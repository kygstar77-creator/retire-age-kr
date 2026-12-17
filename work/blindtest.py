# 사람/AI 눈가림 시험(블라인드 테스트) — 2026-12-18 사장님 "사람처럼 쓰는 건 도대체 어떻게 하면 할 수 있는 거야?"
# 우리 대본 문단 4개 + 같은 주제 경쟁 영상 자막 문단 4개를 섞어, 서로 모르는 새 심사관(40·50·60대, Agent 하나씩)에게
# 문단마다 "사람이 쓴 것 / AI가 쓴 것"을 고르게 한다. 통과 = 우리 문단이 AI로 찍힌 비율 ≤ 경쟁 문단이 AI로 찍힌 비율(우연 수준).
# 잰 적 없음·빈 답·대본이 바뀐 뒤의 옛 결과는 통과가 아니다(ytlong gate가 check()로 막는다).
#   py -3.12 work/blindtest.py prep <ep폴더> [--seed N]        # 문단 8개를 섞어 ep/check/blind_set.json(정답 포함)·blind_prompt.txt(심사관에게 줄 글) 생성
#   py -3.12 work/blindtest.py score <ep폴더> <답.json>         # 답 = [{"judge": "40대", "answers": {"1": "사람", "2": "AI", ...}}, ...] → blind_test.json 기록
#   py -3.12 work/blindtest.py check <ep폴더>                   # 관문만(종료코드 0 통과)
# 경쟁 문단 출처: ep/<편>/raw/tx_*.txt(같은 주제 경쟁 자막, 시각 지움) — 없으면 research/longform/loop/subs/*.ko.json3.
# 공정하게: 양쪽 다 문장부호·숫자 출처 괄호·화자 표시(>>)를 지우고 한 줄로 이어 붙인다. 심사관에게는 "받아쓰기 오타는 무시"라고 말한다.
import sys, os, re, json, glob, random, hashlib, datetime
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
SUBS = os.path.join(HERE, 'research', 'longform', 'loop', 'subs')
N_EACH = 4
MIN_JUDGES = 3
PARA_CHARS = (170, 260)


def spoken_lines(ep):
    md = os.path.join(ep, 'script.md')
    t = open(md, encoding='utf-8').read().split('\n---', 1)[0]
    return [re.sub(r'\s*\(화면.*$', '', l.strip()[2:]).strip() for l in t.splitlines() if l.lstrip().startswith('- ')]


def script_sha(ep):
    return hashlib.sha256('\n'.join(spoken_lines(ep)).encode('utf-8')).hexdigest()


def clean(s):
    s = re.sub(r'\d+:\d\d(?::\d\d)?\s', ' ', s)          # 자막 시각
    s = re.sub(r'>>|\[[^\]]*\]|\([^)]*\)', ' ', s)          # 화자 표시·[음악]·괄호 출처
    s = re.sub(r'[.,?!·…"“”\'‘’~]', ' ', s)                # 문장부호(경쟁 자막엔 없는 곳이 많다)
    return re.sub(r'\s+', ' ', s).strip()


def chunks(sents, rng, k):
    """연속 문장을 PARA_CHARS 길이로 묶은 문단 후보 중 k개(겹치지 않게)."""
    cands, i = [], 0
    while i < len(sents):
        buf, j = '', i
        while j < len(sents) and len(buf) < PARA_CHARS[0]:
            buf = (buf + ' ' + sents[j]).strip(); j += 1
        if PARA_CHARS[0] <= len(buf) <= PARA_CHARS[1]: cands.append((i, buf))
        i = j
    rng.shuffle(cands)
    return [c[1] for c in cands[:k]]


def window(words, st, rng):
    """경쟁 자막과 같은 자르기: 낱말 st부터 PARA_CHARS 안 무작위 길이(문장 중간에서 시작·끝날 수 있음)."""
    buf, want = '', rng.randint(*PARA_CHARS) - 20
    for w in words[st:]:
        buf = (buf + ' ' + w).strip()
        if len(buf) >= want: break
    return buf


def ours(ep, rng):
    # 12/18 첫 판은 문장 경계로 잘라 '깔끔하게 끊긴 = AI'로 들킬 수 있었다 → 경쟁 자막처럼 낱말 위치 무작위로 자른다.
    ls = [l for l in spoken_lines(ep) if not re.search(r'그때 뵙겠습니다|오전 11시 반에는', l)]
    words = clean(' '.join(ls[6:-4])).split()   # 첫 장·끝 장(고정 줄 둘레)은 빼고 본문에서
    span = len(words) // N_EACH
    return [window(words, k * span + rng.randrange(0, max(1, span - 60)), rng) for k in range(N_EACH)]


def competitors(ep, rng):
    out = []
    tx = sorted(glob.glob(os.path.join(ep, 'raw', 'tx_*.txt')))
    if tx:
        rng.shuffle(tx)
        for f in tx:
            t = open(f, encoding='utf-8', errors='replace').read()
            if t.count('>>') > 20: continue                    # 대담(두 사람 말)은 빼고 한 사람이 설명하는 영상만
            words = clean(t).split()
            if len(words) < 300: continue
            st = rng.randrange(60, len(words) - 120)            # 첫 인사 구간 뒤
            out.append((os.path.basename(f), window(words, st, rng)))
            if len(out) == N_EACH: break
    if len(out) < N_EACH:
        for f in sorted(glob.glob(os.path.join(SUBS, '*.ko.json3'))):
            d = json.load(open(f, encoding='utf-8'))
            t = ''.join(s.get('utf8', '') for e in d.get('events', []) for s in e.get('segs', [])).replace('\n', ' ')
            ss = [clean(x) for x in re.split(r'(?<=[.?!])\s+', t) if x.strip()]
            c = chunks(ss[10:], rng, 1)
            if c: out.append((os.path.basename(f), c[0]))
            if len(out) == N_EACH: break
    return out


def prep(ep, seed=None):
    seed = seed if seed is not None else int(datetime.datetime.now().strftime('%m%d%H%M'))
    rng = random.Random(seed)
    a = [('ours', 'script.md', p) for p in ours(ep, rng)]
    b = [('comp', src, p) for src, p in competitors(ep, rng)]
    if len(a) < N_EACH or len(b) < N_EACH: sys.exit(f'문단 모자람 ours {len(a)} comp {len(b)}')
    items = a + b; rng.shuffle(items)
    os.makedirs(os.path.join(ep, 'check'), exist_ok=True)
    s = {'seed': seed, 'script_sha': script_sha(ep), 'at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
         'items': [{'n': i + 1, 'who': w, 'src': src, 'text': t} for i, (w, src, t) in enumerate(items)]}
    json.dump(s, open(os.path.join(ep, 'check', 'blind_set.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    pr = ('아래 8개 문단은 유튜브 경제·부동산 영상에서 말한 내용을 받아 적은 것입니다. 받아쓰기라 문장부호가 없고 오타가 있을 수 있으니 그건 무시하세요.\n'
          '어떤 문단은 사람이 직접 쓰거나 말한 것이고, 어떤 문단은 AI가 쓴 대본입니다. 문단마다 "사람" 또는 "AI" 중 하나를 고르고, 짧은 이유를 붙이세요.\n'
          '답은 마지막에 JSON 한 줄로만: {"1": "사람", "2": "AI", ...}\n\n'
          + '\n\n'.join(f'[{x["n"]}] {x["text"]}' for x in s['items']))
    open(os.path.join(ep, 'check', 'blind_prompt.txt'), 'w', encoding='utf-8').write(pr)
    print(f'blind_set.json·blind_prompt.txt 만듦 (seed {seed}, 우리 {len(a)} · 경쟁 {len(b)})')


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
    res = {'at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), 'script_sha': s['script_sha'], 'seed': s['seed'],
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
    cur = [h for h in hist if h.get('script_sha') == script_sha(ep)]
    if not cur: return ['눈가림 시험이 지금 대본(말 줄)을 잰 기록이 아님 — 대본이 바뀐 뒤 다시 prep·score']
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
