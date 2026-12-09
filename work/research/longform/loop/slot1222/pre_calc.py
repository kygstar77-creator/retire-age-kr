# 국내상장 S&P500 ETF: 같은 날 넣은 돈이 지금 얼마(분배 반영 adjclose, 야후 2차) — 12/22 칸 주제 검증용
import json,urllib.request,datetime as dt,sys
codes=sys.argv[1:] or ['360750','379800','360200','379780','433330','448290','449180','368590','453330','429760']
H={'User-Agent':'Mozilla/5.0'}
res={}
for c in codes:
    u=f'https://query1.finance.yahoo.com/v8/finance/chart/{c}.KS?range=10y&interval=1d&events=div'
    try: j=json.load(urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=20))['chart']['result'][0]
    except Exception as e: print(c,'ERR',e); continue
    m=j['meta']; ts=j['timestamp']; adj=j['indicators']['adjclose'][0]['adjclose']; cl=j['indicators']['quote'][0]['close']
    s=[(dt.datetime.fromtimestamp(t).date(),a,b) for t,a,b in zip(ts,adj,cl) if a]
    res[c]=dict(name=m.get('longName') or m.get('shortName'),s=s)
    print(c,res[c]['name'],s[0][0],s[-1][0],len(s))
json.dump({c:dict(name=v['name'],s=[(str(d),a,b) for d,a,b in v['s']]) for c,v in res.items()},open('px_1209.json','w',encoding='utf-8'),ensure_ascii=False)
# 공통 시작일부터 1천만원
for start in ['2021-08-10','2023-11-01','2025-12-01']:
    print('== start',start)
    for c,v in res.items():
        s=[x for x in v['s'] if str(x[0])>=start]
        if not s or str(s[0][0])>(dt.date.fromisoformat(start)+dt.timedelta(days=10)).isoformat(): continue
        a0=s[0][1]; a1=s[-1][1]; c0=s[0][2]; c1=s[-1][2]
        print(f'  {c} {v["name"][:28]:28} {s[0][0]}→{s[-1][0]} adj x{a1/a0:.4f} = {1000*a1/a0:,.0f}만원 · 가격만 x{c1/c0:.4f}')
