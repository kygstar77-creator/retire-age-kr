# endings_1218: 사람 부동산 영상 자막(loop/subs, 최근 1년·사람 목소리 10편) vs 우리 대본 — 문장 끝 분포·같은 끝 연속·숫자 뒤 끝·장 넘김·비교 말.
#   12/18 사장님 "요 자가 어색한 부분들도 있는데, 유튜브 비슷한 주제들 보고 한국말 좀 연구해봐"
#   py -3.12 endings_1218.py [대본.md ...]  → work/data/endings_1218.json (aitell 관문 기준) + 표 출력
#   자막 원문은 커밋하지 않는다(loop/subs). 여기와 json에는 셈과 짧은 예만.
import sys, os, re, json, statistics as st
from collections import Counter
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__))
SUBS = os.path.join(H, 'subs')
WORK = os.path.abspath(os.path.join(H, '..', '..', '..'))
# 2026-12-18 yt-dlp 검색(분당 선도지구 집값·1기 신도시 재건축 선도지구·분당 아파트 실거래가 분석·분당 재건축 아파트 시세) 상위 중
# 2025-12-18 이후 올림 · 사람 목소리 · data/blind_tts.json(ltPXCbXT8H8 땅집고) 뺌. 조회수는 12/18 값.
# 흘려듣는 경제(Yvy1W863DS0, 4.4만)는 뺌: 자막에 '어·음' 0번, 습니다 36문장 연속 — 사람 말인지 확인 못 함.
VIDS = {
    'cOAYUp9t4ms': '성장읽기 2026-11-14 19.8만', 'tIKyFBNtlis': '아파트사이클연구소 2026-11-30 19.5만',
    'jmhc3gamSac': '집코노미 2026-10-07 13.4만', '-3yURBhWiM8': '실거주부동산 2026-12-13 10.1만',
    'zApSlxLQIys': '매부리TV 2026-12-14 8.4만', 'dY2fyC0ET28': '댑쏭 2026-10-20 6.8만',
    'vGz45ktqs7s': '퇴근길 부동산 2026-10-24 5.8만', 'ThzDSBpp454': '강부기 2026-10-21 1.2만',
    'i87s6nPlC5o': '파가시 2026-10-05 4.2만', 'yl5T0UW5gLs': '후랭이TV 2026-10-09 3.4만',
}
CATS = ['습니다', '거든요', '는데요', '고요', '죠', '잖아요', '요(그 밖 해요)', '다(반말·글말)', '물음', '명사·그 밖']


def cat(s):
    s = s.strip()
    if s.endswith('?'): return '물음'
    w = re.sub(r'[.!,…\s"\'」』)]+$', '', s)
    if re.search(r'(니다|니까)$', w): return '습니다'
    if w.endswith('거든요'): return '거든요'
    if w.endswith('데요'): return '는데요'
    if w.endswith('고요'): return '고요'
    if re.search(r'(죠|지요)$', w): return '죠'
    if w.endswith('잖아요'): return '잖아요'
    if w.endswith('요'): return '요(그 밖 해요)'
    if w.endswith('다'): return '다(반말·글말)'
    return '명사·그 밖'


def sub_sents(vid):
    for nm in (f'{vid}.ko-orig.json3', f'{vid}.ko.json3'):
        p = os.path.join(SUBS, nm)
        if os.path.exists(p) and os.path.getsize(p) > 10000:
            d = json.load(open(p, encoding='utf-8'))
            t = ' '.join(''.join(s.get('utf8', '') for s in e.get('segs', [])) for e in d['events'])
            t = re.sub(r'\s+', ' ', t)
            return [x.strip() for x in re.split(r'(?<=[.?!])\s+', t) if len(x.strip()) > 3]
    return []


def script_sents(p):
    lines = [l[2:].strip() for l in open(p, encoding='utf-8').read().split('\n---', 1)[0].splitlines() if l.startswith('- ')]
    return [x.strip() for l in lines for x in re.split(r'(?<=[.?!])\s+', l) if len(x.strip()) > 1]


def stats(S):
    c = [cat(s) for s in S]
    n = max(1, len(c))
    share = {k: 100 * c.count(k) / n for k in CATS}
    runs, cur = [], 1
    for a, b in zip(c, c[1:]):
        if a == b: cur += 1
        else: runs.append((a, cur)); cur = 1
    if c: runs.append((c[-1], cur))
    yo = {'거든요', '는데요', '고요', '죠', '잖아요', '요(그 밖 해요)'}
    # 해요체 묶음 연속(…요 로 끝나는 문장이 몇 개 이어지나)
    yr, cur = [], 0
    for k in c:
        if k in yo: cur += 1
        else:
            if cur: yr.append(cur)
            cur = 0
    if cur: yr.append(cur)
    numc = Counter(cat(s) for s in S if re.search(r'\d', s))
    return dict(n=len(c), share=share, max_run=max((r for _, r in runs), default=0),
                max_run_same=max(((k, r) for k, r in runs), key=lambda x: x[1], default=('', 0)),
                yo_share=sum(share[k] for k in yo), yo_max_run=max(yr, default=0),
                yo_p90_run=sorted(yr)[int(0.9 * (len(yr) - 1))] if yr else 0,
                num_share={k: 100 * v / max(1, sum(numc.values())) for k, v in numc.items()})


OPEN = ['그래서', '그런데', '근데', '그리고', '그러면', '그럼', '이제', '자', '다음으로', '먼저', '첫 번째', '두 번째', '마지막으로', '결국', '사실', '또', '반면', '특히', '왜냐하면', '그러니까', '그러다 보니']


def openers(S):
    c = Counter()
    for s in S:
        for o in OPEN:
            if re.match(re.escape(o) + r'(?:[\s,]|$)', s): c[o] += 1; break
    return c


def main(scripts):
    per = {}
    allS = []
    for v in VIDS:
        S = sub_sents(v)
        if not S: print('자막 없음', v); continue
        per[v] = stats(S); allS += S
    keys = CATS + ['yo_share']
    rng = {}
    for k in keys:
        vals = [per[v]['share'][k] if k in CATS else per[v][k] for v in per]
        q = st.quantiles(vals, n=4) if len(vals) >= 4 else [min(vals)] * 3
        rng[k] = dict(min=round(min(vals), 1), q1=round(q[0], 1), med=round(st.median(vals), 1), q3=round(q[2], 1), max=round(max(vals), 1))
    runs = [per[v]['max_run'] for v in per]; yo_runs = [per[v]['yo_max_run'] for v in per]
    out = dict(_rule='12/18 사장님 "요 자가 어색한… 유튜브 비슷한 주제들 보고 한국말 좀 연구해봐" — 사람 부동산 영상 10편 문장 끝 분포(endings_1218.py). aitell script_endings가 우리 대본이 각 갈래 [min,max] 안·같은 끝 연속 ≤ 경쟁 최대인지 본다.',
               videos=VIDS, n_sents={v: per[v]['n'] for v in per}, share_range=rng,
               max_run_same=dict(min=min(runs), med=st.median(runs), max=max(runs)),
               yo_max_run=dict(min=min(yo_runs), med=st.median(yo_runs), max=max(yo_runs)),
               per_video={v: dict(share={k: round(x, 1) for k, x in per[v]['share'].items()}, max_run=per[v]['max_run_same'], yo_max_run=per[v]['yo_max_run']) for v in per})
    num = Counter(); [num.update({k: 1}) for s in allS if re.search(r'\d', s) for k in [cat(s)]]
    out['after_number'] = {k: round(100 * v / sum(num.values()), 1) for k, v in num.most_common()}
    op = openers(allS); out['openers_per_100'] = {k: round(100 * v / len(allS), 2) for k, v in op.most_common(12)}
    cmp_ = [s for s in allS if re.search(r'보다|대비|차이|vs|에 비해', s)]
    out['compare_endings'] = {k: round(100 * v / len(cmp_), 1) for k, v in Counter(cat(s) for s in cmp_).most_common()}
    json.dump(out, open(os.path.join(WORK, 'data', 'endings_1218.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('경쟁 10편 문장', sum(per[v]['n'] for v in per))
    print('| 끝맺음 | 경쟁 최소 | 1사분위 | 중앙 | 3사분위 | 최대 | ' + ' | '.join(os.path.basename(os.path.dirname(p)) + ' ' + os.path.basename(p) for p in scripts) + ' |')
    ours = [stats(script_sents(p)) for p in scripts]
    for k in keys:
        r = rng[k]
        print(f"| {k if k != 'yo_share' else '…요 합계'} | {r['min']} | {r['q1']} | {r['med']} | {r['q3']} | {r['max']} | " + ' | '.join(f"{(o['share'][k] if k in CATS else o[k]):.1f}" for o in ours) + ' |')
    print(f"| 같은 끝 최대 연속 | {min(runs)} | | {st.median(runs)} | | {max(runs)} | " + ' | '.join(f"{o['max_run_same'][1]}({o['max_run_same'][0]})" for o in ours) + ' |')
    print(f"| …요 최대 연속 | {min(yo_runs)} | | {st.median(yo_runs)} | | {max(yo_runs)} | " + ' | '.join(str(o['yo_max_run']) for o in ours) + ' |')
    print('숫자 문장 끝', out['after_number']); print('여는 말/100문장', out['openers_per_100']); print('비교 문장 끝', out['compare_endings'])
    for v in per: print(v, VIDS[v], per[v]['n'], {k: round(x) for k, x in per[v]['share'].items() if x >= 1}, per[v]['max_run_same'], per[v]['yo_max_run'])


if __name__ == '__main__': main(sys.argv[1:])
