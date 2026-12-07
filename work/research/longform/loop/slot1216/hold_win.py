"""보유 기간별: 매 거래일 시작해 N년 들고 있었을 때 3배·2배가 1배보다 적었던 비율 (맞춘 비용 반영, youtube-loop 12/8)"""
import sys,datetime as dt
sys.stdout.reconfigure(encoding='utf-8')
src=open('calib.py',encoding='utf-8').read().split('for st in')[0]
import io,contextlib
exec(src)
ks=sorted(S1); idx={k:i for i,k in enumerate(ks)}
import bisect
for yrs in (1,3,5,10,15,20):
    n=0;l3=0;l2=0;l3_loss=0;l3b2=0;l1_loss=0
    for i,a in enumerate(ks):
        b=dt.date(a.year+yrs,a.month,min(a.day,28))
        j=bisect.bisect_left(ks,b)
        if j>=len(ks): break
        e=ks[j]; r1=S1[e]/S1[a]; r2=S2[e]/S2[a]; r3=S3[e]/S3[a]
        n+=1; l3+=r3<r1; l2+=r2<r1; l3_loss+=r3<1; l1_loss+=r1<1; l3b2+=r3<r2
    print(f'{yrs:>2}년 표본 {n:>5}  3배<1배 {l3/n:6.1%}  2배<1배 {l2/n:6.1%}  3배<2배 {l3b2/n:6.1%}  원금 밑: 1배 {l1_loss/n:6.1%} 3배 {l3_loss/n:6.1%}')
# 2010-02-11 이후 시작만(실제 상품 기간)
print('-- 시작일 2010-02-11 이후만')
for yrs in (1,3,5,10):
    n=0;l3=0;l2=0
    for a in ks:
        if a<dt.date(2010,2,11): continue
        b=dt.date(a.year+yrs,a.month,min(a.day,28)); j=bisect.bisect_left(ks,b)
        if j>=len(ks): break
        e=ks[j]; n+=1; l3+=S3[e]/S3[a]<S1[e]/S1[a]; l2+=S2[e]/S2[a]<S1[e]/S1[a]
    print(f'{yrs:>2}년 표본 {n:>5}  3배<1배 {l3/n:6.1%}  2배<1배 {l2/n:6.1%}')
