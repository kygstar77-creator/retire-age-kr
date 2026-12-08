"""SD-1 대본 v1 보탬 계산(youtube-loop 12/8 21시): 2023~2025 세 해 묶음(제자리 3년)을 달러 가격·달러 배당넣음·원화 배당넣음으로 · 환율 오른 해/내린 해 수 · 입력은 krw_calc.py와 같은 파일"""
import json,sys,os,bisect,datetime as dt
sys.stdout.reconfigure(encoding='utf-8'); H=os.path.dirname(os.path.abspath(__file__))
X=json.load(open(os.path.join(H,'ecos_usdkrw_1208.json'))); FX={dt.date(int(t[:4]),int(t[4:6]),int(t[6:])):float(v) for t,v in X}; fk=sorted(FX)
def fx(d): return FX[fk[bisect.bisect_right(fk,d)-1]]
r=json.load(open(os.path.join(H,'yh_SCHD_1208.json'),encoding='utf-8'))['chart']['result'][0]
D=[dt.datetime.fromtimestamp(t,dt.UTC).date() for t in r['timestamp']]
P=[(d,c,a) for d,c,a in zip(D,r['indicators']['quote'][0]['close'],r['indicators']['adjclose'][0]['adjclose']) if c and a]
ks=[p[0] for p in P]; Cl={p[0]:p[1] for p in P}; Ad={p[0]:p[2] for p in P}
a=[d for d in ks if d.year==2023][0]; e=[d for d in ks if d.year==2025][-1]
print('2023~2025 묶음',a,e,f'달러 가격 {Cl[e]/Cl[a]-1:+.1%} 달러 배당넣음 {Ad[e]/Ad[a]-1:+.1%} 환율 {fx(a):.1f}→{fx(e):.1f} 원화 배당넣음 {Ad[e]/Ad[a]*fx(e)/fx(a)-1:+.1%}')
up=dn=0
for y in range(2012,2027):
    xs=[d for d in ks if d.year==y]; f=fx(xs[-1])/fx(xs[0])-1
    up+=f>0; dn+=f<0
print('2012~2026 환율 오른 해',up,'내린 해',dn)
