# 사람/AI 눈가림 시험(블라인드 테스트) — 2026-12-18 사장님 "사람처럼 쓰는 건 도대체 어떻게 하면 할 수 있는 거야?"
# 우리 대본 문단 4개 + 같은 주제 경쟁 영상 자막 문단 4개를 섞어, 서로 모르는 새 심사관(40·50·60대, Agent 하나씩)에게
# 문단마다 "사람이 쓴 것 / AI가 쓴 것"을 고르게 한다. 통과 = 우리 문단이 AI로 찍힌 비율 ≤ 경쟁 문단이 AI로 찍힌 비율(우연 수준).
# 잰 적 없음·빈 답·대본이 바뀐 뒤의 옛 결과는 통과가 아니다(ytlong gate가 check()로 막는다).
#   py -3.12 work/blindtest.py prep <ep폴더> [--seed N]        # 문단 8개를 섞어 ep/check/blind_set.json(정답 포함)·blind_prompt.txt(심사관에게 줄 글) 생성
#   py -3.12 work/blindtest.py score <ep폴더> <답.json>         # 답 = [{"judge": "40대", "answers": {"1": "사람", "2": "AI", ...}}, ...] → blind_test.json 기록
#   py -3.12 work/blindtest.py check <ep폴더>                   # 관문만(종료코드 0 통과)
# 경쟁 문단 출처: ep/<편>/raw/tx_*.txt(같은 주제 경쟁 자막, 시각 지움) — 없으면 research/longform/loop/subs/*.ko.json3.
# 판 2(12/18 지휘 결정): 1판은 경쟁=받아쓰기(군말·오타·문장부호 없음) vs 우리=깨끗한 대본이라 '형식'으로 갈렸다
#   (2회 모두 우리 AI 12/12·경쟁 3/12, 심사관 6명 전원 이유로 '군말·더듬음·받아쓰기 오류 없음'을 듦).
#   → 양쪽을 같은 꼴로: 경쟁 문단은 군말(어·음·그…)·더듬은 말·겹친 낱말만 지우고, 뻔한 받아쓰기 오타만 고치고, 문장부호만 붙인다(제미나이).
#     그 결과를 기계로 맞춘다: 원문 낱말 순서의 부분열이어야 하고(지운 것은 군말·겹침·더듬음만), 바뀐 낱말은 띄어쓰기 또는 철자 비슷(오타 고침)만.
#     어긋나면 그 문단은 버리고 다른 자리에서 다시. 바뀐 것은 모두 check/blind_norm.json에 남긴다.
#   우리 문단은 서로 다른 장 4개에서 하나씩(4문단 말투가 같다는 신호는 진짜 AI 티라 시험에서 숨기지 않고 대본에서 고친다).
#   TTS(기계 음성) 채널 문단은 다른 갈래라 경쟁 후보에서 뺀다 — data/blind_tts.json(영상 id·근거).
#   양쪽 다 문장 경계에서 시작·끝(문장부호가 생겼으니).
import sys, os, re, json, glob, random, hashlib, datetime, difflib
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
SUBS = os.path.join(HERE, 'research', 'longform', 'loop', 'subs')
TTS = os.path.join(HERE, 'data', 'blind_tts.json')
N_EACH = 4
MIN_JUDGES = 3
PARA_CHARS = (170, 260)
FORM = 2
FILLERS = {'어', '음', '그', '아', '저', '에', '으', '뭐', '자', '이제', '막', '어어', '음음', '그그'}
NORM_SYS = ('너는 받아쓰기 정리기다. 아래 유튜브 자동 자막 조각에서 딱 네 가지만 해라: '
            '(1) 군말(어, 음, 그, 아, 저, 뭐, 자, 이제, 막 같은 말버릇)을 지운다 (2) 더듬은 말·바로 겹친 낱말을 하나만 남긴다 '
            '(3) 뻔한 음성 인식 오타만 고친다(예: 야탐역→야탑역, 약세권→역세권, 제한서→제안서) (4) 문장부호(. , ?)를 붙이고 띄어쓰기를 바로잡는다. '
            '그 밖의 낱말은 하나도 바꾸거나 더하거나 순서를 바꾸지 마라. 말투(~거든요, ~죠)도 그대로. 정리한 글만 내라.')


def spoken_lines(ep):
    md = os.path.join(ep, 'script.md')
    t = open(md, encoding='utf-8').read().split('\n---', 1)[0]
    return [re.sub(r'\s*\(화면.*$', '', l.strip()[2:]).strip() for l in t.splitlines() if l.lstrip().startswith('- ')]


def chapters(ep):
    """[(장 제목, [말 줄...])] — script.md '## [..]' 머리 기준."""
    t = open(os.path.join(ep, 'script.md'), encoding='utf-8').read().split('\n---', 1)[0]
    out = []
    for l in t.splitlines():
        if l.startswith('## '): out.append((l[3:].strip(), []))
        elif l.lstrip().startswith('- ') and out:
            out[-1][1].append(re.sub(r'\s*\(화면.*$', '', l.strip()[2:]).strip())
    return out


def script_sha(ep):
    return hashlib.sha256('\n'.join(spoken_lines(ep)).encode('utf-8')).hexdigest()


def clean(s):
    s = re.sub(r'\d+:\d\d(?::\d\d)?\s', ' ', s)          # 자막 시각
    s = re.sub(r'>>|\[[^\]]*\]|\([^)]*\)', ' ', s)          # 화자 표시·[음악]·괄호 출처
    s = re.sub(r'[.,?!·…"“”\'‘’~]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def toks(s):
    return re.sub(r'[.,?!·…"“”\'‘’~:;]', ' ', s).split()


def sents(s):
    return [x.strip() for x in re.split(r'(?<=[.?!])\s+', s.strip()) if x.strip()]


def run(ss, rng, first=0):
    """문장 목록에서 first 이후 이어진 문장을 PARA_CHARS 길이로(문장 경계 시작·끝). 후보 중 하나."""
    if ss and not re.search(r'[.?!]["\'’”]?$', ss[-1]): ss = ss[:-1]     # 잘린 끝 문장(문장부호 없음)은 버림
    cands = []
    for i in range(first, len(ss)):
        buf = ''
        for j in range(i, len(ss)):
            buf = (buf + ' ' + ss[j]).strip()
            if len(buf) >= PARA_CHARS[0]: break
        if PARA_CHARS[0] <= len(buf) <= PARA_CHARS[1]: cands.append(buf)
    return rng.choice(cands) if cands else None


def ours(ep, rng):
    chs = [(h, ls) for h, ls in chapters(ep) if not re.match(r'\[?(0|8)\.', h)]   # 여는 장·끝 장(고정 줄)은 빼고
    rng.shuffle(chs)
    out = []
    for h, ls in chs:
        p = run(sents(" ".join(ls)), rng)                  # 쉼표로 끝난 줄은 다음 줄과 한 문장
        if p: out.append((h, p))
        if len(out) == N_EACH: break
    return out


def small_fix(ja, jb, n):
    """띄어쓰기 뺀 글자 비교: 낱말마다 글자 1~2개 고친 정도(받아쓰기 오타)인가."""
    sm = difflib.SequenceMatcher(None, ja, jb, autojunk=False)
    ch = sum(max(i2 - i1, j2 - j1) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != 'equal')
    return sm.ratio() >= 0.6 and ch <= max(2, n) and abs(len(ja) - len(jb)) <= max(2, n // 2)


def check_norm(orig, new):
    """정리 글이 원문의 허용 변형인지 기계로. (통과여부, 바뀐 것 목록)"""
    a, b = toks(orig), toks(new)
    diffs, ok = [], True
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == 'equal': continue
        A, B = a[i1:i2], b[j1:j2]
        if op == 'delete':
            for k, w in enumerate(A):
                nxt = a[i2] if i2 < len(a) else ''
                prv = a[i1 + k - 1] if i1 + k > 0 else ''
                why = ('군말' if w in FILLERS else '겹침' if w in (prv, nxt) else
                       '더듬음' if nxt.startswith(w) and len(w) < len(nxt) else None)
                diffs.append({'op': '지움', 'from': w, 'why': why or '허용 안 됨'}); ok &= why is not None
            continue
        if op == 'insert':
            diffs.append({'op': '더함', 'to': ' '.join(B), 'why': '허용 안 됨'}); ok = False; continue
        A2 = [w for w in A if w not in FILLERS]
        ja, jb = ''.join(A2), ''.join(B)
        if ja == jb: why = '띄어쓰기' + ('·군말' if A2 != A else '')
        elif small_fix(ja, jb, len(A2)):
            why = '오타 고침' + ('·군말' if A2 != A else '')
        else: why = None
        diffs.append({'op': '바꿈', 'from': ' '.join(A), 'to': ' '.join(B), 'why': why or '허용 안 됨'}); ok &= why is not None
    return ok, diffs


_CACHE = {}


def normalize(raw, log, src):
    if raw in _CACHE:                                   # 같은 조각은 지난 정리 결과를 다시 씀(제미나이 호출 아낌, 판정은 다시)
        c = _CACHE[raw]; ok, diffs = check_norm(raw, c['clean'])
        log.append({'src': src, 'model': c['model'] + '(재사용)', 'raw': raw, 'clean': c['clean'], 'ok': ok, 'diffs': diffs})
        return c['clean'] if ok else None
    os.environ.setdefault('CROSSCHECK_BUDGET', '3600')   # crosscheck 기본 300초 예산은 정리 8~12회에 모자람(12/18 실측: 300초에 끊김)
    import crosscheck
    kv = crosscheck.load_key('gemini_key.txt')
    model, t = crosscheck.gemini_chat(kv, NORM_SYS, raw, prefer='flash')
    t = re.sub(r'\s+', ' ', t.strip().strip('`')).strip()
    ok, diffs = check_norm(raw, t)
    log.append({'src': src, 'model': model, 'raw': raw, 'clean': t, 'ok': ok, 'diffs': diffs})
    return t if ok else None


TTS_FILLER = 3.0   # 군말(어·음·아·그) 1,000낱말당 3 미만 = 기계 음성/원고 낭독 의심으로 뺌 — 12/18 BD-1 경쟁 15편 실측:
#   1판에서 유일하게 AI로 찍힌 땅집고(ltPXCbXT8H8, 6/6)가 2.3, 그 밖 1.7(k3RFnaRis6I)·5.6~56.1. 사람이 원고를 읽은 영상도 빠질 수 있다(우리에겐 더 어려운 쪽).


def filler_rate(words):
    return 1000 * sum(w in ('어', '음', '어어', '아', '그') for w in words) / max(1, len(words))


def tts_ids():
    return set(json.load(open(TTS, encoding='utf-8')).get('ids', {})) if os.path.exists(TTS) else set()


def competitors(ep, rng, log):
    out, bad = [], tts_ids()
    pool = []
    for f in sorted(glob.glob(os.path.join(ep, 'raw', 'tx_*.txt'))):
        vid = os.path.basename(f)[3:-4]
        t = open(f, encoding='utf-8', errors='replace').read()
        if vid in bad or t.count('>>') > 20: continue              # TTS 채널·대담(두 사람 말) 빼고 한 사람이 설명하는 영상만
        w = clean(t).split()
        if filler_rate(w) < TTS_FILLER: continue
        pool.append((os.path.basename(f), w))
    if len(pool) < N_EACH:
        for f in sorted(glob.glob(os.path.join(SUBS, '*.ko.json3'))):
            vid = os.path.basename(f).split('.')[0]
            if vid in bad: continue
            d = json.load(open(f, encoding='utf-8'))
            t = ' '.join(s.get('utf8', '') for e in d.get('events', []) for s in e.get('segs', [])).replace('\n', ' ')
            w = clean(t).split()
            if filler_rate(w) < TTS_FILLER: continue
            pool.append((os.path.basename(f), w))
    pool = [p for p in pool if len(p[1]) >= 300]
    rng.shuffle(pool)
    for src, words in pool:
        for _ in range(3):                                          # 정리가 허용 밖이면 다른 자리에서 다시
            st = rng.randrange(60, len(words) - 140)
            raw = ' '.join(words[st:st + 120])
            c = normalize(raw, log, src)
            if not c: continue
            p = run(sents(c), rng, first=1)                          # 첫 문장(잘린 앞부분)은 버림
            if p: out.append((src, p)); break
        if len(out) == N_EACH: break
    return out


PROMPT = ('아래 8개 문단은 유튜브 경제·부동산 영상에서 말한 내용을 글로 옮긴 것입니다. 모두 같은 방식으로 군말과 더듬은 말은 지우고 문장부호를 붙였습니다.\n'
          '어떤 문단은 사람이 직접 쓰거나 말한 것이고, 어떤 문단은 AI가 쓴 대본입니다. 문단마다 "사람" 또는 "AI" 중 하나를 고르고, 짧은 이유를 붙이세요.\n'
          '답은 마지막에 JSON 한 줄로만: {"1": "사람", "2": "AI", ...}\n\n')


def prep(ep, seed=None):
    seed = seed if seed is not None else int(datetime.datetime.now().strftime('%m%d%H%M'))
    rng = random.Random(seed)
    rng_c = random.Random(f'{seed}-comp')   # 12/18: 경쟁 문단은 우리 대본과 따로 뽑음(같은 seed면 대본을 고쳐도 같은 경쟁 문단 — 판끼리 비교되게)
    log = []
    np_ = os.path.join(ep, 'check', 'blind_norm.json')
    if os.path.exists(np_):
        for x in json.load(open(np_, encoding='utf-8')).get('items', []):
            if x.get('ok'): _CACHE[x['raw']] = x
    a = [('ours', 'script.md ' + h, p) for h, p in ours(ep, rng)]
    b = [('comp', src, p) for src, p in competitors(ep, rng_c, log)]
    os.makedirs(os.path.join(ep, 'check'), exist_ok=True)
    seen = {x['raw'] for x in log}             # 지난 정리 결과도 남김(다음 판 재사용)
    log += [x for r, x in _CACHE.items() if r not in seen]
    json.dump({'seed': seed, 'at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), 'items': log},
              open(os.path.join(ep, 'check', 'blind_norm.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if len(a) < N_EACH or len(b) < N_EACH: sys.exit(f'문단 모자람 ours {len(a)} comp {len(b)}')
    items = a + b; rng.shuffle(items)
    s = {'form': FORM, 'seed': seed, 'script_sha': script_sha(ep), 'at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
         'items': [{'n': i + 1, 'who': w, 'src': src, 'text': t} for i, (w, src, t) in enumerate(items)]}
    json.dump(s, open(os.path.join(ep, 'check', 'blind_set.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(os.path.join(ep, 'check', 'blind_prompt.txt'), 'w', encoding='utf-8').write(
        PROMPT + '\n\n'.join(f'[{x["n"]}] {x["text"]}' for x in s['items']))
    rej = sum(not x['ok'] for x in log)
    print(f'blind_set.json·blind_prompt.txt·blind_norm.json 만듦 (판 {FORM}, seed {seed}, 우리 {len(a)} · 경쟁 {len(b)}, 정리 허용 밖으로 버린 조각 {rej})')


def score(ep, ans_path):
    s = json.load(open(os.path.join(ep, 'check', 'blind_set.json'), encoding='utf-8'))
    ans = json.load(open(ans_path, encoding='utf-8'))
    who = {str(x['n']): x['who'] for x in s['items']}
    tally = {'ours': [0, 0], 'comp': [0, 0]}   # [AI로 찍힘, 답한 수]
    bad = []
    for j in ans:
        a = {str(k): str(v) for k, v in (j.get('answers') or {}).items()}
        if set(a) != set(who) or any(v not in ('사람', 'AI') for v in a.values()):
            bad.append(f"{j.get('judge')} 답 빠짐/형식 틀림"); continue
        for k, v in a.items():
            tally[who[k]][1] += 1; tally[who[k]][0] += (v == 'AI')
    r = lambda t: (t[0] / t[1]) if t[1] else None
    ro, rc = r(tally['ours']), r(tally['comp'])
    judges = len(ans) - len(bad)
    ok = judges >= MIN_JUDGES and ro is not None and rc is not None and ro <= rc and not bad
    res = {'at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), 'form': s.get('form', 1), 'script_sha': s['script_sha'], 'seed': s['seed'],
           'judges': judges, 'ours_ai': tally['ours'], 'comp_ai': tally['comp'],
           'ours_ai_rate': ro, 'comp_ai_rate': rc, 'pass': ok, 'problems': bad, 'answers': ans}
    p = os.path.join(ep, 'blind_test.json')
    hist = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []
    hist.append(res); json.dump(hist, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"심사관 {judges} · 우리 AI {tally['ours'][0]}/{tally['ours'][1]} · 경쟁 AI {tally['comp'][0]}/{tally['comp'][1]} → {'통과' if ok else '미통과'}")
    return ok


def check(ep):
    """ytlong gate용: 문제 목록(빈 목록 = 통과). 지금 script.md 말 줄과 같은 판을 잰 마지막 기록이 통과여야 한다."""
    p = os.path.join(ep, 'blind_test.json')
    if not os.path.exists(p): return [f'사람/AI 눈가림 시험 기록 없음 — py -3.12 work/blindtest.py prep {ep} 뒤 새 심사관 3명 → score']
    hist = json.load(open(p, encoding='utf-8'))
    cur = [h for h in hist if h.get('script_sha') == script_sha(ep) and h.get('form', 1) == FORM]
    if not cur: return [f'눈가림 시험이 지금 대본(말 줄)을 판 {FORM}으로 잰 기록이 아님 — 다시 prep·score']
    h = cur[-1]
    if not h.get('pass'): return [f"눈가림 시험 미통과: 우리 AI {h['ours_ai'][0]}/{h['ours_ai'][1]} > 경쟁 AI {h['comp_ai'][0]}/{h['comp_ai'][1]} 또는 심사관 {h['judges']}명"]
    return []


if __name__ == '__main__':
    if len(sys.argv) < 3: print(__doc__ or open(__file__, encoding='utf-8').read().split('import')[0]); sys.exit(2)
    cmd, ep = sys.argv[1], sys.argv[2]
    if cmd == 'prep':
        sd = int(sys.argv[sys.argv.index('--seed') + 1]) if '--seed' in sys.argv else None
        prep(ep, sd)
    elif cmd == 'score': sys.exit(0 if score(ep, sys.argv[3]) else 1)
    elif cmd == 'check':
        b = check(ep); print('\n'.join(b) or '통과'); sys.exit(1 if b else 0)
