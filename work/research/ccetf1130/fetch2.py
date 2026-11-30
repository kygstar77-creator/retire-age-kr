import urllib.request, json
H={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36','Accept':'application/json'}
def get(u,f):
    try:
        d=urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=25).read(); open('raw/'+f,'wb').write(d); print('OK',f,len(d))
    except Exception as e: print('FAIL',f,e)
for t in ['QYLD','XYLD','QQQ','SPY']:
    get(f'https://api.nasdaq.com/api/quote/{t}/dividends?assetclass=etf',f'nq_div_{t}.json')
    for a,b in [('2016-11-28','2016-11-29'),('2026-11-25','2026-11-27'),('2021-11-29','2021-11-30'),('2023-11-27','2023-11-28')]:
        get(f'https://api.nasdaq.com/api/quote/{t}/historical?assetclass=etf&fromdate={a}&todate={b}&limit=5',f'nq_hist_{t}_{a}.json')
get('https://www.globalxetfs.com/funds/qyld/','gx_qyld.html')
get('https://www.globalxetfs.com/funds/xyld/','gx_xyld.html')
