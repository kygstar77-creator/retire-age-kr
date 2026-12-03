# 롱폼 업로드 메타데이터 전 필드 자동 생성 — 2026-12-03. 영상 본편(대본·화면·렌더)은 gen/run.py·screen.py·pipeline.py, 쇼츠는 gen/shorts/ 몫.
#   py -3.12 work/gen/yt/meta.py build <편>            # 예: NDX-1 → work/gen/yt/out/<편>/meta_gen.json + 썸네일 후보 png + captions.ko.srt (업로드·수정 호출 없음)
#   py -3.12 work/gen/yt/meta.py plan <편> <videoId>    # 올린 뒤 부를 API 호출 목록만 찍는다(thumbnails.set·playlistItems.insert·captions.insert·videos.update)
#   py -3.12 work/gen/yt/meta.py plan <편> <videoId> --really   # 실제로 부른다 — 이 파일을 만든 12/3 직원은 한 번도 안 돌렸다(지휘자·PD가 정함)
# 요소 목록과 근거 = work/gen/COVERAGE.md, 옮긴 방법·라이선스 = work/gen/yt/SOURCE.txt.
# 부르는 쪽(연결 함수 — run.py·ytlong.py는 이 직원이 고치지 않는다):
#   gen = meta.build(ep)                     → dict(api_body, meta_for_ytlong, title_variants, thumb_variants, ...)
#   meta.apply_after_upload(ep, videoId)     → 올린 뒤 호출 목록(기본 dry-run)
#   feedback.sync()                          → 실측 클릭률로 optimize yt_title·yt_thumb 갱신(gen/yt/feedback.py)
# 고르기: 제목·썸네일 글은 optimize.instruction_for(yt_title|yt_thumb, 편)이 Thompson으로 고른 갈래가 본판, 같은 줄(현재+실측 줄 2) 갈래들이
#   만든 후보가 Studio A/B 테스트 후보(최대 3개, answer/16391400 — API 없음 → test_compare에 적어 둠).
# 지키는 규칙(새로 짓지 않음): rules.json rules · registry.md C-행 적용값(프롬프트에 그대로) · ytlong.gate의 메타 검사(제목 100자·숫자 4개부터 막음·
#   대문자 단어·BANNED·aitell.gate_text·설명 첫 5줄 카페·utm·출처·AI 음성·챕터·권유 아님 줄) · 숫자는 대본·facts·research 원문에 있는 값만.
import datetime, json, math, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
YT = os.path.dirname(os.path.abspath(__file__)); HERE = os.path.dirname(YT); WORK = os.path.dirname(HERE)
for p in (WORK, HERE, YT):
    if p not in sys.path: sys.path.insert(0, p)
EPS = os.path.join(WORK, 'research', 'longform', 'ep')
VID = os.path.join(WORK, 'video')
OUT = os.path.join(YT, 'out')
KST = datetime.timezone(datetime.timedelta(hours=9))
AXES = ('배당', '지수', '부동산')            # 주제 범위(사장님 11/19 결정) — 밖이면 만들지 않는다
TC_MAX = 3                                  # Studio A/B 테스트 최대 후보 수(answer/16391400 "up to 3")
ROUNDS = 3                                  # 썸네일 글: 그려서 잰 폭을 돌려주고 다시 쓰게 하는 횟수(관문 값은 그대로)
SPARE = 2                                   # 관문에 떨어질 것을 대비해 갈래마다 더 받는 후보 수(받은 순서대로 앞에서 씀 — 점수 아님)
DIS = '특정 상품을 사거나 팔라는 뜻이 아닙니다. 지난 값만 센 비교 자료이고, 앞날을 말해 주지 않습니다.'   # disclaim.py 예시 문장 꼴
AI_LINE = '내레이션은 AI 음성 내레이션(Google Cloud Text-to-Speech Chirp 3 HD)이에요. 숫자는 모두 위 원문에서 가져와 파이어맵이 계산했습니다.'   # NDX-1 meta 문장 그대로
CAFE_HOME = 'https://cafe.naver.com/firemap'
PLAYLIST_BY_AXIS = {'부동산': '대신 둘러봐 드립니다', '지수': '지수투자 기록으로 보기', '배당': None}   # research/longform/loop/link-plan-1125.md '한 것'
CALLS = []


# ───────── LLM: Codex 먼저 → plan.llm(claude → Gemini) ─────────
def ask(prompt, tag, images=()):
    import codexllm, plan
    a = codexllm.ask(prompt, images)
    if a: CALLS.append((tag, 'codex')); return a
    CALLS.append((tag, 'plan.llm')); return plan.llm(prompt, tag)


def jparse(t, kind='['):
    end = ']' if kind == '[' else '}'
    i, j = t.find(kind), t.rfind(end)
    if i < 0 or j < i: raise ValueError('JSON 없음: ' + t[:200])
    return json.loads(t[i:j + 1])


# ───────── 편 읽기 ─────────
def sections(ep):
    """script.md '## [n. 이름]' → [(이름, [말 문장])]. '(화면'·'[자막' 줄은 뺀다(ytlong.body_sentences와 같은 거르기)."""
    t = open(os.path.join(EPS, ep, 'script.md'), encoding='utf-8').read().split('\n# 대조', 1)[0]
    out, cur = [], None
    # gen/run.py export는 '## 이름'(번호·대괄호 없음, lfvoice는 '## '면 장으로 읽는다) — '## [n.' 꼴이 하나도 없을 때만 그 꼴을 장으로 본다
    hd = r'^##\s*\[\s*\d+\.\s*(.+?)\]' if re.search(r'^##\s*\[\s*\d+\.', t, re.M) else r'^##\s+(?!\[)(.+?)\s*$'
    for l in t.splitlines():
        m = re.match(hd, l)
        if m: cur = (m.group(1).strip(), []); out.append(cur); continue
        if cur and l.lstrip().startswith('- '): cur[1].append(re.sub(r'\s*\(화면.*$', '', l.strip()[2:]).strip())
    return out


def read(p):
    return open(p, encoding='utf-8').read() if os.path.exists(p) else ''


def numset(text):
    return {re.sub(r'[,]', '', n).rstrip('.') for n in re.findall(r'\d[\d,]*(?:\.\d+)?', text)}


def bad_numbers(cand, nums):
    return [n for n in numset(cand) if n not in nums]


def slot_of(ep):
    s = json.load(open(os.path.join(WORK, 'research', 'slots.json'), encoding='utf-8'))
    for x in (s.get('slots', []) if isinstance(s, dict) else s):
        if x.get('kind') in ('long', 'longform', '롱폼') and str(x.get('item', '')).startswith(ep + '('): return x
    return None


def axis_of(ep, meta=None, slot=None):
    meta = meta if meta is not None else (json.load(open(os.path.join(EPS, ep, 'meta.json'), encoding='utf-8')) if os.path.exists(os.path.join(EPS, ep, 'meta.json')) else {})
    for src in (meta.get('series') or '', (slot or {}).get('item', '')):
        m = re.search(r'(배당|지수|부동산)', src)
        if m: return m.group(1)
    return None


def context(ep):
    d = os.path.join(EPS, ep)
    meta = json.load(open(os.path.join(d, 'meta.json'), encoding='utf-8')) if os.path.exists(os.path.join(d, 'meta.json')) else {}
    slot = slot_of(ep); axis = axis_of(ep, meta, slot)
    if axis not in AXES: raise SystemExit(f'{ep}: 주제 축을 못 찾음({axis}) — 배당·지수·부동산만 만든다')
    secs = sections(ep)
    research = read(os.path.join(d, 'research.md')); facts = read(os.path.join(d, 'facts.txt'))
    calc = ''.join(read(os.path.join(d, f)) for f in sorted(os.listdir(d)) if re.match(r'calc\d*_out.*\.txt$', f))
    script_all = read(os.path.join(d, 'script.md'))
    topic = re.sub(r'^#\s*\S+\s*자료조사\s*—\s*', '', research.splitlines()[0]) if research else ''
    topic = re.sub(r'\s*\(.*?\)\s*$', '', topic)
    return dict(ep=ep, dir=d, meta=meta, slot=slot, axis=axis, secs=secs, research=research, facts=facts, calc=calc,
                topic=topic, nums=numset(script_all + facts + research + calc), script_all=script_all)


def rules_text():
    R = json.load(open(os.path.join(HERE, 'rules.json'), encoding='utf-8'))
    return '\n'.join(f"- {r['text']} (근거: {r['evidence'][0][:160]})" for r in R.get('rules', []))


def registry_rows(words):
    """registry.md 'C-' 행 중 요소 칸에 words가 있는 행: '아이디 · 요소 · 적용값(맨 끝 칸)'."""
    out = []
    for l in read(os.path.join(WORK, 'research', 'criteria', 'registry.md')).splitlines():
        if not re.match(r'^\|\s*C-\d+', l): continue
        c = [x.strip() for x in l.strip().strip('|').split('|')]
        if len(c) > 2 and any(w in c[1] for w in words):
            # 큰 표(9칸)는 맨 끝이 적용값, C-36~39 작은 표(4칸: 아이디·요소·규칙·근거)는 셋째 칸이 규칙 — 12/3 고침(전엔 근거 칸을 적용값으로 넣었다)
            out.append(f'- {c[0]} {c[1]}: {c[2][:160]} ⇒ 적용: {c[-1][:200]}' if len(c) > 4 else f'- {c[0]} {c[1]}: {c[2][:300]}')
    return '\n'.join(out)


# C-38(registry.md 268행): 제목 첫 마디 = 시청자 조건('연봉 5천이면'·'월 100만원 받으려면') 또는 떠도는 말('폭락설'), '검색어+실거래 전부 세어 보니' 열기 금지.
#   첫 마디 = 제목 맨 앞에서 첫 쉼표·물음표·말줄임·대시까지. 조건 꼴 = 그 덩어리가 조건 어미(-면·-라면·-다면·-려면)로 끝남(예시 두 개의 꼴),
#   떠도는 말 꼴 = '-설'·'-라던데'·'-다던데'·'-카더라' 또는 따옴표로 남의 말을 듦(예시 '폭락설'의 꼴). 세어 보니 꼴 = 금지 예시의 동사(세어 보니·세 봤다·셌다·전부·다 세).
C38_COND = re.compile(r'[가-힣]면(?=[\s,?]|$)')   # 첫 덩어리 안에 조건 어미로 끝나는 낱말('원이면'·'받으려면'·'샀다면') — registry 예시 '연봉 5천만 원이면 … 몇 %일까?'는 쉼표 없이 이어진다
C38_RUMOR = re.compile(r'(?:[가-힣]설|라던데|다던데|카더라|["“‘\'])')
C38_COUNT = re.compile(r'(세어\s*보니|세\s*봤|셌|다\s*세|전부\s*세|모두\s*세)')


def first_chunk(t):
    return re.split(r'[,，?？…]|\s[—–-]\s', t, 1)[0].strip()


def c38_problem(t):
    h = first_chunk(t)
    if C38_COUNT.search(h): return f"C-38 첫 마디 '{h}' = 세어 보니 꼴(금지)"
    if not (C38_COND.search(h) or C38_RUMOR.search(h)): return f"C-38 첫 마디 '{h}'가 시청자 조건(-면·-라면·-려면 낱말)도 떠도는 말(-설·따옴표)도 아님"
    return None


def video_brief(c, n_lines=2):
    s = [f'주제: {c["topic"]}', f'축: {c["axis"]}', '장 이름: ' + ' → '.join(n for n, _ in c['secs'])]
    if c['secs']: s.append('여는 말(대본 그대로):\n' + '\n'.join('  ' + x for x in c['secs'][0][1]))
    for n, ls in c['secs'][1:]: s.append(f'[{n}] ' + ' '.join(ls[:n_lines]))
    return '\n'.join(s)


# ───────── 검사(ytlong.gate의 메타 검사를 같은 값으로) ─────────
def title_problems(t, c):
    import aitell, ytlong
    p = []
    if not t or len(t) > 100: p.append('C9 제목 0자 또는 100자 넘음')
    if len(re.findall(r'\d[\d,.]*', t)) > 3: p.append('C-28 제목 숫자 4개 이상')
    if re.search(r'\b[A-Z]{5,}\b', t) and not re.search(r'\b(KODEX|TIGER)\b', t): p.append('C7 대문자 단어')
    hit = [w for w in ytlong.BANNED if w in t]
    if hit: p.append('C7 금지 표현 ' + ','.join(hit))
    ok, msg, _ = aitell.gate_text(t, False)
    if not ok: p.append('aitell ' + msg)
    bn = bad_numbers(t, c['nums'])
    if bn: p.append('원문에 없는 숫자 ' + ','.join(bn))
    c38 = c38_problem(t or '')
    if c38: p.append(c38)
    return p


def overlap(big, title):
    """C-26: 큰 글 낱말 중 제목에 있는 비율(띄어쓰기 낱말)."""
    w = [x for x in re.split(r'\s+', ' '.join(big)) if x]
    return sum(1 for x in w if x.strip('?.,!') in title) / len(w) if w else 0


def fact_check(c, items, what):
    """숫자 대조(bad_numbers)는 값만 본다 — '지금 20% 빠졌다'처럼 맞는 숫자를 틀린 때·대상에 붙인 말은 못 잡는다.
    그래서 대본·대조표 전문을 주고 LLM에게 후보마다 대본과 어긋나는 사실 주장이 있는지 묻는다(있으면 뺀다). 돌려줌 {번호: 이유}."""
    if not items: return {}
    body = c['script_all'].split('\n# 대조', 1)[0][:9000]
    prompt = f'''아래 대본과 대조표가 유일한 사실 근거입니다. {what} 후보마다, 대본과 어긋나거나 대본에 없는 사실 주장(숫자·날짜·시점·대상·인과)이 있는지 보세요.
질문형 표현·궁금증은 사실 주장이 아닙니다. '지금'·'이번' 같은 시점 말은 대본의 가장 최근 기준일 값과 맞아야 합니다.
또 C-36(registry): 후보가 이 영상의 결론(답) 숫자를 미리 드러내면 ok=false, why='C-36 결론 숫자'입니다. 시청자 조건으로 건 숫자('연봉 5천만 원이면')는 결론 숫자가 아닙니다.
JSON 배열만: [{{"i": 번호, "ok": true/false, "why": "어긋나면 대본 줄을 들어 한 문장"}}]

[후보]
''' + '\n'.join(f'{i}. {t}' for i, t in enumerate(items)) + f'''

[대본]
{body}

[대조표]
{c['facts'][:4000]}'''
    try: got = jparse(ask(prompt, 'fact_check'))
    except Exception as e: print('  사실 대조 못 함(후보 그대로)', type(e).__name__); return {}
    return {int(g['i']): str(g.get('why', '')) for g in got if g.get('ok') is False and str(g.get('i', '')).isdigit() and int(g['i']) < len(items)}


# ───────── 갈래(optimize) ─────────
def arm_pool(task, ep):
    import optimize
    S = optimize.load(task)
    if not S['candidates'] and not S.get('reserve'):
        print(f'[{task}] 실측 줄이 비어 OPRO 한 단계(optimize.cycle)'); print(optimize.cycle(task))
    primary, text = optimize.instruction_for(task, ep)
    S = optimize.load(task)
    pool = [S['current']] + (S['candidates'][:optimize.N_LIVE] if optimize.active(task) else [])
    pool = [primary] + [a for a in pool if a != primary]
    return [(a, S['arms'][a]['text']) for a in pool]


def per_arm(n_arms): return max(1, math.ceil(TC_MAX / n_arms))


# ───────── 제목 ─────────
def gen_titles(c):
    pool = arm_pool('yt_title', c['ep']); k = per_arm(len(pool)); out = []
    for a, ins in pool:
        prompt = f'''유튜브 롱폼 영상의 제목 후보를 {k + SPARE}개 쓰세요. 한국어. JSON 문자열 배열만 답하세요.

[영상]
{video_brief(c)}

[우리 채널에서 실측으로 확인된 규칙 — 따르세요]
{rules_text()}
{registry_rows(('제목', '검색어', '결론 숫자'))}

[지켜야 할 것]
- 숫자는 위 대본에 나온 값만. 결론(답) 숫자를 걸지 말고 남은 질문을 건다(C-36).
- 첫 마디(첫 쉼표나 물음표 앞)는 시청자 조건('연봉 5천이면'·'월 100만원 받으려면'처럼 -면·-려면으로 끝남) 또는 떠도는 말('폭락설'처럼)로 연다.
  '검색어 + 전부 세어 보니'로 열지 않는다(C-38).
- 사라·팔라·추천·전망·기회·바닥 같은 투자 권유·단정 말 금지. 100자 이하.
- 후보끼리 서로 다른 각도로.
{ins}'''.rstrip()
        keep = []
        for rnd in range(ROUNDS):   # 떨어진 이유를 돌려주고 다시(관문 값은 그대로)
            fb = []
            for t in jparse(ask(prompt, f'title_{a[:6]}_{rnd}')):
                t = str(t).strip(); pr = title_problems(t, c)
                if pr: out.append({'arm': a, 'text': t, 'rejected': pr}); fb.append((t, pr))
                elif t not in keep: keep.append(t)
            if len(keep) >= k: break
            prompt += '\n\n[앞 답이 떨어진 이유 — 고쳐 다시]\n' + '\n'.join(f'- {t}: {"; ".join(p)}' for t, p in fb[-6:])
        for t in keep[:k]: out.append({'arm': a, 'text': t})
    ok = [v for v in out if 'rejected' not in v]
    if not ok: raise SystemExit('제목 후보가 전부 관문에 떨어짐: ' + json.dumps(out, ensure_ascii=False)[:800])
    return ok[:TC_MAX], [v for v in out if 'rejected' in v]


# ───────── 썸네일 ─────────
def gen_thumbs(c, title, outdir, extra='', start=0):
    from yt import thumb   # work/thumb.py(쇼츠 쪽)와 이름이 같아 꾸러미 이름으로
    pics, pic_src = thumb.photos(c['ep'])
    if not pics: raise SystemExit(f'{c["ep"]}: 썸네일 배경 사진 없음(research/visual/{c["ep"]}-thumb/photo · bg_used.json 둘 다 없음)')
    pool = arm_pool('yt_thumb', c['ep']); k = per_arm(len(pool)); out, rej = [], []
    lo, hi = thumb.char_range()
    for ai, (a, ins) in enumerate(pool):
        prompt = f'''유튜브 롱폼 썸네일 글 후보를 {k + SPARE}개 쓰세요. 한국어.
JSON 배열만: [{{"top": "위 흰 줄(작은 글, 주제·범위)", "big": ["큰 글 첫 줄(흰)", "큰 글 둘째 줄(주황)"], "hot": "첫 줄 안에서 주황으로 칠할 낱말 하나 또는 빈 문자열"}}]

[영상] 제목: {title}
{video_brief(c, 1)}

[우리 채널에서 실측으로 확인된 규칙 — 따르세요]
{rules_text()}
{registry_rows(('썸네일', '큰 글', '결론 숫자'))}

[지켜야 할 것]
- 큰 글은 두 줄, 줄마다 공백 빼고 {lo}~{hi}자 안팎(C-02 높이 45%와 C-35 폭 85~95%를 함께 지키는 길이), 두 줄 길이를 비슷하게. 위 흰 줄은 한 줄.
- 제목과 같은 말을 통째로 되풀이하지 않는다(C-26). 결론(답) 숫자 금지(C-36), 숫자는 대본에 나온 값만.
- 투자 권유·단정 말 금지.
{ins}'''.rstrip() + extra
        n_ok = 0
        for rnd in range(ROUNDS):   # 그려서 잰 폭을 돌려주고 다시 쓰게 한다(관문을 낮추지 않음)
            got = jparse(ask(prompt, f'thumb_{a[:6]}_{rnd}')); fb = []
            for g in got:
                if n_ok >= k: break
                top, big, hot = str(g.get('top', '')).strip(), [str(x).strip() for x in g.get('big', [])], (str(g.get('hot') or '').strip() or None)
                pr = thumb.text_rules(top, big) + [f'원문에 없는 숫자 {n}' for n in bad_numbers(top + ' ' + ' '.join(big), c['nums'])]
                if overlap(big, title) >= 0.8: pr.append('C-26 큰 글 80% 이상이 제목과 같은 말')
                if hot and (not big or hot not in big[0]): hot = None
                if pr: rej.append({'arm': a, 'top': top, 'big': big, 'rejected': pr}); fb.append((big, pr)); continue
                pic = pics[len(out) % len(pics)]
                name = f'thumb_{start + len(out) + 1}_{a[:6]}.png'; path = os.path.join(outdir, name)
                r = thumb.render(path, pic, top, big, hot)
                if r['problems']:
                    for q in (path, path.replace('.png', '_412.png'), path.replace('.png', '_168.png'), path + '.lines.json'):
                        if os.path.exists(q): os.remove(q)
                    rej.append({'arm': a, 'top': top, 'big': big, 'rejected': r['problems'], 'widths': r['widths']}); fb.append((big, r['problems'])); continue
                out.append(dict(arm=a, top=top, big=big, hot=hot, png=name, render=r)); n_ok += 1
            if n_ok >= k: break
            prompt += '\n\n[앞 답을 그려서 잰 결과 — 떨어진 이유를 고쳐 다시]\n' + '\n'.join(f'- {" / ".join(b)}: {"; ".join(p)}' for b, p in fb[-6:])
    return out[:TC_MAX], rej, pic_src


# ───────── 챕터·자막 ─────────
def chapter_list(c):
    comp = c['ep'].replace('-', '').lower(); pp = os.path.join(VID, comp + '.json')
    # 12/3: 생성기 props(gen/screen.py)에는 장 띠(strip)가 없다 — 있을 때만 strip, 없으면 voice.json 장(G-1203이 장 1개로 나와 C9에 걸림)
    if os.path.exists(pp) and ((json.load(open(pp, encoding='utf-8')).get('strip') or {}).get('chapters')):
        P = json.load(open(pp, encoding='utf-8')); fps = P.get('fps', 30); st = P.get('strip') or {}
        names = [c['secs'][0][0] if c['secs'] else '여는 말'] + [x['name'] for x in st.get('chapters', [])]
        starts = [0] + list(st.get('starts', []))
        src = f'video/{comp}.json strip(렌더 입력)'
    else:   # 렌더 입력이 없으면 voice.json 장 길이를 더한다(retention.timeline과 같은 셈)
        v = json.load(open(os.path.join(c['dir'], 'voice.json'), encoding='utf-8')); fps = v.get('fps', 30); a = 0; starts, names = [], []
        for s in v['sections']:
            starts.append(a); names.append(re.sub(r'^\[\s*\d+\.\s*|\]$', '', s.get('title', '')).strip()); a += s['frames']
        src = 'voice.json 장 길이(렌더 입력 없음)'
    ch = [[round(s / fps), n] for s, n in zip(starts, names)]
    # answer/9884579: 00:00 시작·오름차순 3개 이상·10초 이상
    ok = len(ch) >= 3 and ch[0][0] == 0 and all(b[0] - a[0] >= 10 for a, b in zip(ch, ch[1:]))
    return ch, ok, src


def fmt(s): return f'{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}' if s >= 3600 else f'{s // 60}:{s % 60:02d}'


def srt_ts(sec):
    """cdown/srt timedelta_to_srt_timestamp 그대로(MIT, SOURCE.txt) — 초(float)를 받게만 바꿈."""
    td = datetime.timedelta(seconds=sec)
    hrs, rem = divmod(td.seconds, 3600); hrs += td.days * 24
    mins, secs = divmod(rem, 60); msecs = td.microseconds // 1000
    return '%02d:%02d:%02d,%03d' % (hrs, mins, secs, msecs)


def captions(c, outdir):
    """대본 줄 시각(retention.timeline — 렌더 입력 장면·줄 frames 합)으로 SRT. 자막 = 화면 글(text), 소리 글(say) 아님. Subtitle.to_srt 틀 그대로."""
    import retention
    tl, dur, src = retention.timeline(c['ep'])
    if not tl: return None
    rows = ['{idx}\n{start} --> {end}\n{content}\n\n'.format(idx=i + 1, start=srt_ts(a), end=srt_ts(b), content=t.strip())
            for i, (a, b, t, _, _) in enumerate(tl)]
    p = os.path.join(outdir, 'captions.ko.srt'); open(p, 'w', encoding='utf-8').write(''.join(rows))
    return dict(file=os.path.basename(p), lines=len(rows), seconds=round(dur, 1), timing=src,
                snippet={'language': 'ko', 'name': '한국어', 'isDraft': False})


# ───────── 설명 ─────────
def sources(c):
    out, day = [], ''
    blk = c['research'].split('\n# 원문', 1)[1].split('\n# ', 1)[0] if '\n# 원문' in c['research'] else ''
    m = re.search(r'확인일\s*(20\d\d-\d\d-\d\d)', blk); day = m.group(1) if m else ''
    for l in blk.splitlines():
        m = re.match(r'^-\s*(S\d+)\s+(.*)$', l.strip())
        if not m or m.group(2).startswith('(우리 셈'): continue
        url = re.search(r'https?://[^\s,)]+', m.group(2))
        name = re.split(r"\s+—\s+|\s*'|\s+·\s+", m.group(2))[0].strip()
        if url: out.append(f'· {name} {url.group(0)}')
    return out, day


def credits(c):
    bu = os.path.join(c['dir'], 'bg_used.json')
    return list(dict.fromkeys(x['desc_line'] for x in json.load(open(bu, encoding='utf-8')) if x.get('desc_line'))) if os.path.exists(bu) else []


def gen_first2(c, title):
    prompt = f'''유튜브 설명란 맨 위 두 문장을 쓰세요(접기 전에 보이는 줄). 한국어. JSON 문자열 배열 [첫 문장, 둘째 문장]만.
- 첫 문장 앞쪽에 영상 주제 낱말(검색어)을 둔다(C-30: 중요한 말을 앞에).
- 숫자는 아래 대본·대조표에 있는 원값만, 날짜(기준일)를 같이. 권유·전망·단정 금지. '안녕하세요' 같은 인사 금지.
- 둘째 문장은 무엇을 어떤 원자료로 셌는지.

[영상] 제목: {title}
{video_brief(c)}

[대조표(원값)]
{c['research'].split('# 대조', 1)[1][:2500] if '# 대조' in c['research'] else c['facts'][:2500]}'''
    for _ in range(2):
        got = [str(x).strip() for x in jparse(ask(prompt, 'desc_first2'))][:2]
        bn = bad_numbers(' '.join(got), c['nums'])
        if not bn and len(got) == 2: return got, []
        prompt += f'\n\n(앞 답에 원문에 없는 숫자 {bn}가 있었다. 원값만 쓰세요.)'
    return got, bn


def tag_candidates(c, title):
    from yt import feedback
    prompt = f'''이 유튜브 영상을 찾을 시청자가 유튜브 검색창에 칠 말을 15개 쓰세요. 흔한 띄어쓰기·영문/한글 표기 차이도 포함(유튜브 도움말 146402: 태그는 잘못 쓰기 쉬운 말에 쓸모). JSON 문자열 배열만.
제목: {title}
{video_brief(c, 1)}'''
    llm = [str(x).strip() for x in jparse(ask(prompt, 'tags'))]
    # 같은 축 지난 편으로 실제 들어온 유튜브 검색어(feedback.sync가 저장, Analytics YT_SEARCH)
    st = os.path.join(YT, 'state', 'search_terms.json'); seen = []
    if os.path.exists(st):
        T = json.load(open(st, encoding='utf-8'))['terms']
        for ep, rows in T.items():
            if axis_of(ep) == c['axis']: seen += [(t, v) for t, v in rows]
    seen = [t for t, _ in sorted(seen, key=lambda x: -x[1])]
    cands = list(dict.fromkeys([t for t in llm + seen if t and len(t) <= 30]))
    vol = naver_volume(cands)
    ranked = sorted(cands, key=lambda t: -(vol.get(t.replace(' ', '')) or 0))
    tags, used = [], 0
    for t in ranked:   # API 한도: 합 500자(쉼표 포함, 띄어쓴 태그는 따옴표 2자 더) — videos 문서
        add = len(t) + (2 if ' ' in t else 0) + (1 if tags else 0)
        if used + add > 500: break
        tags.append(t); used += add
    return tags, {'llm': llm, 'search_terms_same_axis': seen[:20], 'naver_monthly': {k: v for k, v in vol.items() if v is not None}}


def naver_volume(words):
    """네이버 검색광고 키워드도구 월 검색수(PC+모바일, work/kwvol.py). 유튜브 검색량 공개 API는 없다 — 약한 대체 신호로 순서만 정한다."""
    try:
        import kwvol
        kv = kwvol.load()
    except SystemExit as e:
        print('  네이버 검색수 못 씀:', e); return {}
    out = {}
    hints = list(dict.fromkeys(w.replace(' ', '') for w in words))
    for i in range(0, len(hints), 5):
        try:
            for r in kwvol.call(kv, hints[i:i + 5]):
                k = r['relKeyword']
                if k in hints: out[k] = kwvol.num(r.get('monthlyPcQcCnt')) + kwvol.num(r.get('monthlyMobileQcCnt'))
        except Exception as e:
            print('  네이버 검색수 실패', type(e).__name__); break
    return out


def pick_hashtags(c, title, st):
    """해시태그 — 12/3 고침(전: 긴 태그 문장을 붙여 '#나스닥10020하락고점회복기간' 꼴 = 결함).
    공식(answer/6390658): 제목·설명에 넣을 수 있음, 제목 위에는 최대 3개, 띄어쓰기 금지, 영상과 직접 관련 없는 것 금지, 많을수록 관련성 떨어짐, 60개 넘으면 전부 무시.
    경쟁 실측(pair.hashtag_stats — 같은 검색 상위 영상의 실제 해시태그): 쓰는 영상이 절반 넘으면 쓴다, 개수 = 쓰는 영상 중앙값, 자리 = 대부분 설명(제목에 넣는 쪽이 절반 넘으면 제목),
      꼴 = 경쟁이 실제 쓴 해시태그 중 우리 대본·자료에 그 말이 나오는 것(관련성)을 많이 쓴 순서로. 자기 채널 이름 태그는 경쟁 절반 이상이 그럴 때만 끝에."""
    if not st.get('using') or st['using'] * 2 < st['n']:
        return [], dict(st, rule='경쟁 상위 중 해시태그 쓰는 영상이 절반 미만 → 안 씀')
    n = int(round(st['count_median']))
    # 관련성(도움말 '영상과 직접 관련된 것만') = 영상이 실제로 말하는 것: 제목 + 대본(대조표 앞). research.md는 경쟁 조사 메모가 섞여 있어 뺀다(12/3: QLD·TQQQ가 거기서 걸렸다)
    said = re.sub(r'https?://\S+', ' ', title + '\n' + c['script_all'].split('\n# 대조', 1)[0])
    flat = re.sub(r'\s+', '', said).lower()
    out = []
    for h, k in st['freq']:
        core = h[1:]
        if len(core) < 2 or not re.fullmatch(r'[\w&]+', core): continue
        hit = (re.search(rf'(?<![A-Za-z0-9]){re.escape(core)}(?![A-Za-z0-9])', said, re.I) if re.fullmatch(r'[A-Za-z0-9&]+', core)
               else core.lower() in flat)
        if hit and h not in out: out.append(h)
        if len(out) >= n: break
    own = None
    if st.get('own_channel_tag', 0) * 2 >= st['using']:
        from yt import pair
        own = '#' + re.sub(r'\W', '', pair.channel_title())
        out = out[:max(0, n - 1)] + [own]
    note = {k: v for k, v in st.items() if k != 'freq'}
    note.update(rule=f'경쟁 {st["n"]}편 중 {st["using"]}편이 씀 · 개수 중앙 {st["count_median"]} → {n}개 · 경쟁이 쓴 것 중 대본·자료에 나오는 말만 · 채널 이름 태그 {own or "안 붙임"}',
                freq_top=[f for f, _ in st['freq'][:15]], where='제목' if st.get('in_title', 0) * 2 > st['n'] else '설명 끝')
    return out, note


def search_query(c, title):
    """C-39 경쟁 썸네일과 해시태그 실측에 쓸 같은 주제 검색어들: LLM이 시청자가 칠 짧은 검색어 5개 → 네이버 월 검색수 순(유튜브 검색량 API 없음 — 약한 대체). 전부 검색해 합친다."""
    prompt = f'''이 유튜브 영상과 같은 주제의 다른 영상을 찾을 때 유튜브 검색창에 칠 짧은 검색어(2~4낱말) 5개. JSON 문자열 배열만.
제목: {title}
{video_brief(c, 1)}'''
    qs = [str(x).strip() for x in jparse(ask(prompt, 'search_query')) if str(x).strip()]
    vol = naver_volume(qs)
    qs.sort(key=lambda q: -(vol.get(q.replace(' ', '')) or 0))   # 경쟁은 모든 검색어 결과를 합쳐 조회 순으로 고른다(pair.competitors)
    return qs, {'candidates': qs, 'naver_monthly': {k: v for k, v in vol.items() if v is not None}}


def thumbs_c39(c, title, outdir, comps):
    """썸네일 후보 만들기(gen_thumbs) → 사실 대조 → C-39 짝 비교. 이긴 후보만 남긴다. 이긴 것이 없으면 진 이유(우리 후보 한 줄 평)를 넣어 다시(ROUNDS번).
    이긴 후보들 중 무엇을 걸지는 지금처럼 Thompson(optimize.instruction_for가 고른 갈래가 맨 앞)."""
    from yt import pair
    ctx = f'제목: {title} / ' + ' → '.join(n for n, _ in c['secs'])
    win, rej, log, extra, start, pic_src = [], [], [], '', 0, None
    def drop(v):
        for q in ('', '_412', '_168'):
            q = os.path.join(outdir, v['png'].replace('.png', q + '.png'))
            if os.path.exists(q): os.remove(q)
        q = os.path.join(outdir, v['png'] + '.lines.json')
        if os.path.exists(q): os.remove(q)
    for rnd in range(ROUNDS):
        thv, r0, pic_src = gen_thumbs(c, title, outdir, extra, start); rej += r0
        start += len(thv) + len(r0)
        bad = fact_check(c, [v['top'] + ' / ' + ' / '.join(v['big']) for v in thv], '유튜브 썸네일 글(위 줄 / 큰 글 두 줄)')
        notes = []
        for i, v in enumerate(thv):
            if i in bad:
                rej.append({'arm': v['arm'], 'top': v['top'], 'big': v['big'], 'rejected': ['사실 대조: ' + bad[i]]}); drop(v); continue
            r = pair.c39(c['ep'], os.path.join(outdir, v['png']), comps, ctx)
            log.append(dict(r, png=v['png'], big=v['big'], round=rnd))
            if r['win']: v['c39'] = {k: r[k] for k in ('w1', 'w2', 'engine', 'rival')}; win.append(v)
            else:
                rej.append({'arm': v['arm'], 'top': v['top'], 'big': v['big'], 'rejected': ['C-39 ' + r['why']]}); drop(v)
                notes += [f'- {" / ".join(v["big"])}: 경쟁 1위에 짐({r["why"]}) · 심사 평 {" | ".join(r.get("our_note") or [])}']
        if win: break
        extra = '\n\n[같은 주제 경쟁 상위 썸네일 옆 짝 비교(C-39)에서 진 후보와 심사 평 — 경쟁 옆에서 먼저 눌리게 고쳐 다시]\n' + '\n'.join(notes[-6:])
    # Thompson이 고른 갈래(arm_pool 맨 앞)의 후보가 남아 있으면 맨 앞에
    import optimize
    primary = optimize.instruction_for('yt_thumb', c['ep'])[0]
    win.sort(key=lambda v: v['arm'] != primary)
    return win[:TC_MAX], rej, pic_src, log


def gen_first_comment(c):
    narr = {x for _, ls in c['secs'] for x in ls}
    prompt = f'''유튜브 영상 공개 직후 채널이 다는 첫 댓글을 쓰세요. 한국어 3~5줄, 글만.
- '영상에 못 넣은 숫자 하나'를 대조표·계산 결과에서 골라 원값 그대로(대본 말에 이미 나온 문장은 쓰지 않는다).
- 마지막 줄 '출처: …(기준일)'. 권유·전망 금지. 구독·좋아요·댓글을 달면 무엇을 준다는 말 금지.
[대본 말]
{chr(10).join(list(narr)[:80])}
[대조표·계산]
{(c['research'].split('# 대조', 1)[1] if '# 대조' in c['research'] else c['facts'])[:2500]}
{c['calc'][:2000]}'''
    t = ask(prompt, 'first_comment').strip()
    return t, bad_numbers(t, c['nums'])


def gen_en(title, desc):
    prompt = f'''Translate this Korean YouTube title and description into natural English for the video's English localization.
Keep every URL, timestamp line (like 0:00) and number exactly. Do not add anything. Answer JSON only: {{"title": "...", "description": "..."}}
TITLE: {title}
DESCRIPTION:
{desc}'''
    for rnd in range(ROUNDS):   # 한도(videos 문서: 제목 100자·설명 5,000바이트)를 넘거나 시각·링크가 빠지면 이유를 붙여 다시
        j = jparse(ask(prompt, f'localize_en_{rnd}'), '{')
        p = []
        if len(j.get('title', '')) > 100: p.append(f'title is {len(j.get("title", ""))} characters — must be 100 or fewer, shorten it')
        if len(j.get('description', '').encode('utf-8')) > 5000: p.append('description over 5000 bytes')
        if re.findall(r'^\d+:\d\d', desc, re.M) != re.findall(r'^\d+:\d\d', j.get('description', ''), re.M): p.append('chapter timestamps differ from the original')
        if set(re.findall(r'https?://\S+', desc)) - set(re.findall(r'https?://\S+', j.get('description', ''))): p.append('some links are missing')
        if not p: break
        prompt += '\n\nYour previous answer had problems: ' + '; '.join(p) + '. Fix them.'
    return {'title': j.get('title', ''), 'description': j.get('description', '')}, p


# ───────── 재생목록·끝 화면 ─────────
def playlists(axis):
    """link-plan-1125.md 축별 목록 이름 → 우리 채널 playlists.list(mine, 읽기)로 ID."""
    name = PLAYLIST_BY_AXIS.get(axis)
    if not name: return None, f'{axis} 축 재생목록 없음(link-plan-1125.md: 배당 목록은 CC-1 공개 때 만든다) — playlists.insert 필요'
    try:
        import ytupload
        yt = ytupload.service(); tok = None
        while True:
            r = yt.playlists().list(part='snippet', mine=True, maxResults=50, pageToken=tok).execute()
            for p in r.get('items', []):
                if p['snippet']['title'] == name: return p['id'], name
            tok = r.get('nextPageToken')
            if not tok: break
    except Exception as e:
        return None, f'playlists.list 실패 {type(e).__name__}'
    return None, f'"{name}" 목록을 못 찾음'


def endscreen(c):
    """link-plan-1125.md 규칙 '같은 축 안에서 조회가 가장 많은 편으로 보낸다' + 같은 축 재생목록. 끝 화면은 API가 없다(answer/6388789 Studio만) → 계획만."""
    import ytupload
    from yt import feedback
    same = [u for u in feedback.uploads() if u['ep'] != c['ep'] and axis_of(u['ep']) == c['axis']]
    if not same: return {'how': 'Studio 최종 화면(API 없음)', 'video': None, 'note': '같은 축 공개 롱폼 없음'}
    yt = ytupload.service(); st = {}
    ids = [u['videoId'] for u in same]
    for k in range(0, len(ids), 50):
        for v in yt.videos().list(part='statistics,status', id=','.join(ids[k:k + 50])).execute().get('items', []):
            if v['status'].get('privacyStatus') == 'public': st[v['id']] = int(v['statistics'].get('viewCount', 0))
    if not st: return {'how': 'Studio 최종 화면(API 없음)', 'video': None, 'note': '같은 축 공개 편 없음'}
    best = max(st, key=st.get)
    return {'how': 'Studio 최종 화면 — 업로드 뒤(API 없음, answer/6388789)', 'video': best, 'views': st[best],
            'ep': next(u['ep'] for u in same if u['videoId'] == best), 'rule': 'link-plan-1125.md 같은 축 최다 조회'}


# ───────── 묶기 ─────────
def build(ep):
    c = context(ep); outdir = os.path.join(OUT, ep); os.makedirs(outdir, exist_ok=True)
    print(f'[{ep}] 축 {c["axis"]} · 장 {len(c["secs"])}개 · 원문 숫자 {len(c["nums"])}개')
    tv, t_rej = gen_titles(c)
    bad = fact_check(c, [v['text'] for v in tv], '유튜브 제목')
    t_rej += [dict(v, rejected=['사실 대조: ' + bad[i]]) for i, v in enumerate(tv) if i in bad]
    tv = [v for i, v in enumerate(tv) if i not in bad]
    if not tv: raise SystemExit('제목 후보가 사실 대조에서 전부 떨어짐: ' + json.dumps(t_rej[-3:], ensure_ascii=False))
    title = tv[0]['text']; print('제목 후보', [v['text'] for v in tv])
    from yt import pair
    query, q_note = search_query(c, title)
    comps, comp_all = pair.competitors(ep, query)
    print('경쟁 검색어', query, '· 상위', [(x['id'], x['views']) for x in comps])
    thv, th_rej, pic_src, c39_log = thumbs_c39(c, title, outdir, comps)
    print('C-39 이긴 썸네일', [(v['big'], v['png']) for v in thv])
    ch, ch_ok, ch_src = chapter_list(c)
    first2, f2bad = gen_first2(c, title)
    srcs, day = sources(c)
    tags, tag_note = tag_candidates(c, title)
    hstats = pair.hashtag_stats(comp_all)
    htags, h_note = pick_hashtags(c, title, hstats)
    cafe = c['meta'].get('cafe_url') or CAFE_HOME
    lines = first2 + [DIS, '', f'카페 전체 표: {cafe}',
                      f'파이어맵: https://firemap.kr/?utm_source=youtube&utm_medium=description&utm_campaign={ep.lower()}', '']
    lines += [f'{fmt(s)} {n}' for s, n in ch] + ['', f'출처(확인일 {day})' if day else '출처'] + srcs + credits(c)
    lines += ['', AI_LINE] + (['', ' '.join(htags)] if htags else [])
    desc = '\n'.join(lines)
    en, en_p = gen_en(title, desc)
    comment, cbad = gen_first_comment(c)
    pl_id, pl_note = playlists(c['axis'])
    es = endscreen(c)
    slot = c['slot'] or {}
    pa = (datetime.datetime.strptime(slot['at'], '%Y-%m-%d %H:%M').replace(tzinfo=KST).isoformat() if slot.get('at') else c['meta'].get('publishAt'))
    v = json.load(open(os.path.join(c['dir'], 'voice.json'), encoding='utf-8'))
    rec = max((l.get('rec') or '' for s in v['sections'] for l in s['lines']), default='') or datetime.date.today().isoformat()
    cap = captions(c, outdir)
    paid = bool(c['meta'].get('paid'))
    body = {'snippet': {'title': title, 'description': desc, 'tags': tags, 'categoryId': '27', 'defaultLanguage': 'ko', 'defaultAudioLanguage': 'ko'},
            'status': {'privacyStatus': 'private', 'publishAt': datetime.datetime.fromisoformat(pa).astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') if pa else None,
                       'selfDeclaredMadeForKids': False, 'containsSyntheticMedia': True, 'embeddable': True, 'publicStatsViewable': True, 'license': 'youtube'},
            'recordingDetails': {'recordingDate': f'{rec}T00:00:00Z'},
            'localizations': {'en': en}}
    if paid: body['paidProductPlacementDetails'] = {'hasPaidProductPlacement': True}
    # 마지막 확인 — ytlong.gate가 메타에서 보는 것 중 이 파일이 만든 것
    checks = {'title': title_problems(title, c), 'chapters_ok(answer/9884579)': ch_ok, 'disclaim': bool(__import__('disclaim').line(desc)),
              'cafe_in_first5': bool(re.search(r'cafe\.naver\.com', ' '.join(desc.splitlines()[:5]))), 'utm': 'utm_source=youtube' in desc,
              'source_line': '출처' in desc, 'ai_voice': 'AI 음성' in desc, 'desc_len': len(desc), 'desc_bytes': len(desc.encode('utf-8')), 'desc_ok': len(desc.encode('utf-8')) <= 5000,   # videos 문서: 5,000바이트
              'desc_first2_bad_numbers': f2bad, 'tags_chars': len(','.join(tags)) + 2 * sum(' ' in t for t in tags),
              'aitell_llm_prose': __import__('aitell').gate_text(title + '\n\n' + '\n'.join(first2), False)[1],   # LLM이 쓴 글만(출처·스톡 줄은 정해진 꼴이라 뺌, ytlong.gate도 설명에 aitell을 돌리지 않음)
              'en_localization': en_p or 'ok', 'first_comment_bad_numbers': cbad, 'containsSyntheticMedia': True,
              'C-38_first_chunk': c38_problem(title) or f"ok '{first_chunk(title)}'",
              'C-39_winners': len(thv), 'C-39_ok': bool(thv)}
    t0 = thv[0] if thv else None   # C-39에서 이긴 후보가 없으면 썸네일 없음 → ytlong.gate의 썸네일 검사에서 막힌다(이겨야 공개)
    gen = dict(ep=ep, at=datetime.datetime.now(KST).isoformat(timespec='minutes'), axis=c['axis'], dry_run=True,
               api_body=body, api_part='snippet,status,recordingDetails,localizations' + (',paidProductPlacementDetails' if paid else ''),
               title_variants=tv, title_rejected=t_rej, thumb_variants=[{k: x for k, x in t.items()} for t in thv], thumb_rejected=th_rej,
               thumb_photo_sources=pic_src, thumbnail={'png': t0 and t0['png'], 'call': 'thumbnails.set(videoId, media_body=png)'},
               c39={'rule': 'registry.md C-39 — 같은 주제 경쟁 상위 5 옆, 우리 후보 vs 경쟁 1위 자리 바꿔 2번 다 이김(thumbpair 판·물음)',
                    'query': query, 'query_note': q_note, 'competitors': [{'id': x['id'], 'views': x['views']} for x in comps], 'log': c39_log},
               test_compare={'how': 'YouTube Studio > 콘텐츠 > 영상 > 제목·썸네일 A/B 테스트(answer/16391400, 공개 API 없음 — 업로드 뒤 사람)',
                             'titles': [x['text'] for x in tv], 'thumbs': [x['png'] for x in thv], 'judge': 'YouTube가 시청 시간으로 고름 → feedback.sync가 걸린 쪽 갈래에 클릭률 기록'},
               chapters=ch, chapters_src=ch_src, tags=tags, tag_sources=tag_note, hashtags=htags, hashtag_basis=h_note, captions=cap,
               playlist={'id': pl_id, 'note': pl_note, 'call': 'playlistItems.insert(snippet.playlistId, resourceId{kind: youtube#video, videoId})'},
               endscreen=es, cards={'how': 'Studio 카드(API 없음, answer/6140493)', 'plan': None, 'why': '저장소에 카드 규칙 없음 — 지어내지 않음'},
               first_comment={'text': comment, 'post': 'py -3.12 work/ytcomment.py post <videoId> <파일> (공개 뒤, 고정은 API 없음)'},
               publish={'publishAt': pa, 'from': 'research/slots.json(사장님 정한 칸)' if slot.get('at') else 'ep meta.json'},
               checks=checks, llm_calls=CALLS,
               meta_for_ytlong={'title': title, 'desc': desc, 'tags': tags, 'thumb': t0 and os.path.join(outdir, t0['png']).replace('\\', '/'),
                                'thumb_text_top': t0 and t0['top'], 'thumb_text': t0 and ' / '.join(t0['big']), 'chapters': ch,
                                'synthetic': True, 'publishAt': pa, 'privacy': 'private', 'paid': paid})
    json.dump(gen, open(os.path.join(outdir, 'meta_gen.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if comment: open(os.path.join(outdir, 'first_comment.txt'), 'w', encoding='utf-8').write(comment + '\n')
    print('저장', os.path.join(outdir, 'meta_gen.json')); print(json.dumps(checks, ensure_ascii=False, indent=1))
    return gen


def apply_after_upload(ep, vid, really=False):
    """올린 뒤 호출(기본 dry-run). ytlong.up()이 이미 하는 것(insert·thumbnails.set)은 빼고, 그 밖의 것만."""
    g = json.load(open(os.path.join(OUT, ep, 'meta_gen.json'), encoding='utf-8')); plan = []
    b = g['api_body']
    plan.append(('videos.update', {'part': 'snippet,recordingDetails,localizations', 'body': {'id': vid, 'snippet': b['snippet'], 'recordingDetails': b['recordingDetails'], 'localizations': b['localizations']}}))
    if g['playlist']['id']: plan.append(('playlistItems.insert', {'part': 'snippet', 'body': {'snippet': {'playlistId': g['playlist']['id'], 'resourceId': {'kind': 'youtube#video', 'videoId': vid}}}}))
    if g['captions']: plan.append(('captions.insert', {'part': 'snippet', 'body': {'snippet': dict(g['captions']['snippet'], videoId=vid)}, 'file': os.path.join(OUT, ep, g['captions']['file'])}))
    for name, kw in plan: print(('부름 ' if really else '[dry-run] ') + name, json.dumps(kw, ensure_ascii=False)[:300])
    if not really: return plan
    import f2_coupang   # youtube.force-ssl 토큰(captions·playlistItems·videos.update)
    from googleapiclient.http import MediaFileUpload
    yt = f2_coupang.service()
    for name, kw in plan:
        if name == 'videos.update': yt.videos().update(part=kw['part'], body=kw['body']).execute()
        elif name == 'playlistItems.insert': yt.playlistItems().insert(part=kw['part'], body=kw['body']).execute()
        elif name == 'captions.insert': yt.captions().insert(part=kw['part'], body=kw['body'], media_body=MediaFileUpload(kw['file'], mimetype='application/octet-stream')).execute()
    return plan


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'build': build(a[1])
    elif a and a[0] == 'plan': apply_after_upload(a[1], a[2], '--really' in a)
    else: print(open(__file__, encoding='utf-8').read().split('import datetime')[0])
