# 2026년에 산 날짜별로 최신 종가 기준 손익(가격만, 분배금·세금·수수료 빼고), 매달 첫 거래일 같은 돈 적립 결과. 사전 셈.
import json,datetime as dt
KST=dt.timezone(dt.timedelta(hours=9))
def rows(f):
    r=json.load(open(f,encoding='utf-8'))['chart']['result'][0]
    return [(dt.datetime.fromtimestamp(t,KST).date(),v) for t,v in zip(r['timestamp'],r['indicators']['quote'][0]['close']) if v]
for f,name in [('yh_069500.KS_1219.json','KODEX 200'),('yh_122630.KS_1219.json','KODEX 레버리지'),('yh_360750.KS_1219.json','TIGER 미국S&P500'),('yh_133690.KS_1219.json','TIGER 미국나스닥100')]:
    R=[x for x in rows(f) if x[0]>=dt.date(2026,1,1)]; last=R[-1]
    loss=[d for d,v in R if v>last[1]]
    print(f"== {name} 최신 {last[0]} {last[1]:,.0f} | 2026 거래일 {len(R)} 중 지금 손해인 날 {len(loss)} ({len(loss)/len(R):.0%})")
    # 월별: 그 달 첫 거래일에 1억 → 지금
    seen=set(); monthly=[]
    for d,v in R:
        if d.month in seen: continue
        seen.add(d.month); monthly.append((d,v))
    print('  달 첫날 1억→지금:',' · '.join(f"{d.month}월 {1e8*last[1]/v/1e8:.2f}억" for d,v in monthly))
    # 적립: 매달 첫 거래일 1천만원씩
    sh=sum(1e7/v for d,v in monthly); paid=1e7*len(monthly)
    print(f"  매달 1천만원 적립 {len(monthly)}번 = {paid/1e8:.1f}억 → {sh*last[1]/1e8:.3f}억 ({sh*last[1]/paid-1:+.1%})")
    if loss: print('  손해 구간 처음·끝:',loss[0],loss[-1])
