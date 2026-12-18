"""LEV-1 대조 줄 'S2 2021-11-19 시작 실제 수정 종가' 둘째 출처 (12/19 LEV-1 제작 담당)
- TQQQ·QLD: Yahoo 종가(배당 빼기 전)로 같은 식을 다시 셈 — 이 구간(2016-12-05~2026-11-27) Yahoo 종가는 Nasdaq 공식 시세(S8)와 같은 날 차 최대 0.014%(nasdaq_xcheck_out_1208.txt)
- QQQ: FRED NASDAQ100(S9, 원 자료 Nasdaq) 지수로 같은 식 — QQQ가 따라가는 지수. 차이는 배당(수정 종가에 들어감)·보수
12/19 api.nasdaq.com 직접 받기는 403·시간 초과라 새로 받지 못함(받은 파일만 씀)."""
import json,sys,datetime as d
sys.stdout.reconfigure(encoding='utf-8')
def yh(t,key):
    r=json.load(open(f'yh_{t}_1208.json',encoding='utf-8'))['chart']['result'][0]
    arr=r['indicators']['adjclose'][0]['adjclose'] if key=='adj' else r['indicators']['quote'][0]['close']
    return {d.datetime.fromtimestamp(a,d.timezone.utc).date().isoformat():v for a,v in zip(r['timestamp'],arr) if v}
F={o['date']:float(o['value']) for o in json.load(open('fred_NASDAQ100_1208.json',encoding='utf-8'))['observations'] if o['value'] not in ('.','')}
def row(name,s,end='2026-11-27'):
    ks=sorted(k for k in s if '2021-11-19'<=k<=end); b=s[ks[0]]; mn=min(ks,key=lambda k:s[k]); last=ks[-1]
    be=next((k for k in ks if k>mn and s[k]>=b),None)
    print(f'{name:<28} 시작 {ks[0]} 최저 {mn} {s[mn]/b*100:.1f}% 지금 {last} {s[last]/b:.2f}배 본전 {be}')
print('# 2021-11-19 시작 — 둘째 출처 대조 (real2021_out_1209.txt와 견줌)')
for t in ('QQQ','QLD','TQQQ'): row(f'{t} Yahoo 수정 종가(S2)',yh(t,'adj'))
for t in ('QLD','TQQQ'): row(f'{t} Yahoo 종가=Nasdaq 종가(S8)',yh(t,'close'))
row('나스닥100 지수 FRED(S9)',F,end='2026-11-27')
