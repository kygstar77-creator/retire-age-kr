# mkif1203 — 맥쿼리인프라(088980) 분배금 해마다 — 원본: mkif.com 분배 내역(raw/668b9e.html) · 종가: 야후 chart(raw/yahoo_088980.json), 네이버 대조
import json, datetime as dt, sys
sys.stdout.reconfigure(encoding='utf-8')
DPS={2016:400,2017:540,2018:622,2019:700,2020:720,2021:750,2022:770,2023:775,2024:760,2025:760}
HALF={(2021,1):370,(2021,2):380,(2022,1):380,(2022,2):390,(2023,1):385,(2023,2):390,(2024,1):380,(2024,2):380,(2025,1):380,(2025,2):380,(2026,1):350}
j=json.load(open('raw/yahoo_088980.json'))['chart']['result'][0]
off=j['meta']['gmtoffset']
days=[(dt.datetime.fromtimestamp(a+off,dt.UTC).date(),c) for a,c in zip(j['timestamp'],j['indicators']['quote'][0]['close']) if c]
def last(y): return [p for d,p in days if d.year==y][-1]
print('== 연간 1주 분배금(원) · 그해 마지막 종가 · 분배율')
for y,v in DPS.items():
    p=last(y); print(y, v, f"{p:,.0f}", f"{v/p*100:.2f}%")
print('2016→2025', f"{(DPS[2025]/DPS[2016]-1)*100:+.1f}%", '· 2019→2025', f"{(DPS[2025]/DPS[2019]-1)*100:+.1f}%")
print('2026 상반기 350 vs 2025 상반기 380', f"{(350/380-1)*100:+.1f}%")
pe=days[-1]; print('최근 종가', pe)
ttm=380+350; print('최근 1년(2025 하반기 380+2026 상반기 350)=',ttm, f"÷ {pe[1]:,.0f} = {ttm/pe[1]*100:.2f}%", '· 1억이면 1년', f"{1e8/pe[1]*ttm/1e4:,.0f}만")
for y in [2016,2021]:
    p0=[p for d,p in days if d>=dt.date(y,12,1)][0]; d0=[d for d,p in days if d>=dt.date(y,12,1)][0]
    print(f'{d0} 종가 {p0:,.0f} → {pe[0]} {pe[1]:,.0f} 가격 {(pe[1]/p0-1)*100:+.1f}%')
print('== 2016-12-01 종가로 1억원어치 → 분배금 꺼내 쓰기(유상증자 참여 안 함, 세전) — 기준일 2016-12-31 회차부터 2026-06-30 회차까지')
REC=[(2016,2,200)]+[(y,h,v) for (y,h),v in HALF.items()]
REC=[(2016,2,200),(2017,1,250),(2017,2,290),(2018,1,310),(2018,2,312),(2019,1,350),(2019,2,350),(2020,1,360),(2020,2,360)]+[(y,h,v) for (y,h),v in sorted(HALF.items())]
p0=[p for d,p in days if d>=dt.date(2016,12,1)][0]; sh=1e8/p0
tot=sum(v for _,_,v in REC); print('회차',len(REC),'1주 합',tot,'원 · 주식',f'{sh:,.1f}주 @ {p0:,.0f}')
P_END=9690  # 2026-12-02 종가(네이버 siseJson 12/2, 15:30 뒤)
print(f'받은 분배 {sh*tot/1e4:,.0f}만 + 남은 주식 {sh*P_END/1e4:,.0f}만 = {(sh*tot+sh*P_END)/1e4:,.0f}만')
for y in [2017,2020,2023,2025]:
    s=sum(v for yy,_,v in REC if yy==y); print(f'{y}년 1억(2016 매수) 받은 분배 {sh*s/1e4:,.0f}만')
print('2026 상반기 350 1억(2016 매수) →', f'{sh*350/1e4:,.0f}만')
print('지금 9,690원에 1억 →', f'{1e8/P_END:,.0f}주', '· 350원이면 반기', f'{1e8/P_END*350/1e4:,.0f}만', '· 최근 1년 730원', f'{1e8/P_END*730/1e4:,.0f}만', f'{730/P_END*100:.2f}%')
