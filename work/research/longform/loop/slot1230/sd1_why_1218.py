"""SD-1 심사 1차(12/18 레드팀) '왜' 근거: 1년 보유(배당 다시 넣음)에서 달러로 손해였던 날 중 그 1년 환율이 오른 날·원화로는 손해가 아니었던 날 비율. krw_calc.py와 같은 자료·같은 셈."""
import json,sys,os,bisect,datetime as dt
sys.stdout.reconfigure(encoding='utf-8')
H=os.path.dirname(os.path.abspath(__file__))
X=json.load(open(os.path.join(H,'ecos_usdkrw_1217.json'))); FX={dt.date(int(t[:4]),int(t[4:6]),int(t[6:])):float(v) for t,v in X}; fk=sorted(FX)
def fx(d): return FX[fk[bisect.bisect_right(fk,d)-1]]
r=json.load(open(os.path.join(H,'yh_SCHD_1217.json'),encoding='utf-8'))['chart']['result'][0]
D=[dt.datetime.fromtimestamp(t,dt.UTC).date() for t in r['timestamp']]
P=[(d,c,a) for d,c,a in zip(D,r['indicators']['quote'][0]['close'],r['indicators']['adjclose'][0]['adjclose']) if c and a and d>=fk[0]]
ks=[p[0] for p in P]; Ad={p[0]:p[2] for p in P}
n=loss=up=krwok=0; fxall=[]
for a in ks:
    b=dt.date(a.year+1,a.month,min(a.day,28)); j=bisect.bisect_left(ks,b)
    if j>=len(ks): break
    e=ks[j]; n+=1; f=fx(e)/fx(a); fxall.append(f-1)
    if Ad[e]/Ad[a]<1:
        loss+=1; up+=f>1; krwok+=Ad[e]/Ad[a]*f>=1
print(f'1년 표본 {n}일 · 달러(배당 넣음) 손해 {loss}일')
print(f'그중 그 1년 환율이 오른 날 {up}일 ({up/loss:.1%}) · 원화로는 손해 아님 {krwok}일 ({krwok/loss:.1%})')
print(f'전체 1년 구간 중 환율 오른 구간 {sum(x>0 for x in fxall)/n:.1%}')
