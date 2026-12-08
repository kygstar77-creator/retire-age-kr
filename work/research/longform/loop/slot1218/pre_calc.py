"""12/18 칸 후보(SCHD) 1차 계산(youtube-loop 12/8): 가격만 vs 배당 다시 넣음, 상장 뒤 아무 날 시작 보유 기간별 결과 (Yahoo = 2차, 검증용)"""
import json,datetime as dt,sys,bisect,statistics
sys.stdout.reconfigure(encoding='utf-8')
r=json.load(open('yh_SCHD_1208.json',encoding='utf-8'))['chart']['result'][0]
D=[dt.datetime.fromtimestamp(t,dt.UTC).date() for t in r['timestamp']]
C=r['indicators']['quote'][0]['close']; A=r['indicators']['adjclose'][0]['adjclose']
P=[(d,c,a) for d,c,a in zip(D,C,A) if c and a]
dv=sorted((dt.datetime.fromtimestamp(int(k),dt.UTC).date(),v['amount']) for k,v in r.get('events',{}).get('dividends',{}).items())
print('SCHD',P[0][0],P[-1][0],len(P),'배당',len(dv),'번',dv[0],dv[-1])
# 연도별 배당 합 (주식분할 2024-10 3:1 — Yahoo 배당은 분할 조정값인지 확인 필요)
yr={}
for d,a in dv: yr[d.year]=yr.get(d.year,0)+a
print('연 배당 합',{k:round(v,4) for k,v in yr.items()})
# 가격 고점·지금
pk=max(P,key=lambda x:x[1]); last=P[-1]
print('종가 최고',pk[0],round(pk[1],2),'지금',last[0],round(last[1],2),f'{last[1]/pk[1]-1:.1%}')
for y in (2021,2022,2023,2024,2025,2026):
    xs=[p for p in P if p[0].year==y]
    if xs: print(y,'첫',xs[0][0],round(xs[0][1],2),'끝',xs[-1][0],round(xs[-1][1],2),'가격',f'{xs[-1][1]/xs[0][1]-1:.1%}','배당포함',f'{xs[-1][2]/xs[0][2]-1:.1%}')
ks=[p[0] for p in P]; Cl=dict((p[0],p[1]) for p in P); Ad=dict((p[0],p[2]) for p in P)
for yrs in (1,3,5,10):
    pr=[];tr=[];neg_p=neg_t=0
    for a in ks:
        b=dt.date(a.year+yrs,a.month,min(a.day,28)); j=bisect.bisect_left(ks,b)
        if j>=len(ks): break
        e=ks[j]; x=Cl[e]/Cl[a]-1; y=Ad[e]/Ad[a]-1; pr.append(x); tr.append(y); neg_p+=x<0; neg_t+=y<0
    n=len(pr); print(f'{yrs}년 표본 {n} 가격만 중앙 {statistics.median(pr):.1%} 손해 {neg_p/n:.1%} | 배당 다시 넣음 중앙 {statistics.median(tr):.1%} 손해 {neg_t/n:.1%}')
# 최근 고점에서 산 사람
for st in (pk[0],dt.date(2022,3,29),dt.date(2024,11,27)):
    a=ks[bisect.bisect_left(ks,st)]
    print('시작',a,'가격만',f'{Cl[last[0]]/Cl[a]-1:.1%}','배당포함',f'{Ad[last[0]]/Ad[a]-1:.1%}')
