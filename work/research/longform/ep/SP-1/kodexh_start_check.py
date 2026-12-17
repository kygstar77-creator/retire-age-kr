# KODEX(H) 3년 시작일 확인: 운용사 API yieldYear3 40.84(기준가)·clsYieldYear3 37.16(종가)과 엑셀 값 맞대기
import pandas as pd
d=pd.read_excel('raw/kodexh_excel_1218.bin',header=None).iloc[4:,[0,1,5]]
d.columns=['dt','cls','nav']; d['dt']=d['dt'].astype(str); d=d.set_index('dt')
e=d.loc['20261216']
for s in ['20231214','20231215','20231218','20231219']:
    if s in d.index:
        r=d.loc[s]; print(s,'종가 %+.2f%%'%((float(e.cls)/float(r.cls)-1)*100),'기준가 %+.2f%%'%((float(e.nav)/float(r.nav)-1)*100))
