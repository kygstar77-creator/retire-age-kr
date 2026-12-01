"""krw2022pair1205 자료 받기(12/2): ECOS 731Y001 원/달러 매매기준율 일별 + 야후 월별 수정종가(QQQ, 133690.KS TIGER 미국나스닥100, 304940.KS KODEX 미국나스닥100선물(H))"""
import json, os, sys, urllib.request
sys.path.insert(0, os.path.abspath('../../'))
import apis
k=apis.key('ecos')
rows=[]
for a,b in [('20111001','20191231'),('20200101','20261202')]:
    u=f'https://ecos.bok.or.kr/api/StatisticSearch/{k}/json/kr/1/5000/731Y001/D/{a}/{b}/0000001'
    rows+=apis._j(u,t=60)['StatisticSearch']['row']
json.dump(rows,open('raw/ecos_usdkrw_1202.json','w',encoding='utf-8'),ensure_ascii=False)
print('ECOS',len(rows),rows[0]['TIME'],rows[-1]['TIME'],rows[-1]['DATA_VALUE'])
for t in ['QQQ','133690.KS','304940.KS']:
    u=f'https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1=1293840000&period2=1796000000&interval=1mo&events=div'
    r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
    open(f'raw/{t}_1mo_1202.json','wb').write(r)
    d=json.loads(r)['chart']['result'][0]
    print(t,len(d['timestamp']),d['meta'].get('longName'),d['meta'].get('firstTradeDate'))
