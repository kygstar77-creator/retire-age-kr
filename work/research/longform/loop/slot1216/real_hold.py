# 2010-02-11 뒤 시작일 — 실제 TQQQ·QLD·QQQ 수정 종가로 보유 기간별 '3배<1배' 비율 (youtube-loop 12/9 심사 3차 뒤)
import json,datetime as d,bisect
def load(t):
    r=json.load(open(f'yh_{t}_1208.json',encoding='utf-8'))['chart']['result'][0]
    return {d.datetime.fromtimestamp(a,d.timezone.utc).date().isoformat():v for a,v in zip(r['timestamp'],r['indicators']['adjclose'][0]['adjclose']) if v}
Q,L2,T=load('QQQ'),load('QLD'),load('TQQQ')
days=sorted(k for k in T if k>='2010-02-11' and k in Q and k in L2)
print('# 실제 수정 종가 2010-02-11~',days[-1],'거래일',len(days))
for y in [1,3,5,10]:
    n=w3=w2=0
    for i,s in enumerate(days):
        e=f'{int(s[:4])+y}{s[4:]}'
        if e>days[-1]: break
        j=bisect.bisect_left(days,e); 
        if j>=len(days): break
        t=days[j]; n+=1
        q=Q[t]/Q[s]; w3+= T[t]/T[s]<q; w2+= L2[t]/L2[s]<q
    print(f'{y:>2}년 표본 {n:5d}  3배<1배 {w3/n*100:5.1f}%  2배<1배 {w2/n*100:5.1f}%')
