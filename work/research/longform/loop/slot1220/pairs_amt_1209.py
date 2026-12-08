# JS-1 질문 '작년보다 2억 올랐다' — 같은 단지 짝(pairs.py와 같은 기준)의 원 단위 변화 분포
import sys, os, json, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(os.path.join(H, '..', '..', '..', '..'))
sgg = json.load(open(os.path.join(W, 'research', 'seoul_sgg.json'), encoding='utf-8'))
def n(s): return int(str(s).replace(',', '') or 0)
def load(lawd, y):
    rows = []
    for m in ('07', '08', '09', '10'): rows += json.load(open(os.path.join(H, 'raw', f'{lawd}_{y}{m}_rent.json'), encoding='utf-8'))
    return rows
def grp(R):
    d = {}
    for r in R:
        if n(r['monthlyRent']) == 0: d.setdefault((r['aptSeq'], round(float(r['excluUseAr']))), []).append(n(r['deposit']))
    return d
diff = []
for lawd in sgg:
    ga, gb = grp(load(lawd, '2025')), grp(load(lawd, '2026'))
    diff += [st.median(gb[k]) - st.median(ga[k]) for k in ga if k in gb and len(ga[k]) >= 2 and len(gb[k]) >= 2]
N = len(diff)
print(f'짝 {N} · 원 단위 변화 가운데 {st.median(diff):,.0f}만원')
for t in (5000, 10000, 20000):
    k = sum(d >= t for d in diff); print(f'{t/1e4:.1f}억 이상 오른 짝 {k} ({k/N*100:.1f}%)')
print(f'내린 짝 {sum(d < 0 for d in diff)} ({sum(d < 0 for d in diff)/N*100:.1f}%)')
