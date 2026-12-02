import urllib.request, json, sys
UA={'User-Agent':'Mozilla/5.0'}
for t in ['QYLD','XYLD','QQQ','SPY','JEPI']:
    u=f'https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1=1356998400&period2=9999999999&interval=1d&events=div%7Csplit'
    for k in range(4):
        try: d=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read(); break
        except Exception as e: print(t,'다시',k,e)
    open(f'raw/{t}.json','wb').write(d)
    j=json.loads(d)['chart']['result'][0]
    ts=j['timestamp']; print(t,len(ts),j['meta'].get('firstTradeDate'),len(j.get('events',{}).get('dividends',{})), j.get('events',{}).get('splits'))
