# WS-1 셈2(12/19) — 중랑구 2026 실제 전환율 7.58%가 새 단지 쏠림인지: 준공연도(buildYear)로 나눔 + 서울 전체도 준공 5년 안/밖으로
import sys, os, collections, statistics as st
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
spec = importlib.util.spec_from_file_location('c', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'calc.py'))
src = open(spec.origin, encoding='utf-8').read().split('def pct')[0]; exec(src)
def rates(D, keep=lambda r: True):
    jeon = collections.defaultdict(list)
    for r in D:
        if r['_rent'] == 0: jeon[(r['aptSeq'], r['_band'])].append(r['_dep'])
    out = []
    for r in D:
        k = (r['aptSeq'], r['_band'])
        if r['_rent'] > 0 and k in jeon and keep(r):
            gap = st.median(jeon[k]) - r['_dep']
            if gap >= 1000: out.append((r, r['_rent'] * 12 / gap * 100))
    return out
for y in (2025, 2026):
    R = rates(load(y))
    jr = [(r, c) for r, c in R if r['sggCd'] == '11260']
    print(f'\n[{y}] 중랑구 {len(jr)}건 중앙 {st.median(c for _, c in jr):.2f}%')
    by = collections.defaultdict(list)
    for r, c in jr: by[(r['aptNm'], r['buildYear'])].append(c)
    for (n, b), v in sorted(by.items(), key=lambda x: -len(x[1]))[:6]: print(f'   {n}({b}) {len(v)}건 중앙 {st.median(v):.2f}%')
    old = [c for r, c in jr if int(r['buildYear'] or 0) < y - 4]
    if old: print(f'   준공 5년 넘은 단지만 {len(old)}건 중앙 {st.median(old):.2f}%')
    for lab, f in (('준공 5년 안', lambda r: int(r['buildYear'] or 0) >= y - 4), ('준공 5년 넘음', lambda r: int(r['buildYear'] or 0) < y - 4)):
        v = [c for r, c in R if f(r)]; print(f'   서울 {lab}: {len(v):,}건 중앙 {st.median(v):.2f}%')
