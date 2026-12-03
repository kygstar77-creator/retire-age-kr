# 화면 단계 — TheoremExplainAgent(TEA, MIT, work/gen/tea/SOURCE.txt)의 '장면 코드 생성 → 렌더 → 오류를 다시 넣어 고침(최대 5회)'을
#   우리 Remotion 장면 props 생성에 그대로 옮김(2026-12-02). TEA에서 'Manim 코드' 자리에 우리 'props 장면 목록 JSON'이 들어간다.
#   입력: gen/out/<편>/storyboard.json(plan.py) · script.md(script.py) [· ep/<편>/voice.json 있으면 줄 길이·소리]
#   출력: gen/out/<편>/screen/scene{n}/code/scene{n}_v{k}.json(+_init_log·_fix_log·_error.log) · media/scene{n}_v{k}.mp4 · succ_rendered.txt
#   py -3.12 work/gen/screen.py <out 폴더> [--scenes 1,2] [--vfix 2] [--critic code2video|tea]   # 장면별 생성·미리보기 렌더·렌더 후 비평(selfcheck.py)
#   12/2 지휘자: 렌더 후 비평 기본 = Code2Video(6×6 격자 칸으로 지적, 문제 장면만 다시, 소리째 보임) — TEA 시각 검수는 --critic tea 비교용
#
# 출처(줄 번호는 커밋 e9ece5d 기준):
#   흐름        TEA src/core/generate_video.py process_scene (tea/src_core/generate_video.py:335-424) — 초기 코드 → while 렌더 → 실패면 fix_code_errors, curr_version+1, max_retries에서 멈춤
#   재시도 수   generate_video.py:682 '--max_retries' 기본 5
#   파일 이름   generate_video.py:375-377·419-422 '{prefix}_scene{n}_v{k}.py'·'_init_log.txt'·'_fix_log.txt' → 우리는 .json
#   렌더·검수   TEA src/core/video_renderer.py render_scene(WebFetch로 읽음, 줄≈32-127): 렌더 실패 → '_v{k}_error.log'에 남기고 오류 문자열을 돌려줌(≈114-121),
#               성공 + use_visual_fix_code면 visual_self_reflection(≈71-110) → '<LGTM>'이면 끝(≈101), 아니면 새 코드로 v+1 다시 렌더(≈104-110), 성공이면 succ_rendered.txt(≈124-125)
#   이어 하기   generate_video.py:568 succ_rendered.txt 있는 장면은 다시 안 함
#   고치기 프롬프트 tea/prompts_raw/prompt_fix_error.txt 원문을 아래 SUB_FIX 표대로만 바꿈
#   첫 생성 프롬프트 TEA task_generator/prompts_raw/prompt_code_generation.txt — WebFetch가 원문 재현을 거부해 요약만 받음(12/2).
#               그래서 원문 대신 요약에 나온 요구(장면 하나=출력 하나, 정해진 색만, 외부 파일 금지, 해설 타이밍에 맞춤, 코드 블록 하나로 출력)만 GEN_PROMPT에 옮겼다.
#               TEA가 additional_context로 넣는 Manim 치트시트(generate_video.py:367) 자리에는 우리 부품의 실제 tsx 코드와 실제 props 예시를 넣는다.
# 이 파일이 새로 정한 것: ① 컴포지션 고르기(장면에 쓴 kind를 모두 그리는 기존 컴포지션 중 가장 최근 것) ② 목소리 전 줄 길이 = 기존 편 실측 초/글자
#   ③ 목소리 전 소리 = public/audio/_silence.wav(research/cardshorts/v3redo.py:68에서 쓰던 방식) ④ 미리보기는 --scale=0.5(짧은 렌더, 본편 품질 설정은 lfrender가 따로)
import datetime, glob, json, os, re, statistics, subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE)
VID = os.path.join(WORK, 'video'); SRC = os.path.join(VID, 'src')
sys.path.insert(0, WORK); sys.path.insert(0, HERE)   # gen 먼저 — work/selfcheck.py(다른 파일)와 이름이 같다
MAX_RETRIES = 5          # TEA generate_video.py:682 (렌더 오류 고치기)
FEEDBACK_ROUNDS = 2      # Code2Video src/agent.py render_section feedback_rounds 기본 2(렌더 후 비평 횟수)
SILENCE = 'audio/_silence.wav'
BUSY = 75                # renderlock.py BUSY
PY = sys.executable


# ───────── LLM: Gemini만(claude.exe 헤드리스는 로그인 만료, 12/2 지시) — viewer.py의 ask()를 그대로 쓴다(429면 다음 모델) ─────────
CALLS = []
# flash 한도(429)가 다 막히면 lite로 한 번 더 — second_opinion.py:11 'lite는 flash 한도(429) 때 예비'(admin 10-01)와 같은 순서
LITE = ['gemini-3.5-flash-lite', 'gemini-3.1-flash-lite']

def ask(parts, res=None, max_out=32000):
    """viewer.ask와 같은 요청(생성 설정·영상 사이 65초·모델 차례 = viewer.MODELS 다음 LITE)을 gen/gemini.call로 — 12/3: 하루 한도(429 PerDay)로
    막힌 모델은 다시 두드리지 않고, 다 막히면 gemini.Exhausted로 이 단계를 멈춘다(run.py가 다음 실행에서 이어 감). viewer.py는 고치지 않는다."""
    import viewer, gemini, codexllm
    t0 = time.time()
    if not any('file_data' in p or 'inline_data' in p for p in parts):   # 12/3 지휘자: 글만 있는 부르기는 Codex(ChatGPT 유료 구독) 먼저 — 영상은 Codex가 못 봐 Gemini로
        a = codexllm.ask(chr(10).join(p['text'] for p in parts if 'text' in p))
        if a: return 'codex', a, {}, round(time.time() - t0), 'STOP'
    if any('file_data' in p for p in parts):   # viewer.ask 그대로: 영상 부르기 사이 65초(분당 토큰 429)
        gap = time.time() - viewer.LAST_VIDEO[0]
        if gap < 65: time.sleep(65 - gap)
        viewer.LAST_VIDEO[0] = time.time()
    gc = {'maxOutputTokens': max_out, 'temperature': 0.4}
    if res: gc['mediaResolution'] = res
    m, r = gemini.call(parts, list(dict.fromkeys(viewer.MODELS + LITE)), gc, tag='screen', timeout=1200)
    txt, fin = gemini.text_of(r)
    if not txt.strip(): raise RuntimeError(f'{m} 빈 답 {fin}')
    return m, txt, r.get('usageMetadata', {}), round(time.time() - t0), fin

def llm(parts, tag):
    if isinstance(parts, str): parts = [{'text': parts}]
    m, txt, usage, sec, fin = ask(parts, max_out=32000)
    CALLS.append((tag, m, sec)); return txt


# ───────── 우리 부품(kind)과 컴포지션 ─────────
def comps():
    """Root.tsx에 등록된 컴포지션 → {id: {'tsx', 'kinds', 'props', 'mtime'}}. kinds = tsx 안 'const KIND' 표 + 디스패치에서 직접 그리는 broll."""
    root = open(os.path.join(SRC, 'Root.tsx'), encoding='utf-8').read()
    out = {}
    for cid in re.findall(r'<Composition id="([A-Z0-9]+)"', root):
        tsx = os.path.join(SRC, cid + '.tsx')
        if not os.path.exists(tsx): continue
        t = open(tsx, encoding='utf-8').read()
        m = re.search(r'const KIND: Record<[^>]*>>? = \{(.*?)\};', t)
        if not m: continue
        kinds = dict(re.findall(r'(\w+):\s*(\w+)', m.group(1)))
        pj = os.path.join(VID, cid.lower() + '.json')
        out[cid] = {'tsx': tsx, 'kinds': kinds, 'props': pj if os.path.exists(pj) else None, 'mtime': os.path.getmtime(tsx)}
    return out


def pick_comp(used):
    """① 장면에 쓴 kind를 모두 그리는 컴포지션 중 가장 최근 tsx. 없으면 가장 많이 덮는 것(남는 kind는 프롬프트가 있는 kind로 바꾸게 한다)."""
    C = comps()
    cand = sorted(C.items(), key=lambda kv: (len(set(used) & set(kv[1]['kinds'])), kv[1]['props'] is not None, kv[1]['mtime']), reverse=True)
    cid, c = cand[0]
    return cid, c, sorted(set(used) - set(c['kinds']))


def _block(src, name):
    """tsx에서 'const <name>' 정의 한 덩어리(다음 줄 '};'까지, 한 줄짜리면 그 줄)."""
    L = src.split('\n')
    for i, l in enumerate(L):
        if re.match(rf'const {name}\b', l):
            if l.rstrip().endswith(';') and '=> {' not in l and not l.rstrip().endswith('{'): return l
            for j in range(i + 1, len(L)):
                if L[j].startswith('};'): return '\n'.join(L[i:j + 1])
    return ''


def frame_kinds(c):
    """<Frame s={s}>로 그리는 kind(그 컴포넌트 코드에 '<Frame'이 있다) — Frame이 d.title을 제목으로 쓴다."""
    t = open(c['tsx'], encoding='utf-8').read()
    return {k for k, comp in c['kinds'].items() if '<Frame' in (_block(t, comp) or '')}


def kind_docs(cid, c, kinds):
    """TEA 치트시트 자리: 각 kind를 그리는 실제 코드 + 그 컴포지션 props의 실제 예시 하나."""
    t = open(c['tsx'], encoding='utf-8').read()
    ex = {}
    if c['props']:
        for s in json.load(open(c['props'], encoding='utf-8')).get('scenes', []):
            ex.setdefault(s.get('kind'), s.get('data'))
    out = [f'// composition {cid} ({os.path.relpath(c["tsx"], WORK)}) — shared helpers', _block(t, 'COL'), _block(t, 'art'), _block(t, 'Frame')]
    for k in kinds:
        comp = c['kinds'].get(k)
        if not comp: continue
        out.append(f'\n// kind "{k}" → component {comp}\n' + _block(t, comp))
        if ex.get(k) is not None:
            out.append(f'// real example of data for kind "{k}" (from {os.path.basename(c["props"])}):\n' + json.dumps(ex[k], ensure_ascii=False)[:2500])
    return '\n'.join(x for x in out if x)


def colors(c):
    t = open(c['tsx'], encoding='utf-8').read()
    m = re.search(r'const COL: Record<string, string> = \{(.*?)\}', t)
    return re.findall(r'(\w+):', m.group(1)) if m else []


# ───────── 줄 길이(목소리 전) ─────────
def sec_per_char():
    """② 기존 편 props에서 소리 있는 줄의 (초 ÷ 공백 뺀 글자 수) 중앙값. 12/2 측정: x1·h6·kospi1·h5·n3 779줄 0.147초/자."""
    r = []
    for cid, c in comps().items():
        if not c['props']: continue
        d = json.load(open(c['props'], encoding='utf-8')); fps = d.get('fps', 30)
        for s in d.get('scenes', []):
            for l in s.get('lines', []):
                n = len((l.get('text') or '').replace(' ', ''))
                if l.get('audio') and l['audio'] != SILENCE and n > 8 and l.get('frames'): r.append(l['frames'] / fps / n)
    return statistics.median(r), len(r)


def narration(d, ep=None):
    """script.md 장 → 말할 줄(lfvoice.sections 그대로 — '(화면: …)' 꼬리 뺌). voice.json이 있으면 그 줄의 audio·frames를 쓴다."""
    import lfvoice
    secs = lfvoice.sections(d)
    vj = os.path.join(ep, 'voice.json') if ep else None
    voice = json.load(open(vj, encoding='utf-8')) if vj and os.path.exists(vj) else None
    spc, n = sec_per_char()
    for i, s in enumerate(secs):
        vl = voice['sections'][i]['lines'] if voice and i < len(voice['sections']) else []
        s['lines'] = [({'text': t, 'audio': vl[j]['audio'], 'frames': vl[j]['frames'], 'cap': None} if j < len(vl) and vl[j].get('text') == t and vl[j].get('audio')
                       else {'text': t, 'audio': SILENCE, 'frames': max(30, round(len(t.replace(' ', '')) * spc * 30)), 'cap': None, 'est': True})
                      for j, t in enumerate(s['lines'])]
    return secs, {'sec_per_char': round(spc, 4), 'measured_lines': n, 'voice': bool(voice)}


# ───────── 프롬프트 ─────────
# 첫 생성(TEA generate_manim_code 자리). 요약으로만 받은 TEA 요구를 줄마다 [TEA] 표시로 옮겼다 — 위 머리 주석 참고.
GEN_PROMPT = """You are an expert in building educational videos from our screen scene list (JSON props for Remotion scene kinds).
Generate the scene list JSON for Scene {scene_number} of the video below, implementing its storyboard plan and narration.

Topic: {topic}
Description: {description}

Scene Outline:
{scene_outline}

Scene Implementation Plan (storyboard):
{scene_implementation}

Narration lines of this scene (index: text). These are spoken in this order:
{lines}

Fact Table (facts.txt — the only numbers allowed on screen):
{facts}

Our scene kinds — the code that draws each kind and a real example of its `data` (this is the only API you may use):
{docs}

Requirements:
1. Output one JSON array; each item is one screen: {{"kind": "<kind>", "data": {{...}}, "lines": [<narration indexes shown on this screen>]}}.   [TEA: one scene class per scene]
2. Use only these kinds: {kinds}. `data` must have exactly the shape the component code reads (look at the code and the real example, e.g. nested arrays).   [TEA: use only the documented API]
3. Every narration index must appear exactly once, in increasing order across the array, so the screens follow the narration timing.   [TEA: animations synced to the narration plan]
4. Colors only from this palette (field `c` and color slots): {colors}.   [TEA: only predefined colors]
5. No external assets: no image, video or audio paths in `data`.   [TEA: no external assets]
6. Every number on screen (digits in any text, chart series values, bar values) must appear in the Fact Table below (원문 or 원값 column). If a number is not in the table, leave it out. Do not write `source`; it is filled from the Fact Table's 출처 column.
7. Write on-screen text in Korean.

Output only:
```json
[ ... ]
```"""

# prompt_fix_error.txt — (원문 줄에 들어 있는 글, 새 줄(None=지움), 이유)  [TEA tea/prompts_raw/prompt_fix_error.txt]
SUB_FIX = [
    ('You are an expert Manim developer', 'You are an expert developer of our screen scene list (JSON props for Remotion scene kinds) specializing in debugging and error resolution. Based on the provided implementation plan and scene list JSON, analyze the error message to provide a comprehensive fix and explanation.', '① 도구 이름 Manim → 우리 장면 목록 JSON'),
    ('=Manim Code:', 'Scene List JSON (each item: kind, data, lines = narration indexes shown on that screen):', '① 코드 이름'),
    ('You MUST NOT come up with any other format like JSON', 'You MUST only output the following format (from <THINKING> to </FULL_CORRECTED_CODE>). You MUST NOT come up with any other format; the JSON goes only inside the code block.', '① 원문은 JSON 출력을 막지만 우리 "코드"가 JSON이라 블록 안 JSON만 허용'),
    ('=```python', '```json', '① 언어 표시 python → json'),
    ('voiceover is present', '5. **Keep every item\'s "lines" indexes as they are unless the error is about them.**', '① TEA의 voiceover 보존 → 우리 줄 번호(해설 타이밍) 보존'),
    ('current Manim version', '7. Use only the kinds and data shapes shown in the component code.', '① Manim 버전 → 우리 부품 코드'),
    ('=```python', '```json', '① 출력 블록 언어(원문 두 번째 ```python)'),
    ('Complete corrected and fully implemented Python code', '[the complete corrected JSON array of screens for this scene]', '① 파이썬 주석 → JSON 배열'),
    ('Include all necessary imports', None, '① import 줄 없음(JSON)'),
]


def fix_prompt(plan_text, code, err, docs):
    import plan as P
    raw = open(os.path.join(P.RAW, 'prompt_fix_error.txt'), encoding='utf-8').read().split('\n')
    for key, new, why in SUB_FIX:
        exact = key.startswith('=')
        hit = [i for i, l in enumerate(raw) if (l.strip() == key[1:] if exact else key in l)]
        if not hit: raise RuntimeError(f'prompt_fix_error.txt: TEA 원문 줄 "{key[:40]}" 없음 — 원문이 바뀌었다')
        i = hit[0]
        if new is None: del raw[i]
        else: raw[i] = new
    t = '\n'.join(raw)
    left = [l for l in t.split('\n') if re.search(r'manim(?!_code)', l, re.I)]
    if left: raise RuntimeError(f'prompt_fix_error.txt: 바꾼 뒤에도 Manim이 남음 — {left[0][:80]}')
    # TEA는 RAG 문서를 additional_context로 붙인다(code_generator.fix_code_errors) — 그 자리에 우리 부품 코드
    return t.format(implementation_plan=plan_text, manim_code=code, error_message=err) + '\n\nThe code that draws each kind (the only API you may use):\n' + docs + P.LANG


def extract_json(txt):
    """TEA _extract_code_with_retries의 r"```python(.*)```" 자리 → ```json 블록(없으면 첫 '['부터 끝 ']'까지)."""
    m = re.search(r'```json(.*)```', txt, re.DOTALL) or re.search(r'<FULL_CORRECTED_CODE>.*?```(?:json)?(.*?)```', txt, re.DOTALL)
    body = m.group(1) if m else txt[txt.find('['): txt.rfind(']') + 1]
    return json.loads(body.strip())


# ───────── '렌더' 자리: 형식 검사 → Remotion 미리보기 렌더 ─────────
def to_props(cid, c, items, lines):
    """LLM 출력(kind·data·lines 번호) → 컴포지션 props {fps, scenes:[{kind, lines:[{text,audio,frames,cap}], frames, data}], +그 컴포지션의 다른 맨 위 칸}."""
    top = {}
    if c['props']:
        for k, v in json.load(open(c['props'], encoding='utf-8')).items():
            # 2026-12-03 실측: 빈 {}는 tsx에서 참이라 NDX1 strip={}가 st.dark에서 죽었다(scene2_v0_error.log) — 객체·배열 칸은 빼고(없으면 그 층을 안 그림) 글자 칸만 ''
            if k in ('fps', 'scenes') or isinstance(v, (dict, list)): continue
            top[k] = '' if isinstance(v, str) else None
    sc = []
    for it in items:
        ls = [{k: v for k, v in lines[i].items() if k != 'est'} for i in it['lines']]
        sc.append({'kind': it['kind'], 'lines': ls, 'frames': sum(l['frames'] for l in ls), 'data': it['data']})
    return {'fps': 30, 'scenes': sc, **top, 'gen_preview': True}


# ───────── 사실표 대조(지휘자 12/3: 출처·숫자는 LLM 말고 facts.txt에서만) ─────────
# 숫자 뽑기는 work/gen/cafe/storm.py:14·94(NUM·_nums = work/scriptnum.py 기준)와 같은 식 — STORM 전체를 불러오지 않으려고 두 줄만 옮겼다.
NUM = re.compile(r'(?<![\w.])-?\d[\d,]*(?:\.\d+)?')
def _num_key(s):
    """'5,100.50'과 JSON 수 5100.5를 같은 값으로 — 소수점 뒤 끝 0과 빈 소수점만 뗀다(12/3 장면1이 이 표기 차이로 6번 다 떨어짐)."""
    s = s.replace(',', '').lstrip('-').lstrip('0')
    if '.' in s: s = s.rstrip('0').rstrip('.')
    return s or '0'
def _nums(t): return {_num_key(m.group(0)) for m in NUM.finditer(t)}
NOT_SHOWN = {'source', 'icon', 'c', 'c1', 'c2', 'dir'}   # 글자로 안 보이는 칸(색·아이콘·방향)과 우리가 채우는 source


def load_facts(d, fill=True):
    """facts.txt 표 행 [(원문, 원값, 출처, 숫자들)]. 행이 없으면 cafe.storm.fill_facts(None, d)로 채운다(plan.json queue_item, 커밋 1c16aba)."""
    f = os.path.join(d, 'facts.txt')
    def rows():
        if not os.path.exists(f): return []
        out = []
        for l in open(f, encoding='utf-8'):
            if not l.startswith('| ') or l.startswith('| 원문'): continue
            c = [x.strip() for x in l.strip().strip('|').split('|')]
            if len(c) >= 4: out.append((c[0], c[1], c[3], _nums(c[0] + ' ' + c[1])))
        return out
    r = rows()
    if not r and fill:
        sp = importlib.util.spec_from_file_location('gen_cafe_storm', os.path.join(HERE, 'cafe', 'storm.py'))
        m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
        m.fill_facts(None, d); r = rows()
    return r


def facts_text(facts):
    return '\n'.join(f'| {a} | {b} | {c} |' for a, b, c, _ in facts) or '(empty)'


def shown_nums(data):
    """화면에 보이는 숫자: data 안 모든 글자 속 숫자(NOT_SHOWN 칸 빼고) + 선 그래프 값(series[i][2]) + 막대 값(bars[i][1]). 그 밖의 맨숫자(줄 번호·dur·min·max)는 배치 값이라 뺀다."""
    out = set()
    def walk(x, k):
        if isinstance(x, str):
            if k not in NOT_SHOWN: out.update(_nums(x))
        elif isinstance(x, dict):
            for kk, v in x.items(): walk(v, kk)
        elif isinstance(x, list):
            for v in x: walk(v, k)
    walk(data, None)
    def num(v): return _nums(str(int(v)) if isinstance(v, float) and v.is_integer() else str(v)) if isinstance(v, (int, float)) and not isinstance(v, bool) else set()
    for se in data.get('series') or []:
        if isinstance(se, list) and len(se) >= 3 and isinstance(se[2], list):
            for v in se[2]: out.update(num(v))
    for b in data.get('bars') or []:
        if isinstance(b, list) and len(b) >= 2: out.update(num(b[1]))
    return out


def short_src(cell):
    """출처 칸 그대로에서 'S1 ' 번호와 https://·www.만 뗀다(낱말은 안 짓는다)."""
    return re.sub(r'https?://(www\.)?', '', re.sub(r'^S\d+\s+', '', cell)).strip()


def ground(items, facts):
    """장면 숫자마다 그 숫자가 든 사실표 행을 찾고, source는 그 행들의 출처 칸으로만 채운다. 못 찾은 숫자가 있으면 오류 글(TEA 루프가 되먹인다)."""
    bad = []
    for i, it in enumerate(items):
        ns = shown_nums(it['data']); srcs = []; it['data']['source'] = ''   # LLM이 쓴 출처는 어떤 경우에도 버린다
        miss = sorted(n for n in ns if not any(n in r[3] for r in facts))
        if miss: bad.append(f'Item {i} ({it["kind"]}): {", ".join(miss)}'); continue
        for n in sorted(ns):
            for a, b, c, rn in facts:
                if n in rn and short_src(c) not in srcs: srcs.append(short_src(c))
        it['data']['source'] = ' · '.join(srcs)
    if bad:
        return ('Numbers not found in the Fact Table: ' + '; '.join(bad) + '. Every number on screen (text digits, series values, bar values) must appear in the Fact Table '
                '(원문 or 원값 column). Replace each with a number from the table or remove it. Do not write "source"; it is filled from the table.\n\nFact Table:\n| 원문 | 원값 | 출처 |\n' + facts_text(facts))
    return None


# 본문 요소 칸과 '이 화면 몇 번째 줄에 나타나나' 자리 — video/src/X1.tsx Rows(rows[i][3])·Bars(bars[i][4])·List5(items)
BODY = {'rows': ('rows', 3), 'bars': ('bars', 4), 'list5': ('items', None)}


def empty_body(it):
    """빈 화면(제목만 있고 본문 없음)을 렌더 전에 거부한다. 초가 아니라 '본문이 있나'만 본다.
    12/3 실측 G-1203 1:30~1:45 '지지선 붕괴 뒤 이어지는 과정': rows 2개의 등장 줄 번호가 4·5인데 그 화면 줄은 0~3뿐이라
    X1.tsx가 둘 다 마지막 줄 중간으로 미뤄 화면 대부분이 제목만 떠 있었다(f95·f101)."""
    b = BODY.get(it.get('kind'))
    if not b: return None
    key, ai = b; el = it['data'].get(key); n = len(it.get('lines') or [])
    if not isinstance(el, list) or not el:
        return f'data.{key} is empty — a screen with only a title and no body is an empty screen. Put the body elements in data.{key}.'
    if ai is None: return None
    ats = [x[ai] if isinstance(x, list) and len(x) > ai else None for x in el]
    over = [a for a in ats if isinstance(a, int) and a >= n]
    if over: return (f'data.{key} element appear indexes {over} point past this screen\'s narration lines (this screen has {n} lines: 0..{n - 1}; '
                     f'the index counts lines of THIS screen, not the whole narration). Use 0..{n - 1} or leave it out.')
    return None   # 첫 줄 뒤에 차례로 나타나는 건(장면 9·10처럼) 본문이 있는 화면이다 — 막지 않는다


def check_items(items, c, n_lines):
    """TEA에서 Manim이 코드를 읽다 내는 오류 자리 — 렌더 전에 바로 알 수 있는 것만: JSON 꼴, 모르는 kind, 줄 번호 빠짐·겹침·순서."""
    if not isinstance(items, list) or not items: return 'Output must be a non-empty JSON array of screens.'
    seq = []
    for i, it in enumerate(items):
        if not isinstance(it, dict) or not isinstance(it.get('data'), dict) or not isinstance(it.get('lines'), list):
            return f'Item {i}: each item must be {{"kind", "data" (object), "lines" (array of narration indexes)}}.'
        if it.get('kind') not in c['kinds']: return f'Item {i}: unknown kind "{it.get("kind")}". Allowed kinds: {", ".join(c["kinds"])}.'
        if not it['lines']: return f'Item {i}: "lines" is empty — every screen must show at least one narration line.'
        # 12/3 실측(G-1203 장면4 v0·v3): bars에 title이 없어 Frame→TallyFrame.titleSize([...undefined])가 'TypeError: t is not iterable'로 렌더째 죽었고,
        #   LLM은 그 오류 문장으로 자리를 못 찾아 lines만 고치다 5회를 다 썼다 — <Frame>으로 그리는 kind는 렌더 전에 title을 요구한다
        if it['kind'] in c.get('frame_kinds', ()) and not (isinstance(it['data'].get('title'), str) and it['data']['title'].strip()):
            return f'Item {i} ({it["kind"]}): data.title (non-empty string) is required — this kind is drawn inside <Frame>, which renders d.title as the screen heading. Add a short title; keep "lines" as they were.'
        e = empty_body(it)
        if e: return f'Item {i} ({it["kind"]}): {e}'
        seq += it['lines']
    if seq != list(range(n_lines)):
        return (f'"lines" must be plain integers (narration indexes), together exactly 0..{n_lines - 1}, each once, in order — e.g. "lines": [0, 1, 2]. '
                f'Do not put objects or text in "lines". Got {[x if isinstance(x, int) else type(x).__name__ for x in seq]}.')
    return None


def render_preview(props_file, mp4, cid, label, wait_min=60, tries=3):
    """renderlock.py로 감싼 짧은 렌더(--scale=0.5). 종료코드 75(바쁨)면 기다렸다 다시. → (ok, 오류 꼬리)"""
    rel = os.path.relpath(props_file, VID).replace(os.sep, '/'); out = os.path.relpath(mp4, VID).replace(os.sep, '/')
    cmd = [PY, os.path.join(WORK, 'renderlock.py'), '--wait', str(wait_min), '--label', label, '--min-free', '2.5', '--',
           'npx', 'remotion', 'render', 'src/index.ts', cid, out, f'--props={rel}', '--scale=0.5', '--pixel-format=yuv420p']
    for t in range(tries):
        r = subprocess.run(cmd, cwd=VID, capture_output=True, text=True, encoding='utf-8', errors='replace')
        if r.returncode == BUSY:
            print(f'  렌더 줄 바쁨(75) — {t + 1}/{tries}, 다시 줄 선다', flush=True); continue
        if r.returncode == 0 and os.path.exists(mp4): return True, ''
        # 12/3: 꼬리 25줄만 주면 오류 문장(…Error: …)이 잘리고 코드 틀만 남아 LLM이 못 고쳤다(장면 4가 4번 같은 오류) — TEA처럼 오류 문장을 함께 준다
        allx = [re.sub(r'\x1b\[[0-9;]*m', '', l) for l in ((r.stderr or '') + '\n' + (r.stdout or '')).strip().splitlines()]
        msg = [l for l in allx if re.search(r'\b\w*Error\b|error:|must be|is not|undefined|NaN', l) and not l.lstrip().startswith('at ')][:6]
        tail = '\n'.join([x for x in msg if x not in allx[-25:]] + allx[-25:])
        return False, f'Render failed (exit {r.returncode}):\n{tail}'
    return False, f'BUSY: renderlock {tries}회 모두 75 — 다음 회차에'


def _selfcheck():
    """work/selfcheck.py(다른 일)와 이름이 겹쳐 경로로 불러온다."""
    import importlib.util
    if 'gen_selfcheck' in sys.modules: return sys.modules['gen_selfcheck']
    sp = importlib.util.spec_from_file_location('gen_selfcheck', os.path.join(HERE, 'selfcheck.py'))
    m = importlib.util.module_from_spec(sp); sys.modules['gen_selfcheck'] = m; sp.loader.exec_module(m); return m


# ───────── 장면 하나: TEA process_scene ─────────
def process_scene(d, sb, plan, sec, vfix=FEEDBACK_ROUNDS, critic='code2video', comp=None, facts=None, ref=None):
    facts = facts if facts is not None else load_facts(d)
    n = sb['n']; base = os.path.join(d, 'screen', f'scene{n}')
    code_dir, media = os.path.join(base, 'code'), os.path.join(base, 'media')
    os.makedirs(code_dir, exist_ok=True); os.makedirs(media, exist_ok=True)
    if os.path.exists(os.path.join(base, 'succ_rendered.txt')):   # TEA generate_video.py:568
        return json.load(open(os.path.join(base, 'succ_rendered.txt'), encoding='utf-8'))
    used = [x['kind'] for x in sb['scene_list']] or ['big']
    cid, c, missing = comp or pick_comp(used)   # make_screen이 편 전체로 하나 골라 넘긴다(assemble: 한 편은 컴포지션 하나)
    kinds = sorted(set(c['kinds']) - {'mo'})   # mo는 props 맨 위 motion 표를 따로 채워야 그려진다(X1.tsx Mo) — 생성 대상에서 뺀다
    docs = kind_docs(cid, c, sorted(set(used) & set(kinds)) or kinds)
    lines = sec['lines']
    so = next((s for s in plan['scenes'] if s['n'] == n), {})
    impl = sb['plan_text']
    gen = GEN_PROMPT.format(scene_number=n, topic=plan['topic'], description=plan['description'], scene_outline=so.get('outline', ''),
                            scene_implementation=impl, lines='\n'.join(f'{i}: {l["text"]}' for i, l in enumerate(lines)),
                            docs=docs, kinds=', '.join(kinds), colors=', '.join(colors(c)), facts='| 원문 | 원값 | 출처 |\n' + facts_text(facts))
    if ref: gen += '\n\n' + ref   # CUTOVER B9: 화면 단계 앞에서 고른 경쟁 장면·구상(gen/lfpack shot_pick ← run.py s_screen)
    v = 0; f0 = os.path.join(code_dir, f'scene{n}_v0.json')
    # 12/3 이어 하기: 한도로 멈춘 실행이 남긴 가장 늦은 판부터 다시 본다(v0부터 다시 보면 같은 오류에 고치기 호출을 또 쓴다). TEA generate_video.py:568 이어 하기의 판 단위판
    have = [int(m.group(1)) for m in (re.fullmatch(rf'scene{n}_v(\d+)\.json', x) for x in os.listdir(code_dir)) if m]
    if have and max(have) > 0:
        v = max(have); code = open(os.path.join(code_dir, f'scene{n}_v{v}.json'), encoding='utf-8').read()
    elif os.path.exists(f0): code = open(f0, encoding='utf-8').read()
    else:
        txt = llm(gen, f'screen{n}_v0'); open(os.path.join(code_dir, f'scene{n}_v0_init_log.txt'), 'w', encoding='utf-8').write(txt)
        try: code = json.dumps(extract_json(txt), ensure_ascii=False, indent=1)
        except Exception as e: code = txt
        open(f0, 'w', encoding='utf-8').write(code)
    rec = {'n': n, 'comp': cid, 'missing_kinds': missing, 'versions': []}
    v_start = v   # 12/3: MAX_RETRIES는 실행 한 번 안의 고치기 횟수(TEA generate_video.py:682는 실행마다 0부터) — 이어 한 판이 v5여도 이번 실행에서 다시 5번
    vrounds = len([x for x in os.listdir(code_dir) if x.endswith('_vfix_log.txt')])   # 12/3 이어 하기: 이미 한 렌더 후 비평 횟수
    while True:   # TEA generate_video.py:383 'while True: # Retry loop controlled by break statements'
        err = None
        try: items = json.loads(code)
        except Exception as e: items, err = None, f'JSON parse error: {e}'
        if isinstance(items, list):   # 2026-12-03 실측(scene2 v0~v4): lite 모델이 lines를 [{"index":0,"text":…}]로 냄 — 뜻이 하나라 번호만 꺼낸다
            for it in items:
                if isinstance(it, dict) and isinstance(it.get('lines'), list):
                    it['lines'] = [x['index'] if isinstance(x, dict) and isinstance(x.get('index'), int) else x for x in it['lines']]
        err = err or check_items(items, {'kinds': kinds, 'frame_kinds': frame_kinds(c)}, len(lines))
        err = err or ground(items, facts)   # 지휘자 12/3: 숫자는 사실표 행에 있어야 하고 source는 그 행 출처 칸으로만 — 없으면 이 오류가 TEA 루프로 되먹여지고 MAX_RETRIES 뒤 멈춘다
        mp4 = os.path.join(media, f'scene{n}_v{v}.mp4')
        if not err:
            props = to_props(cid, c, items, lines); pf = os.path.join(code_dir, f'scene{n}_v{v}.props.json')
            json.dump(props, open(pf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            if not os.path.exists(mp4):
                print(f'  장면 {n} v{v} 미리보기 렌더({cid}, {sum(s["frames"] for s in props["scenes"]) / 30:.0f}초)…', flush=True)
                ok, err = render_preview(pf, mp4, cid, f'gen 미리보기 scene{n} v{v}')
                if err and err.startswith('BUSY'): rec['stopped'] = err; break
        rec['versions'].append({'v': v, 'error': err, 'mp4': mp4 if not err else None})
        if err:
            open(os.path.join(code_dir, f'scene{n}_v{v}_error.log'), 'a', encoding='utf-8').write(err + '\n')   # TEA video_renderer ≈118-119
            if v - v_start >= MAX_RETRIES: rec['stopped'] = f'최대 {MAX_RETRIES}회 고쳐도 오류: {err[:200]}'; break   # TEA generate_video.py:402-404
            v += 1
            txt = llm(fix_prompt(impl, code, err, docs), f'screen{n}_v{v}_fix')   # TEA fix_code_errors
            open(os.path.join(code_dir, f'scene{n}_v{v}_fix_log.txt'), 'w', encoding='utf-8').write(txt)
            try: code = json.dumps(extract_json(txt), ensure_ascii=False, indent=1)
            except Exception: code = txt
            open(os.path.join(code_dir, f'scene{n}_v{v}.json'), 'w', encoding='utf-8').write(code)
            continue
        # 렌더 성공 → 렌더 후 비평. 기본 Code2Video get_mllm_feedback(agent.py≈382, feedback_rounds 2), 비교 TEA visual_self_reflection(video_renderer ≈71-110)
        if vrounds >= vfix: rec['ok'] = True; rec['vfix'] = 'skipped' if not vfix else rec.get('vfix'); break
        selfcheck = _selfcheck()
        log = os.path.join(code_dir, f'scene{n}_v{v}_vfix_log.txt')
        has_audio = any(l['audio'] != SILENCE for l in lines)
        if critic == 'tea': res = selfcheck.tea(mp4, impl, code, log)
        else: res = selfcheck.code2video(mp4, code, sb['title'], [l['text'] for l in lines], kinds, colors(c), has_audio, log)
        vrounds += 1
        rec.update(critic=critic, audio=has_audio, vfix_rounds=vrounds, vfix=res['verdict'], critic_model=res.get('model'),
                   reflection=res.get('reflection', '')[:1500], improvements=res.get('improvements'))
        if res['verdict'] == 'ERROR': rec['ok'] = False; rec['stopped'] = res['error']; break
        if res['verdict'] == 'LGTM': rec['ok'] = True; rec.pop('unresolved', None); break       # TEA ≈101-102 · Code2Video optimize_with_feedback: has_issues 아니면 그대로
        new = res.get('code') if critic == 'tea' else selfcheck.code2video_fix(code, res['improvements'], kinds, docs, log)   # Code2Video: 그 장면만 다시
        if not new: rec['ok'] = False; rec['stopped'] = '비평 뒤 고친 JSON을 못 받음'; break
        if new == json.loads(code):   # 2026-12-03 실측: 격자 칸 지시가 props로 표현 안 되면 고친 판이 그대로다 — 같은 걸 다시 렌더하지 않고 지금 판을 쓰고 지적은 남긴다
            rec['ok'] = True; rec['unresolved'] = res['improvements']; rec['unresolved_why'] = '고친 판이 이전 판과 같음 — 지적(격자 칸 배치)이 props로 표현 안 됨, tsx 손질 필요'; break
        v += 1; code = json.dumps(new, ensure_ascii=False, indent=1)                   # TEA ≈104-107 · Code2Video: 고친 코드로 다시 렌더
        open(os.path.join(code_dir, f'scene{n}_v{v}.json'), 'w', encoding='utf-8').write(code)
        rec['unresolved'] = res['improvements']   # 다음 비평이 LGTM이면 지운다. 비평 횟수를 다 쓰면 위 318행에서 고친 판을 렌더한 채 받는다(Code2Video render_section: feedback_rounds 뒤 마지막 판을 쓴다)
    rec['final_v'] = v
    if rec.get('ok'):   # LGTM·비평 생략·비평 횟수 소진(지적은 unresolved로 남겨 편집자가 본다)
        rec['props'] = os.path.join(code_dir, f'scene{n}_v{v}.props.json')
        json.dump(rec, open(os.path.join(base, 'succ_rendered.txt'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)   # TEA ≈124-125(우리는 기록을 담는다)
    json.dump(rec, open(os.path.join(base, 'status.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return rec


def make_screen(d, scenes=None, ep=None, vfix=FEEDBACK_ROUNDS, critic='code2video', unit=None, refs=None):
    """run.py s_screen에 붙일 함수. 장면마다 차례로 process_scene(렌더가 한 번에 하나라 TEA의 동시 실행 대신 순서대로)."""
    plan = json.load(open(os.path.join(d, 'plan.json'), encoding='utf-8'))
    sb = json.load(open(os.path.join(d, 'storyboard.json'), encoding='utf-8'))['scenes']
    secs, info = narration(d, ep)
    facts = load_facts(d)
    if not facts: raise RuntimeError(f'사실표 행 없음 — {os.path.join(d, "facts.txt")}(cafe.storm.fill_facts 뒤에도). 숫자·출처를 댈 데가 없어 화면을 만들지 않는다')
    allk = [x['kind'] for s in sb for x in s['scene_list']] or ['big']
    try: comp = __import__('legacy.motion', fromlist=['x']).pick_comp(unit or os.path.basename(os.path.normpath(ep or d)), allk)   # CUTOVER B43 지난 편 틀 빼고 Thompson(unit = 편 이름 — optimize._learn(learn/<편>.json)이 실측을 붙이는 열쇠) · 옛: pick_comp(allk) —2026-12-03 실측: 장면마다 고르면 1장면 X1·2장면 NDX1로 갈려 assemble이 멈춘다 — 편 전체 kind로 한 번
    except Exception as e: comp = pick_comp(allk); print(f'  legacy.motion 실패 — 옛 pick_comp(건너뜀): {type(e).__name__}: {e}', flush=True)
    out = []
    for s in sb:
        if scenes and s['n'] not in scenes: continue
        sec = next((x for x in secs if x['title'].strip() == s['title'].strip()), secs[s['n'] - 1] if s['n'] - 1 < len(secs) else None)
        if not sec or not sec['lines']: out.append({'n': s['n'], 'stopped': 'script.md에 이 장면의 말 줄이 없음'}); continue
        out.append(process_scene(d, s, plan, sec, vfix, critic, comp, facts, (refs or {}).get(s['n'])))
    json.dump({'at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), 'lines_info': info, 'scenes': out, 'llm_calls': CALLS},
              open(os.path.join(d, 'screen', 'screen.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return out


def assemble(d, cid=None):
    """장면별 최종 props(succ_rendered 기록의 props)를 이어 한 편 props로. 컴포지션이 장면마다 다르면 멈춘다."""
    recs = []
    for f in sorted(glob.glob(os.path.join(d, 'screen', 'scene*', 'succ_rendered.txt')), key=lambda p: int(re.search(r'scene(\d+)', p).group(1))):
        recs.append(json.load(open(f, encoding='utf-8')))
    if not recs: raise RuntimeError('통과한 장면 없음 — screen 단계 먼저')
    cs = {r['comp'] for r in recs}
    if len(cs) > 1: raise RuntimeError(f'장면마다 컴포지션이 다름({", ".join(sorted(cs))}) — 한 편은 컴포지션 하나')
    P = None
    for r in recs:
        p = json.load(open(r['props'], encoding='utf-8'))
        if P is None: P = p
        else: P['scenes'] += p['scenes']
    return cs.pop(), P, [r['n'] for r in recs]


if __name__ == '__main__':
    a = sys.argv[1:]
    def opt(k): return a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else None
    d = os.path.abspath(a[0])
    sc = [int(x) for x in opt('--scenes').split(',')] if opt('--scenes') else None
    res = make_screen(d, sc, opt('--ep'), int(opt('--vfix')) if opt('--vfix') else FEEDBACK_ROUNDS, opt('--critic') or 'code2video')
    for r in res: print(json.dumps({k: v for k, v in r.items() if k != 'reflection'}, ensure_ascii=False))
    print('LLM 호출', len(CALLS), CALLS)
