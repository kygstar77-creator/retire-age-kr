# 기획 단계 — TheoremExplainAgent(TEA, MIT, work/gen/tea/SOURCE.txt) video_planner.py 흐름을 그대로 옮김(2026-12-02 사장님 "법칙 만들지 말고 베껴서 100% 기계화").
#   TEA: generate_scene_outline(prompt_scene_plan) → 장면마다 동시에 _generate_scene_implementation_single
#        (vision_storyboard → technical_implementation → animation_narration).
#   여기: 장면 계획(plan.json) → 장면별 스토리보드(storyboard.json). 해설 대본은 script.py.
#   TEA의 technical_implementation(Manim 코드 계획)은 건너뛴다 — 우리 화면은 기존 부품 조립이라 코드 계획 단계가 없다(화면 단계에서 만든다).
#   py -3.12 work/gen/plan.py [videoId]   # queue.json 맨 앞 new(또는 그 videoId) 하나로 out/<날짜>_<videoId>/에 plan.json·storyboard.json
# 프롬프트는 tea/prompts_raw/ 원문을 읽어 아래 SUB_* 표대로만 바꾼다. 표의 한 줄 = 바꾼 곳 하나(주석: TEA 원문 → 바꾼 이유).
#   원문 줄을 못 찾거나, 바꾼 뒤 'Manim'이 남으면 멈춘다(원문이 바뀌었거나 옮기다 빠진 것).
# 이 파일이 새로 정한 것은 없다: 순서·내용은 TEA, 바꾼 것은 ① 도구 이름(Manim→우리 화면 장면 목록 JSON) ② 주제=queue.json 클릭 제목 하나 ③ 한국어 출력 ④ rules.json 확인 규칙 덧붙임.
import concurrent.futures, datetime, glob, json, os, re, subprocess, sys, tempfile, time, collections
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE)
RAW = os.path.join(HERE, 'tea', 'prompts_raw')
OUT = os.path.join(HERE, 'out')
KST = datetime.timezone(datetime.timedelta(hours=9))
CLAUDE_GLOB = os.path.join(os.environ.get('APPDATA', r'C:\Users\강영준\AppData\Roaming'), 'Claude', 'claude-code', '*', '*', 'claude.exe')
CALLS = []   # [(단계, 엔진, 초)] — 마지막 보고용 LLM 호출 수
CLAUDE_DEAD = []   # 로그인 만료 같은 실패가 한 번 나면 이 실행 안에서는 claude를 다시 부르지 않는다(12/2 시험: 11번 같은 인증 오류)

# ───────── LLM: claude.exe 헤드리스 먼저, 실패하면 second_opinion.py 방식 Gemini ─────────
def claude_exe():
    c = glob.glob(CLAUDE_GLOB)
    return max(c, key=os.path.getmtime) if c else None


def llm(prompt, tag):
    t0 = time.time()
    sys.path.insert(0, HERE); import codexllm   # 12/3: Codex(ChatGPT 유료 구독) 먼저 — 무료 Gemini 하루 한도에 안 묶이게
    a = codexllm.ask(prompt)
    if a: CALLS.append((tag, 'codex', round(time.time() - t0))); return a
    exe =None if (CLAUDE_DEAD or os.environ.get('GEN_LLM') == 'gemini') else claude_exe()   # GEN_LLM=gemini: claude 로그인 만료 동안 Gemini만(12/2 지휘자)
    if exe:
        try:
            # 빈 임시 폴더에서 돌린다 — 저장소 CLAUDE.md·메모리를 읽혀 토큰을 쓰지 않게
            r = subprocess.run([exe, '-p', '--output-format', 'json', '--tools', ''], input=prompt, capture_output=True,
                               text=True, encoding='utf-8', errors='replace', timeout=1200, cwd=tempfile.gettempdir())
            j = json.loads(r.stdout or '{}')
            if r.returncode == 0 and not j.get('is_error') and (j.get('result') or '').strip():
                CALLS.append((tag, 'claude', round(time.time() - t0))); return j['result']
            msg = (j.get('result') or r.stderr or '')
            if 'authenticat' in msg or 'login' in msg: CLAUDE_DEAD.append(msg[:200])
            print(f'  [{tag}] claude 실패(코드 {r.returncode}): {msg[:160]} — Gemini로')
        except Exception as e:
            print(f'  [{tag}] claude 실패: {type(e).__name__} {str(e)[:120]} — Gemini로')
    sys.path.insert(0, WORK); import second_opinion as so   # 키는 so.KEY(파일에서 읽음) — 출력하지 않는다
    sys.path.insert(0, HERE); import gemini   # 12/3: 하루 한도(429 PerDay)로 막힌 모델은 건너뛰고, 다 막히면 gemini.Exhausted — run.py가 이 단계에서 멈추고 다음 실행에서 이어 간다
    for rnd in range(3):   # 동시 호출이면 429(분당)·503이 몰린다(12/2 시험) — 모델 한 바퀴 실패 시 쉬고 두 번 더. 하루 한도면 쉬지 않고 바로 Exhausted
      if rnd: time.sleep(30 * rnd)
      try: m, r = gemini.call([{'text': prompt}], so.MODELS, tag=tag)
      except gemini.Exhausted: raise
      except RuntimeError as e: print(f'  [{tag}] {e}'); continue
      t, _ = gemini.text_of(r)
      if t.strip(): CALLS.append((tag, m, round(time.time() - t0))); return t
    raise RuntimeError(f'{tag}: claude·Gemini 모두 실패')


# ───────── TEA 원문 → 우리 판 ─────────
def rules_text():
    """④ rules.json의 확인된 규칙(rules)만 — 후보(candidates)는 측정이 2편 이상 겹쳤을 뿐 확정 전이라 넣지 않는다."""
    R = json.load(open(os.path.join(HERE, 'rules.json'), encoding='utf-8'))
    out = ['**Measured rules for our channel (each has measured evidence; follow them):**']
    for r in R.get('rules', []): out.append(f"*   {r['text']} (근거: {r['evidence'][0]}; {r['date']})")
    return '\n'.join(out)


# ③ 출력 언어 — TEA 원문에는 언어 지시가 없다(영어 출력) → 한국어 시청자용. 태그·영어 머리말은 파싱에 쓰므로 그대로 두게 한다.
LANG = ('\n\n**Output language:** Write all planned content and all narration in Korean (한국어). '
        'Keep the XML tags and English field labels (e.g., `Scene Title:`) exactly as specified.')

# 공통 낱말 바꾸기(모든 원문에 차례로, 줄 바꾸기 뒤에 적용). (원문 낱말, 바꿀 말, 이유)
SUB_WORDS = [
    ('0.5 units', '68px', 'Manim 단위 → 우리 1920×1080 화면 px: Manim 화면 높이 8 units = 1080px이라 0.5u = 67.5px(숫자는 TEA 그대로, 단위만 환산)'),
    ('0.3 units', '41px', '같은 환산: 0.3u = 40.5px'),
    ('0.3 unit spacing', '41px spacing', '같은 환산(단수형 표기)'),
    ('Manim objects', 'screen elements', '도구 이름: Manim 객체 → 우리 화면 요소'),
    ('`run_time`', 'duration (seconds)', 'Manim 인자 이름 → 초'),
    ('`Wait()`', 'pause', 'Manim Wait() → 쉼(초)'),
    ('`Wait`', 'pause', 'Manim Wait → 쉼(초)'),
    ('VGroups', 'groups', 'Manim VGroup → 요소 묶음'),
    ('VGroup', 'group', 'Manim VGroup → 요소 묶음'),
    ('Mobjects', 'elements', 'Manim Mobject → 화면 요소'),
    ('`Animation` type', 'motion type', 'Manim Animation 클래스 → 움직임 종류'),
]

def length_target():
    """⑤ 길이·장 수 목표 — 옛 흐름이 실제로 낸 결과를 잰다(12/3 지휘자: '옛 흐름이 결과를 낸 건 따른다'). 새로 정한 숫자 없음.
    TEA 원문 '장면 3~7개'는 수학 정리 해설 기준이라 G-1203이 5장·178초로 나왔다(ytlong 8분 관문에 걸림).
      초: state/legacy_pubvids.json 공개 롱폼(#shorts 아님) 길이의 사분위(p25~p75). 아래는 ytlong gate 8분(중간 광고 자격)보다 낮출 수 없다.
      장: 옛 편 ep/*/meta.json chapters 개수의 사분위(생성기 편 made_by=gen/run.py 제외).
      말 속도: 옛 편 voice.json(Chirp 3 HD Charon) 글자(공백 뺌)/초 중앙, 줄당 글자 중앙."""
    import statistics as S
    q = lambda xs, p: sorted(xs)[min(len(xs) - 1, int(len(xs) * p))]
    pv = json.load(open(os.path.join(HERE, 'state', 'legacy_pubvids.json'), encoding='utf-8'))['videos']
    secs = [v['sec'] for v in pv if '#shorts' not in v.get('title', '').lower() and v.get('sec', 0) > 90]
    EPS = os.path.join(WORK, 'research', 'longform', 'ep'); ch, cps, cpl = [], [], []
    for m in glob.glob(os.path.join(EPS, '*', 'meta.json')):
        try: j = json.load(open(m, encoding='utf-8'))
        except Exception: continue
        if j.get('made_by') == 'gen/run.py': continue
        if j.get('chapters'): ch.append(len(j['chapters']))
        v = os.path.join(os.path.dirname(m), 'voice.json')
        try: vj = json.load(open(v, encoding='utf-8'))
        except Exception: continue
        if 'Charon' not in vj.get('voice', '') or not vj.get('seconds'): continue
        ls = [re.sub(r'\s', '', l['text']) for s in vj['sections'] for l in s['lines']]
        if ls: cps.append(sum(map(len, ls)) / vj['seconds']); cpl.append(S.median(map(len, ls)))
    lo, hi = max(8 * 60, q(secs, .25)), max(8 * 60, q(secs, .75))   # 8분 = ytlong gate(281행)
    r = S.median(cps)
    return {'sec': (lo, hi), 'chapters': (q(ch, .25), q(ch, .75)), 'cps': round(r, 2), 'chars': (round(lo * r), round(hi * r)),
            'chars_per_line': round(S.median(cpl)), 'n': {'videos': len(secs), 'chapters': len(ch), 'voice': len(cps)}}


LT = length_target()

# prompt_scene_plan.txt — (원문 줄에 들어 있는 글, 새 줄(None=지움), 이유)
SUB_PLAN = [
    # TEA 원문 "2. The total number of scenes should be between 3 and 7." → ⑤ 옛 공개 롱폼 장 수 사분위
    ('The total number of scenes should be between 3 and 7.', f'2. The total number of scenes should be between {LT["chapters"][0]} and {LT["chapters"][1]}. Each scene is one chapter of a {LT["sec"][0] // 60}-{LT["sec"][1] // 60} minute narrated video.',
     f'⑤ 장 수: TEA 3~7(수학 정리) → 옛 롱폼 meta.json 장 수 사분위 {LT["chapters"]}(n={LT["n"]["chapters"]})'),
    # TEA 원문 "*Use only Manim built-in elements and procedural generation." → ① 도구 이름
    ('*Use only Manim built-in elements', '7. **No External Assets:** Do not import any external files (images, audio, video). *Use only the built-in scene kinds of our screen (Remotion scene list JSON) and procedural generation.',
     '① 도구 이름: Manim 내장 요소 → 우리 화면 장면 kind'),
    # TEA 원문 "Focus on in-depth explanation of the theorem." → ② 주제 단위
    ('in-depth explanation of the theorem', '8. **Focus on in-depth explanation of the topic (the viewer\'s question in the clicked title). Do not include any promotional elements (like YouTube channel promotion, subscribe messages, or external resources) or quiz sessions. Detailed example questions are acceptable and encouraged.**',
     '② 주제 단위: 정리(theorem) → 시청자가 클릭한 제목 하나'),
]

# prompt_scene_vision_storyboard.txt
SUB_STORY = [
    # TEA "expert in educational video production and Manim animation." → ①
    ('You are an expert in educational video production and Manim animation.', 'You are an expert in educational video production and in building videos from our screen scene list (JSON of Remotion scene kinds).', '① 도구 이름'),
    # TEA "thinking in Manim terms" → ①
    ('thinking in Manim terms', 'Create a scene vision and storyboard plan for Scene {scene_number}, thinking in terms of our screen scene kinds, and strictly adhering to the defined spatial constraints.', '① 도구 이름'),
    # TEA "The following manim plugins are relevant to the scene:" (RAG 플러그인 목록 자리) → ① 우리 부품 목록
    ('The following manim plugins are relevant to the scene:', 'Our screen scene kinds (kind: data keys, most used first). Use only these kinds:', '① TEA가 플러그인 목록을 넣던 자리에 우리 화면 부품(kind) 목록을 넣는다'),
    # TEA "Relative positioning (`next_to`, `align_to`, `shift`) from `ORIGIN` ..." → ①
    ('Relative positioning (`next_to`', '3.  Relative positioning (slots of the kind, or next to / aligned with another element) from the center, margins, or element references. **No absolute coordinates are allowed.** All positioning MUST be relative and clearly specified using reference points.', '① Manim 위치 메서드 이름 → 부품 칸·다른 요소 기준'),
    # TEA "effective use of Manim objects and animations" → ①
    ('effective use of Manim objects and animations', "*   Focus on clear visual communication of the scene's learning objective through effective use of our scene kinds and their motion, while strictly adhering to the defined spatial constraints.", '① 도구 이름'),
    # TEA "in Manim terms to guide human implementation" → ① 사람 구현 대신 코드가 장면 목록을 조립
    ('in Manim terms to guide human implementation', '*   Provide detailed visual descriptions in scene-kind terms (kind + data) so our code can assemble the scene list.', '① 도구 이름 · 구현 주체(사람 → 우리 조립 코드)'),
    # TEA "visualization of the theorem" → ②
    ('visualization of the theorem', '*   Prioritize explanation and visualization of the topic. Do not include any promotional elements or quiz sessions.', '② 주제 단위'),
    # TEA "**Common Mistakes:**" + Triangle 줄 → 지움
    ('**Common Mistakes:**', None, '① Manim API 함정(Triangle 클래스) — 우리 도구엔 없는 함정'),
    ('The Triangle class in Manim', None, '① 같은 이유'),
    # TEA "**Manim Plugins:**" 절 → 지움
    ('**Manim Plugins:**', None, '① Manim 플러그인 권유 — 우리 도구엔 플러그인이 없다(TEA도 RAG를 끄면 빈 목록)'),
    ('Consider using established Manim plugins', None, '① 같은 이유'),
    # TEA "Visual learning objectives ... *specific Manim object types* ... (`MathTex`, `Shapes` ...)" → ①
    ('**Visual learning objectives for viewers:**', '    - **Visual learning objectives for viewers:** Think about *specific scene kinds* that best represent the learning objective. Example: "Show the two compared values as a `vs` scene." Be specific about scene kinds (e.g., `big`, `bars`, `line`, `vs`, `rows`).', '① Manim 클래스 예시 → 우리 kind 예시(가장 많이 쓴 kind에서)'),
    # TEA "How Manim visuals & animations support learning? Consider `MathTex` ..." → ①
    ('How Manim visuals & animations support learning?', '    - How our scene kinds & motion support learning? Consider `big`, `bars`, `line`, `vs`, `rows`. Focus on spatial arrangement and clarity, ensuring adherence to safe area margins and minimum spacing (41px).', '① 도구 이름'),
    # TEA "Key concepts to emphasize visually ... Use `MathTex` ... `Tex` ..." → ① LaTeX 조판 지시는 뺌
    ('Key concepts to emphasize visually', '    - Key concepts to emphasize visually using visual hierarchy and spatial arrangement in our screen, while respecting safe area margins and minimum spacing (41px).', '① MathTex/Tex(LaTeX) 지시 — 우리 화면엔 LaTeX 없음'),
    # TEA "Visual Flow & Pacing (Manim Animation Sequence)" → ①
    ('Visual Flow & Pacing (Manim Animation Sequence)', '1.  **Visual Flow & Pacing (scene list sequence)**:', '① 도구 이름'),
    # TEA "Describe the sequence of Manim visuals and animations (`Text`, `Circle` ...)" → ①
    ('Describe the sequence of Manim visuals and animations', '    - Describe the sequence of scene kinds and their motion (appear, count up, highlight, transition). Be specific about timing (seconds).', '① Manim 애니메이션 클래스 → 움직임 종류'),
    # TEA "Key visual moments: composition and arrangement of Manim elements ... `.move_to(ORIGIN)` ..." → ①
    ('Key visual moments: composition', '    - Key visual moments: composition and arrangement of elements within the kind, ensuring all elements are within safe area margins and maintain a minimum 41px spacing.', '① Manim 메서드 예시 뺌'),
    # TEA "Visual transitions between ideas using Manim animations (`Transform` ...)" → ①
    ('Visual transitions between ideas using Manim animations', '    - Visual transitions between ideas (cut, fade, slide). Specify the transition and its timing.', '① 도구 이름'),
    # TEA "Scene pacing (pauses, action) and Manim animation timing's role. Use `Wait()` ..." → ①
    ('Scene pacing (pauses, action) and Manim animation timing', "    - Scene pacing (pauses, action) and timing's role. Use pauses (seconds) for transition buffers and visual clarity.", '① 도구 이름'),
    # TEA "start with a **Visual Element**: ... plugin ..." → ①
    ('For each sub-scene, start with a **Visual Element**', '        - For each sub-scene, start with a **Visual Element**: the scene kind that drives the explanation (one of the kinds listed above).', '① 시각 요소 = 우리 kind'),
    # TEA "Describe step-by-step the Manim animations" → ①
    ('Detail the **Animation Sequence**', '        - Detail the **Animation Sequence**: Describe step-by-step the motion and visual elements for each sub-scene. Be specific about:', '① 도구 이름'),
    # TEA Text Usage Guidelines 4줄(MathTex/Tex) → 지움
    ('**Text Usage Guidelines:**', None, '① LaTeX 조판 규칙 — 우리 화면엔 LaTeX 없음'),
    ('**Use `MathTex` *only*', None, '① 같은 이유'),
    ('**Use `Tex` for all other text', None, '① 같은 이유'),
    ('wrap the text portions in', None, '① 같은 이유'),
    # TEA "Manim object classes (`MathTex`, `Circle` ...)" → ①
    ('Manim object classes (`MathTex`', '            - Scene kinds and their `data` keys (from the list above), prioritizing numbers and visual elements over text.', '① Manim 클래스 → 우리 kind·data 칸'),
    # TEA "Animation types (`Create`, `Write` ...) and their parameters" → ①
    ('Animation types (`Create`', '            - Motion types (appear, write, fade in, transform, highlight) and their duration in seconds.', '① Manim 애니메이션 클래스 → 움직임 종류'),
    # TEA "Positioning of objects using relative positioning methods (`.next_to()` ...)" → ①
    ('Positioning of objects using relative positioning methods', '            - Positioning of elements using relative positioning (slot of the kind, next to another element). **No absolute coordinates allowed.**', '① Manim 메서드 이름 뺌'),
    # TEA "Color and style specifications (e.g., `color=BLUE`, `stroke_width=2` ...)" → ①
    ('Color and style specifications', '            - Color and style specifications (which element is emphasized).', '① Manim 인자 예시 뺌'),
    # TEA 출력 꼴 끝줄 "</SCENE_VISION_STORYBOARD_PLAN>" 앞에 우리 화면 장면 목록(JSON) 칸을 넣는다 → ① 우리 도구가 읽는 꼴
    ('=</SCENE_VISION_STORYBOARD_PLAN>', '[SCENE_LIST_JSON]\n```json\n[{{"sub": 1, "kind": "<one kind from the list>", "data": {{}}, "visual": "<what is on screen>", "motion": "<animation sequence>", "pause_s": 0.5}}]\n```\n</SCENE_VISION_STORYBOARD_PLAN>',
     '① TEA 부속 장면(Visual Element·Animation Sequence·Wait)을 우리 화면 장면 목록(JSON)으로도 내게 함 — 화면 단계가 코드로 읽는다'),
]


def adapt(name, line_subs, fmt, words=()):
    """TEA 원문 읽기 → 줄 바꾸기(line_subs) → 낱말 바꾸기(words, SUB_WORDS) → TEA처럼 .format 채움 → ③ 언어 + ④ 규칙 덧붙임."""
    lines = open(os.path.join(RAW, name), encoding='utf-8').read().split('\n')
    for key, new, why in line_subs:
        exact = key.startswith('=')
        hit = [i for i, l in enumerate(lines) if (l.strip() == key[1:] if exact else key in l)]
        if len(hit) != 1: raise RuntimeError(f'{name}: TEA 원문 줄 "{key[:50]}"이 {len(hit)}곳 — 원문이 바뀌었다, 표를 다시 맞춰야 한다')
        if new is None: del lines[hit[0]]
        else: lines[hit[0]] = new
    t = '\n'.join(lines)
    for old, new, why in list(words) + SUB_WORDS: t = t.replace(old, new)
    left = [l for l in t.split('\n') if re.search(r'manim', l, re.I)]
    if left: raise RuntimeError(f'{name}: 바꾼 뒤에도 Manim이 남음 — {left[0][:80]}')
    return t.format(**fmt) + LANG + '\n\n' + rules_text()


def changes():
    """바꾼 곳 수: 줄 표 + 낱말 표 + 언어 1 + 규칙 1(+script.py 표는 그쪽에서 더한다)."""
    return len(SUB_PLAN) + len(SUB_STORY) + len(SUB_WORDS) + 2


def kinds_list(n=30):
    """우리 화면 부품 목록: work/video/*.json props에서 실제로 쓴 kind를 많이 쓴 순으로, 각 kind의 data 칸 이름과 함께.
    30개 = 디자인 정체성 '부품 30개만 조립'(firemap-design-identity)."""
    c, keys = collections.Counter(), {}
    for f in glob.glob(os.path.join(WORK, 'video', '*.json')):
        try: d = json.load(open(f, encoding='utf-8'))
        except Exception: continue
        if not (isinstance(d, dict) and isinstance(d.get('scenes'), list)): continue
        for s in d['scenes']:
            if isinstance(s, dict) and s.get('kind'):
                c[s['kind']] += 1
                if isinstance(s.get('data'), dict): keys.setdefault(s['kind'], list(s['data'].keys())[:8])
    return '\n'.join(f"- {k}: {', '.join(keys.get(k, [])) or '(data 없음)'}" for k, _ in c.most_common(n))


def topic_desc(it):
    """② TEA의 description(정리 설명) 자리 — 큐 항목에 있는 사실만 적는다."""
    return (f"Viewers clicked this competing video title: \"{it['clicked_title']}\" (channel {it['channel']}, "
            f"{it['views']:,} views = {it['x']}x its {it['subs']:,} subscribers, {it['sec']} s long, published {it['published']}). "
            f"Our video answers the same viewer question. Scope: {it['scope']}.")


def pick(vid=None):
    q = json.load(open(os.path.join(HERE, 'queue.json'), encoding='utf-8'))
    for it in q['items']:
        if (vid and it['videoId'] == vid) or (not vid and it.get('status') == 'new'): return it
    raise RuntimeError('큐에 고를 항목이 없음')


def out_dir(it):
    old = sorted(glob.glob(os.path.join(OUT, '*_' + it['videoId'])))   # 같은 주제 폴더가 있으면 이어 쓴다(받은 응답 재사용 — 자정을 넘겨도 다시 부르지 않게)
    d = old[-1] if old else os.path.join(OUT, datetime.datetime.now(KST).strftime('%Y-%m-%d') + '_' + it['videoId'])
    os.makedirs(os.path.join(d, 'raw'), exist_ok=True); return d


def save(d, name, text): open(os.path.join(d, 'raw', name), 'w', encoding='utf-8').write(text)


def cached(d, name, make):
    """같은 폴더에 받은 응답이 있으면 다시 부르지 않는다(중간에 멈춘 실행 이어 하기 — 토큰 아낌)."""
    f = os.path.join(d, 'raw', name)
    if os.path.exists(f) and os.path.getsize(f) > 200: return open(f, encoding='utf-8').read()
    t = make(); save(d, name, t); return t


def parse_outline(text):
    """TEA generate_scene_outline: <SCENE_OUTLINE> 뽑기(없으면 응답 전체) → <SCENE_i> 블록."""
    m = re.search(r'(<SCENE_OUTLINE>.*?</SCENE_OUTLINE>)', text, re.DOTALL)
    outline = m.group(1) if m else text
    scenes = []
    for n, body in re.findall(r'<SCENE_(\d+)>(.*?)</SCENE_\1>', outline, re.DOTALL):
        f = {k: (re.search(rf'{k}:\s*(.*?)(?=\n\s*Scene (?:Title|Purpose|Description|Layout):|\Z)', body, re.DOTALL) or [None, ''])[1].strip()
             for k in ('Scene Title', 'Scene Purpose', 'Scene Description', 'Scene Layout')}
        scenes.append({'n': int(n), 'title': f['Scene Title'], 'purpose': f['Scene Purpose'], 'description': f['Scene Description'],
                       'layout': f['Scene Layout'], 'outline': f'<SCENE_{n}>{body}</SCENE_{n}>'})
    return outline, scenes


def make_plan(it, d):
    desc = topic_desc(it)
    txt = cached(d, 'scene_outline.txt', lambda: llm(adapt('prompt_scene_plan.txt', SUB_PLAN, {'topic': it['clicked_title'], 'description': desc}), 'scene_plan'))
    outline, scenes = parse_outline(txt)
    if not scenes: raise RuntimeError('장면 계획에서 <SCENE_n>을 못 찾음 — raw/scene_outline.txt 확인')
    plan = {'source': 'TEA prompt_scene_plan (work/gen/tea)', 'topic': it['clicked_title'], 'description': desc, 'queue_item': it, 'scenes': scenes}
    json.dump(plan, open(os.path.join(d, 'plan.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return plan


MAX_RETRIES = 5   # TEA generate_video.py:682 '--max_retries' 기본 5 (tea/src_core/generate_video.py)


def storyboard_one(plan, s, d, kinds):
    """TEA _generate_scene_implementation_single 첫 단계(vision_storyboard).
    장면 목록 JSON이 안 읽히면 TEA 렌더 재시도(generate_video.py:382-418 — 오류 메시지를 다시 넣어 고치게, 최대 MAX_RETRIES)처럼
    같은 호출에 오류 메시지와 앞 출력을 붙여 다시 부른다. 손으로 JSON을 고치는 파서는 두지 않는다."""
    base = adapt('prompt_scene_vision_storyboard.txt', SUB_STORY,
                 {'scene_number': s['n'], 'topic': plan['topic'], 'description': plan['description'], 'scene_outline': s['outline'],
                  'relevant_plugins': kinds})
    prompt, err = base, None
    for ver in range(MAX_RETRIES + 1):
        name = f'scene{s["n"]}_vision_storyboard.txt' if ver == 0 else f'scene{s["n"]}_vision_storyboard_v{ver}_fix_log.txt'   # TEA도 _v{n}_fix_log.txt로 남긴다
        txt = cached(d, name, lambda: llm(prompt, f'storyboard{s["n"]}' + (f'_v{ver}' if ver else '')))
        m = re.search(r'(<SCENE_VISION_STORYBOARD_PLAN>.*?</SCENE_VISION_STORYBOARD_PLAN>)', txt, re.DOTALL)
        block = m.group(1) if m else txt
        # 모델이 ```json 울타리를 빼고 내기도 한다(12/2 시험 5장면 중 4) — 울타리는 있어도 없어도 읽는다
        j = re.search(r'\[SCENE_LIST_JSON\]\s*(?:```(?:json)?)?\s*(\[.*\])\s*(?:```)?\s*(?:</SCENE_VISION_STORYBOARD_PLAN>|\Z)', block, re.DOTALL)
        try:
            if not j: raise ValueError('[SCENE_LIST_JSON] section with a JSON array not found')
            lst = json.loads(j.group(1)); err = None; break
        except Exception as e:
            err = f'{type(e).__name__}: {e}'; lst = []
            # TEA fix_code_errors처럼 오류 메시지를 넣는다(프롬프트 말은 TEA prompt_fix_error.txt의 'Error Message:' 칸 그대로)
            prompt = (base + '\n\nYour previous output could not be parsed.\n\nError Message:\n' + err +
                      '\n\nPrevious output:\n' + block +
                      '\n\nFix the error and output the full plan again in the required format. The [SCENE_LIST_JSON] must be valid JSON.')
    return {'n': s['n'], 'title': s['title'], 'scene_list': lst, 'plan_text': block, 'retries': ver, 'error': err}


def make_storyboards(plan, d):
    """TEA generate_scene_implementation_concurrently처럼 장면마다 동시에."""
    kinds = kinds_list()
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(2, len(plan['scenes']))) as ex:
        sb = list(ex.map(lambda s: storyboard_one(plan, s, d, kinds), plan['scenes']))
    json.dump({'source': 'TEA prompt_scene_vision_storyboard (work/gen/tea)', 'scenes': sb},
              open(os.path.join(d, 'storyboard.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return sb


def main(a):
    it = pick(a[0] if a else None); d = out_dir(it)
    plan = make_plan(it, d); make_storyboards(plan, d)
    print('기획:', ' / '.join(s['title'] for s in plan['scenes']), '→', d)
    print('LLM 호출', len(CALLS), CALLS)


if __name__ == '__main__':
    main(sys.argv[1:])
