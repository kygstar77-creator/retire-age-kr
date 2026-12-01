# 코스피 지수 12월 수익률(11월 마지막 거래일 종가 → 12월 마지막 거래일 종가), 야후 ^KS11 월봉·일봉
import json, urllib.request, datetime, os, sys
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__))
url = 'https://query1.finance.yahoo.com/v8/finance/chart/%5EKS11?period1=852076800&period2=' + str(int(datetime.datetime.now().timestamp())) + '&interval=1d'
raw = os.path.join(H, 'raw', 'KS11_1d.json')
if not os.path.exists(raw):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    open(raw, 'wb').write(urllib.request.urlopen(req, timeout=30).read())
r = json.load(open(raw, encoding='utf-8'))['chart']['result'][0]
ts, cl = r['timestamp'], r['indicators']['quote'][0]['close']
last = {}  # (y,m) -> 그 달 마지막 거래일 종가
for t, c in zip(ts, cl):
    if c is None: continue
    d = datetime.datetime.fromtimestamp(t + 9 * 3600, datetime.timezone.utc).date()
    last[(d.year, d.month)] = (d, c)
rows = []
for y in range(1997, 2026):
    if (y, 11) in last and (y, 12) in last:
        a, b = last[(y, 11)], last[(y, 12)]
        rows.append((y, a[0], a[1], b[0], b[1], (b[1] / a[1] - 1) * 100))
up = [x for x in rows if x[5] > 0]
print(f'12월 표본 {len(rows)}해({rows[0][0]}~{rows[-1][0]}) · 오른 해 {len(up)} · 내린 해 {len(rows)-len(up)}')
s = sorted(x[5] for x in rows); m = s[len(s)//2] if len(s) % 2 else (s[len(s)//2-1] + s[len(s)//2]) / 2
print(f'12월 중앙 {m:+.2f}% · 평균 {sum(s)/len(s):+.2f}% · 최고 {max(rows,key=lambda x:x[5])[0]} {max(s):+.2f}% · 최저 {min(rows,key=lambda x:x[5])[0]} {min(s):+.2f}%')
# 다른 달과 견줌(오른 해 비율)
for mo in range(1, 13):
    pm = (lambda y: (y - 1, 12) if mo == 1 else (y, mo - 1))
    v = [(last[(y, mo)][1] / last[pm(y)][1] - 1) * 100 for y in range(1998, 2026) if (y, mo) in last and pm(y) in last]
    print(f'{mo:2d}월 {len(v)}해 오른 해 {sum(1 for x in v if x>0)} ({sum(1 for x in v if x>0)/len(v)*100:.0f}%) 평균 {sum(v)/len(v):+.2f}%')
for x in rows: print(f'{x[0]} {x[1]} {x[2]:.2f} → {x[3]} {x[4]:.2f} {x[5]:+.2f}%')
print('마지막 데이터', max(last.values())[0], f'{max(last.values())[1]:.2f}')
