# sq5pair1202 — 쇼츠 sq1s_5yr 짝 글: 5년 전 1억, QQQ·SCHD 반반(해마다 10월 말 다시 맞춤) vs QQQ만, 달마다 길
# 자료: 야후 chart API 월봉 수정종가(분배 재투자). 1억을 넣은 날 달러로 바꿔 굴림(환율 고정, 세전)
import json, urllib.request, datetime, sys
UA = {'User-Agent': 'Mozilla/5.0'}
P1 = int(datetime.datetime(2021, 9, 1).timestamp()); P2 = int(datetime.datetime(2026, 12, 3).timestamp())
S = {}
for t in ('QQQ', 'SCHD'):
    for iv in ('1d',):
        u = f'https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1={P1}&period2={P2}&interval={iv}&events=div'
        j = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
        open(f'raw/{t}_{iv}.json', 'w', encoding='utf-8').write(json.dumps(j))
        r = j['chart']['result'][0]
        ts = [datetime.datetime.utcfromtimestamp(x + 4 * 3600).date().isoformat() for x in r['timestamp']]
        S[t] = dict(zip(ts, r['indicators']['adjclose'][0]['adjclose']))
days = sorted(set(S['QQQ']) & set(S['SCHD']))
# 월말 거래일
me = {}
for d in days: me[d[:7]] = d
months = [me[k] for k in sorted(me) if k >= '2021-10']
START = me['2021-10']; END_OCT = me['2026-10']; LAST = days[-1]
print('시작', START, '10월말 끝', END_OCT, '마지막 거래일', LAST)
def run(w_s, rebal=True, end=LAST, daily=False):
    q = S['QQQ']; s = S['SCHD']
    val = 1.0; uq = val * (1 - w_s) / q[START]; us = val * w_s / s[START]
    path = []
    seq = [d for d in days if START <= d <= end] if daily else [m for m in months if m <= end]
    if end not in seq: seq.append(end)
    for d in seq:
        v = uq * q[d] + us * s[d]
        path.append((d, v))
        if rebal and d[5:7] == '10' and d != START and d in me.values():
            uq = v * (1 - w_s) / q[d]; us = v * w_s / s[d]
    return path
def mdd(path):
    pk = 0; m = 0; at = None
    for d, v in path:
        pk = max(pk, v); dd = v / pk - 1
        if dd < m: m = dd; at = d
    return m, at
res = {}
for name, w in (('반반', .5), ('QQQ만', 0.0), ('SCHD만', 1.0)):
    p_oct = run(w, end=END_OCT); p_last = run(w, end=LAST); pd_ = run(w, end=LAST, daily=True)
    under = [d for d, v in p_last if v < 1.0]
    low = min(p_last, key=lambda x: x[1])
    res[name] = dict(oct=p_oct[-1][1], last=p_last[-1][1], mdd_m=mdd(p_last), mdd_d=mdd(pd_), under=len(under), under_first=under[0] if under else None, under_last=under[-1] if under else None, low=low, path=p_last)
    print(f"{name}: 10월말 {p_oct[-1][1]*1e8:,.0f}원 · {LAST} {p_last[-1][1]*1e8:,.0f}원 · 월말 낙폭 {mdd(p_last)[0]*100:.1f}% ({mdd(p_last)[1]}) · 일 낙폭 {mdd(pd_)[0]*100:.1f}% ({mdd(pd_)[1]}) · 1억 밑 월말 {len(under)}번 ({under[0] if under else '-'}~{under[-1] if under else '-'}) · 가장 낮은 월말 {low[0]} {low[1]*1e8:,.0f}원")
# 달마다 어느 쪽이 앞섰나
a = res['반반']['path']; b = res['QQQ만']['path']
ahead = sum(1 for (d, x), (_, y) in zip(a, b) if x > y)
print(f'월말 {len(a)-1}번 중(시작 뺌) 반반이 앞선 달 {sum(1 for (d,x),(_,y) in list(zip(a,b))[1:] if x>y)}번')
last_flip = None
for (d, x), (_, y) in list(zip(a, b))[1:]:
    print(d, f'반반 {x*1e8/1e4:,.0f}만', f'QQQ만 {y*1e8/1e4:,.0f}만', '반반 앞' if x > y else 'QQQ 앞')
# 해마다(10월 말 기준) 값
print('--- 해마다 10월 말')
for d, x in a:
    if d[5:7] == '10':
        y = dict(b)[d]; z = dict(res['SCHD만']['path'])[d]
        print(d, f'반반 {x*1e4:,.0f}만', f'QQQ만 {y*1e4:,.0f}만', f'SCHD만 {z*1e4:,.0f}만')
