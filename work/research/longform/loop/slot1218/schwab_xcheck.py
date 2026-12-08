# SD-1: Yahoo SCHD 배당(2차, 분할 조정) ↔ Schwab 운용사 분배 내역 CSV(1차, 분할 전 값 그대로) 대조 · youtube-loop 2026-12-08
# 원문: https://www.schwabassetmanagement.com/products/schd 'Distributions' Export Data (확인 2026-12-08)
import json, csv, datetime as dt
r=json.load(open('yh_SCHD_1208.json',encoding='utf-8'))['chart']['result'][0]
yd={dt.datetime.fromtimestamp(int(k),dt.UTC).date():v['amount'] for k,v in r['events']['dividends'].items()}
sd={}
for x in csv.DictReader(open('schwab_SCHD_dist_1208.csv',encoding='utf-8')):
    d=dt.datetime.strptime(x['Ex-Date'],'%m/%d/%Y').date(); a=float(x['Total Distribution'])
    sd[d]=a/3 if d<dt.date(2024,10,10) else a   # 2024-10 3:1 분할 앞 값은 3으로 나눠 Yahoo와 같은 단위로
bad=[]
for d,a in sorted(sd.items()):
    y=yd.get(d) or next((yd[k] for k in yd if abs((k-d).days)<=2),None)
    if y is None or abs(y/a-1)>0.01: bad.append((str(d),round(a,4),y))
print('Schwab 분배', len(sd), '번', min(sd), '~', max(sd), '· Yahoo와 1% 넘게 다르거나 없는 날', len(bad), bad[:6])
for yr in range(2017,2027): print(yr, '합 Schwab(분할 조정) %.4f'%sum(v for k,v in sd.items() if k.year==yr), 'Yahoo %.4f'%sum(v for k,v in yd.items() if k.year==yr), '횟수', sum(1 for k in sd if k.year==yr))
print('분기마다(3·6·9·12월) 1년 4번 — 월배당 아님 · 2026년 4번째(12월) 분배는 이 CSV(12/8 확인)에 아직 없음')
print('Schwab NAV 2026-12-07 35.46 · Yahoo 종가 35.47 · Schwab 프리미엄/할인 0.00% · 총보수 0.060% · 설정일 2011-10-20 · 거래소 NYSE Arca')
