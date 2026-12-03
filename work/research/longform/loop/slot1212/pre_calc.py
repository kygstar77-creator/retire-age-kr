"""12/12 칸 후보 검증용 1차 계산(youtube-loop 12/4): SCHD 상장 뒤 아무 달에 샀다면 1·3·5년 뒤 손해였던 횟수
배당 재투자(adjclose) vs 가격만(close), 같은 달 SPY와 견줌 (Yahoo 월봉 = 2차, 대본 땐 Schwab 분배 원문으로 대조)"""
import json, datetime as dt, statistics as st
def load(s,k):
    r=json.load(open(f'yh_{s}_1204.json',encoding='utf-8'))['chart']['result'][0]
    arr = r['indicators']['adjclose'][0]['adjclose'] if k=='adj' else r['indicators']['quote'][0]['close']
    o={}
    for t,a in zip(r['timestamp'],arr):
        if a is None: continue
        d=dt.datetime.fromtimestamp(t,dt.UTC); o[(d.year,d.month)]=a
    return o
SA,SC,PA=load('SCHD','adj'),load('SCHD','close'),load('SPY','adj')
ms=[m for m in sorted(SA) if m in PA]
print('달', ms[0], '~', ms[-1], len(ms), '(마지막 달은 덜 끝남)')
last=ms[-1]; hi=max(SC[m] for m in ms[-24:]); print('SCHD 최근 가격', round(SC[last],2), '최근 2년 월말 최고', round(hi,2), f'{SC[last]/hi-1:+.1%}')
for H in (1,3,5):
    n=H*12; rows=[(ms[i],SA[ms[i+n]]/SA[ms[i]],SC[ms[i+n]]/SC[ms[i]],PA[ms[i+n]]/PA[ms[i]]) for i in range(len(ms)-n)]
    tl=sum(r[1]<1 for r in rows); pl=sum(r[2]<1 for r in rows); sw=sum(r[3]>r[1] for r in rows)
    print(f'{H}년: {len(rows)}번 · 배당 넣고도 손해 {tl} · 가격만 보면 손해 {pl} · SPY가 더 남음 {sw}')
    w=min(rows,key=lambda r:r[1]); print('   최악 시작', w[0], f'배당포함 x{w[1]:.3f} 가격만 x{w[2]:.3f} SPY x{w[3]:.3f}')
    print('   중앙 배당포함', round(st.median(r[1] for r in rows),3), '가격만', round(st.median(r[2] for r in rows),3), 'SPY', round(st.median(r[3] for r in rows),3))
