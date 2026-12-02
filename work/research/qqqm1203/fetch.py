import json, urllib.request, time
UA={'User-Agent':'Mozilla/5.0'}
for t in ['QQQ','QQQM']:
    u=f'https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1=1602460800&period2={int(time.time())}&interval=1d&events=div'
    d=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30))
    json.dump(d,open(f'raw/{t}_1202.json','w'))
    r=d['chart']['result'][0]; ts=r['timestamp']
    print(t,len(ts),time.strftime('%Y-%m-%d',time.gmtime(ts[0])),time.strftime('%Y-%m-%d',time.gmtime(ts[-1])),len(r.get('events',{}).get('dividends',{})))
