# CC-1 끝날 6개 1년 총수익(야후 adjclose, 세전, 2차) — youtube-loop 2026-12-17 · 마지막 끝날 11/18 → 12/16
import json, datetime as dt, urllib.request
def adj(t):
    out={}
    for f in (f'raw/1217/{t}_chart.json',f'raw/1217/{t}_recent.json'):
        r=json.load(open(f))['chart']['result'][0]
        a=r['indicators'].get('adjclose',[{}])[0].get('adjclose') or r['indicators']['quote'][0]['close']
        for ts,c in zip(r['timestamp'],a):
            d=dt.datetime.fromtimestamp(ts,dt.timezone(dt.timedelta(hours=9))).date()
            if c and ('chart' in f or d not in out): out[d]=c
    return out
K,T=adj('441640.KS'),adj('458730.KS')
def tr(px,end):
    e=max(d for d in px if d<=end); s=max(d for d in px if d<=end.replace(year=end.year-1))
    return round((px[e]/px[s]-1)*100,1)
for e in ['2024-12-06','2025-06-05','2025-12-05','2026-03-05','2026-06-05','2026-12-16']:
    d=dt.date.fromisoformat(e); k,t=tr(K,d),tr(T,d); print(e,k,t,'커버드콜' if k>t else '일반형')
u='https://api.finance.naver.com/siseJson.naver?symbol=441640&requestType=1&startTime=20251215&endTime=20251217&timeframe=day'
print(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read().decode('utf-8','replace'))
