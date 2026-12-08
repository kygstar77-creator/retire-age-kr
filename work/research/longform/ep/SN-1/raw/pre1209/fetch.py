import json, urllib.request, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import sys; sys.path.insert(0, r'C:/Users/강영준/Documents/GitHub/retire-age-kr/work'); import apis; k = apis.key('fred')
for s, start in (('NASDAQ100','1985-12-01'),('DEXKOUS','1985-12-01'),('SP500','2016-01-01')):
    try:
        u = f'https://api.stlouisfed.org/fred/series/observations?series_id={s}&api_key={k}&file_type=json&observation_start={start}'
        d = json.load(urllib.request.urlopen(u, timeout=90))
        with open(f'fred_{s}.csv','w') as f:
            f.write('observation_date,'+s+'\n')
            for o in d['observations']: f.write(f"{o['date']},{o['value']}\n")
        print(s, len(d['observations']), d['observations'][-3:])
    except Exception as e: print(s, 'ERR', type(e).__name__)
for s in ('%5EGSPC','QQQ','SPY'):
    try:
        r = urllib.request.Request(f'https://query1.finance.yahoo.com/v8/finance/chart/{s}?interval=1mo&range=max', headers={'User-Agent':'Mozilla/5.0'})
        b = urllib.request.urlopen(r, timeout=60).read(); open(f'yh_{s.replace("%5E","")}.json','wb').write(b); print(s, len(b))
    except Exception as e: print(s, 'ERR', type(e).__name__)
try:
    print('shiller', urllib.request.urlopen('http://www.econ.yale.edu/~shiller/data.htm', timeout=40).status)
except Exception as e: print('shiller ERR', type(e).__name__)
