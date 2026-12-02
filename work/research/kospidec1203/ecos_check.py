# 한국은행 ECOS 802Y001(주식시장 일별) 코스피 — 야후 ^KS11 월말 종가 대조 — 12/2 write
import sys, os, json, datetime
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.stdout.reconfigure(encoding='utf-8')
import apis
rows = apis.ecos('802Y001', 'D', '19971101', '20261201', '0001000', n=100000)
json.dump(rows, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw', 'ecos_802Y001_kospi.json'), 'w', encoding='utf-8'), ensure_ascii=False)
last = {}
for t, v, _ in rows:
    last[(int(t[:4]), int(t[4:6]))] = (t, float(v))
print('ECOS 건수', len(rows), '첫', rows[0][:2], '끝', rows[-1][:2])
H = os.path.dirname(os.path.abspath(__file__))
r = json.load(open(os.path.join(H, 'raw', 'KS11_1d.json'), encoding='utf-8'))['chart']['result'][0]
yl = {}
for t, c in zip(r['timestamp'], r['indicators']['quote'][0]['close']):
    if c is None: continue
    d = datetime.datetime.fromtimestamp(t + 9 * 3600, datetime.timezone.utc).date(); yl[(d.year, d.month)] = (d, c)
bad = 0
for y in range(1998, 2026):
    for m in (11, 12):
        e, k = last.get((y, m)), yl.get((y, m))
        if not e or abs(e[1] - k[1]) > 0.06:
            bad += 1; print('다름', y, m, e, k)
    de = (last[(y, 12)][1] / last[(y, 11)][1] - 1) * 100
    print(y, '12월 ECOS', f'{de:+.2f}%', last[(y, 12)][0])
print('다른 곳', bad)
for k in [(2026, 10), (2026, 11)]: print(k, last.get(k))
print('12/1', [x for x in rows if x[0] >= '20261127'])
