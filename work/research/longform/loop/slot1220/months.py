# 확인 1(참모): 10월만 튄 것인지 — 7~10월 해마다 월세 낀 비율·84㎡ 전세 가운데 (국토부 전월세, 같은 셈)
import sys, os, json, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__))
sgg = json.load(open(os.path.join(H, '..', '..', '..', 'seoul_sgg.json'), encoding='utf-8'))
def n(s): return int(str(s).replace(',', '') or 0)
for m in ('07', '08', '09', '10'):
    for y in ('2025', '2026'):
        rows = []
        for lawd in sgg: rows += json.load(open(os.path.join(H, 'raw', f'{lawd}_{y}{m}_rent.json'), encoding='utf-8'))
        w = sum(1 for r in rows if n(r['monthlyRent']) > 0)
        j = [n(r['deposit']) for r in rows if n(r['monthlyRent']) == 0 and 80 <= float(r['excluUseAr']) <= 86]
        g = sum(1 for r in rows if r.get('contractType') == '갱신')
        print(f'{y}-{m}: 계약 {len(rows):,} · 월세 낀 {w/len(rows)*100:.1f}% · 84㎡ 전세 가운데 {st.median(j):,.0f}만원(n {len(j)}) · 갱신 {g/len(rows)*100:.1f}%')
