# haeundae1203 — 부산 해운대구 26350 아파트 매매 실거래(S1 raw)로 동별 같은 평형 1년·2021년 하반기 대비 · firemap-write-b 2026-12-01 (sanbon1123/calc.py 틀)
# 같은 평형 = 같은 단지(aptSeq)·같은 전용면적(1㎡ 반올림). 매매는 해제(cdealType) 뺌.
import json, os, glob, statistics as st, sys, collections as C
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__))
RAW = sys.argv[1] if len(sys.argv) > 1 else 'raw'
num = lambda s: float(str(s or '0').replace(',', '') or 0)
TA = []
for p in sorted(glob.glob(os.path.join(H, RAW, '26350_*_trade.json'))):
    for r in json.load(open(p, encoding='utf-8')):
        r['_ym'] = int(r['dealYear']) * 100 + int(r['dealMonth']); r['_a'] = round(num(r['excluUseAr']))
        r['_k'] = (r.get('aptSeq') or r['aptNm'], r['_a']); TA.append(r)
T = [r for r in TA if not r.get('cdealType')]
for r in T: r['_p'] = num(r['dealAmount'])
print('해운대구 매매(해제 뺌)', len(T), '· 해제', len(TA) - len(T), '· 단지', len({r['_k'][0] for r in T}))
print('기간', min(r['_ym'] for r in T), max(r['_ym'] for r in T))
print('동별 건수', C.Counter(r['umdNm'] for r in T).most_common())
PER = {'1년전': (202506, 202510), '최근': (202606, 202610), '고점21': (202107, 202112), '바닥23': (202301, 202306)}
def inper(r, k): lo, hi = PER[k]; return lo <= r['_ym'] <= hi
def pairs(rows, a, b):
    d = C.defaultdict(lambda: C.defaultdict(list)); nm = {}
    for r in rows:
        nm[r['_k']] = (r['aptNm'], r['umdNm'], r.get('buildYear'))
        for k in (a, b):
            if inper(r, k): d[r['_k']][k].append(r['_p'])
    return [(st.median(v[b]) / st.median(v[a]) - 1, st.median(v[b]) - st.median(v[a]), nm[k], k[1], st.median(v[a]), st.median(v[b]), len(v[a]), len(v[b])) for k, v in d.items() if v[a] and v[b]]
def show(lbl, ps):
    if not ps: print(lbl, '0쌍'); return
    rs = [x[0] for x in ps]; ds = [x[1] for x in ps]
    print(f"{lbl}: {len(ps)}쌍 · 가운데 {st.median(rs)*100:+.1f}% · 가운데 금액 {st.median(ds)/10000:+.2f}억 · 오른 쌍 {sum(1 for x in rs if x>0)}/{len(rs)} · >=0 {sum(1 for x in rs if x>=0)}개 · 내린 {sum(1 for x in rs if x<0)}")
DONG = ['우동', '중동', '좌동', '재송동', '반여동', '송정동', '반송동']
for lab, v in [('해운대구 전체', T)] + [(d, [r for r in T if r['umdNm'] == d]) for d in DONG]:
    print(f'\n## {lab}')
    for a, b in (('1년전', '최근'), ('고점21', '최근'), ('바닥23', '최근'), ('고점21', '바닥23')):
        show(f'{a}→{b}', pairs(v, a, b))
    x = [r['_p'] for r in v if inper(r, '최근')]
    if x: print('  최근 6~10월 매매', len(x), '건 · 가운데', round(st.median(x)/10000, 2), '억')
    for ar, lo, hi in (('84㎡안팎', 83, 86),):
        print('  ', ar, ' · '.join(f"{per} {len(x)}건 {st.median(x)/10000:.2f}억" if x else f'{per} 0건' for per in ('고점21', '1년전', '최근') for x in [[r['_p'] for r in v if inper(r, per) and lo <= r['_a'] <= hi]]))
print('\n# 지은 해로 나눔(전체 1년)')
for lab, f in (('1999년까지', lambda r: int(r.get('buildYear') or 0) <= 1999), ('2000~2014', lambda r: 2000 <= int(r.get('buildYear') or 0) <= 2014), ('2015년 이후', lambda r: int(r.get('buildYear') or 0) >= 2015)):
    v = [r for r in T if f(r)]; show(f'  {lab} 1년', pairs(v, '1년전', '최근')); show(f'  {lab} 고점21', pairs(v, '고점21', '최근'))
print('\n# 좌동 1999년까지(신시가지) vs 좌동 나머지')
zd = [r for r in T if r['umdNm'] == '좌동']
print('  좌동 지은 해', sorted(C.Counter(r.get('buildYear') for r in zd).items()))
print('\n# 1년 같은 평형 높은 8·낮은 8(양쪽 2건 이상)')
ps = sorted([x for x in pairs(T, '1년전', '최근') if x[6] >= 2 and x[7] >= 2], reverse=True)
for x in ps[:8] + ps[-8:]: print('  ', f'{x[0]*100:+.1f}%', x[2], f'{x[3]}㎡', f'{x[4]/10000:.2f}→{x[5]/10000:.2f}억', f'({x[6]}/{x[7]}건)')
print('\n# 반기별 건수')
for y in range(2021, 2027):
    for h, (lo, hi) in (('상', (1, 6)), ('하', (7, 12))):
        v = [r for r in T if r['_ym'] // 100 == y and lo <= r['_ym'] % 100 <= hi]
        if v: print(f'{y}{h}', len(v))
print('\n# 같은 평형 반기 사슬(전체)')
HS = [(f'{y}{h}', (y*100+lo, y*100+hi)) for y in range(2021, 2027) for h, lo, hi in (('상', 1, 6), ('하', 7, 12))]
for (la, pa), (lb, pb) in zip(HS, HS[1:]):
    PER['_a'], PER['_b'] = pa, pb; ps2 = pairs(T, '_a', '_b')
    if ps2: print(f'{la}→{lb}: {len(ps2)}쌍 {st.median([x[0] for x in ps2])*100:+.1f}%')
print('\n# 직거래(최근)', C.Counter(r.get('dealingGbn') for r in T if inper(r, '최근')).most_common())
print('# 11월 계약(뺌)', sum(1 for r in T if r['_ym'] == 202611))
print('# 좌동 1996~1999년 지은 단지 몫', round(sum(1 for r in zd if 1996 <= int(r.get('buildYear') or 0) <= 1999) / len(zd) * 100, 1), '%')
print('# 해운대구 전체 단지 수(해제 뺀 매매)', len({r['_k'][0] for r in T}))
