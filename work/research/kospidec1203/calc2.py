# (ECOS 원자료로 다시 12/2) 1998~2025 기준(다른 달과 같은 28해) 12월 통계 + 11월 성적별 12월 + 2026년 11월·12월 초 — 12/2 write
import json, datetime, os, sys, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
H=os.path.dirname(os.path.abspath(__file__))
rows=json.load(open(os.path.join(H,'raw','ecos_802Y001_kospi.json'),encoding='utf-8'))  # 한국은행 ECOS 802Y001(원자료 KRX)
last={}; daily=[]
for t,v,_ in rows:
    d=datetime.date(int(t[:4]),int(t[4:6]),int(t[6:])); c=float(v); last[(d.year,d.month)]=(d,c); daily.append((d,c))
def ret(y,m):
    p=(y-1,12) if m==1 else (y,m-1)
    return (last[(y,m)][1]/last[p][1]-1)*100
Y=range(1998,2026)
dec={y:ret(y,12) for y in Y}; nov={y:ret(y,11) for y in Y}
v=sorted(dec.values()); up=[y for y in Y if dec[y]>0]
print(f'12월 1998~2025 {len(v)}해 오른 해 {len(up)} 내린 해 {len(v)-len(up)} 중앙 {st.median(v):+.2f}% 평균 {st.mean(v):+.2f}%')
print('12월 5% 넘게 오른 해', [ (y,round(dec[y],2)) for y in Y if dec[y]>5])
print('12월 5% 넘게 내린 해', [ (y,round(dec[y],2)) for y in Y if dec[y]<-5])
for a,b in [(2006,2015),(2016,2025)]:
    yy=[y for y in range(a,b+1)]; print(f'{a}~{b} 12월 오른 해 {sum(dec[y]>0 for y in yy)}/10 중앙 {st.median([dec[y] for y in yy]):+.2f}%')
print('--- 11월 성적별 그해 12월')
for name,cond in [('11월 내린 해',lambda x:x<0),('11월 5% 넘게 내린 해',lambda x:x<-5),('11월 오른 해',lambda x:x>0)]:
    yy=[y for y in Y if cond(nov[y])]
    print(f'{name} {len(yy)}해 → 12월 오른 해 {sum(dec[y]>0 for y in yy)} 중앙 {st.median([dec[y] for y in yy]):+.2f}%')
    for y in yy: print(f'   {y} 11월 {nov[y]:+.2f}% → 12월 {dec[y]:+.2f}%')
print('--- 2026')
n26=ret(2026,11); print(f'2026년 11월 {n26:+.2f}% (10월 말 {last[(2026,10)][1]:.2f} → 11월 말 {last[(2026,11)][0]} {last[(2026,11)][1]:.2f})')
print('11월 하락률 순위(1998~2026 29해 중 낮은 순)', sorted([(round(nov[y],2),y) for y in Y]+[(round(n26,2),2026)])[:5])
for d,c in daily[-4:]: print(d, f'{c:.2f}', f'11월 말 대비 {(c/last[(2026,11)][1]-1)*100:+.2f}%')
print('2026 연간 지금까지', f'{(daily[-1][1]/last[(2025,12)][1]-1)*100:+.2f}%')
