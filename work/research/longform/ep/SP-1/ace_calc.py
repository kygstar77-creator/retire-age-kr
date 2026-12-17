# SP-1 ACE 360200: 운용사 화면 API의 기준가·분배금으로 '분배금 재투자 세전 수익률'을 TIGER와 같은 날짜로 셈 (youtube-loop 2026-12-17)
# 자료: raw/ace_1217.json (papi.aceetf.co.kr/api/funds/K55101D78195/performance·dividend). 검산: 2023-12-16→2026-12-16 55.99 = 화면 yy3ErnRt 55.99, 5년 75.46 ≈ 75.51
import json,os
j=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'raw','ace_1217.json'),encoding='utf-8'))
nav={str(x['std_DT']):x['fundPrice'] for x in j['performance']['priceList']}
on=lambda d:max(x for x in nav if x<=d)
def run(s,e):
    a,b=on(s),on(e); u=1
    for r in j['dividend']:
        if a<r['std_DT']<=b: u*=1+r['dividend_PRI']/nav[on(r['std_DT'])]
    return round((u*nav[b]/nav[a]-1)*100,2)
for s,e in [('20211216','20261215'),('20231218','20261215'),('20231216','20261216'),('20211216','20261216')]:
    print(s,e,run(s,e))
