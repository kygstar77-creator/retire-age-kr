"""12/16 칸 후보 검증용 1차 계산(youtube-loop 12/8): 나스닥100 하루 값으로 3배·2배를 다시 만들어 실제 TQQQ·QLD와 대조(Yahoo 일봉 = 2차, 검증용)"""
import json, datetime as dt, sys
sys.stdout.reconfigure(encoding='utf-8')
def load(s, adj=True):
    r=json.load(open(f'yh_{s}_1208.json',encoding='utf-8'))['chart']['result'][0]
    a=r['indicators']['adjclose'][0]['adjclose'] if adj else r['indicators']['quote'][0]['close']
    return [(dt.datetime.fromtimestamp(t,dt.UTC).date(),x) for t,x in zip(r['timestamp'],a) if x]
N=load('NDX',False); T=dict(load('TQQQ')); Q2=dict(load('QLD'))
print('NDX', N[0][0], N[-1][0], len(N)); print('TQQQ', min(T), max(T))
def sim(k, fee=0.0095):
    v=[1.0]; 
    for i in range(1,len(N)): v.append(v[-1]*max(0.0,1+k*(N[i][1]/N[i-1][1]-1)-fee/252))
    return dict(zip([d for d,_ in N],v))
S3,S2,S1=sim(3),sim(2),sim(1,0)
def mult(S,a,b):
    ks=sorted(S); a=min(k for k in ks if k>=a); b=max(k for k in ks if k<=b); return S[b]/S[a],a,b
last=N[-1][0]
t0=min(T)
for nm,S in (('1배',S1),('2배',S2),('3배',S3)):
    print(nm,'2010-02-11~끝', round(mult(S,t0,last)[0],1))
print('실제 TQQQ', round(T[max(T)]/T[t0],1),'· 실제 QLD 같은 날부터', round(Q2[max(Q2)]/Q2[min(k for k in Q2 if k>=t0)],1))
# 고점 낙폭·본전 걸린 날
def dd(S,start):
    ks=[k for k in sorted(S) if k>=start]; pk=S[ks[0]];pkd=ks[0];worst=0;wd=None
    for k in ks:
        if S[k]>pk: pk=S[k];pkd=k
        x=S[k]/pk-1
        if x<worst: worst=x;wd=(pkd,k)
    return worst,wd
for nm,S in (('1배',S1),('2배',S2),('3배',S3)):
    w,(p,b)=dd(S,dt.date(1985,10,1)); 
    rec=next((k for k in sorted(S) if k>b and S[k]>=S[p]),None)
    print(nm,'최대낙폭',f'{w:.1%}',p,b,'본전',rec)
for st in (dt.date(1999,3,10),dt.date(2000,3,10),dt.date(2007,10,31),dt.date(2021,11,19)):
    for nm,S in (('1배',S1),('3배',S3)):
        ks=[k for k in sorted(S) if k>=st]; base=S[ks[0]]
        rec=next((k for k in ks[1:] if S[k]>=base),None); lo=min(S[k] for k in ks)/base
        print(st,nm,'최저',f'{lo:.1%}','본전',rec,'지금배수',round(S[last]/base,2))
