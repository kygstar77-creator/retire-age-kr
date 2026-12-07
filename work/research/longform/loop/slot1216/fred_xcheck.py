"""^NDX 둘째 출처: FRED NASDAQ100(원 자료 Nasdaq) ↔ Yahoo ^NDX 종가 대조 + FRED만으로 보유 기간 비율 다시 셈 (youtube-loop 12/8)"""
import json,sys,datetime as dt,bisect,io,contextlib
sys.stdout.reconfigure(encoding='utf-8')
F={dt.date.fromisoformat(o['date']):float(o['value']) for o in json.load(open('fred_NASDAQ100_1208.json',encoding='utf-8'))['observations'] if o['value'] not in ('.','')}
src=open("calib.py",encoding="utf-8").read().split("for st in")[0]; exec(src)
Y=dict(N)
com=sorted(set(F)&set(Y)); d=[abs(Y[k]/F[k]-1) for k in com]
print('FRED',min(F),max(F),len(F),'· Yahoo',min(Y),max(Y),len(Y))
print('같은 날',len(com),'종가 차 최대',f'{max(d):.4%}','0.1% 넘는 날',sum(x>0.001 for x in d))
big=[(k,Y[k],F[k]) for k,x in zip(com,d) if x>0.001][:10]; print('예',big)
print('Yahoo에만 있는 날',len(set(Y)-set(F)),'FRED에만',len(set(F)-set(Y)))
# FRED로 다시 셈(비용은 calib 맞춘 값 그대로)
NF=sorted(F.items())
def simc(k,cost):
    v=[1.0]
    for i in range(1,len(NF)): v.append(v[-1]*max(0.0,1+k*(NF[i][1]/NF[i-1][1]-1)-cost/252))
    return dict(zip([a for a,_ in NF],v))
A1=simc(1,0);A2=simc(2,res['2배']);A3=simc(3,res['3배']); ks=sorted(A1)
for yrs in (10,20):
    n=l3=l3loss=0
    for a in ks:
        b=dt.date(a.year+yrs,a.month,min(a.day,28)); j=bisect.bisect_left(ks,b)
        if j>=len(ks): break
        e=ks[j]; n+=1; r3=A3[e]/A3[a]; l3+=r3<A1[e]/A1[a]; l3loss+=r3<1
    print(f'FRED {yrs}년 표본 {n} 3배<1배 {l3/n:.1%} 3배 원금 밑 {l3loss/n:.1%}')
for yrs in (10,):
    n=l3=0
    for a in ks:
        if a<dt.date(2010,2,11): continue
        b=dt.date(a.year+yrs,a.month,min(a.day,28)); j=bisect.bisect_left(ks,b)
        if j>=len(ks): break
        e=ks[j]; n+=1; l3+=A3[e]/A3[a]<A1[e]/A1[a]
    print(f'FRED 2010-02-11 뒤 {yrs}년 표본 {n} 3배<1배 {l3/n:.1%}')
last=max(ks)
for st in (dt.date(2000,3,10),dt.date(2021,11,19)):
    s=min(k for k in ks if k>=st)
    print('FRED',st,'지금배수 1·2·3배',*(round(S[last]/S[s],2) for S in (A1,A2,A3)),'끝',last)
# 같은 기간(1986-01-02~2026-11-27)으로 두 출처를 나란히
print('-- 같은 기간 1986-01-02~2026-11-27, 두 출처 나란히')
def rows(series):
    ks=sorted(k for k in series if dt.date(1986,1,2)<=k<=dt.date(2026,11,27)); NN=[(k,series[k]) for k in ks]
    def sm(kk,c):
        v=[1.0]
        for i in range(1,len(NN)): v.append(v[-1]*max(0.0,1+kk*(NN[i][1]/NN[i-1][1]-1)-c/252))
        return dict(zip(ks,v))
    B1=sm(1,0);B3=sm(3,res['3배']); out=[]
    for yrs in (10,20):
        n=l3=ll=0
        for a in ks:
            b=dt.date(a.year+yrs,a.month,min(a.day,28)); j=bisect.bisect_left(ks,b)
            if j>=len(ks): break
            e=ks[j]; n+=1; r3=B3[e]/B3[a]; l3+=r3<B1[e]/B1[a]; ll+=r3<1
        out.append(f'{yrs}년 n{n} 3배<1배 {l3/n:.1%} 3배원금밑 {ll/n:.1%}')
    return out
print('Yahoo',rows(Y)); print('FRED ',rows(F))
print('-- FRED로 대본 숫자 나머지')
for nm,S in (('1배',A1),('2배',A2),('3배',A3)):
    pk=0;mdd=0
    for k in ks:
        pk=max(pk,S[k]); mdd=min(mdd,S[k]/pk-1)
    print(nm,'최대낙폭',f'{mdd:.1%}')
for yrs in (10,20):
    n=x=l1=0
    for a in ks:
        b=dt.date(a.year+yrs,a.month,min(a.day,28)); j=bisect.bisect_left(ks,b)
        if j>=len(ks): break
        e=ks[j]; n+=1; x+=A3[e]/A3[a]<A2[e]/A2[a]; l1+=A1[e]/A1[a]<1
    print(f'{yrs}년 3배<2배 {x/n:.1%} 1배 원금밑 {l1/n:.1%}')
for yrs in (1,5):
    n=l3=0
    for a in ks:
        if a<dt.date(2010,2,11): continue
        b=dt.date(a.year+yrs,a.month,min(a.day,28)); j=bisect.bisect_left(ks,b)
        if j>=len(ks): break
        e=ks[j]; n+=1; l3+=A3[e]/A3[a]<A1[e]/A1[a]
    print(f'2010 뒤 {yrs}년 3배<1배 {l3/n:.1%}')
for st in (dt.date(2000,3,10),dt.date(2007,10,31),dt.date(2021,11,19)):
    s=min(k for k in ks if k>=st)
    for nm,S in (('1배',A1),('2배',A2),('3배',A3)):
        kk=[k for k in ks if k>=s]; lo=min(kk,key=lambda k:S[k]); rec=next((k for k in kk if k>lo and S[k]>=S[s]),None)
        print('FRED',st,nm,'최저',f'{S[lo]/S[s]:.1%}',lo,'본전',rec,'지금',round(S[last]/S[s],2))
s=min(k for k in ks if k>=dt.date(2010,2,11)); print('FRED 2010-02-11~ 1배',round(A1[dt.date(2026,11,27)]/A1[s],1))
st=dt.date(1999,3,10); s=min(k for k in ks if k>=st)
for nm,S in (('1배',A1),('2배',A2),('3배',A3)):
    kk=[k for k in ks if k>=s]; lo=min(kk,key=lambda k:S[k]); rec=next((k for k in kk if k>lo and S[k]>=S[s]),None)
    print('FRED',st,nm,'최저',f'{S[lo]/S[s]:.1%}',lo,'본전',rec,'지금',round(S[last]/S[s],2))
n=l3=0
for a in ks:
    if a<dt.date(2010,2,11): continue
    b=dt.date(a.year+3,a.month,min(a.day,28)); j=bisect.bisect_left(ks,b)
    if j>=len(ks): break
    e=ks[j]; n+=1; l3+=A3[e]/A3[a]<A1[e]/A1[a]
print(f'2010 뒤 3년 3배<1배 {l3/n:.1%}')
