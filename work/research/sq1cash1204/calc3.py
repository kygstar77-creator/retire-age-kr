# 같은 날짜(11/30) 5년 간격 비교 — 2차 이해 시험에서 '분배금 2021→2025 vs 주가 2021.11→2026.11 기간이 다르다'(3/3) 지적 → 기간 맞춤
# 최근 1년 = 11/30 직전 365일 안 배당락. SCHD는 Yahoo(셋째 자리 반올림, 분할 반영), QQQ는 나스닥 API(다섯째 자리)
import json, datetime, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
D = lambda x: datetime.datetime.fromtimestamp(x, datetime.UTC).date()
def yahoo(t):
    r = json.load(open(f'raw/{t}_yahoo_10y.json', encoding='utf-8'))['chart']['result'][0]
    return sorted((D(int(k)), v['amount']) for k, v in r['events']['dividends'].items()), [D(x) for x in r['timestamp']], r['indicators']['quote'][0]['close']
def nas():
    rows = json.load(open('raw/QQQ_nasdaq_div.json', encoding='utf-8'))['data']['dividends']['rows']
    return sorted((datetime.datetime.strptime(r['exOrEffDate'], '%m/%d/%Y').date(), float(r['amount'].strip('$'))) for r in rows)
out = []
for t in ['SCHD', 'QQQ']:
    ydiv, ts, c = yahoo(t)
    div = ydiv if t == 'SCHD' else nas()
    v = {}
    for end in (datetime.date(2021, 11, 30), datetime.date(2026, 11, 30)):
        s = sum(a for d, a in div if end - datetime.timedelta(days=365) < d <= end)
        i = max(j for j, d in enumerate(ts) if d <= end)
        v[end.year] = (s, c[i])
    (s1, p1), (s2, p2) = v[2021], v[2026]
    out.append(f'{t} 11/30 최근1년 1주 분배금 {s1:.4f}→{s2:.4f} {(s2/s1-1)*100:+.1f}% · 종가 {p1:.2f}→{p2:.2f} {(p2/p1-1)*100:+.1f}% · 그때 분배율 {s1/p1*100:.2f}% → 지금 {s2/p2*100:.2f}%')
open('calc3_out_1201.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
