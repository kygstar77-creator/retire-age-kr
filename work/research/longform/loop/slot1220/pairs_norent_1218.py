# JS-1 레드팀 2차(12/18): 짝 계산에 공공임대(단지명 '임대'·'BL'·'국민'·'행복주택'·'영구') 섞였나 — 빼고 다시 셈
import sys, os, json, statistics as st, re
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__))
sgg = json.load(open(os.path.join(H, '..', '..', '..', 'seoul_sgg.json'), encoding='utf-8'))
PAT = re.compile(r'임대|BL|국민|행복주택|영구|휴먼시아')
def n(s): return int(str(s).replace(',', '') or 0)
def load(lawd, y):
    rows = []
    for m in ('07', '08', '09', '10'): rows += json.load(open(os.path.join(H, 'raw', f'{lawd}_{y}{m}_rent.json'), encoding='utf-8'))
    return rows
allp, nor, names, per = [], [], set(), {}
for lawd, name in sgg.items():
    A, B = load(lawd, '2025'), load(lawd, '2026')
    def grp(R):
        d = {}
        for r in R:
            if n(r['monthlyRent']) == 0: d.setdefault((r['aptSeq'], round(float(r['excluUseAr']))), []).append((n(r['deposit']), r.get('aptNm', '')))
        return d
    ga, gb = grp(A), grp(B)
    ch = []
    for k in ga:
        if k in gb and len(ga[k]) >= 2 and len(gb[k]) >= 2:
            c = st.median([x for x, _ in gb[k]]) / st.median([x for x, _ in ga[k]]) - 1
            nm = ga[k][0][1]; allp.append(c)
            if PAT.search(nm): names.add(f'{name} {nm}')
            else: nor.append(c); ch.append(c)
    per[name] = (len(ch), st.median(ch) if ch else None)
f = lambda L: f'{len(L)}개 · 가운데 {st.median(L)*100:+.1f}% · 오른 {sum(c>0 for c in L)/len(L)*100:.1f}% · 내린 {sum(c<0 for c in L)/len(L)*100:.1f}%'
print('전체 ', f(allp)); print('임대 뺌', f(nor)); print('뺀 단지', len(names), sorted(names))
print('임대 뺀 구별 짝 가운데:', ' · '.join(f'{k} {v[0]} {v[1]*100:+.1f}%' for k, v in per.items()))
print('음수 구:', [k for k, v in per.items() if v[1] is not None and v[1] < 0])
