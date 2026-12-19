# 2025년 마지막 거래일 종가 → 최신 종가, 1억 넣었다면(분배금은 현금으로 받은 합, 세전). 사전 셈 — 12/30 종가로 다시.
import json,datetime as dt,glob
KST=dt.timezone(dt.timedelta(hours=9))
def load(f):
    r=json.load(open(f,encoding='utf-8'))['chart']['result'][0]
    ts=r['timestamp']; c=r['indicators']['quote'][0]['close']
    rows=[(dt.datetime.fromtimestamp(t,KST).date(),v) for t,v in zip(ts,c) if v]
    divs=[(dt.datetime.fromtimestamp(int(k),KST).date(),v['amount']) for k,v in (r.get('events',{}).get('dividends',{}) or {}).items()]
    return rows,sorted(divs)
for f in sorted(glob.glob('yh_*_1219.json')):
    rows,divs=load(f)
    base=[x for x in rows if x[0]<=dt.date(2025,12,31)][-1]
    last=rows[-1]
    hi=max((x for x in rows if x[0]>base[0]),key=lambda x:x[1]); lo=min((x for x in rows if x[0]>base[0]),key=lambda x:x[1])
    sh=1e8/base[1]; dsum=sum(a for d,a in divs if d>base[0])
    val=sh*last[1]; cash=sh*dsum
    # 연중 최대 낙폭(종가 기준)
    pk=base[1]; mdd=0; mdd_at=None
    for d,v in rows:
        if d<=base[0]: continue
        pk=max(pk,v); dd=v/pk-1
        if dd<mdd: mdd,mdd_at=dd,d
    print(f"{f[3:-10]:10s} 기준 {base[0]} {base[1]:,.2f} → {last[0]} {last[1]:,.2f} 가격 {last[1]/base[1]-1:+.2%} | 분배금 {len([1 for d,a in divs if d>base[0]])}회 합 {dsum:,.1f}원/주 | 1억→ 평가 {val:,.0f} + 분배금 {cash:,.0f} = {val+cash:,.0f} ({(val+cash)/1e8-1:+.2%}) | 최고 {hi[0]} {hi[1]:,.0f} 최저 {lo[0]} {lo[1]:,.0f} | 최대낙폭 {mdd:.2%} ({mdd_at})")
