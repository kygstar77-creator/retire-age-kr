"""시작 연도별: 그해 매 거래일 시작해 10년 들고 있었을 때 1·2·3배 가운데 값과 3배<1배 비율 (카페 표 재료, youtube-loop 12/8)"""
import sys,datetime as dt,bisect,statistics as st_
sys.stdout.reconfigure(encoding='utf-8')
src=open('calib.py',encoding='utf-8').read().split('for st in')[0]
exec(src)
ks=sorted(S1)
print('| 시작 연도 | 표본(거래일) | 나스닥 가운데 값(배) | 2배 가운데 값 | 3배 가운데 값 | 3배<나스닥 |')
print('|---|---|---|---|---|---|')
for y in range(1985,2017):
    r=[]
    for a in ks:
        if a.year!=y: continue
        b=dt.date(a.year+10,a.month,min(a.day,28)); j=bisect.bisect_left(ks,b)
        if j>=len(ks): break
        e=ks[j]; r.append((S1[e]/S1[a],S2[e]/S2[a],S3[e]/S3[a]))
    if not r: continue
    m=lambda k: st_.median(x[k] for x in r)
    lose=sum(x[2]<x[0] for x in r)/len(r)
    tag=' (2010-02 앞 다시 만든 값)' if y<2010 else ''
    print(f'| {y}{tag} | {len(r)} | {m(0):.2f} | {m(1):.2f} | {m(2):.2f} | {lose:.0%} |')
