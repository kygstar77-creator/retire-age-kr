# KODEX 미국S&P500 엑셀 기준가(분배 안 넣은 값)로 5년·3년 시작일 확인 — 화면 yieldYear5 76.00(분배 재투자)과 맞대기
import pandas as pd, sys
sys.stdout.reconfigure(encoding='utf-8')
d=pd.read_excel('raw/kodex_excel_1217.bin',header=None).iloc[4:,[0,1,5]]
d.columns=['dt','close','nav']; d['dt']=d['dt'].astype(int).astype(str); d=d.set_index('dt')
end=d.loc['20261216']
for start in ['20211215','20211216','20211217','20231215','20231218']:
    if start in d.index:
        s=d.loc[start]; print(start,'nav',s.nav,'→',end.nav,'가격만 %.2f%%'%((end.nav/s.nav-1)*100),'종가 %.2f%%'%((end.close/s.close-1)*100))
