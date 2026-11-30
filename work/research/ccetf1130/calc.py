# 커버드콜 ETF(QYLD·XYLD·JEPI) vs 지수 ETF(QQQ·SPY) — 1억원어치를 넣었다면(달러 수익률, 환율 뺌, 세전)
import json, datetime as dt, sys
sys.stdout.reconfigure(encoding='utf-8')
def load(t):
    j=json.load(open(f'raw/{t}.json'))['chart']['result'][0]
    ts=j['timestamp']; c=j['indicators']['quote'][0]['close']
    days=[(dt.datetime.utcfromtimestamp(a+j['meta']['gmtoffset']).date(),b) for a,b in zip(ts,c) if b is not None]
    dv={}
    for v in j.get('events',{}).get('dividends',{}).values():
        d=dt.datetime.utcfromtimestamp(v['date']+j['meta']['gmtoffset']).date(); dv[d]=v['amount']
    return days,dv
END=dt.date(2026,11,27)
def run(t,start,amt=1e8):
    days,dv=load(t)
    days=[x for x in days if start<=x[0]<=END]
    p0=days[0][1]; sh=amt/p0; shr=sh; cash=0.0
    for d,p in days:
        if d in dv and d>days[0][0]:
            cash+=sh*dv[d]; shr+=shr*dv[d]/p
    pe=days[-1][1]
    return dict(t=t,d0=days[0][0],p0=p0,de=days[-1][0],pe=pe,price=(pe/p0-1)*100,cash=cash,left=sh*pe,sumcash=cash+sh*pe,reinv=shr*pe)
def ttm(t):
    days,dv=load(t); pe=[p for d,p in days if d<=END][-1]
    s=sum(a for d,a in dv.items() if END-dt.timedelta(days=365)<d<=END)
    n=sum(1 for d in dv if END-dt.timedelta(days=365)<d<=END)
    return s,n,pe,s/pe*100
for lab,st in [('10년',dt.date(2016,11,28)),('5년',dt.date(2021,11,29)),('3년',dt.date(2023,11,27))]:
    print('==',lab,st)
    for t in ['QYLD','QQQ','XYLD','SPY','JEPI']:
        try: r=run(t,st)
        except Exception as e: print(t,'없음',e); continue
        if r['d0']>st+dt.timedelta(days=7): print(t,'상장 전'); continue
        print(f"{t:5} {r['d0']} {r['p0']:.2f}→{r['de']} {r['pe']:.2f} 가격 {r['price']:+.1f}% | 현금받기: 받은 분배 {r['cash']/1e4:,.0f}만 + 남은 주식 {r['left']/1e4:,.0f}만 = {r['sumcash']/1e4:,.0f}만 | 재투자 {r['reinv']/1e4:,.0f}만")
print('== 최근 1년 분배(세전, 배당락 기준 11/28/25~11/27/26)')
for t in ['QYLD','XYLD','JEPI','QQQ','SPY']:
    s,n,pe,y=ttm(t); print(f"{t} 합 {s:.4f}달러 {n}번 ÷ {pe:.2f} = {y:.2f}%")
# 2022 하락장
print('== 2022-01-03 → 2022-12-30 가격, 고점→저점(종가)')
for t in ['QYLD','QQQ','XYLD','SPY']:
    days,dv=load(t); a=[(d,p) for d,p in days if dt.date(2022,1,1)<=d<=dt.date(2022,12,31)]
    print(t, f"{a[0][1]:.2f}→{a[-1][1]:.2f} {((a[-1][1]/a[0][1])-1)*100:+.1f}%")
# 분배금 1주당 연도별 합
print('== QYLD 연도별 1주 분배 합')
days,dv=load('QYLD')
for y in range(2017,2027):
    print(y, round(sum(a for d,a in dv.items() if d.year==y),4), sum(1 for d in dv if d.year==y))
d0=[p for d,p in days if d>=dt.date(2016,11,28)][0]
print('QYLD 2016-11-28 종가',d0)
print('== 대조: Global X 10년 평균(2016-10-31→2026-10-30, 시장가) 같은 방법으로')
for t in ['QYLD','XYLD']:
    END=dt.date(2026,10,30)
    r=run(t,dt.date(2016,10,31)); print(t, r['d0'],r['de'], f"재투자 {r['reinv']/1e8:.4f}배 → 연 {((r['reinv']/1e8)**(1/10)-1)*100:.2f}%")
    for lab,st in [('5년',dt.date(2021,10,29)),('3년',dt.date(2023,10,31)),('1년',dt.date(2025,10,31))]:
        r=run(t,st); y={'5년':5,'3년':3,'1년':1}[lab]; print('  ',lab, f"연 {((r['reinv']/1e8)**(1/y)-1)*100:.2f}%")
END=dt.date(2026,11,27)
print('== 야후 2026 분배(대조용)')
for t in ['QYLD','XYLD']:
    days,dv=load(t); print(t,[(str(d),round(a,4)) for d,a in sorted(dv.items()) if d.year==2026])
print('== 대조2: SPY·QQQ 같은 창(SSGA·Invesco 월말 시장가 연평균과 맞대기)')
for t in ['SPY','QQQ']:
    END=dt.date(2026,10,30)
    for y,st in [(10,dt.date(2016,10,31)),(5,dt.date(2021,10,29)),(3,dt.date(2023,10,31)),(1,dt.date(2025,10,31))]:
        r=run(t,st); print(t,y,f"{((r['reinv']/1e8)**(1/y)-1)*100:.2f}%")
END=dt.date(2026,11,27)
