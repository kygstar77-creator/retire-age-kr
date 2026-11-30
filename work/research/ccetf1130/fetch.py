import urllib.request, json, sys
UA={'User-Agent':'Mozilla/5.0'}
for t in ['QYLD','XYLD','QQQ','SPY','JEPI']:
    u=f'https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1=1356998400&period2=1796000000&interval=1d&events=div%7Csplit'
    d=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read()
    open(f'raw/{t}.json','wb').write(d)
    j=json.loads(d)['chart']['result'][0]
    ts=j['timestamp']; print(t,len(ts),j['meta'].get('firstTradeDate'),len(j.get('events',{}).get('dividends',{})), j.get('events',{}).get('splits'))
