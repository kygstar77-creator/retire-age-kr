import json, time
def load(t):
    r=json.load(open(f'raw/{t}_1202.json'))['chart']['result'][0]
    ts=r['timestamp']; c=r['indicators']['quote'][0]['close']; adj=r['indicators']['adjclose'][0]['adjclose']
    days=[time.strftime('%Y-%m-%d',time.gmtime(x-4*3600)) for x in ts]  # NY date
    divs={time.strftime('%Y-%m-%d',time.gmtime(int(k)-4*3600)):v['amount'] for k,v in r.get('events',{}).get('dividends',{}).items()}
    return dict(zip(days,c)),divs,dict(zip(days,adj))
Q,Qd,Qa=load('QQQ'); M,Md,Ma=load('QQQM')
days=sorted(set(Q)&set(M)); days=[d for d in days if Q[d] and M[d]]
def tr(P,D,a,b):
    sh=1.0; cash=0
    for d in days:
        if d<=a or d>b: continue
        if d in D: sh+=sh*D[d]/P[d]
    return sh*P[b]/P[a]-1
def pr(P,D,a,b):
    dv=sum(v for k,v in D.items() if a<k<=b)
    return P[b]/P[a]-1, dv/P[a]
a,b=days[0],days[-1]
print('기간',a,b,'거래일',len(days))
for n,P,D,A in [('QQQ',Q,Qd,Qa),('QQQM',M,Md,Ma)]:
    t=tr(P,D,a,b); p,dv=pr(P,D,a,b)
    print(n,'시작',round(P[a],2),'끝',round(P[b],2),'가격',f'{p*100:.2f}%','분배합',f'{dv*100:.2f}%','재투자총수익',f'{t*100:.2f}%','1억→',round(1e8*(1+t)),'adj',f'{(A[b]/A[a]-1)*100:.2f}%','분배횟수',sum(1 for k in D if a<k<=b))
tq=tr(Q,Qd,a,b); tm=tr(M,Md,a,b)
print('차이 1억 기준 QQQM-QQQ', round(1e8*(tm-tq)))
yrs=(time.mktime(time.strptime(b,'%Y-%m-%d'))-time.mktime(time.strptime(a,'%Y-%m-%d')))/86400/365.25
print('년수',round(yrs,2),'연복리 QQQ',f'{((1+tq)**(1/yrs)-1)*100:.3f}','QQQM',f'{((1+tm)**(1/yrs)-1)*100:.3f}')
# 보수 차이만으로 기대: 0.05%p (2020-10~2025-12) 그다음 0.03%p
print('--- 해마다(전해 마지막 거래일→그해 마지막 거래일)')
for y in range(2020,2027):
    s=[d for d in days if d<f'{y}-01-01']; e=[d for d in days if d<=f'{y}-12-31']
    if not s: s=[a]
    s=s[-1] if y>2020 else a; e=e[-1]
    q=tr(Q,Qd,s,e); m=tr(M,Md,s,e)
    print(y,s,e,f'QQQ {q*100:.2f}% QQQM {m*100:.2f}% 차 {(m-q)*100:.3f}%p 1억 {round(1e8*(m-q))}')
print('QQQ 분배',[(k,v) for k,v in sorted(Qd.items())][-6:])
print('QQQM 분배',[(k,v) for k,v in sorted(Md.items())][-6:])
