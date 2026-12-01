# sq1cash1204 원자료 받기 — 나스닥 배당 API(지급일 포함) + Yahoo 일봉(종가·분할 반영 분배) · 2026-12-01 firemap-write
import sys, os, json, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
H = {'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'}
def j(u): return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=30))
os.makedirs('raw', exist_ok=True)
for s in ('SCHD', 'QQQ'):
    for ac in ('etf', 'stocks'):
        try:
            d = j(f'https://api.nasdaq.com/api/quote/{s}/dividends?assetclass={ac}')
            rows = (((d or {}).get('data') or {}).get('dividends') or {}).get('rows') or []
            if rows:
                json.dump(d, open(f'raw/{s}_nasdaq_div.json', 'w', encoding='utf-8'), ensure_ascii=False); print(s, 'nasdaq', ac, len(rows)); break
        except Exception as e: print(s, ac, 'ERR', e)
    d = j(f'https://query1.finance.yahoo.com/v8/finance/chart/{s}?range=10y&interval=1d&events=div%7Csplit')
    json.dump(d, open(f'raw/{s}_yahoo_10y.json', 'w', encoding='utf-8')); print(s, 'yahoo', len(d['chart']['result'][0]['timestamp']))
