"""12/10 칸 후보 검증용 1차 계산(youtube-loop 12/2): SPY vs QQQ 아무 달에 사서 10년 묻었다면(분배 재투자, Yahoo 월봉 adjclose = 2차)"""
import json, datetime as dt, statistics as st
def load(s):
    r=json.load(open(f'yh_{s}_1202.json',encoding='utf-8'))['chart']['result'][0]
    o={}
    for t,a in zip(r['timestamp'],r['indicators']['adjclose'][0]['adjclose']):
        if a is None: continue
        d=dt.datetime.fromtimestamp(t,dt.UTC); o[(d.year,d.month)]=a
    return o
S,Q=load('SPY'),load('QQQ')
ms=[m for m in sorted(Q) if m in S]
print('공통 달', ms[0], ms[-1], len(ms))
for H in (5,10,15):
    n=H*12; w=[];rows=[]
    for i in range(len(ms)-n):
        a,b=ms[i],ms[i+n]
        rs,rq=S[b]/S[a],Q[b]/Q[a]; w.append(rq>rs); rows.append((a,rs,rq))
    print(f'{H}년 묻기 {len(w)}번 중 QQQ가 더 남음 {sum(w)}번 · SPY {len(w)-sum(w)}번')
    lo=min(rows,key=lambda r:r[2]); print('  QQQ 최악 시작', lo[0], f'QQQ x{lo[2]:.2f} SPY x{lo[1]:.2f}')
    print('  배수 중앙 QQQ', round(st.median(r[2] for r in rows),2),'SPY',round(st.median(r[1] for r in rows),2))
