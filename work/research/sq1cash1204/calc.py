# sq1cash1204 계산 — Yahoo 10년 일봉(분할 반영 종가·분배) · 최근 4회 분배 합 ÷ 종가 × 1억(세전·환율 고정) = 쇼츠 sq1s_cash 식
# 새로 더한 것: ① 5년 전·10년 전에 1억 넣었다면 지금 한 해 분배금(산 값 기준) ② 분배 달 ③ 해마다 주당 분배 합
import sys, json, datetime
sys.stdout.reconfigure(encoding='utf-8')
ET = datetime.timezone(datetime.timedelta(hours=-5))
D = lambda t: datetime.datetime.fromtimestamp(t, ET).strftime('%Y-%m-%d')
R = {}
for s in ('SCHD', 'QQQ'):
    r = json.load(open(f'raw/{s}_yahoo_10y.json'))['chart']['result'][0]
    px = [(D(t), c) for t, c in zip(r['timestamp'], r['indicators']['quote'][0]['close']) if c]
    dv = sorted((D(int(k)), v['amount']) for k, v in r.get('events', {}).get('dividends', {}).items())
    sp = r.get('events', {}).get('splits', {})
    R[s] = (px, dv)
    last4 = dv[-4:]; s4 = sum(a for _, a in last4); dt, c = px[-1]
    print(f'{s} 종가 {dt} {c:.2f}$ · 최근 4회 {[f"{d} {a:.4f}" for d, a in last4]} 합 {s4:.4f}$ · 분배율 {s4/c*100:.2f}% · 1억이면 한 해 {s4/c*1e4:.0f}만원(세전) · 15% 뗀 {s4/c*1e4*0.85:.0f}만원')
    print(f'  분할: {[(D(int(k)), v.get("splitRatio")) for k, v in sp.items()]}')
    print(f'  분배 달(최근 3년): {sorted(set(d[5:7] for d, _ in dv if d >= "2023-12-01"))}')
    for back in (3, 5):
        tgt = f'{int(dt[:4])-back}{dt[4:]}'
        b = [p for p in px if p[0] <= tgt][-1]
        print(f'  {back}년 전 {b[0]} 종가 {b[1]:.2f}$ 에 샀다면: 산 값 대비 지금 한 해 분배 {s4/b[1]*100:.2f}% → 1억이면 {s4/b[1]*1e4:.0f}만원(세전) · 그때 분배율(그 전 4회 합 ÷ 그날 종가) {sum([a for d,a in dv if d<=b[0]][-4:])/b[1]*100:.2f}%')
    yr = {}
    for d, a in dv: yr[d[:4]] = yr.get(d[:4], 0) + a
    print('  해마다 주당 분배 합($):', {y: round(v, 4) for y, v in yr.items() if y >= '2017'})
