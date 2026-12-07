"""다시 만든 3배·2배에 '연 추가 비용'을 더해 실제 TQQQ·QLD 2010-02-11~끝 배수에 맞춤 → 1985년부터 다시 셈(youtube-loop 12/8)"""
import json,datetime as dt,sys
sys.stdout.reconfigure(encoding='utf-8')
src=open('pre_calc.py',encoding='utf-8').read().split('S3,S2,S1')[0]
exec(src)
t0=min(T); last=N[-1][0]
def simc(k,cost):
    v=[1.0]
    for i in range(1,len(N)): v.append(v[-1]*max(0.0,1+k*(N[i][1]/N[i-1][1]-1)-cost/252))
    return dict(zip([d for d,_ in N],v))
def m(S,a,b):
    ks=sorted(S); a=min(k for k in ks if k>=a); return S[b]/S[a]
res={}
for k,target,nm in ((3,T[max(T)]/T[t0],'3배'),(2,Q2[max(Q2)]/Q2[min(x for x in Q2 if x>=t0)],'2배')):
    lo,hi=0.0,0.2
    for _ in range(40):
        c=(lo+hi)/2; v=m(simc(k,c),t0,last)
        lo,hi=(c,hi) if v>target else (lo,c)
    res[nm]=c; print(nm,'실제',round(target,1),'맞춘 연비용',f'{c:.2%}')
S1=simc(1,0); S2=simc(2,res['2배']); S3=simc(3,res['3배'])
for st in (dt.date(1999,3,10),dt.date(2000,3,10),dt.date(2007,10,31),dt.date(2021,11,19)):
    for nm,S in (('1배',S1),('2배',S2),('3배',S3)):
        ks=[k for k in sorted(S) if k>=st]; base=S[ks[0]]
        lod=min(ks,key=lambda k:S[k]); rec=next((k for k in ks if k>lod and S[k]>=base),None)
        print(st,nm,'최저',f'{S[lod]/base:.1%}',lod,'본전',rec,'지금배수',round(S[last]/base,2))
