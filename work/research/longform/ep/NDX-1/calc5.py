# NDX-1 올리기 전 확인 (youtube-loop 2026-12-03 00시) — '지금' 줄 다시 셈. FRED NASDAQ100 1203판 · ECOS 731Y001 1203판
import csv, json, sys, datetime as dt
sys.stdout.reconfigure(encoding='utf-8')
r = [(dt.date.fromisoformat(a), float(b)) for a, b in csv.reader(open('fred_NASDAQ100_1203.csv')) if a[:1].isdigit() and b not in ('', '.')]
old = {dt.date.fromisoformat(a): float(b) for a, b in csv.reader(open('fred_NASDAQ100_1127.csv')) if a[:1].isdigit() and b not in ('', '.')}
diff = [(d, old[d], v) for d, v in r if d in old and abs(old[d]-v) > 1e-6]
print('1127판과 값 다른 날', len(diff), diff[:5])
pk = max(r, key=lambda x: x[1]); print('역대 최고 종가', pk)
after = [x for x in r if x[0] > pk[0]]; lo = min(after, key=lambda x: x[1]); last = r[-1]
print('고점 뒤 가장 낮은 종가', lo, f'{(lo[1]/pk[1]-1)*100:.1f}%', (lo[0]-pk[0]).days, '일째')
print('마지막 종가', last, f'{(last[1]/pk[1]-1)*100:.1f}%', (last[0]-pk[0]).days, '일째 · 고점까지', f'+{(pk[1]/last[1]-1)*100:.1f}%')
print('11/20 뒤 종가', [(d.isoformat(), v, f'{(v/pk[1]-1)*100:.1f}%') for d, v in r if d > lo[0]])
e = {x['TIME']: float(x['DATA_VALUE']) for x in json.load(open('raw/ecos_731Y001_usd_1203.json', encoding='utf-8'))}
def krw(d): return dict(r)[d] * e[d.strftime('%Y%m%d')]
kr = [(d, v * e[d.strftime('%Y%m%d')]) for d, v in r if d.strftime('%Y%m%d') in e]
kpk = max(kr, key=lambda x: x[1]); print('원화 고점', kpk[0], round(kpk[1]))
for d in (dt.date(2026, 11, 20), dt.date(2026, 11, 25), last[0]):
    if d.strftime('%Y%m%d') in e: print('원화', d, f'{(krw(d)/kpk[1]-1)*100:.1f}%', '환율', e[d.strftime('%Y%m%d')])
print('달러 고점 날부터 원화', last[0], f'{(krw(last[0])/krw(pk[0])-1)*100:.1f}%')
