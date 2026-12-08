"""12/18 칸(SCHD) 원화 기준 계산(youtube-loop 12/8 14:5x): 한국은행 ECOS 원/달러 매매기준율(731Y001/0000001, 1차) × SCHD(Yahoo 2차, 녹음 전 1차로 바꿈)
배당 다시 넣음 = 세전(adjclose) · 세후는 배당 15% 원천징수만 뺀 근사(배당수익률 연 y → 연 0.15y 덜 붙음) · 증권사 환전·매매 수수료 안 뺌(한계)"""
import json,sys,os,bisect,statistics,datetime as dt,urllib.request
sys.stdout.reconfigure(encoding='utf-8')
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(H,'..','..','..','..'))
F=os.path.join(H,'ecos_usdkrw_1208.json')
if not os.path.exists(F):
    import apis; k=apis.key('ecos'); rows=[]
    for y0 in range(2011,2027,4):
        u=f'https://ecos.bok.or.kr/api/StatisticSearch/{k}/json/kr/1/2000/731Y001/D/{y0}0101/{min(y0+3,2026)}1231/0000001'
        rows+=json.load(urllib.request.urlopen(u,timeout=60))['StatisticSearch']['row']
    json.dump([(r['TIME'],r['DATA_VALUE']) for r in rows],open(F,'w'),ensure_ascii=False)
X=json.load(open(F)); FX={dt.date(int(t[:4]),int(t[4:6]),int(t[6:])):float(v) for t,v in X}
fk=sorted(FX); print('ECOS 원/달러',fk[0],fk[-1],len(fk),'일 · 최고',max(FX.items(),key=lambda x:x[1]),'지금',fk[-1],FX[fk[-1]])
def fx(d):  # 그날 또는 바로 앞 영업일 매매기준율 (미국 종가 날짜 d → 한국 다음날 아침 환전이 실제지만 같은 날로 둠 = 한계)
    j=bisect.bisect_right(fk,d)-1; return FX[fk[j]]
r=json.load(open(os.path.join(H,'yh_SCHD_1208.json'),encoding='utf-8'))['chart']['result'][0]
D=[dt.datetime.fromtimestamp(t,dt.UTC).date() for t in r['timestamp']]
P=[(d,c,a) for d,c,a in zip(D,r['indicators']['quote'][0]['close'],r['indicators']['adjclose'][0]['adjclose']) if c and a and d>=fk[0]]
ks=[p[0] for p in P]; Cl={p[0]:p[1] for p in P}; Ad={p[0]:p[2] for p in P}; last=ks[-1]
# 배당 15% 뗀 근사 지수: 날마다 adj/close 비 변화(=배당 몫)의 85%만 붙임
Net={}; v=1.0; prev=None
for d in ks:
    if prev: g=(Ad[d]/Ad[prev])/(Cl[d]/Cl[prev]); v*=Cl[d]/Cl[prev]*(1+(g-1)*0.85)
    Net[d]=v*Cl[ks[0]]; prev=d
print('기간',ks[0],last,'· SCHD 상장 뒤 원화 결과')
for yrs in (1,3,5,10):
    out={k:[] for k in ('달러 가격','달러 배당넣음','원화 가격','원화 배당넣음','원화 배당넣음 세후')}
    for a in ks:
        b=dt.date(a.year+yrs,a.month,min(a.day,28)); j=bisect.bisect_left(ks,b)
        if j>=len(ks): break
        e=ks[j]; f=fx(e)/fx(a)
        out['달러 가격'].append(Cl[e]/Cl[a]-1); out['달러 배당넣음'].append(Ad[e]/Ad[a]-1)
        out['원화 가격'].append(Cl[e]/Cl[a]*f-1); out['원화 배당넣음'].append(Ad[e]/Ad[a]*f-1); out['원화 배당넣음 세후'].append(Net[e]/Net[a]*f-1)
    n=len(out['달러 가격']); print(f'{yrs}년 표본 {n}일:',' | '.join(f'{k} 중앙 {statistics.median(v):+.1%} 손해 {sum(x<0 for x in v)/n:.1%}' for k,v in out.items()))
# 환율 덕·탓: 해마다 원화 vs 달러
for y in range(2012,2027):
    xs=[d for d in ks if d.year==y]
    if xs: a,e=xs[0],xs[-1]; print(y,f'달러 배당넣음 {Ad[e]/Ad[a]-1:+.1%} 환율 {fx(a):.0f}→{fx(e):.0f} ({fx(e)/fx(a)-1:+.1%}) 원화 {Ad[e]/Ad[a]*fx(e)/fx(a)-1:+.1%}')
# 환율 꼭대기 날 시작
top=max((d for d in fk if d>=dt.date(2024,1,1)),key=lambda d:FX[d]); a=ks[bisect.bisect_left(ks,top)]
print('2024 뒤 환율 최고',top,FX[top],'→ 그날 시작 지금까지: 달러 배당넣음',f'{Ad[last]/Ad[a]-1:+.1%}','원화 배당넣음',f'{Ad[last]/Ad[a]*fx(last)/fx(a)-1:+.1%}','원화 가격만',f'{Cl[last]/Cl[a]*fx(last)/fx(a)-1:+.1%}')
for st in (dt.date(2026,1,2),dt.date(2025,1,2)):
    a=ks[bisect.bisect_left(ks,st)]; print('시작',a,'달러 배당넣음',f'{Ad[last]/Ad[a]-1:+.1%}','환율',fx(a),'→',fx(last),'원화',f'{Ad[last]/Ad[a]*fx(last)/fx(a)-1:+.1%}')
