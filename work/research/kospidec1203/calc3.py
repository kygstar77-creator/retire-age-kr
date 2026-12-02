# 달마다 28해(1998~2025) 오른 해·중앙·평균, 1~11월 평균 — ECOS 802Y001 원자료로 — 12/2 write
import json, os, sys, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
H=os.path.dirname(os.path.abspath(__file__))
rows=json.load(open(os.path.join(H,'raw','ecos_802Y001_kospi.json'),encoding='utf-8'))
last={}
for t,v,_ in rows: last[(int(t[:4]),int(t[4:6]))]=float(v)
M={}
for m in range(1,13):
    v=[(last[(y,m)]/last[(y-1,12) if m==1 else (y,m-1)]-1)*100 for y in range(1998,2026)]
    M[m]=v; print(f'{m:2d}월 28해 오른 해 {sum(x>0 for x in v)} ({sum(x>0 for x in v)/28*100:.0f}%) 중앙 {st.median(v):+.2f}% 평균 {st.mean(v):+.2f}%')
a=[st.mean(M[m]) for m in range(1,12)]; print(f'1~11월 달 평균의 평균 {st.mean(a):+.2f}%')
d=[x for y,x in zip(range(1998,2026),M[12]) if y!=1998]; print(f'12월 1998 빼고 27해 평균 {st.mean(d):+.2f}% 중앙 {st.median(d):+.2f}%')
json.dump({str(m):M[m] for m in M},open(os.path.join(H,'months.json'),'w'),indent=0)
