# SP-1 1차 값: 미래에셋 TIGER 상품 화면의 기준가 수익률 곡선 (youtube-loop 2026-12-17)
import sys, json
from playwright.sync_api import sync_playwright
sys.stdout.reconfigure(encoding='utf-8')
U='https://investments.miraeasset.com/tigeretf/ko/product/'
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(); out={}
    pg.goto(U+'search/detail/index.do?ksdFund=KR7360750004',timeout=60000)
    for isin,start in [('KR7360750004','20211216'),('KR7360750004','20231216'),('KR7448290007','20231216')]:
        d=pg.request.post(f'{U}chart/prdct-profit-list.ajax?ksdFund={isin}&strtDt={start}&endDt=20261216&period=').json()['rtnData']
        if not d: print(isin,start,'빈 값'); continue
        out[f'{isin}_{start}']=d; z=d[-1]
        print(isin,d[0]['jongName'],d[0]['wkdate'],z['wkdate'],'nav',z['nav'],'prc',z['prc'],'jisu',z['jisu'])
    json.dump(out,open('raw/tiger_profit_1217.json','w',encoding='utf-8'),ensure_ascii=False)
    b.close()
