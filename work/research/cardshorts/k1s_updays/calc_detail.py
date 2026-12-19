# 상승 상위 날 앞뒤 종가·하루 변화 (kospi_ecos_1219.json)
import json
rows=json.load(open('kospi_ecos_1219.json')); d={t:i for i,(t,v) in enumerate(rows)}
for t in ['20260304','20260305','20260728','20260729','20260730','20260731','20081024','20081028','20081030','20200319','20200323','20200324','20260608','20260609']:
  i=d[t]; print(t,rows[i][1],f"{(rows[i][1]/rows[i-1][1]-1)*100:+.2f}%")
print('마지막 날',rows[-1][0],'첫날',rows[0][0],'일수',len(rows))
