# sq1s_cash(12/4 19:20 후보) 올리기 전 다시 셈 — SQ-1 calc_mix.py 50행과 같은 식: 최근 4회 분배 합(주당) ÷ 최근 종가 × 1억 (세전, 환율 고정 가정)
# 분배: 나스닥 배당 API(없으면 Yahoo events=div, work/apis.dividends) · 종가: Yahoo v8 chart 일봉 마지막 값(미국 장 마감)
import sys, os, json, datetime, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
W = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); sys.path.insert(0, W)
import apis
def close(sym):
    d = json.load(urllib.request.urlopen(urllib.request.Request(f'https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=10d&interval=1d', headers={'User-Agent': 'Mozilla/5.0'}), timeout=25))
    r = d['chart']['result'][0]; ts = r['timestamp']; c = r['indicators']['quote'][0]['close']
    rows = [(datetime.datetime.fromtimestamp(t, datetime.timezone(datetime.timedelta(hours=-5))).strftime('%Y-%m-%d'), v) for t, v in zip(ts, c) if v]
    return rows[-1]
out = {}
for s in ('SCHD', 'QQQ'):
    dv = apis.dividends(s, 2)[-4:]; dt, px = close(s)
    out[s] = (sum(a for _, a in dv), px)
    print(f'{s} 최근 4회 분배 {[f"{d} {a:.4f}" for d, a in dv]} 합 {sum(a for _, a in dv):.4f}$ · 종가 {dt} {px:.2f}$ · 분배율 {sum(a for _, a in dv)/px*100:.2f}%')
ys, yq = out['SCHD'][0]/out['SCHD'][1], out['QQQ'][0]/out['QQQ'][1]
print(f'1억 연 분배 어림(세전, 환율 고정): SCHD 100% {1e4*ys:.0f}만원 · 50% {1e4*(ys+yq)/2:.0f}만원 · QQQ 100% {1e4*yq:.0f}만원')
