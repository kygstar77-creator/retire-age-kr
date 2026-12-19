# 2026 한 해 결산 사전 셈 재료 — Yahoo chart(일봉+분배금). 12/30 종가로 올리기 전 다시 받는다.
import json,urllib.request,time
SYMS={'069500.KS':'KODEX 200','360750.KS':'TIGER 미국S&P500','133690.KS':'TIGER 미국나스닥100','^KS11':'코스피 지수','122630.KS':'KODEX 레버리지'}
for s in SYMS:
    u=f'https://query1.finance.yahoo.com/v8/finance/chart/{s}?range=2y&interval=1d&events=div'
    r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
    open(f'yh_{s.replace("^","")}_1219.json','wb').write(r); time.sleep(1)
    print(s,len(r))
