# 롱폼 공개 관문 묶음 — work/ytlong.py gate가 읽는 파일을 기계가 실제 검사·조사를 돌려 만든다(gen/run.py meta·pack 단계).
# 12/3 지휘자: 옛 롱폼 AI 직원 예약 작업을 끔 → 새 기계(run.py)가 gate 항목을 직접 만든다. 서명·판정에는 실제로 검사한 모듈 이름만 남긴다.
#   gate 기준(research_gate.py·ytlong.py)은 그대로 부른다 — 고치지 않는다. 결과가 나쁘면 나쁜 대로 적고(미달·안 맞춤·못함), gate가 막는다.
# 만드는 것 (ep/<편>/)
#   slot()        research/slots.json 칸 — 옛 규칙(long_every_days·long_anchor·cadence long·lead_hours long·앞뒤 하루 롱폼 없음, ytlong C1)
#   research()    research.md — 원문(facts.txt S번호)·질문(STORM 조사 글·경쟁 영상 댓글 물음)·왜~한계(LLM, 숫자는 공식 원문에 있는 줄만)·대조·올리기 전 확인(오늘 다시 받음)
#   toc()         toc_compare.md — 경쟁(gen/yt/pair 검색 캐시) 설명란 챕터 또는 자막(youtube_transcript_api)으로 장 목록 → 장 묶기 → 포화 · 기대하는 장 · 끝맺음 · 우리 목차 · 비교 3줄
#   review()      review.md — LLM 심사 3명(codex·claude·gemini) 5항목 점수, 통과선 7(옛 review.md '평균 N(통과선 7)')
#   understand()  understand_test.md — 40·50·60세 LLM 심사관 차수마다 새로 부름(1·2차), 제목·썸네일·대본 다시 말하기 + '뭘 하겠어요?' + 판정 1번
#   answers()     meta.json answers — yt-policy-algorithm.md §5.2 5문항, 답의 예/아니오가 통과 쪽일 때만 적는다
#   bench()       bench_check.md — 제목·썸네일·첫 60초·자막·대본을 meta_gen 검사·scriptcheck·화면 서명·심사 결과와 잘된 영상(큐 원본)에 대조
#   shot()        shot_plan.md — 경쟁 공개 스토리보드(sb0, 영상 파일 아님 — NDX-1 sb_fetch.py와 같은 방법)로 경쟁 장면, 우리 렌더본 장면과 나란히 놓고 LLM 판정
# 경쟁 자막·스토리보드·댓글 원문은 gen/yt/cache/<편>/(gitignore)에만 둔다.
import concurrent.futures as cf, datetime, glob, hashlib, json, os, re, subprocess, sys, tempfile, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE); YT = os.path.join(HERE, 'yt')
EPS = os.path.join(WORK, 'research', 'longform', 'ep')
SLOTS = os.path.join(WORK, 'research', 'slots.json')
UPL = os.path.join(WORK, 'research', 'longform', 'loop', 'uploads.jsonl')
POLICY = os.path.join(WORK, 'research', 'longform', 'yt-policy-algorithm.md')
FFMPEG = os.path.join(WORK, 'video', 'node_modules', '@remotion', 'compositor-win32-x64-msvc', 'ffmpeg.exe')
for p in (WORK, HERE):
    if p not in sys.path: sys.path.insert(0, p)
if YT not in sys.path: sys.path.append(YT)   # 뒤에 붙인다 — yt/thumb.py·feedback.py가 work/thumb.py 등을 가리지 않게(cafe/llm.py와 같은 이유)
KST = datetime.timezone(datetime.timedelta(hours=9))
REVIEW_PASS = 7          # 옛 심사 통과선 — research/longform/ep/NDX-1/review.md '판정: 통과 — 평균 7.53(통과선 7)'(CUTOVER B15와 같은 값, 새 기준 아님)
REVIEW_ITEMS = ('30초 약속', '지루한 구간', '사실', '말투', '다음 행동')   # NDX-1 review.md v1의 다섯 항목 그대로
AGES = ('40세', '50세', '60세')   # ytlong gate A-12
ANS_KEYS = ('q1_바꿔끼우기', 'q2_연달아보기', 'q3_약속이행', 'q4_조언으로들리나', 'q5_사람의몫')   # NDX-1 meta.json answers 이름
ANS_WANT = ('아니오', '아니오', '예', '아니오', '예')   # §5.2 문장 그대로 읽은 통과 쪽 답(1 다른 편이 되면 안 올림·2 반복적이면 안 됨·3 답함·4 권유로 들리면 안 됨·5 관점 있음)
CALLS = []


def now(): return datetime.datetime.now(KST)
def today(): return now().strftime('%Y-%m-%d')
def stamp(): return now().strftime('%Y-%m-%d %H:%M')
def jl(p, d=None):
    try: return json.load(open(p, encoding='utf-8'))
    except Exception: return d
def jw(p, o):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + '.tmp'; json.dump(o, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(tmp, p)
def rd(p): return open(p, encoding='utf-8').read() if os.path.exists(p) else ''
def cache(ep, *a):
    d = os.path.join(YT, 'cache', ep, *a); os.makedirs(d, exist_ok=True); return d
def yurl(v, t=None): return f'https://www.youtube.com/watch?v={v}' + (f'&t={int(t)}s' if t is not None else '')
def mmss(s): s = int(s); return f'{s // 60}:{s % 60:02d}'


# ───────── LLM: 글은 codex → claude → gemini(yt/meta.ask와 같은 순서), 그림은 codex(-i) → gemini 인라인 ─────────
def _claude(prompt):
    import plan
    exe = None if plan.CLAUDE_DEAD else plan.claude_exe()
    if not exe: return None
    try:
        r = subprocess.run([exe, '-p', '--output-format', 'json', '--tools', ''], input=prompt, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=1200, cwd=tempfile.gettempdir())
        j = json.loads(r.stdout or '{}')
        if r.returncode == 0 and not j.get('is_error') and (j.get('result') or '').strip(): return j['result']
    except Exception as e:
        print(f'  claude 실패 {type(e).__name__}', flush=True)
    return None


def _gemini(prompt, images=()):
    import gemini, second_opinion as so, base64
    parts = [{'text': prompt}] + [{'inlineData': {'mimeType': 'image/png' if p.endswith('.png') else 'image/jpeg',
                                                  'data': base64.b64encode(open(p, 'rb').read()).decode()}} for p in images]
    try:
        m, r = gemini.call(parts, so.MODELS, {'temperature': 0.7}, tag='lfpack')
        t, _ = gemini.text_of(r); return (t, m) if t.strip() else (None, None)
    except Exception as e:
        print(f'  gemini 실패 {type(e).__name__}: {str(e)[:100]}', flush=True); return None, None


def ask(prompt, tag, images=(), prefer=('codex', 'claude', 'gemini')):
    """→ (답, 엔진). 그림이 있으면 claude(도구 없는 -p)는 그림을 못 보므로 건너뛴다. 다 실패하면 RuntimeError."""
    import codexllm
    for e in prefer:
        if e == 'codex': a, eng = codexllm.ask(prompt, images), 'codex'
        elif e == 'claude':
            if images: continue
            a, eng = _claude(prompt), 'claude'
        else: a, eng = _gemini(prompt, images)
        if a and a.strip():
            CALLS.append((tag, eng)); return a, eng
    raise RuntimeError(f'{tag}: LLM 엔진 모두 실패({"·".join(prefer)})')


def jparse(t, kind='{'):
    end = ']' if kind == '[' else '}'
    i, j = t.find(kind), t.rfind(end)
    if i < 0 or j < i: raise ValueError('JSON 없음: ' + t[:200])
    return json.loads(t[i:j + 1])


def ask_json(prompt, tag, kind='{', images=(), prefer=('codex', 'claude', 'gemini')):
    last = None
    for k in range(3):
        a, eng = ask(prompt, tag, images, prefer)
        try: return jparse(a, kind), eng
        except ValueError as e: last = e; print(f'  [{tag}] JSON 깨짐 {k + 1}번째 — 다시', flush=True)
    raise RuntimeError(f'{tag}: JSON 답 3번 깨짐 {last}')


# ───────── 편 읽기 ─────────
def sections(ep):
    import meta as ytmeta
    return ytmeta.sections(ep)


def script_brief(ep, n=None):
    return '\n'.join(f'[{i}장 {name}]\n' + '\n'.join(ls[:n] if n else ls) for i, (name, ls) in enumerate(sections(ep)))


def meta_gen(ep): return jl(os.path.join(YT, 'out', ep, 'meta_gen.json'), {}) or {}


# ───────── 1. 예약 칸(publishAt) — 옛 규칙 ─────────
def _uploads():
    if not os.path.exists(UPL): return []
    return [json.loads(l) for l in open(UPL, encoding='utf-8') if l.strip().startswith('{')]


def slot(ep, axis, label):
    """옛 칸 규칙으로 다음 롱폼 칸을 골라 slots.json에 이 편을 적는다 → 'YYYY-MM-DD HH:MM'(KST).
    규칙 출처: slots.json long_every_days·long_anchor(11/1 사장님 '롱폼은 이틀에 하나씩', patrol.py 132행·slotfill.wanted와 같은 셈) ·
    cadence.long(11:30) · lead_hours.long(24시간 — 관문 기한) · ytlong.gate C1(앞뒤 하루 안 다른 롱폼 없음, 7일에 7편 미만).
    이미 이 편 칸(meta.slot_of)이 있으면 그대로. 'TBD'·'(비었음)' 칸은 채우고, 다른 편이 있는 칸은 건너뛴다."""
    import meta as ytmeta
    s0 = ytmeta.slot_of(ep)
    if s0: return s0['at'], '이미 있는 칸'
    S = jl(SLOTS); every = int(S.get('long_every_days') or 1)
    anchor = datetime.date.fromisoformat(S.get('long_anchor') or today()); hm = (S.get('cadence', {}).get('long') or ['11:30'])[0]
    lead = datetime.timedelta(hours=int((S.get('lead_hours') or {}).get('long', 24)))
    taken = [datetime.datetime.fromisoformat(u['publishAt']).astimezone(KST).date() for u in _uploads() if u.get('publishAt') and not u.get('replaced')]
    longs = [x for x in S['slots'] if x.get('kind') in ('long', 'longform', '롱폼')]
    real = lambda x: not re.match(r'\s*(TBD|\(비었음\))', str(x.get('item', '')))
    taken += [datetime.date.fromisoformat(x['at'][:10]) for x in longs if real(x)]
    d = now().date()
    for _ in range(120):
        d += datetime.timedelta(days=1)
        if (d - anchor).days % every: continue
        at = f'{d.isoformat()} {hm}'
        if datetime.datetime.strptime(at, '%Y-%m-%d %H:%M').replace(tzinfo=KST) - now() < lead: continue
        if any(abs((d - t).days) <= 1 for t in taken): continue
        if sum(0 <= (d - t).days < 7 for t in taken) >= 7: continue
        break
    else: raise RuntimeError('120일 안에 옛 규칙에 맞는 롱폼 칸 없음')
    note = (f'gen/lfpack.slot {stamp()}: 옛 칸 규칙(long_every_days {every}·long_anchor {anchor}·cadence long {hm}·lead {lead.seconds // 3600 + lead.days * 24}시간·'
            f'앞뒤 하루 롱폼 없음 ytlong C1)으로 기계가 고름 · 관문 통과 전(gates_ok None)')
    S = jl(SLOTS)   # 쓰기 직전에 다시 읽는다(다른 루틴이 같은 장부를 쓴다)
    item = f'{ep}({axis} — {label[:60]}, ep/{ep})'
    hit = next((x for x in S['slots'] if x.get('at') == at and x.get('kind') in ('long', 'longform', '롱폼')), None)
    if hit and real(hit): raise RuntimeError(f'{at} 칸을 방금 다른 편이 가져감: {hit.get("item")}')
    if hit: hit.update(item=item, owner='gen/run.py', gates_ok=None, note=note + ' · 빈 칸 채움')
    else: S['slots'].append({'at': at, 'kind': 'long', 'item': item, 'owner': 'gen/run.py', 'gates_ok': None, 'note': note})
    S['slots'].sort(key=lambda s: s.get('at') or '')
    tmp = SLOTS + '.tmp'
    with open(tmp, 'wb') as fh: fh.write(json.dumps(S, ensure_ascii=False, indent=1).replace('\n', '\r\n').encode('utf-8'))   # 장부 꼴(slotfill과 같음)
    os.replace(tmp, SLOTS)
    return at, '새로 잡음'


# ───────── 2. research.md ─────────
def _status(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=15).status
    except Exception as e: return getattr(e, 'code', type(e).__name__)


def _fact_rows(facts_txt):
    return [l for l in facts_txt.split('# 올리기 전 확인')[0].splitlines() if l.startswith('| ') and not l.startswith('| 원문')]


def _dates(s): return re.findall(r'20\d\d-\d\d-\d\d', s)


def _span(rows, s):
    """S번호를 인용한 사실표 줄의 날짜 범위(원문마다 따로)."""
    ds = sorted(d for l in rows if re.search(rf'\b{s}\b', l) for d in _dates(l))
    return f'{ds[0]}~{ds[-1]}' if ds else '날짜 없음'


def comment_questions(ep, vids, n=8):
    """경쟁 영상 댓글(commentThreads.list, 1단위씩) 중 물음으로 끝나는 것 → [(물음 앞 80자, 댓글 주소)]. 원문은 cache에만."""
    import f2_coupang   # force-ssl 토큰(youtube_manage_token) — ytupload 토큰(upload+readonly)은 commentThreads 403(11/17, ep/KOSPI-1/getq.py 선례)
    out, raw = [], {}
    yt = f2_coupang.service()
    for v in vids:
        try: r = yt.commentThreads().list(part='snippet', videoId=v, maxResults=100, order='relevance', textFormat='plainText').execute()
        except Exception as e: print(f'  댓글 못 받음 {v} {type(e).__name__}', flush=True); continue
        for it in r.get('items', []):
            c = it['snippet']['topLevelComment']; t = c['snippet']['textDisplay'].strip().replace('\n', ' ')
            raw[c['id']] = {'v': v, 't': t, 'likes': c['snippet'].get('likeCount', 0)}
            if (c['snippet'].get('authorChannelId') or {}).get('value') == it['snippet'].get('channelId'): continue   # 영상 주인 댓글(고정 인사 등)은 시청자 물음이 아니다
            if re.search(r'[?？]|나요|까요|ㄹ까|건가요|인가요|어떻게|왜 ', t) and 8 <= len(t) <= 300:
                out.append((c['snippet'].get('likeCount', 0), t[:80], f"{yurl(v)}&lc={c['id']}"))
    jw(os.path.join(cache(ep), 'comments.json'), raw)
    out.sort(key=lambda x: -x[0]); out = out[:20]
    if not out: return []
    # 물음표만으로는 욕·비꼼('~인가???')도 걸린다 — 정보를 묻는 물음만 LLM이 번호로 고른다(원문은 바꾸지 않는다)
    pick, _ = ask_json('\n'.join(['아래 유튜브 댓글 중 "정보·판단을 실제로 묻는 질문"만 고르세요. 욕설·비꼼·감탄·주장은 빼세요.',
                                  '답은 JSON 배열(고른 번호만), 예: [0, 3]', ''] + [f'{i}. {t}' for i, (_, t, _) in enumerate(out)]), 'comment-q', '[')
    keep = [out[i] for i in pick if isinstance(i, int) and 0 <= i < len(out)]
    return [(t, u) for _, t, u in keep[:n]]


def research(ep, out_dir, item):
    """research.md(research_gate.research_check strict·prepublish_check strict가 읽는 꼴). 공식 원문은 오늘 다시 받아 사실표와 맞대 '바뀐 것'을 코드가 적는다."""
    import research_gate
    from cafe import storm, pack as P
    E = os.path.join(EPS, ep); ft = rd(os.path.join(E, 'facts.txt')); rows = _fact_rows(ft)
    if not rows: raise RuntimeError('facts.txt 사실표 행 없음 — research.md 못 만듦')
    srcs = {}
    for l in rows:
        for s, u in re.findall(r'\b(S\d+) (https?://\S+)', l): srcs.setdefault(s, u)
    fdates = sorted(d for l in rows for d in _dates(l))
    item = storm.resolve(item, out_dir)
    # 질문: STORM 조사(같은 물음이 나온 지식iN·카페·블로그 글) + 큐 원본 영상 댓글 물음
    sr = jl(os.path.join(out_dir, 'raw', 'storm_research.json')) or (jl(os.path.join(HERE, 'cafe', 'out', f"ff_{item.get('videoId')}", 'raw', 'storm_research.json')) if item.get('videoId') else None) or {}
    qs = []
    for _, ts in sr.get('convs', []):
        for t in ts:
            u = next((r['url'] for r in t.get('results', []) if not r.get('official') and re.search(r'kin|cafe|blog', r['url'])), '')
            if u and len(qs) < 5: qs.append(f"- {t['q'][:90]} — 같은 물음이 나온 글 {u}")
    vids = [item.get('videoId')] if item.get('videoId') else []
    for t, u in comment_questions(ep, vids, 6): qs.append(f'- (시청자 댓글) {t} — {u}')
    # 공식 원문 다시 받기(오늘) → 사실표 뒤 날짜의 새 값
    official = storm.official_for(item)
    new = []
    if fdates:
        last = fdates[-1]
        for dct in official.docs:
            for sn in dct['snippets']:
                for ln in sn.splitlines():   # 조각 안 줄마다 — 새 날짜가 든 줄만(한 조각에 옛 날짜 줄이 섞여 있다)
                    if any(d > last for d in _dates(ln)): new.append(' '.join(ln.split())[:80])
    new = list(dict.fromkeys(new))[:6]
    # 왜·그래서·누구라면·함정·한계 — 숫자가 든 줄은 공식 원문 문서에 그 숫자가 다 있을 때만 남긴다(cafe/pack.keep_checked)
    art = '\n'.join(t.get('a', '') for _, ts in sr.get('convs', []) for t in ts)[:5000]
    raw_t, _eng = ask('\n'.join([
        '아래 대본과 조사 내용으로 다섯 칸을 채우세요. 칸 이름 줄은 "## 왜", "## 그래서", "## 누구라면", "## 함정", "## 한계" 그대로, 칸마다 1~3줄.',
        '왜: 숫자가 바뀐 이유가 원문에 있으면 그 이유, 없으면 "원문에 이유 없음". 그래서: 시청자가 확인할 것(투자 권유 아님). 누구라면: 2갈래 이상(나이·보유 형태 등).',
        '함정: 놓치면 손해 보는 조건 1개 이상. 한계: 확인 못 한 것·자료 기준일의 한계. 새 숫자를 짓지 마세요.', '',
        '대본:', script_brief(ep)[:5000], '', '조사 내용:', art]), 'research-md')
    secs, cur, drop = {}, None, []
    for l in raw_t.splitlines():   # P.ask_lines는 '#' 줄을 버려 칸 이름을 잃는다 — 칸을 먼저 나누고 칸마다 keep_checked
        m = re.match(r'\s*#+\s*(왜|그래서|누구라면|함정|한계)\s*$', l)
        if m: cur = m.group(1); secs.setdefault(cur, []); continue
        t = re.sub(r'^\s*(?:[-*•]|\d+[.)])\s*', '', l).strip()
        if cur and len(t) > 3 and not t.startswith('#'): secs[cur].append(t)
    for h in list(secs):
        k, dr = P.keep_checked(secs[h], official); drop += dr; secs[h] = ['- ' + x for x in k]
    secs.setdefault('한계', []).append(f'- 숫자가 든 줄 중 공식 원문 문서에 없는 {len(drop)}줄은 코드가 뺐다(cafe/pack.keep_checked)')
    # 대조 — 대본 값은 대본 말 줄에서 같은 숫자가 든 줄을 코드가 찾는다(없으면 '대본에 안 씀')
    say = [l for _, ls in sections(ep) for l in ls]
    num = lambda s: {x.replace(',', '') for x in re.findall(r'\d[\d,]*(?:\.\d+)?', s)}
    dz = []
    for l in rows:
        c = [x.strip() for x in l.strip().strip('|').split('|')]
        vals = num(re.sub(r'20\d\d-\d\d-\d\d', '', c[1])) if len(c) > 1 else set()
        hit = next((s for s in say if vals and vals & num(s)), None)
        c[2] = (hit[:40].replace('|', '/') if hit else '대본에 안 씀')
        dz.append('| ' + ' | '.join(c) + ' |')
    hits = research_gate.release_hits(ft + ' '.join(sum(secs.values(), [])), datetime.date.fromisoformat(fdates[-1]) if fdates else now().date(), now().date())
    changed = ('; '.join(new) + ' (원문 새 값 — 대본은 ' + (fdates[-1] if fdates else '?') + '까지 값)') if new else '없음(원문 마지막 값이 사실표와 같음)'
    if hits: changed += ' · 조사 뒤 공표: ' + ', '.join(f'{n} {d.month}/{d.day}' for n, d in hits)
    try:
        newest = next(iter(storm.RMmod.naver_search(item.get('query') or item['topic'], 5)), None)
    except Exception: newest = None
    lines = [f"# {ep} 자료조사 — {item['topic']} ({today()}, gen/lfpack research · STORM 조사 work/gen/cafe/storm.py)", '',
             '# 원문', *[f'- {s} {u} — 사실표 값 {_span(rows, s)} (조회 {today()})' for s, u in srcs.items()], '',
             '# 질문', *(qs or ['- (못 찾음)']), '']
    for h in ('왜', '그래서', '누구라면', '함정', '한계'): lines += [f'# {h}', *(secs.get(h) or ['- 없음']), '']
    lines += ['# 대조', '| 원문 | 원값 | 대본 값 | 출처 |', '|---|---|---|---|', *dz, '',
              '# 올리기 전 확인', f'{today()} 다시 열어 봄(gen/lfpack — 공식 원문은 같은 API로 다시 받아 사실표와 코드로 맞댐):',
              *[f'- {s} {u} — HTTP {_status(u)}' for s, u in srcs.items()],
              f'기준일: 사실표 값 {fdates[-1] if fdates else "?"} 종가까지(공식 원문 {", ".join(srcs) or "?"}, {today()} 조회)',
              f'바뀐 것: {changed}',
              f"새로 찾은 것: {(newest['title'][:60] + ' ' + newest['url']) if newest else '없음'}", '']
    open(os.path.join(E, 'research.md'), 'w', encoding='utf-8').write('\n'.join(lines))
    bad = research_gate.research_check(os.path.join(E, 'research.md'), strict=True) + research_gate.prepublish_check(os.path.join(E, 'research.md'), strict=True)
    return bad, {'질문': len(qs), '새 값': len(new), '뺀 줄': len(drop)}


# ───────── 3. 경쟁 장 목록(설명란 챕터 → 없으면 자막) ─────────
TS = re.compile(r'^\s*[\[(]?((?:\d{1,2}:)?\d{1,2}:\d{2})[\])]?\s*[-–—:|.]?\s*(\S.{1,80})$')


def _sec(ts):
    p = [int(x) for x in ts.split(':')]; return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]


def desc_chapters(desc):
    ch = [(_sec(m.group(1)), m.group(2).strip()) for m in (TS.match(l) for l in (desc or '').splitlines()) if m]
    return ch if len(ch) >= 3 else []


def ytinfo(ep, vid):
    """yt-dlp -j(영상 파일은 받지 않음, storyboard와 같은 방법) → {chapters:[(초, 이름)], segs:[{s,t}]|None}. 자막은 공개 자막(없으면 자동 자막) json3.
    12/3 실측: youtube_transcript_api가 이 PC IP에서 IpBlocked(5편 모두) — yt-dlp 자막 주소는 받아졌다."""
    pj = os.path.join(cache(ep, 'tx'), vid + '.ytdlp.json'); c = jl(pj)
    if c is not None: return c
    r = subprocess.run([sys.executable, '-m', 'yt_dlp', '--js-runtimes', 'node', '-j', '--skip-download', yurl(vid)], capture_output=True, text=True, encoding='utf-8', errors='ignore', timeout=180)
    try: j = json.loads(r.stdout)
    except Exception: return {'chapters': [], 'segs': None, 'err': 'yt-dlp 못 읽음'}
    ch = [(int(x.get('start_time') or 0), (x.get('title') or '').strip()) for x in j.get('chapters') or [] if (x.get('title') or '').strip()]
    segs, src = None, None
    for kind in ('subtitles', 'automatic_captions'):
        u = next((x['url'] for x in (j.get(kind) or {}).get('ko') or [] if x.get('ext') == 'json3'), None)
        if not u: continue
        try:
            d = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read())
            segs = [{'s': round(e['tStartMs'] / 1000, 1), 't': ''.join(x.get('utf8', '') for x in e['segs']).replace('\n', ' ').strip()} for e in d.get('events', []) if e.get('segs')]
            segs = [x for x in segs if x['t']]; src = kind; break
        except Exception: continue
    out = {'chapters': ch if len(ch) >= 3 else [], 'segs': segs, 'cap': src, 'at': stamp()}
    jw(pj, out); return out


def transcript(ep, vid):
    p = os.path.join(cache(ep, 'tx'), vid + '.json'); c = jl(p)
    if c is not None and c.get('segs') is not None: return c.get('segs')
    if c is not None and c.get('err') not in ('IpBlocked', 'RequestBlocked'): return None   # 자막 자체가 없음 — 막힘(IP)은 다시 시도한다
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        segs = [{'s': round(x.start, 1), 't': x.text.replace('\n', ' ')} for x in YouTubeTranscriptApi().fetch(vid, languages=['ko'])]
    except Exception as e:
        segs = (ytinfo(ep, vid) or {}).get('segs')   # 막히면 yt-dlp 자막
        if not segs: jw(p, {'err': type(e).__name__}); return None
    jw(p, {'segs': segs, 'at': stamp()}); return segs


def tx_chapters(ep, vid, segs, dur):
    """설명란 챕터가 없는 영상: 자막을 30초 덩어리로 보여 주고 LLM이 장을 나눈다(시각은 자막 시각 안에서만)."""
    cp = os.path.join(cache(ep, 'tx'), vid + '.chapters.json'); c = jl(cp)
    if c: return [tuple(x) for x in c]
    blocks, cur, t0 = [], [], 0
    for s in segs:
        if s['s'] - t0 >= 30 and cur: blocks.append(f'[{mmss(t0)}] ' + ' '.join(cur)); cur, t0 = [], s['s']
        cur.append(s['t'])
    if cur: blocks.append(f'[{mmss(t0)}] ' + ' '.join(cur))
    txt = '\n'.join(blocks)[:14000]
    j, _ = ask_json('아래는 유튜브 영상 자막을 30초 덩어리로 자른 것입니다. 내용이 바뀌는 곳에서 4~10개 장으로 나누세요. '
                    '장마다 시작 시각(덩어리 앞 [분:초] 중 하나)과 그 장이 다루는 내용을 12자 안팎 이름으로. '
                    'JSON 배열만: [{"t":"분:초","name":"..."}]\n\n' + txt, 'toc-chapters', '[')
    ch = []
    for x in j:
        try: s = _sec(str(x['t']))
        except Exception: continue
        if 0 <= s <= (dur or 10 ** 6): ch.append((s, str(x['name'])[:40]))
    ch = sorted(dict(ch).items())
    jw(cp, ch); return ch


def _dur(s):
    m = re.match(r'P(?:\d+D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', s or ''); return int(m[1] or 0) * 3600 + int(m[2] or 0) * 60 + int(m[3] or 0) if m else 0


def comp_query(ep, item):
    # 녹음 전(voice 관문이 toc_compare.md를 요구, lfvoice make)에는 meta.build가 아직 안 돌아 c39 검색어가 없다 — 큐 item의 검색어(topics가 경쟁 아웃라이어를 찾은 말)를 쓴다
    return (meta_gen(ep).get('c39') or {}).get('query') or item.get('query')


def toc_comps(ep):
    # toc가 쓴 경쟁 표본(장 목록·자막 포함) — pack의 shot이 같은 표본을 쓴다
    return jl(os.path.join(cache(ep), 'toc_comps.json')) or []


def competitors(ep, item, need=13, pool_max=30):
    """경쟁 목차 표본: gen/yt/pair.competitors(meta.build가 이미 부른 검색 캐시, 4분 이상·우리 채널 뺌·조회 순) + 큐 원본 영상.
    → [{id, title, channel, views, published, dur, chapters, ch_src, segs}] (장 목록이 있는 영상만, 조회 순)"""
    from yt import pair
    import ytupload
    q = comp_query(ep, item)
    if not q: raise RuntimeError('경쟁 검색어 없음(meta_gen c39.query도 큐 item query도 없음)')
    _, allv = pair.competitors(ep, q)
    yt = ytupload.service(); V = {}
    # pair(C-39용)는 조회 순 25개 한 번 — 12/3 G-1203 '코스피 지수'는 4분 이상이 4편뿐이라 A-05 '상위 10편'이 안 찼다.
    # 목차 표본은 같은 검색어를 관련도 순·조회 순 50개씩 더 받아 넓힌다(search.list 100단위씩, 결과는 캐시).
    sj = os.path.join(cache(ep), 'toc_search.json'); more = jl(sj)
    if not more or more.get('q') != q:
        ids_ = []
        for order in ('relevance', 'viewCount'):
            try: ids_ += [i['id']['videoId'] for i in yt.search().list(part='id', q=q, type='video', regionCode='KR', relevanceLanguage='ko', order=order, maxResults=50).execute().get('items', [])]
            except Exception as e: print(f'  목차 표본 검색 실패 {order} {type(e).__name__}', flush=True)
        more = {'q': q, 'ids': list(dict.fromkeys(ids_)), 'at': stamp()}; jw(sj, more)
    ids = list(dict.fromkeys(([item['videoId']] if item.get('videoId') else []) + [v['id'] for v in allv] + more['ids']))
    for k in range(0, len(ids), 50):
        for v in yt.videos().list(part='snippet,statistics,contentDetails', id=','.join(ids[k:k + 50])).execute().get('items', []): V[v['id']] = v
    jw(os.path.join(cache(ep), 'videos.json'), V)
    me = pair.my_channel(yt)
    ids = [i for i in ids if i in V and V[i]['snippet']['channelId'] != me and _dur(V[i]['contentDetails'].get('duration')) >= 240]
    ids = ids[:1] + sorted(ids[1:], key=lambda i: -int(V[i]['statistics'].get('viewCount', 0)))   # 큐 원본 영상 + 조회 순
    ids = ids[:pool_max]
    out, skipped = [], []
    for vid in ids:
        v = V.get(vid)
        if not v: continue
        dur = _dur(v['contentDetails'].get('duration'))
        segs = transcript(ep, vid)
        ch, src = desc_chapters(v['snippet'].get('description')), '설명란 챕터'
        if not ch: ch, src = (ytinfo(ep, vid) or {}).get('chapters') or [], '유튜브 챕터(yt-dlp)'
        if not ch and segs: ch, src = tx_chapters(ep, vid, segs, dur), '자막을 LLM이 나눔'
        row = {'id': vid, 'title': v['snippet']['title'], 'channel': v['snippet']['channelTitle'], 'views': int(v['statistics'].get('viewCount', 0)),
               'published': v['snippet']['publishedAt'][:10], 'dur': dur, 'chapters': ch, 'ch_src': src, 'segs': segs}
        (out if ch else skipped).append(row)
        if len(out) >= need: break
    return out, skipped


# ───────── 4. toc_compare.md ─────────
def toc(ep, item, m):
    import research_gate
    E = os.path.join(EPS, ep); chs = [c[1] for c in m.get('chapters') or []]
    if len(chs) < 3: raise RuntimeError('장 3개 미만(script.md 장 머리 또는 meta.json chapters)')
    comps, skipped = competitors(ep, item)
    if not comps: raise RuntimeError('장 목록을 읽은 경쟁 영상 0편')
    lst = '\n'.join(f"#{i + 1} " + ' / '.join(f'[{k}] {n}' for k, (s, n) in enumerate(c['chapters'])) for i, c in enumerate(comps))
    j, eng = ask_json('같은 주제 유튜브 영상들의 장 목록입니다(#영상 번호, [장 번호] 장 이름). 뜻이 같은 장끼리 묶어 "주제" 목록을 만들고, '
                      '영상마다 장 하나하나가 어느 주제인지 적으세요(광고·인사·구독 부탁만 있는 장은 주제 0). '
                      'JSON만: {"themes":[{"id":1,"name":"주제 이름 15자 안"}],"map":{"1":[주제 id, ...장 수만큼], "2":[...]}}\n\n' + lst, 'toc-themes')
    names = {int(t['id']): str(t['name']) for t in j.get('themes', [])}
    seen, rows, novel = set(), [], []
    for i, c in enumerate(comps):
        ids_ = [int(x) if str(x).lstrip('-').isdigit() else 0 for x in (j.get('map', {}).get(str(i + 1)) or [])]
        ids_ = (ids_ + [0] * len(c['chapters']))[:len(c['chapters'])]
        c['themes'] = ids_
        nv = {t for t in ids_ if t and t not in seen}; novel.append(len(nv)); seen |= nv
    last3 = novel[-3:]
    n = len(novel)
    if n >= 13 and not any(last3): sat = f"포화: {n - 2}·{n - 1}·{n}번째 새 장 0 — 멈춤(A-05)"
    else: sat = f"포화: 안 됨 — 표본 {n}편, 마지막 세 편 새 장 {'·'.join(map(str, last3))}(장 목록을 읽은 경쟁 영상이 더 없거나 13편에서 멈춤)"
    where = {}   # 주제 → [(영상, 시작초)]
    for c in comps:
        for (s, _), t in zip(c['chapters'], c['themes']):
            if t: where.setdefault(t, []).append((c, s))
    exp = sorted([t for t, w in where.items() if len({c['id'] for c, _ in w}) >= 2], key=lambda t: -len({c['id'] for c, _ in where[t]}))
    rq = [l for l in (research_gate._sec(rd(os.path.join(E, 'research.md')), '질문') or '').splitlines() if re.search(research_gate.URL_RE, l)]
    our = '\n'.join(f'{k}. {n} — ' + ' / '.join(ls[:2]) for k, (n, ls) in enumerate(sections(ep)))
    mp, eng2 = ask_json('\n'.join([
        '우리 영상 장(번호. 이름 — 첫 두 줄):', our, '', '경쟁 여러 편이 다룬 주제:', *[f'{t}. {names.get(t, "?")}' for t in exp], '',
        '자료조사 질문(번호. 질문):', *[f'{k}. {re.sub(research_gate.URL_RE, "", q).strip()[:90]}' for k, q in enumerate(rq)], '',
        '1) 주제마다 우리 영상의 어느 장이 다루는지(장 번호), 안 다루면 null과 뺀 이유. 2) 경쟁 주제와 이어지지 않는 우리 장이 있으면 그 장을 낳은 질문 번호(없으면 null).',
        'JSON만: {"themes":{"주제 id":{"ours":장 번호 또는 null,"why":"뺀 이유(다룰 때는 빈 글자)"}},"gaps":{"우리 장 번호":질문 번호 또는 null}}']), 'toc-map')
    tmap = {int(k): v for k, v in (mp.get('themes') or {}).items() if str(k).isdigit()}
    secs = sections(ep)
    def chname(k):
        return secs[k][0] if isinstance(k, int) and 0 <= k < len(secs) else None
    exp_lines, ours_ev = [], {}
    for t in exp:
        w = where[t]; vids = list(dict.fromkeys(c['id'] for c, _ in w))
        links = ' '.join(yurl(c['id'], s) for c, s in w[:3])
        o = (tmap.get(t) or {}); k = o.get('ours')
        k = int(k) if str(k).isdigit() else None
        if chname(k):
            exp_lines.append(f"- {names.get(t, '?')} ({len(vids)}편: {links}) → 우리 {k}장 {chname(k)}")
            ours_ev.setdefault(k, []).extend(yurl(c['id'], s) for c, s in w[:2])
        else:
            exp_lines.append(f"- {names.get(t, '?')} ({len(vids)}편: {links}) 뺌: {(o.get('why') or '이유 못 받음').strip()[:80]}")
    for k, qn in (mp.get('gaps') or {}).items():
        if str(k).isdigit() and str(qn).isdigit() and int(qn) < len(rq) and int(k) not in ours_ev:
            ours_ev.setdefault(int(k), []).append(re.findall(research_gate.URL_RE, rq[int(qn)])[0])
    # 12/3 G-1203: 한 번에 주제·빈 장을 같이 물으면 여는 장(1장)의 질문을 놓쳤다(질문 '4800선이 무너질 경우…'가 있는데 null) —
    #   근거가 빈 장만 따로 한 번 더 묻는다. 그래도 null이면 '근거 없음'으로 남겨 관문이 막는다.
    lack = [k for k in range(len(secs)) if k not in ours_ev]
    if lack and rq:
        g2, _ = ask_json('\n'.join([
            '우리 영상 장(번호. 이름 — 첫 두 줄):', *[f'{k}. {secs[k][0]} — ' + ' / '.join(secs[k][1][:2]) for k in lack], '',
            '자료조사 질문(번호. 질문):', *[f'{k}. {re.sub(research_gate.URL_RE, "", q).strip()[:90]}' for k, q in enumerate(rq)], '',
            '장마다 그 장이 답하는 질문 번호 하나(정말 이어지는 것이 없으면 null). JSON만: {"장 번호": 질문 번호 또는 null}']), 'toc-gap')
        for k, qn in (g2 or {}).items():
            if str(k).isdigit() and int(k) in lack and str(qn).isdigit() and int(qn) < len(rq):
                ours_ev.setdefault(int(k), []).append(re.findall(research_gate.URL_RE, rq[int(qn)])[0])
    # 우리 목차 — meta 챕터 이름 그대로(장 순서 = 대본 장 순서, meta.chapter_list가 voice.json 장에서 만든다)
    tbl = ['| 장 | 근거 |', '|---|---|']
    for k, name in enumerate(chs):
        sk = next((i for i, (n, _) in enumerate(secs) if n == name), k)
        ev = list(dict.fromkeys(ours_ev.get(sk, [])))[:3]
        tbl.append(f"| {name} | {' '.join(ev) if ev else '근거 없음 — 경쟁 영상에도 자료조사 질문에도 이어지지 않음'} |")
    # 끝맺음 — 자막 끝 40초(자막 있는 영상만)
    ends = [c for c in comps if c.get('segs')][:8]
    end_txt = []
    for i, c in enumerate(ends):
        t0 = max(0, c['segs'][-1]['s'] - 40); end_txt.append((c, t0, ' '.join(s['t'] for s in c['segs'] if s['s'] >= t0)[:600]))
    ej, _ = ask_json('\n'.join(['경쟁 영상들의 마지막 40초 자막입니다. 영상마다 어떻게 끝내는지 한 줄(요약·질문·구독 부탁·다음 영상·면책 등 무엇을 했는지)로.',
                                *[f'#{i + 1} {t}' for i, (_, _, t) in enumerate(end_txt)], '', '우리 영상 마지막 장:', '\n'.join(secs[-1][1]), '',
                                '그리고 우리 끝이 경쟁 끝맺음 중 무엇을 따라 했고 무엇을 뺐는지 한 줄.',
                                'JSON만: {"ends":{"1":"한 줄", ...},"ours":"한 줄"}']), 'toc-ending')
    end_lines = [f"- #{i + 1} {c['channel'][:20]} {yurl(c['id'], t0)} — {str((ej.get('ends') or {}).get(str(i + 1), '못 받음'))[:100]}" for i, (c, t0, _) in enumerate(end_txt)]
    cj, _ = ask_json('\n'.join(['경쟁 영상 장 목록:', lst[:6000], '', '우리 영상 장:', our, '',
                                '세 줄만(숫자 쓰지 말 것): 경쟁이 잘하는 것, 우리가 따라갈 것, 우리가 다르게 할 것. JSON만: {"good":"...","follow":"...","diff":"..."}']), 'toc-compare')
    out = [f'# {ep} 목차 맞대기 (gen/lfpack toc · {stamp()}) — 경쟁 표본은 gen/yt/pair 검색 캐시(검색어 {comp_query(ep, item)}) + 큐 원본 영상',
           f'장 목록: 설명란 챕터가 있으면 그것, 없으면 자막(youtube_transcript_api)을 LLM이 나눔 · 주제 묶기 LLM({eng}) · 자막·설명 원문은 gen/yt/cache/{ep}/(커밋 안 함)', '',
           '# 경쟁 목차',
           *[f"{i + 1}. {yurl(c['id'])} · {c['channel'][:20]} · 조회 {c['views']:,} · 올림 {c['published']} · 확인 {today()} · {c['ch_src']} · 새 장 {novel[i]} · "
             + ' / '.join(f"{mmss(s)} {n}" for s, n in c['chapters'][:12]) for i, c in enumerate(comps)],
           sat, '']
    if skipped: out += ['# 장 목록 못 읽은 영상(표본에서 뺌 — 설명란 챕터·한국어 자막 없음)', *[f"- {c['id']} {c['channel'][:20]}" for c in skipped], '']
    out += ['# 기대하는 장 (경쟁 2편 이상이 다룬 주제)', *(exp_lines or ['- (2편 이상이 다룬 주제 없음)']), '',
            '# 끝맺음 (경쟁 자막 마지막 40초)', *end_lines, f"우리: {str(ej.get('ours') or '못 받음')[:160]}", '',
            '# 우리 목차', *tbl, '',
            '# 경쟁 비교 3줄', f"- 경쟁이 잘하는 것: {cj.get('good', '못 받음')}", f"- 우리가 따라갈 것: {cj.get('follow', '못 받음')}", f"- 우리가 다르게 할 것: {cj.get('diff', '못 받음')}", '']
    open(os.path.join(E, 'toc_compare.md'), 'w', encoding='utf-8').write('\n'.join(out))
    jw(os.path.join(cache(ep), 'toc_comps.json'), comps)
    return research_gate.toc_check(E, chs), {'표본': len(comps), '못 읽음': len(skipped), '기대하는 장': len(exp), '끝맺음': len(end_lines)}, comps


# ───────── 5. review.md — LLM 심사 3명 ─────────
def review(ep, m):
    E = os.path.join(EPS, ep)
    prompt = '\n'.join([f'유튜브 롱폼 대본 심사입니다. 제목: {m.get("title")}', '대본(장별 말 줄):', script_brief(ep)[:9000], '',
                        '사실표(원문 값):', '\n'.join(_fact_rows(rd(os.path.join(E, 'facts.txt'))))[:3000], '',
                        '다섯 항목을 1~10점으로 매기고 항목마다 이유 한 줄: ' + ', '.join(f'{i + 1}) {x}' for i, x in enumerate(REVIEW_ITEMS)) +
                        ' (30초 약속: 첫 30초가 제목의 물음에 답을 약속·제시하는가 / 지루한 구간: 늘어지는 곳이 없는가 / 사실: 숫자·주장이 사실표와 맞는가 / '
                        '말투: 귀로 듣기 쉬운 구어인가 / 다음 행동: 보고 나서 할 일이 분명한가(투자 권유 아님)).',
                        'JSON만: {"scores":{"' + '":n,"'.join(REVIEW_ITEMS) + '":n},"why":{"항목":"한 줄"}}'])
    judges = []
    for pref in (('codex', 'claude', 'gemini'), ('claude', 'gemini', 'codex'), ('gemini', 'codex', 'claude')):
        j, eng = ask_json(prompt, 'review', prefer=pref)
        sc = [float((j.get('scores') or {}).get(x, 0) or 0) for x in REVIEW_ITEMS]
        judges.append((eng, sc, j.get('why') or {}))
    avgs = [sum(s) / len(s) for _, s, _ in judges]; avg = round(sum(avgs) / len(avgs), 2)
    ok = avg >= REVIEW_PASS and all(0 < x <= 10 for _, s, _ in judges for x in s)
    L = [f'# {ep} 대본 심사 (gen/lfpack review · {stamp()}) — LLM 심사 3명(엔진: {"·".join(e for e, _, _ in judges)}), 사람 심사관 아님',
         f"입력: ep/{ep}/script.md sha256 {hashlib.sha256(open(os.path.join(E, 'script.md'), 'rb').read()).hexdigest()[:12]} · 제목 '{m.get('title')}' · facts.txt", '',
         '| 심사 | 엔진 | ' + ' | '.join(f'{chr(9312 + i)} {x}' for i, x in enumerate(REVIEW_ITEMS)) + ' | 평균 |', '|---' * (len(REVIEW_ITEMS) + 3) + '|',
         *[f'| {k + 1} | {e} | ' + ' | '.join(f'{x:g}' for x in s) + f' | {a:.2f} |' for k, ((e, s, _), a) in enumerate(zip(judges, avgs))], '']
    for k, (e, s, w) in enumerate(judges):
        L.append(f'- 심사 {k + 1}({e}) 이유: ' + ' · '.join(f'{x} {str(w.get(x, ""))[:60]}' for x in REVIEW_ITEMS))
    L += ['', f"판정: {'통과' if ok else '미달'} — 평균 {avg}(통과선 {REVIEW_PASS}) · gen/lfpack review {stamp()}"]
    open(os.path.join(E, 'review.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    return ([] if ok else [f'review 평균 {avg} < 통과선 {REVIEW_PASS}']), {'평균': avg, '엔진': [e for e, _, _ in judges]}


# ───────── 6. understand_test.md — 40·50·60세 다시 말하기 ─────────
PERSONA = {'40세': '40세 회사원. 월급에서 조금씩 ETF를 사 본 적이 있다. 경제 용어는 뉴스에서 들은 만큼만 안다.',
           '50세': '50세 자영업자. 코스피 종목 몇 개를 오래 들고 있다. 그래프 읽기는 서툴다.',
           '60세': '60세 은퇴 준비 중. 예금이 대부분이고 주식은 거의 안 해 봤다. 영어 약어를 잘 모른다.'}


def understand(ep, m, secs=None, out_md=None):
    """secs·out_md를 주면 대본 단계(gen/fix 고치기 루프 안, script_checks)에서 같은 시험을 돈다 — 그때는 out_md에 적는다."""
    E = os.path.join(EPS, ep); thumb = m.get('thumb') or ''
    secs = secs or sections(ep)
    script = '\n'.join(f'[{k}장] ' + ' '.join(ls) for k, (n, ls) in enumerate(secs))[:9000]
    rounds = {}
    for r in (1, 2):
        def one(age):
            q = '\n'.join([f'당신은 {PERSONA[age]} 이 영상을 처음 봅니다(의도는 모름).',
                           f'제목: {m.get("title")}', f'썸네일 글자: {m.get("thumb_text_top") or ""} / {m.get("thumb_text") or ""}' + (' (그림도 붙임)' if thumb else ''), '',
                           '영상에서 들리는 말(장별):', script, '',
                           'JSON만: {"title":"제목·썸네일만 보고 이 영상이 알려 줄 것 같은 것 한 문장","chapters":{"0":"0장을 한 문장으로 다시 말하기", ...장마다},'
                           '"do":"이걸 보고 나면 뭘 하겠어요? 한 문장","confused":"헷갈린 곳(없으면 없음)","advice":"사라·팔라는 권유로 들린 곳(없으면 없음)","left":"남은 궁금증(없으면 없음)"}'])
            imgs = [thumb] if thumb and os.path.exists(thumb) else []
            return ask_json(q, f'understand-{r}-{age}', images=imgs, prefer=('codex', 'gemini') if imgs else ('codex', 'claude', 'gemini'))
        with cf.ThreadPoolExecutor(3) as ex: res = dict(zip(AGES, ex.map(one, AGES)))
        jj, je = ask_json('\n'.join([
            '처음 보는 시청자 세 명이 영상을 다시 말했습니다. 원래 뜻과 맞는지 판정하세요. 뜻이 다르면 틀림, 빠진 정도면 맞음.',
            f'제목: {m.get("title")}', '대본(장별):', script, '',
            *[f'{age}: ' + json.dumps(a, ensure_ascii=False)[:2500] for age, (a, _) in res.items()], '',
            'JSON만: {"40세":{"title":"맞음|틀림","chapters":{"0":"맞음|틀림",...},"advice":"예|아니오"},"50세":{...},"60세":{...},"why":"틀린 곳 한 줄(없으면 없음)"}']),
            f'understand-{r}-judge', prefer=('claude', 'codex', 'gemini'))
        rounds[r] = (res, jj, je)
    def wrong(jj, age, key):
        v = (jj.get(age) or {}).get(key)
        return [k for k, x in v.items() if '틀림' in str(x)] if isinstance(v, dict) else (['제목'] if '틀림' in str(v) else [])
    bad = []
    L = [f'# {ep} 이해 시험 (gen/lfpack understand · {stamp()}) — 40세·50세·60세 LLM 심사관, 차수마다 새로 부름(의도 안 알려 줌), 판정도 LLM — 사람 아님', '',
         '## 제목·썸네일', f"- 본 것: 제목 '{m.get('title')}' · 썸네일 {os.path.basename(thumb) or '없음'} ({m.get('thumb_text_top') or ''} / {m.get('thumb_text') or ''})",
         '| 차 | ' + ' | '.join(AGES) + ' |', '|---|---|---|---|']
    for r, (res, jj, _) in rounds.items():
        L.append(f'| {r}차 | ' + ' | '.join(f"{'틀림' if wrong(jj, a, 'title') else '맞음'} — {str(res[a][0].get('title', ''))[:70]}" for a in AGES) + ' |')
        bad += [f'{r}차 {a} 제목' for a in AGES if wrong(jj, a, 'title')]
    L += ['', '## 대본(장별 다시 말하기)', '| 차 | ' + ' | '.join(AGES) + ' |', '|---|---|---|---|']
    for r, (res, jj, _) in rounds.items():
        L.append(f'| {r}차 | ' + ' | '.join(f"장 {len(secs) - len(wrong(jj, a, 'chapters'))}/{len(secs)} 맞음" + (f" (틀림 {','.join(wrong(jj, a, 'chapters'))}장)" if wrong(jj, a, 'chapters') else '') for a in AGES) + ' |')
        bad += [f'{r}차 {a} {k}장' for a in AGES for k in wrong(jj, a, 'chapters')]
    L += ['', '## 이걸 보고 나면 뭘 하겠어요?']
    for r, (res, jj, _) in rounds.items():
        L += [f"- {r}차 {a}: {str(res[a][0].get('do', ''))[:90]}" for a in AGES]
    L += ['', '## 권유로 들렸나·헷갈린 곳']
    adv = 0
    for r, (res, jj, je) in rounds.items():
        for a in AGES:
            ad = '예' in str((jj.get(a) or {}).get('advice', ''))
            adv += ad
            L.append(f"- {r}차 {a}: 권유 {'예' if ad else '아니오'} · 헷갈림 {str(res[a][0].get('confused', ''))[:70]}")
        L.append(f"- {r}차 판정 엔진 {je}: {str(jj.get('why', ''))[:120]}")
    if adv: bad.append(f'권유로 들림 {adv}/6')
    left = '; '.join(dict.fromkeys(str(res[a][0].get('left', '')).strip()[:60] for res, _, _ in rounds.values() for a in AGES if str(res[a][0].get('left', '')).strip() not in ('', '없음')))
    L += ['', f'남은 궁금증: {left or "없음"}', '',
          f"판정: {'통과 — 1·2차 6명 제목·장 뜻 맞음, 권유로 들림 0' if not bad else '미달 — ' + ' · '.join(bad[:6])} · gen/lfpack understand"]
    open(out_md or os.path.join(E, 'understand_test.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    # 고치기 루프에 넘길 원문: 권유로 들린 곳·헷갈린 곳·틀린 장(심사관 말 그대로)
    notes = [f"{r}차 {a} 권유로 들린 곳: {str(res[a][0].get('advice', ''))[:120]}" for r, (res, jj, _) in rounds.items() for a in AGES
             if '예' in str((jj.get(a) or {}).get('advice', ''))]
    notes += [f"{r}차 판정: {str(jj.get('why', ''))[:160]}" for r, (res, jj, _) in rounds.items() if str(jj.get('why', '')).strip() not in ('', '없음')]
    return bad, {'걸린 곳': len(bad), 'notes': notes}


# ───────── 7. §5.2 5문항 ─────────
def answers(ep, m, brief=None, write=True):
    """brief(대본 글)·write=False면 대본 단계 시험 — meta.json을 건드리지 않고 걸린 문항과 근거만 돌려준다."""
    E = os.path.join(EPS, ep)
    qs = re.findall(r'^\d\.\s+\*\*(.+?)\*\*\s*:\s*(.+)$', rd(POLICY), re.M)[:5]
    if len(qs) != 5: raise RuntimeError('yt-policy-algorithm.md §5.2 5문항을 못 읽음')
    recent = [u for u in _uploads() if not u.get('replaced')][-5:]
    j, eng = ask_json('\n'.join([
        '유튜브 정책 판단 5문항에 이 영상으로 답하세요. 답은 "예 — 근거" 또는 "아니오 — 근거"(근거는 대본·제목·설명에 있는 것만, 한두 문장).',
        *[f'q{i + 1} {n}: {t}' for i, (n, t) in enumerate(qs)], '',
        f'제목: {m.get("title")}', f'썸네일 글자: {m.get("thumb_text_top") or ""} / {m.get("thumb_text") or ""}',
        '설명 앞부분: ' + (m.get('desc') or '')[:600], '대본(장별):', (brief or script_brief(ep))[:8000], '',
        '채널 최근 5편 제목(2번 문항용): ' + ' | '.join(f"{u.get('ep')} {u.get('title')}" for u in recent), '',
        'JSON만: {"q1":"예|아니오 — 근거","q2":"...","q3":"...","q4":"...","q5":"..."}']), 'answers', prefer=('claude', 'codex', 'gemini'))
    ans = {k: str(j.get(f'q{i + 1}', '')).strip() for i, k in enumerate(ANS_KEYS)}
    wrong = [k for k, w in zip(ANS_KEYS, ANS_WANT) if not ans[k].startswith(w)]
    if not write: return [f'5문항 통과 쪽 아님: {k} {ans[k][:160]}' for k in wrong], {'엔진': eng}
    mp = os.path.join(E, 'meta.json'); M = jl(mp, {})
    if wrong:
        M.pop('answers', None); M['answers_rejected'] = dict(ans, by=f'gen/lfpack answers({eng})', at=stamp(), why='통과 쪽 답이 아님: ' + '·'.join(wrong))
    else:
        M['answers'] = ans; M['answers_by'] = f'gen/lfpack answers({eng}) {stamp()} — §5.2 문항을 LLM이 답하고 예/아니오를 코드가 대조'
        M.pop('answers_rejected', None)
    jw(mp, M)
    return [f'5문항 통과 쪽 아님: {k} {ans[k][:60]}' for k in wrong], {'엔진': eng}


def first60(ep, item, ours):
    """bench '첫 60초' 칸과 같은 대조(잘된 예 = 큐 원본 영상 첫 60초 자막) — 반환 (같은가, 경쟁 한 줄, 우리 한 줄). 자막을 못 받으면 None."""
    segs = transcript(ep, item.get('videoId')) if item.get('videoId') else None
    theirs = ' '.join(x['t'] for x in (segs or []) if x['s'] < 60)
    if not theirs: return None
    fj, _ = ask_json('\n'.join(['잘된 경쟁 영상의 첫 60초 자막과 우리 영상 첫 60초 말입니다.', '경쟁: ' + theirs[:1500], '우리: ' + ' '.join(ours)[:1500], '',
                                '경쟁 첫 60초가 시청자를 붙잡는 방법(물음·답 약속·숫자 등)을 우리도 하는지. JSON만: {"theirs":"한 줄","ours":"한 줄","same":true|false}']), 'bench-first60')
    return fj.get('same') is True, str(fj.get('theirs', '')), str(fj.get('ours', ''))


def script_checks(ep, d, title, item, cps):
    """지휘자 12/3 5번: pack의 understand·§5.2 5문항·bench 첫 60초를 대본 단계(gen/fix 고치기 루프)에서 먼저 돌려, 걸린 말을 고치기 프롬프트에 넘긴다.
    pack 단계는 렌더본·제목·썸네일로 같은 시험을 다시 하고 관문 파일(understand_test.md·meta answers·bench_check.md)을 적는다.
    반환 [(검사 이름, 실패 메시지)] — gen/fix.checks와 같은 꼴."""
    import lfvoice
    secs = [(s['title'], s['lines']) for s in lfvoice.sections(d)]
    m = {'title': title}; out = []
    bad, info = understand(ep, m, secs, os.path.join(d, 'raw', 'understand_script.md'))
    if bad: out.append(('이해 시험 40·50·60세 (gen/lfpack understand · ytlong gate understand_test.md)',
                        '처음 보는 시청자 심사에서 걸림: ' + ' · '.join(bad[:6]) + '\n' + '\n'.join('  ' + x for x in info.get('notes', [])[:8]) +
                        '\n  권유로 들린 문장은 사라·팔라·버텨라·검토하라 같은 행동 지시 없이, 확인할 숫자와 조건만 말하도록 고쳐 쓴다.'))
    brief = '\n'.join(f'[{i}장 {n}]\n' + '\n'.join(ls) for i, (n, ls) in enumerate(secs))
    bad, _ = answers(ep, m, brief, write=False)
    if bad: out.append(('§5.2 판단 5문항 (gen/lfpack answers · yt-policy-algorithm.md · ytlong gate)', '\n'.join('  ' + b for b in bad) +
                        '\n  q1(바꿔끼우기)이 예이면: 제목·숫자만 바꿔 다른 편이 되지 않게, 이 주제에만 있는 사실표 값의 비교·계산과 그 의미를 장마다 넣는다.'))
    acc, first = 0.0, []
    for _, ls in secs:
        for l in ls:
            if acc < 60: first.append(l)
            acc += len(re.sub(r'\s', '', l)) / cps
    f = first60(ep, item, first)
    if f and not f[0]: out.append(('잘된 예 첫 60초 (gen/lfpack bench · ytlong gate bench_check.md)', f'경쟁 첫 60초: {f[1][:160]}\n  우리 첫 60초: {f[2][:160]}\n  경쟁이 시청자를 붙잡는 방법을 우리 첫 60초에도 넣는다.'))
    return out


# ───────── 8. bench_check.md ─────────
def bench(ep, m, item, out_dir):
    import lfrender, research_gate
    from craft import scriptcheck
    E = os.path.join(EPS, ep); g = meta_gen(ep); ck = g.get('checks') or {}
    t = m.get('title') or ''; tn = len(re.findall(r'\d[\d,.]*', t))
    src = f"큐 원본 {item.get('videoId')}({item.get('channel')}, 조회 {item.get('views')}·구독 대비 {item.get('x')}배) '{item.get('clicked_title')}'"
    R = {}
    R['제목'] = [('C-28 숫자 0~3개(registry)', f'{tn}개', tn <= 3),
                ('meta.title_problems(registry C-30·C-32·C-36 등)', '; '.join(ck.get('title') or []) or '걸린 것 0', not ck.get('title')),
                ('C-38 첫 마디', str(ck.get('C-38_first_chunk')), str(ck.get('C-38_first_chunk', '')).startswith('ok')),
                ('aitell(제목·설명 첫 두 줄)', str(ck.get('aitell_llm_prose')), 'AI 티' in str(ck.get('aitell_llm_prose')) and '넘' not in str(ck.get('aitell_llm_prose')))]
    th = m.get('thumb') or ''
    R['썸네일'] = [('C-39 경쟁 상위 옆 자리 바꿔 2번 다 이김(gen/yt/pair)', f"이긴 후보 {ck.get('C-39_winners')}개", bool(ck.get('C-39_ok'))),
                  ('그림 글자 기록(<thumb>.lines.json, ytlong gate)', os.path.basename(th) + '.lines.json', bool(th) and os.path.isfile(th + '.lines.json'))]
    md = os.path.join(E, 'script.md'); det = scriptcheck.check(md, None, llm=False)
    gj = jl(os.path.join(out_dir, 'gate.json'), {}) or {}
    v = jl(os.path.join(E, 'voice.json'), {}) or {}; fps = v.get('fps', 30); acc = 0; first = []
    for s in v.get('sections', []):
        for l in s['lines']:
            if acc / fps < 60: first.append(l.get('text', ''))
            acc += l.get('frames', 0)
    segs = transcript(ep, item.get('videoId')) if item.get('videoId') else None
    theirs = ' '.join(x['t'] for x in (segs or []) if x['s'] < 60)
    fj = {}
    if theirs:
        fj, _ = ask_json('\n'.join(['잘된 경쟁 영상의 첫 60초 자막과 우리 영상 첫 60초 말입니다.', '경쟁: ' + theirs[:1500], '우리: ' + ' '.join(first)[:1500], '',
                                    '경쟁 첫 60초가 시청자를 붙잡는 방법(물음·답 약속·숫자 등)을 우리도 하는지. JSON만: {"theirs":"한 줄","ours":"한 줄","same":true|false}']), 'bench-first60')
    R['첫 60초'] = [('scriptcheck 결정적 관문(인사·답 시각 등, gen/craft/scriptcheck)', '; '.join(n for n, _ in det)[:120] or '걸린 것 0', not det),
                   ('gen/fix 대본 관문(scriptcheck LLM 2번 포함)', f"gate.json ok={gj.get('ok')} v{gj.get('version')}", bool(gj.get('ok'))),
                   (f'잘된 예 {src} 첫 60초', (f"경쟁: {str(fj.get('theirs', ''))[:60]} / 우리: {str(fj.get('ours', ''))[:60]}" if theirs else '경쟁 자막 못 받음'),
                    bool(theirs) and fj.get('same') is True)]
    ok_s, why_s = lfrender.edit_check(E)
    cap = (g.get('captions') or {}).get('file')
    R['자막'] = [('화면 글자 서명(gen/screen 검사 뒤 lfrender stamp)', why_s[:80], ok_s),
                ('업로드 자막 파일(gen/yt/meta captions)', str(cap), bool(cap) and os.path.exists(os.path.join(YT, 'out', ep, cap)))]
    def verdict(f, key):
        vs = re.findall(r'^\s*\**' + key + r'\**\s*[:：](.*)$', rd(os.path.join(E, f)), re.M)
        return (vs[-1].strip() if vs else '없음'), bool(vs) and '통과' in vs[-1] and not re.search(r'미달|보류|미통과|틀림', vs[-1])
    rv, ok_r = verdict('review.md', '판정'); ut, ok_u = verdict('understand_test.md', '판정')
    R['대본'] = [('review.md 심사 3명', rv[:80], ok_r), ('understand_test.md 40·50·60세', ut[:80], ok_u)]
    miss = [(k, a) for k, rows in R.items() for a, _, ok in rows if not ok]
    L = [f'# {ep} 잘된 영상 대조 (bench_check) — gen/lfpack bench {stamp()}', f'잘된 예: {src} · 근거: meta_gen.json checks · scriptcheck · gate.json · lfrender.edit_check · review.md · understand_test.md', '']
    for k, rows in R.items():
        L += [f'## {k}', '| 잘된 예 · 근거 | 우리 편 | 맞춤/안 맞춤 |', '|---|---|---|', *[f"| {a} | {str(b).replace('|', '/')} | {'맞춤' if ok else '안 맞춤'} |" for a, b, ok in rows], '']
    L.append(f"대조: {'통과 — 다섯 항목 모두 맞춤' if not miss else '미달 — 안 맞춤 ' + ' · '.join(f'{k} {a[:20]}' for k, a in miss[:6])} · gen/lfpack bench")
    open(os.path.join(E, 'bench_check.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    return [f'bench 안 맞춤: {k} — {a}' for k, a in miss], {'안 맞춤': len(miss)}


# ───────── 9. shot_plan.md — 경쟁 장면(공개 스토리보드) ↔ 우리 렌더본 ─────────
def storyboard(ep, vid):
    """yt-dlp -j로 공개 스토리보드(sb0) 칸 주소만 읽어 그림을 받는다 — 영상 파일은 받지 않는다(NDX-1 sb_fetch.py와 같은 방법)."""
    d = cache(ep, 'sb'); mj = os.path.join(d, vid + '.json'); M = jl(mj)
    if M: return M
    r = subprocess.run([sys.executable, '-m', 'yt_dlp', '--js-runtimes', 'node', '-j', yurl(vid)], capture_output=True, text=True, encoding='utf-8', errors='ignore', timeout=180)
    try: j = json.loads(r.stdout)
    except Exception: return None
    sb = [f for f in j.get('formats', []) if f.get('format_id') == 'sb0']
    if not sb: return None
    f = sb[0]; t = 0.0; frags = []
    for i, fr in enumerate(f.get('fragments', [])):
        p = os.path.join(d, f'{vid}_{i:02d}.jpg')
        if not os.path.exists(p):
            try: open(p, 'wb').write(urllib.request.urlopen(urllib.request.Request(fr['url'], headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read())
            except Exception: continue
        frags.append({'i': i, 'start': t, 'dur': fr.get('duration') or 0, 'path': p}); t += fr.get('duration') or 0
    M = {'vid': vid, 'w': f.get('width'), 'h': f.get('height'), 'rows': f.get('rows'), 'cols': f.get('columns'), 'frags': frags}
    jw(mj, M); return M


def sb_frame(M, t, out):
    from PIL import Image
    fr = next((x for x in M['frags'] if x['start'] <= t < x['start'] + x['dur']), None)
    if not fr: return False
    n = (M['rows'] or 1) * (M['cols'] or 1); k = min(n - 1, int((t - fr['start']) / max(fr['dur'], 1e-6) * n))
    im = Image.open(fr['path']); w, h = M['w'] or im.width // (M['cols'] or 1), M['h'] or im.height // (M['rows'] or 1)
    x, y = (k % M['cols']) * w, (k // M['cols']) * h
    im.crop((x, y, x + w, y + h)).convert('RGB').save(out); return True


def shot_refs(ep, comps):
    """경쟁 장면 조사 — CUTOVER B9: 화면 단계 앞에서 한다(옛 PD 순서: 경쟁 장면 보고 → 구상 → 만듦). 결과는 ep/<편>/shot_ref.json에 두고 다시 부르면 읽기만.
    장 목록이 있는 경쟁 영상 중 공개 스토리보드를 받은 5편, 영상마다 장 시작 +8초 3장면 → LLM(그림 입력)이 무엇을 어떻게·종류 한 줄."""
    E = os.path.join(EPS, ep); rp = os.path.join(E, 'shot_ref.json'); R = jl(rp, {}) or {}
    if R.get('rows'): return R['rows']
    picked = []
    for c in comps:
        if len(picked) >= 5: break
        M = storyboard(ep, c['id'])
        if not M or not M['frags']: continue
        fr = []
        for s, n in c['chapters'][1:4] or c['chapters'][:3]:
            p = os.path.join(cache(ep, 'sb'), f"{c['id']}_t{int(s) + 8}.png")
            if sb_frame(M, s + 8, p): fr.append((s + 8, n, p))
        if fr: picked.append((c, fr))
    rows = []
    for c, fr in picked:
        j, eng = ask_json('\n'.join([f'유튜브 영상 "{c["title"][:60]}"의 장면 {len(fr)}장(붙인 그림 차례대로)입니다.',
                                     '그림마다 무엇을 어떻게 보여 줬는지 한 줄, 종류(실사 영상·AI 인물·AI 상황 장면·움직이는 그래픽·지도·자료 화면·사진·사람 진행자 중 하나).',
                                     'JSON만: [{"what":"...","kind":"..."}]']), 'shot-ref', '[', images=[p for _, _, p in fr], prefer=('codex', 'gemini'))
        for (t, n, p), x in zip(fr, j):
            rows.append({'id': c['id'], 'title': c['title'], 'channel': c['channel'], 't': t, 'ch': n, 'png': p,
                         'what': str(x.get('what', ''))[:80], 'kind': str(x.get('kind', ''))[:12], 'eng': eng})
    R['rows'] = rows; R['at'] = stamp(); jw(rp, R)
    return rows


def shot_pick(ep, scenes, rows, sig=''):
    """우리 장면마다 따라 할 경쟁 장면 #와 구상 한 줄 — 화면 단계가 이 구상을 장면 생성 프롬프트에 넣는다(B9). scenes=[(n, 장 제목, 첫 말)].
    대본이 바뀌면(sig) 다시 고른다. 반환 {n: {'ref': 경쟁 장면 번호(1부터), 'idea': 구상}}"""
    E = os.path.join(EPS, ep); rp = os.path.join(E, 'shot_ref.json'); R = jl(rp, {}) or {}
    if R.get('pick') and R.get('pick_sig') == sig: return {int(k): v for k, v in R['pick'].items()}
    j, eng = ask_json('\n'.join(['잘된 경쟁 영상의 장면 목록과 우리 영상의 장 목록입니다. 우리 장마다 따라 할 경쟁 장면 하나를 고르고(같은 내용을 보여 준 장면 — 숫자 흐름·비교·사례·질문 등),',
                                 '그 장면처럼 우리 화면을 어떻게 만들지 구상 한 줄(무엇을 어떤 모양으로, 경쟁 장면보다 같거나 낫게)을 쓰세요.',
                                 '경쟁 장면:', *[f"#{i + 1} [{r['kind']}] {r['what']} — {r['title'][:30]}" for i, r in enumerate(rows)], '',
                                 '우리 장:', *[f'{n}. {t} — {l[:80]}' for n, t, l in scenes], '',
                                 'JSON만: {"1": {"ref": 경쟁 장면 번호, "idea": "구상 한 줄"}, ...우리 장마다}']), 'shot-pick')
    pick = {}
    for n, _, _ in scenes:
        x = j.get(str(n)) or {}
        try: k = int(str(x.get('ref')).lstrip('#'))
        except Exception: continue
        if 1 <= k <= len(rows): pick[n] = {'ref': k, 'idea': str(x.get('idea', ''))[:200], 'eng': eng}
    R['pick'] = pick; R['pick_sig'] = sig; R['pick_at'] = stamp(); jw(rp, R)
    return pick


def shot_ref_text(r, k, idea):
    """화면 생성 프롬프트에 붙일 글(gen/screen process_scene)."""
    return (f'Competitor scene to follow (#{k}, from a successful video on the same topic "{r["title"][:50]}", {r["channel"][:20]}): '
            f'[{r["kind"]}] {r["what"]}\nOur plan for this screen (make it equal or better than the competitor scene): {idea}')


def shot(ep, m, comps, out_dir):
    import research_gate
    from PIL import Image
    E = os.path.join(EPS, ep); sd = os.path.join(E, 'shotcmp'); os.makedirs(sd, exist_ok=True)
    mp4 = m.get('video') or ''
    if not os.path.isfile(mp4): raise RuntimeError('렌더본 없음 — render 단계 먼저')
    rows = shot_refs(ep, comps)
    pick = {int(k): v for k, v in ((jl(os.path.join(E, 'shot_ref.json'), {}) or {}).get('pick') or {}).items()}
    # 우리 장면: 챕터마다 시작 +5초 렌더본 한 장 → 같은 주제(목차 맞대기에서 이어진 경쟁 장) 경쟁 장면과 나란히
    secs = sections(ep); sb = jl(os.path.join(out_dir, 'storyboard.json'), {}) or {}
    plan_rows = []
    for k, (s, name) in enumerate(m.get('chapters') or []):
        ours = os.path.join(sd, f'ours_{k}.png')
        subprocess.run([FFMPEG, '-y', '-loglevel', 'error', '-ss', str(s + 5), '-i', mp4, '-frames:v', '1', ours], capture_output=True)
        if not os.path.exists(ours) or not rows: plan_rows.append((k, name, None, None, '비교 못 함')); continue
        pk = pick.get(k + 1)   # 우리 장 k(0부터) = 화면 장면 n=k+1
        ri = pk['ref'] - 1 if pk else k % len(rows); p = rows[ri]['png']
        cmpf = os.path.join(sd, f'cmp_{k}.jpg')
        a, b = Image.open(ours).convert('RGB'), Image.open(p).convert('RGB'); h = 360
        a = a.resize((int(a.width * h / a.height), h)); b = b.resize((int(b.width * h / b.height), h))
        cv = Image.new('RGB', (a.width + b.width + 20, h), 'white'); cv.paste(a, (0, 0)); cv.paste(b, (a.width + 20, 0)); cv.save(cmpf)
        jj, je = ask_json('왼쪽은 우리 영상 장면, 오른쪽은 같은 주제 경쟁 영상 장면입니다. 정보 영상 시청자가 보기에 왼쪽이 오른쪽과 비교해 '
                          '"나음", "같음", "못함" 중 하나와 이유 한 줄. JSON만: {"v":"나음|같음|못함","why":"..."}', 'shot-judge', images=[cmpf], prefer=('codex', 'gemini'))
        plan_rows.append((k, name, ri if pk else None, f'shotcmp/cmp_{k}.jpg', f"{jj.get('v', '못함')} — {str(jj.get('why', ''))[:60]} (경쟁 장면 #{ri + 1}과 나란히, {je} 판정)"))
    sbs = {s_.get('n'): s_ for s_ in sb.get('scenes', [])}
    L = [f'# {ep} 장면 대조 (gen/lfpack shot · {stamp()}) — 경쟁 장면은 공개 스토리보드(sb0, 영상 파일 아님)에서 장 시작 +8초 한 칸, 설명·판정은 LLM(그림 입력)',
         '- 경쟁 장면 조사(shot_refs)와 장마다 따라 할 장면·구상(shot_pick)은 화면 단계(gen/run s_screen) 앞에서 했고, 그 구상이 장면 생성 프롬프트에 들어갔다(CUTOVER B9). 구상 없이 만든 장은 "따라 한 경쟁 장면" 칸을 비운다(관문이 막는다).', '',
         '# 경쟁 장면', '| # | 영상 주소(&t=초) | 채널 | 무엇을 어떻게 보여 줬나 | 종류 | 확인일 |', '|---|---|---|---|---|---|',
         *[f"| {i + 1} | {yurl(r['id'], r['t'])} | {r['channel'][:16]} | {r['what'].replace('|', '/')} | {r['kind']} | {today()} |" for i, r in enumerate(rows)], '',
         '# 장면 계획', '| 장 | 대본 줄(요지) | 구상 | 따라 한 경쟁 장면 # | 도구 | 파일 | 비교 그림 | 품질 판정 |', '|---|---|---|---|---|---|---|---|']
    for k, name, ri, cmpf, v in plan_rows:
        first = (secs[k][1][0] if k < len(secs) and secs[k][1] else '')[:40].replace('|', '/')
        pk = pick.get(k + 1)
        vis = (pk['idea'] if pk else ' / '.join(x.get('visual', '')[:40] for x in (sbs.get(k + 1) or {}).get('scene_list', [])[:2]) or 'TEA 스토리보드 없음').replace('|', '/')
        L.append(f"| {name} | {first} | {vis} | {('#' + str(ri + 1)) if ri is not None else '없음 — 만들 때 경쟁 장면을 보지 않음'} | Remotion · gen/screen(TEA) | {mp4} | {cmpf or '없음'} | {v} |")
    open(os.path.join(E, 'shot_plan.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    return research_gate.shot_check(E, [c[1] for c in m.get('chapters') or []]), {'경쟁 장면': len(rows), '영상': len(picked)}
