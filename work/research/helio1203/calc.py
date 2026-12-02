# helio1203 — 헬리오시티(송파구 가락동 913, aptSeq 11710-8865) 평형별 1년 흐름
# 원자료: 국토교통부 아파트 매매 실거래(RTMSDataSvcAptTradeDev) 송파구 11710, 계약 2021-01~2026-11, 2026-12-02 받음(fetch.py)
# 뺌: 해제(cdealType)·직거래·공공기관 매수 · 실행: py -3.12 calc.py > calc_out_1202.txt
import json, glob, os, sys, collections, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
D = os.path.dirname(os.path.abspath(__file__))
def num(s): return float(str(s or '0').replace(',', '') or 0)
allr = []
for p in sorted(glob.glob(os.path.join(D, 'raw', '11710_*_trade.json'))):
    for r in json.load(open(p, encoding='utf-8')):
        if isinstance(r, dict) and r.get('aptSeq') == '11710-8865': allr.append(r)
cancel = [r for r in allr if r.get('cdealType')]
direct = [r for r in allr if not r.get('cdealType') and r.get('dealingGbn') == '직거래']
rows = [r for r in allr if not r.get('cdealType') and r.get('dealingGbn') != '직거래' and r.get('buyerGbn') != '공공기관']
print(f'# 헬리오시티 매매 신고 {len(allr)}건 · 해제 {len(cancel)} · 직거래 {len(direct)} · 남은 {len(rows)}건')
print('# 전용면적 값:', sorted(collections.Counter(r["excluUseAr"] for r in rows).items(), key=lambda x: float(x[0])))
def grp(a):
    a = float(a)
    for lo, hi, n in [(39, 40.9, '39㎡'), (49, 49.9, '49㎡'), (59, 60.9, '59㎡'), (84, 85.9, '84㎡'), (99, 101, '99㎡'), (109, 111.9, '110㎡'), (129, 131, '130㎡'), (149, 151, '150㎡')]:
        if lo <= a <= hi: return n
    return '기타'
ym = lambda r: int(r['dealYear']) * 100 + int(r['dealMonth'])
G = collections.defaultdict(list)
for r in rows: G[grp(r['excluUseAr'])].append(r)
A = (202509, 202511); B = (202609, 202611)
def win(rs, w): return [num(r['dealAmount']) for r in rs if w[0] <= ym(r) <= w[1]]
print('\n## 평형별: 1년 전(2025-09~11 계약) vs 요즘(2026-09~11 계약) 가운데 값')
res = []
for g in ['39㎡', '49㎡', '59㎡', '84㎡', '99㎡', '110㎡', '130㎡', '150㎡']:
    rs = G.get(g, []); a, b = win(rs, A), win(rs, B)
    if a and b:
        ma, mb = st.median(a), st.median(b); res.append((g, len(a), ma, len(b), mb, mb / ma - 1))
        print(f'{g} · 1년 전 {len(a)}건 {ma/1e4:.2f}억 → 요즘 {len(b)}건 {mb/1e4:.2f}억 · {mb/ma*100-100:+.1f}% ({(mb-ma)/1e4:+.2f}억)')
    else: print(f'{g} · 1년 전 {len(a)}건 · 요즘 {len(b)}건 (비교 못 함)')
print('\n## 평형별 2021년 최고가(그해 거래 중 가장 높은 값) 대비 요즘 가운데 값')
for g in ['39㎡', '49㎡', '59㎡', '84㎡', '110㎡']:
    rs = G.get(g, []); y21 = [num(r['dealAmount']) for r in rs if r['dealYear'] == '2021']; b = win(rs, B)
    allmax = max(rs, key=lambda r: num(r['dealAmount'])) if rs else None
    if y21 and b:
        print(f'{g} · 2021년 최고 {max(y21)/1e4:.2f}억 ({len(y21)}건 중) · 요즘 가운데 {st.median(b)/1e4:.2f}억 · {st.median(b)/max(y21)*100-100:+.1f}% · 전체 기간 최고 {num(allmax["dealAmount"])/1e4:.2f}억 {allmax["dealYear"]}-{int(allmax["dealMonth"]):02d}-{int(allmax["dealDay"]):02d} {allmax["floor"]}층')
print('\n## 84㎡ 분기별 가운데 값·건수')
q = collections.defaultdict(list)
for r in G['84㎡']: q[(int(r['dealYear']), (int(r['dealMonth']) - 1) // 3 + 1)].append(num(r['dealAmount']))
for k in sorted(q): print(f'{k[0]} {k[1]}분기 · {len(q[k])}건 · 가운데 {st.median(q[k])/1e4:.2f}억 · 최저 {min(q[k])/1e4:.2f} 최고 {max(q[k])/1e4:.2f}')
print('\n## 평형별 반기 가운데 값(2024 하~2026 하)')
for g in ['39㎡', '59㎡', '84㎡', '110㎡']:
    h = collections.defaultdict(list)
    for r in G[g]: h[(int(r['dealYear']), 1 if int(r['dealMonth']) <= 6 else 2)].append(num(r['dealAmount']))
    print(g, ' · '.join(f'{k[0]}{"상" if k[1]==1 else "하"} {len(h[k])}건 {st.median(h[k])/1e4:.2f}억' for k in sorted(h) if k >= (2024, 2)))
print('\n## 월별 전체 건수 2025-01~2026-11')
mc = collections.Counter(ym(r) for r in rows)
print(' '.join(f'{k%100}월{"" if k<202600 else "*"}:{mc[k]}' for k in sorted(mc) if k >= 202501))
print('\n## 최근 거래(2026-10~11 계약) 전부')
for r in sorted([r for r in rows if ym(r) >= 202610], key=lambda r: (ym(r), int(r['dealDay']))):
    print(f"{r['dealYear']}-{int(r['dealMonth']):02d}-{int(r['dealDay']):02d} {r['excluUseAr']}㎡ {r['floor']}층 {num(r['dealAmount'])/1e4:.2f}억")
print('\n## [본문 기준] 평형별: 1년 전(2025-07~11 계약) vs 요즘(2026-07~11 계약) 가운데 값')
A2 = (202507, 202511); B2 = (202607, 202611)
for g in ['39㎡', '49㎡', '59㎡', '84㎡', '99㎡', '110㎡', '130㎡']:
    rs = G.get(g, []); a, b = win(rs, A2), win(rs, B2)
    if a and b:
        ma, mb = st.median(a), st.median(b)
        print(f'{g} · 1년 전 {len(a)}건 {ma/1e4:.2f}억 → 요즘 {len(b)}건 {mb/1e4:.2f}억 · {mb/ma*100-100:+.1f}% ({(mb-ma)/1e4:+.2f}억) · 요즘 최저 {min(b)/1e4:.2f} 최고 {max(b)/1e4:.2f}')
    else: print(f'{g} · 1년 전 {len(a)}건 · 요즘 {len(b)}건 (비교 못 함)')
print('\n## 39㎡ 타입별(39.1x vs 39.86) 요즘·1년 전')
for t, f in [('39.1x', lambda a: a < 39.5), ('39.86', lambda a: a > 39.5)]:
    rs = [r for r in G['39㎡'] if f(float(r['excluUseAr']))]
    a, b = win(rs, A2), win(rs, B2)
    print(t, f'1년 전 {len(a)}건 {st.median(a)/1e4 if a else 0:.2f}억 · 요즘 {len(b)}건 {st.median(b)/1e4 if b else 0:.2f}억')
print('\n## 39㎡ 요즘(2026-07~11) 거래 전부')
for r in sorted([r for r in G['39㎡'] if B2[0] <= ym(r) <= B2[1]], key=lambda r: (ym(r), int(r['dealDay']))):
    print(f"{r['dealYear']}-{int(r['dealMonth']):02d}-{int(r['dealDay']):02d} {r['excluUseAr']}㎡ {r['floor']}층 {num(r['dealAmount'])/1e4:.2f}억 {r['dealingGbn']} 매수 {r['buyerGbn']}")
print('\n## 84㎡ 1년 전 같은 달 대비 금액 차이(평당 아님) · 2026-02-19 최고 31.50억 대비 요즘 가운데')
b84 = st.median(win(G['84㎡'], B2)); print(f'84㎡ 요즘 가운데 {b84/1e4:.2f}억 · 최고 31.50억 대비 {b84/315000*100-100:+.1f}%')
print('\n## 59㎡ 차이: 84㎡ 요즘 가운데 - 59㎡ 요즘 가운데 / 1년 전')
for w, n in [(A2, '1년 전'), (B2, '요즘')]:
    m39, m59, m84 = st.median(win(G['39㎡'], w)), st.median(win(G['59㎡'], w)), st.median(win(G['84㎡'], w))
    print(f'{n} · 84-59 {(m84-m59)/1e4:.2f}억 · 84-39 {(m84-m39)/1e4:.2f}억 · 39/84 {m39/m84*100:.1f}%')
