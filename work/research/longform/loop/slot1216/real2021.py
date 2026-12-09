import json,datetime as d
def load(t):
    j=json.load(open(f'yh_{t}_1208.json',encoding='utf-8')); r=j['chart']['result'][0]
    return {d.datetime.fromtimestamp(a,d.timezone.utc).date().isoformat():v for a,v in zip(r['timestamp'],r['indicators']['adjclose'][0]['adjclose']) if v}
print('# 실제 상품 수정 종가(Yahoo) 2021-11-19 시작 — real2021.py (youtube-loop 12/9 심사 2차 뒤)')
for t in ['QQQ','QLD','TQQQ']:
    s=load(t); ks=sorted(k for k in s if k>='2021-11-19'); b=s[ks[0]]
    mn=min(ks,key=lambda k:s[k]); last=ks[-1]
    be=next((k for k in ks if k>mn and s[k]>=b),None)
    print(t,'시작',ks[0],'최저',mn,round(s[mn]/b*100,1),'%','지금',last,round(s[last]/b,2),'배','본전',be)
