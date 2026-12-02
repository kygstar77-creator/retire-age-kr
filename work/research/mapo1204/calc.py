# 마포래미안푸르지오 1~4단지 매매 실거래(국토부, 2021-01~2026-12 계약) — 해제(cdealType 있음) 뺌
import json, glob, statistics as S, collections, sys
sys.stdout.reconfigure(encoding='utf-8')
rows = []
for p in sorted(glob.glob('raw/*_trade.json')):
    rows += json.load(open(p, encoding='utf-8'))
M = [r for r in rows if str(r.get('aptNm','')).startswith('마포래미안푸르지오')]
cancel = [r for r in M if r.get('cdealType')]
M = [r for r in M if not r.get('cdealType')]
def amt(r): return int(r['dealAmount'].replace(',', ''))
def ym(r): return f"{r['dealYear']}-{int(r['dealMonth']):02d}"
def d(r): return f"{r['dealYear']}-{int(r['dealMonth']):02d}-{int(r['dealDay']):02d}"
def band(r):
    a = float(r['excluUseAr'])
    return '59' if 59 <= a < 60 else '84' if 84 <= a < 85 else '114' if 113 <= a < 115 else f'기타{a}'
print('전체(해제 뺌)', len(M), '해제', len(cancel))
print('단지별', collections.Counter(r['aptNm'] for r in M))
print('면적', collections.Counter(band(r) for r in M).most_common(10))
for b in ('59', '84', '114'):
    X = [r for r in M if band(r) == b]
    print(f'\n== {b}㎡ {len(X)}건')
    byy = collections.defaultdict(list)
    for r in X: byy[r['dealYear']].append(amt(r))
    for y in sorted(byy): print(' ', y, len(byy[y]), '중앙', S.median(byy[y]), '최고', max(byy[y]), '최저', min(byy[y]))
    p21 = [r for r in X if r['dealYear'] == '2021']
    peak21 = max(p21, key=amt) if p21 else None
    if peak21: print('  2021 최고', amt(peak21), d(peak21), peak21['aptNm'], peak21['floor'] + '층')
    allpeak = max(X, key=amt); print('  전체 최고', amt(allpeak), d(allpeak), allpeak['aptNm'], allpeak['floor'] + '층')
    rec = [r for r in X if (r['dealYear'], int(r['dealMonth'])) >= ('2026', 6)]
    rec = [r for r in X if r['dealYear'] == '2026' and int(r['dealMonth']) >= 6]
    if rec: print('  2026-06~ ', len(rec), '중앙', S.median(map(amt, rec)))
    if peak21:
        over = [r for r in X if r['dealYear'] >= '2025' and amt(r) > amt(peak21)]
        print('  2025~ 거래 중 2021 최고 넘은', len(over), '/', len([r for r in X if r['dealYear'] >= '2025']))
        y26 = [r for r in X if r['dealYear'] == '2026']
        print('  2026 거래 중 2021 최고 넘은', len([r for r in y26 if amt(r) > amt(peak21)]), '/', len(y26))
    mm = collections.defaultdict(list)
    for r in X:
        if r['dealYear'] >= '2025': mm[ym(r)].append(amt(r))
    print('  월별(2025~):', ' '.join(f'{k}:{len(v)}/{S.median(v):.0f}' for k, v in sorted(mm.items())))
    lst = sorted(X, key=d)[-5:]
    print('  최근 5건:', '; '.join(f"{d(r)} {r['aptNm'][-3:]} {r['floor']}층 {amt(r)}" for r in lst))

print('\n== 추가: 최고가 대비 요즘(2026-07~11 계약), 저층(1~3층) 뺀 값도')
for b in ('59', '84'):
    X = [r for r in M if band(r) == b]
    pk = max(X, key=amt)
    rec = [r for r in X if r['dealYear'] == '2026' and 7 <= int(r['dealMonth']) <= 11]
    recH = [r for r in rec if int(r['floor']) > 3]
    yr = [r for r in X if r['dealYear'] == '2025' and 7 <= int(r['dealMonth']) <= 11]
    m = S.median(map(amt, rec)); mh = S.median(map(amt, recH)) if recH else None
    print(f'{b}㎡ 최고 {amt(pk)} {d(pk)} {pk["floor"]}층 · 요즘 {len(rec)}건 중앙 {m} ({(m/amt(pk)-1)*100:.1f}%) · 4층 이상 {len(recH)}건 중앙 {mh} ({(mh/amt(pk)-1)*100:.1f}%) · 1년 전 같은 달 {len(yr)}건 중앙 {S.median(map(amt,yr))} ({(m/S.median(map(amt,yr))-1)*100:.1f}%)')
    print('   요즘 거래:', '; '.join(f"{d(r)} {r['aptNm'][-3:]} {r['floor']}층 {r['excluUseAr']} {amt(r)}" for r in sorted(rec, key=d)))
    p21 = max([r for r in X if r['dealYear']=='2021'], key=amt)
    print(f'   2021 최고 {amt(p21)} 대비 요즘 중앙 {(m/amt(p21)-1)*100:.1f}% · 요즘 최저 {min(map(amt,rec))} 대비 {(min(map(amt,rec))/amt(p21)-1)*100:.1f}%')
print('\n== 월별 거래 건수(1~4단지 전 평형, 해제 뺌) 2025-01~')
mc = collections.Counter(ym(r) for r in M if r['dealYear'] >= '2025')
print(' '.join(f'{k}:{v}' for k, v in sorted(mc.items())))
print('2025 1~10월', sum(v for k, v in mc.items() if k < '2025-11'), '· 2025-11~12', sum(v for k, v in mc.items() if '2025-11' <= k <= '2025-12'), '· 2026 1~11월', sum(v for k, v in mc.items() if k.startswith('2026')))
print('연도별', sorted(collections.Counter(r['dealYear'] for r in M).items()))
print('해제 연도별', sorted(collections.Counter(r['dealYear'] for r in cancel).items()))
dg = collections.Counter(r.get('dealingGbn') for r in M if r['dealYear']=='2026'); print('2026 거래유형', dg)
