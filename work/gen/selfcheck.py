# 화면 자기검수(렌더 뒤 비평) — 기본은 Code2Video(showlab, MIT, work/gen/code2video/SOURCE.txt), 비교용으로 TEA(TheoremExplainAgent, MIT, work/gen/tea/SOURCE.txt).
#   12/2 지휘자: 영상 전수 조사(work/research/quality/survey-video-1202.md) 화면 1위 Code2Video — 렌더 후 비평 빼면 −6.5/−21.3(절제 표),
#   6×6 격자 앵커 빼면 −9.8/−26.8. 소리+화면을 보이면 사람 판단과 Spearman 0.71, 화면만 0.62(arXiv 2512.21402 Table 4).
#
# ── Code2Video(기본) — 출처: src/agent.py · prompts/stage4.py (main, WebFetch로 읽음 — 원문 재현은 거부돼 함수 이름·요약 기준, 줄은 ≈)
#   get_mllm_feedback(agent.py≈382)   : 장면 영상 + 격자 기준 그림(GRID.png, agent.py≈98)을 Gemini에 보이고 get_prompt4_layout_feedback(stage4.py≈5)로 묻는다
#   답 꼴                              : {"layout": {"has_issues": bool, "improvements": [{problem, solution, line_number, object_affected}]}} — 문제 최대 3개, 격자 칸으로 해법
#   optimize_with_feedback(agent.py≈437): has_issues가 아니면 그대로, 맞으면 그 장면 코드만 고친다(GridCodeModifier, 실패 시 get_feedback_improve_code로 전체 다시 — stage4.py≈83),
#                                        고치기 시도 max_feedback_gen_code_tries = 3
#   render_section(agent.py≈507)      : feedback_rounds 기본 2번 비평 → 고침 → 다시 렌더
#   get_feedback_list_prefix(stage4.py≈68): 'MLLM FEEDBACK IMPROVEMENTS' 머리 + 줄마다 개선점 — 고치기 프롬프트에 그대로 붙인다
#   우리로 옮기며 바꾼 것: ① Manim 코드 줄 번호 → 장면 목록 JSON의 항목 번호(item_index) ② 왼쪽 강의 노트 칸 → 우리 화면의 제목 띠(위)·자막 띠(아래)
#     ③ 우리 kind는 칸 위치가 부품 코드에 박혀 있어(place_at_grid 같은 자유 배치 없음) 해법은 '격자 칸 + data 바꾸기(글자 줄이기·줄 수 줄이기·kind 바꾸기·화면 나누기)'로 적게 함
#     ④ 위치표(GridPositionExtractor) 자리: 우리 props엔 좌표가 없어 계산 못 함(확인 안 함) — 대신 화면마다 kind·글자를 적어 준다
#     ⑤ GRID.png: Code2Video 그림 파일을 받지 않고 같은 꼴(6×6, 행 A–F·열 1–6)을 1920×1080 위에 그려 만든다(grid_png)
#   소리: 목소리(voice.json)가 있으면 미리보기에 실제 소리가 들어가 그대로 보인다. 없으면 무음이라 프롬프트에 그렇게 적는다.
# ── TEA(비교, --critic tea) — visual_self_reflection(src/core/code_generator.py) + prompt_visual_self_reflection.txt 원문을 SUB_VSR 표대로만 바꿈,
#   '<LGTM>'이면 끝(src/core/video_renderer.py≈101). banned_reasonings 대조는 원문 목록을 못 읽어 안 함(확인 안 함).
#   py -3.12 work/gen/selfcheck.py <mp4> <scene{n}_v{k}.json> <plan_text 파일> [--critic tea|code2video]
import base64, io, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE)
sys.path.insert(0, WORK); sys.path.insert(0, HERE)   # gen 먼저 — work/selfcheck.py(다른 파일)와 이름이 같다
GRID = os.path.join(HERE, 'code2video', 'GRID.png')
FEEDBACK_ROUNDS = 2            # Code2Video render_section feedback_rounds 기본 2
MAX_FEEDBACK_GEN_TRIES = 3     # Code2Video max_feedback_gen_code_tries = 3
ROWS, COLS = 'ABCDEF', 6


def grid_png():
    """⑤ 6×6 격자 기준 그림(행 A–F 위→아래, 열 1–6 왼→오른, 1920×1080)."""
    if os.path.exists(GRID): return GRID
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1920, 1080; im = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(im)
    try: ft = ImageFont.truetype('arial.ttf', 40)
    except Exception: ft = ImageFont.load_default()
    for i in range(COLS + 1): dr.line([(i * W / COLS, 0), (i * W / COLS, H)], fill='black', width=3)
    for j in range(len(ROWS) + 1): dr.line([(0, j * H / 6), (W, j * H / 6)], fill='black', width=3)
    for j, r in enumerate(ROWS):
        for i in range(COLS): dr.text((i * W / COLS + 18, j * H / 6 + 14), f'{r}{i + 1}', fill='black', font=ft)
    os.makedirs(os.path.dirname(GRID), exist_ok=True); im.save(GRID); return GRID


# ───────── Code2Video get_prompt4_layout_feedback 자리 ─────────
C2V_PROMPT = """1. Analysis requirements
Review this rendered scene video only for layout and spatial positioning. Use the provided reference image (6x6 grid) for precise spatial analysis. Remove overlaps and obstructions and make better use of the grid space.
{audio_note}

2. Content context
Title: {title}
Narration lines (subtitles at the bottom): {lines}
Current screens (item_index: kind and on-screen text; exact grid occupancy is not computed):
{table}

3. Visual anchor system
The frame is divided into a 6x6 grid: rows A-F (top to bottom), columns 1-6 (left to right), cells A1 to F6 (see the reference image).
The title band at the top and the subtitle band at the bottom are fixed; they must stay unobstructed.
Each screen is one of our fixed scene kinds: element positions are set by the kind, so a fix is expressed as grid cells plus a change to that item's data
(shorter text, fewer rows, splitting into two screens, or another kind from: {kinds}).

4. Layout assessment
- Elements blocking the title band or the subtitle band [ATTENTION]
- Overlapping elements (numbers, labels, bars, lines, tags)
- Off-screen or clipped elements [ESPECIALLY for LONG LABEL]
- Poor grid utilization (large empty areas, or everything crammed into a few cells)
- Elements that should disappear or change but stay on screen too long

5. Mandatory constraints
- Use only colors from: {colors}.
- Never change the narration text or which narration lines exist; you may change which screen shows which narration index.
- Keep labels within 1 grid unit of the object they label.

6. Output format — exactly this JSON:
```json
{{"layout": {{"has_issues": true, "improvements": [{{"problem": "...", "solution": "Cells C2-D5: ...", "item_index": 0, "object_affected": "..."}}]}}}}
```

7. Solution requirements
- Every solution names specific grid cells.
- At most 3 layout problems, the ones that most affect the visual experience.
- No video timestamps. Concise problems, detailed actionable solutions.
- Solution positions must not overlap with each other.
Write problem and solution in Korean."""

# Code2Video get_feedback_list_prefix + get_feedback_improve_code 자리(고치기 — 그 장면 JSON만 다시)
C2V_FIX = """MLLM FEEDBACK IMPROVEMENTS:
{bullets}

You are an expert in building educational videos from our screen scene list (JSON props for Remotion scene kinds). Improve the scene list JSON below based on the feedback.
Keep every narration index exactly once and in order; never change narration text. Use only these kinds: {kinds}; data must match the component code shapes.

Current scene list JSON:
```json
{code}
```

The code that draws each kind:
{docs}

Output only the updated full JSON array. No explanation.
```json
[ ... ]
```"""


def _table(code):
    try: items = json.loads(code)
    except Exception: return code[:3000]
    out = []
    for i, it in enumerate(items):
        txt = [t for t in re.findall(r'"([^"]*[가-힣][^"]*)"', json.dumps(it.get('data', {}), ensure_ascii=False))][:6]
        out.append(f'{i}: {it.get("kind")} · lines {it.get("lines")} · ' + ' / '.join(txt))
    return '\n'.join(out)


def _parse_json(txt):
    m = re.search(r'```json(.*?)```', txt, re.DOTALL)
    body = m.group(1) if m else txt[txt.find('{'): txt.rfind('}') + 1]
    return json.loads(body.strip())


def code2video(mp4, code, title, lines, kinds, colors, has_audio, log_path=None):
    """get_mllm_feedback: 영상(소리 그대로) + GRID.png → {'verdict': 'LGTM'|'FIX', 'improvements': [...], 'model'}."""
    import viewer, screen
    f = viewer.upload(mp4, 'gen c2v ' + os.path.basename(mp4))
    g = base64.b64encode(open(grid_png(), 'rb').read()).decode()
    note = ('The video has the recorded narration audio; listen to it and check that each screen matches what is being said.' if has_audio else
            'This preview has no narration audio yet (silent); the narration is the subtitle text at the bottom.')
    p = C2V_PROMPT.format(audio_note=note, title=title, lines='; '.join(lines), table=_table(code), kinds=', '.join(kinds), colors=', '.join(colors))
    parts = [{'file_data': {'mime_type': 'video/mp4', 'file_uri': f['uri']}}, {'inline_data': {'mime_type': 'image/png', 'data': g}}, {'text': p}]
    m, txt, usage, sec, fin = screen.ask(parts, res='MEDIA_RESOLUTION_HIGH', max_out=16000)
    if log_path: open(log_path, 'w', encoding='utf-8').write(f'# critic code2video · model {m} · {sec}s · finish {fin} · audio {has_audio}\n' + txt)
    try: L = _parse_json(txt)['layout']
    except Exception as e: return {'verdict': 'ERROR', 'error': f'비평 JSON을 못 읽음: {e}', 'model': m, 'raw': txt[:1500]}
    imp = (L.get('improvements') or [])[:3]
    return {'verdict': 'FIX' if L.get('has_issues') and imp else 'LGTM', 'improvements': imp, 'model': m}


def code2video_fix(code, improvements, kinds, docs, log_path=None):
    """optimize_with_feedback: 개선점으로 그 장면 JSON만 다시(최대 MAX_FEEDBACK_GEN_TRIES)."""
    import screen
    bullets = '\n'.join(f"- [item {x.get('item_index')}] {x.get('problem')} → {x.get('solution')}" for x in improvements)
    p = C2V_FIX.format(bullets=bullets, kinds=', '.join(kinds), code=code, docs=docs)
    err = None
    for t in range(MAX_FEEDBACK_GEN_TRIES):
        txt = screen.llm(p if not err else p + f'\n\nYour previous output could not be parsed: {err}. Output only the JSON array.', f'c2v_fix{t}')
        if log_path: open(log_path, 'a', encoding='utf-8').write(f'\n# fix try {t}\n' + txt)
        try: return screen.extract_json(txt)
        except Exception as e: err = str(e)[:200]
    return None


# ───────── TEA(비교) ─────────
SUB_VSR = [
    ('You are an expert in Manim animations', "You are an expert in our screen (Remotion scene list JSON → rendered video) and educational video quality assessment. Your task is to analyze a rendered video of one scene and its narration to identify areas for visual and narrative improvement, ensuring alignment with the provided implementation plan and enhancing the video's teaching effectiveness.",
     '① 도구 이름 Manim → 우리 화면'),
    ('Please analyze the provided Manim video', 'Please analyze the provided video. If the soundtrack is silent, the narration audio is not recorded yet: the narration is the subtitle text at the bottom and the "lines[].text" fields; judge narration clarity and sync against that text. Conduct a thorough self-reflection focusing on the following aspects:',
     '② 목소리 전 미리보기는 무음일 수 있다'),
    ('Then, you must return the updated Python code', "If any issues are identified in visual presentation, narration, or plan alignment, please provide a detailed reflection on the issues and how to improve the video's visual quality and narration effectiveness. Then, you must return the updated scene list JSON (the complete JSON array, same format as the Generated Scene List JSON) that directly addresses these issues. Only change kinds, data and the grouping of narration indexes; never change the narration text.",
     '① Python 코드 → 장면 목록 JSON · 대본은 이 단계가 고치지 않음'),
    ('=Manim Implementation Plan:', 'Implementation Plan (storyboard):', '① 이름'),
    ('=Generated Code:', 'Generated Scene List JSON (each item: kind, data, lines = narration indexes shown on that screen):', '① 코드 → 장면 목록 JSON'),
    ('[Improved Python Code', '[Improved scene list JSON array - complete - directly addressing reflection points]', '① 출력 형식'),
]
WORDS = [('Manim Implementation Plan', 'Implementation Plan', '① 이름(3번 항목 본문)'),
         ('the code ', 'the scene list JSON ', '① 코드 → JSON(3번 항목 본문)')]


def tea_prompt(plan_text, code):
    import plan as P
    L = open(os.path.join(P.RAW, 'prompt_visual_self_reflection.txt'), encoding='utf-8').read().split('\n')
    for key, new, why in SUB_VSR:
        exact = key.startswith('=')
        hit = [i for i, l in enumerate(L) if (l.strip() == key[1:] if exact else key in l)]
        if len(hit) != 1: raise RuntimeError(f'prompt_visual_self_reflection.txt: TEA 원문 줄 "{key[:40]}"이 {len(hit)}곳 — 원문이 바뀌었다')
        L[hit[0]] = new
    t = '\n'.join(L)
    for old, new, why in WORDS: t = t.replace(old, new)
    left = [l for l in t.split('\n') if re.search(r'manim|python', l, re.I)]
    if left: raise RuntimeError(f'바꾼 뒤에도 Manim/Python이 남음 — {left[0][:80]}')
    return t.format(implementation=plan_text, generated_code=code) + P.LANG


def tea(mp4, plan_text, code, log_path=None):
    import viewer, screen
    f = viewer.upload(mp4, 'gen tea ' + os.path.basename(mp4))
    parts = [{'file_data': {'mime_type': 'video/mp4', 'file_uri': f['uri']}}, {'text': tea_prompt(plan_text, code)}]
    m, txt, usage, sec, fin = screen.ask(parts, res='MEDIA_RESOLUTION_HIGH', max_out=32000)
    if log_path: open(log_path, 'w', encoding='utf-8').write(f'# critic tea · model {m} · {sec}s · finish {fin}\n' + txt)
    if '<LGTM>' in txt: return {'verdict': 'LGTM', 'model': m}
    ref = (re.search(r'<reflection>(.*?)</reflection>', txt, re.DOTALL) or [None, txt])[1].strip()
    mm = re.search(r'<code>(.*?)</code>', txt, re.DOTALL); code2 = None
    if mm:
        try: code2 = json.loads(re.sub(r'^\s*```(?:json)?|```\s*$', '', mm.group(1).strip()).strip())
        except Exception as e: ref += f'\n(JSON 못 읽음: {e})'
    return {'verdict': 'FIX', 'reflection': ref, 'code': code2, 'model': m}


if __name__ == '__main__':
    a = sys.argv[1:]
    mp4, code_f, plan_f = a[:3]; critic = a[a.index('--critic') + 1] if '--critic' in a else 'code2video'
    code = open(code_f, encoding='utf-8').read()
    if critic == 'tea': r = tea(os.path.abspath(mp4), open(plan_f, encoding='utf-8').read(), code)
    else:
        import screen
        cid, c, _ = screen.pick_comp([x['kind'] for x in json.loads(code)])
        r = code2video(os.path.abspath(mp4), code, os.path.basename(mp4), [], sorted(c['kinds']), screen.colors(c), False)
    print(json.dumps(r, ensure_ascii=False, indent=1)[:4000])
