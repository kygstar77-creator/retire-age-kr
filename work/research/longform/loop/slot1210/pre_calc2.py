"""참모 확인 1: 가격지수(배당 빠짐) ^GSPC vs ^NDX, 1985-10~ 모든 달 시작 10년 (Yahoo 월봉 close, 2차)"""
import json, datetime as dt
def load(s):
    r=json.load(open(f'yh_{s}_1202.json',encoding='utf-8'))['chart']['result'][0]
    o={}
    for t,a in zip(r['timestamp'],r['indicators']['quote'][0]['close']):
        if a is None: continue
        d=dt.datetime.fromtimestamp(t,dt.UTC); o[(d.year,d.month)]=a
    return o
S,N=load('GSPC'),load('NDX'); ms=[m for m in sorted(N) if m in S]
print('공통 달',ms[0],ms[-1],len(ms))
for H in (5,10,15):
    n=H*12; w=[(ms[i],N[ms[i+n]]/N[ms[i]]>S[ms[i+n]]/S[ms[i]]) for i in range(len(ms)-n)]
    pre=[x for x in w if x[0]<(1999,4)]
    print(f'{H}년 {len(w)}번 중 NDX 더 남음 {sum(x[1] for x in w)} · 그중 1999-04 전 시작 {len(pre)}번 중 NDX {sum(x[1] for x in pre)}')
