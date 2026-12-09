# JS-1 대본 전 확인(12/9 12시): 서초·은평 — 84㎡ 순수 전세 거래가 어느 단지에서 났나, 2025 ↔ 2026 (구 가운데 값이 내린 까닭 = 단지 섞임인지)
import sys, os, json, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__))
sgg = json.load(open(os.path.join(H, '..', '..', '..', 'seoul_sgg.json'), encoding='utf-8'))
def n(s): return int(str(s).replace(',', '') or 0)
def load(lawd, y):
    rows = []
    for m in ('07', '08', '09', '10'): rows += json.load(open(os.path.join(H, 'raw', f'{lawd}_{y}{m}_rent.json'), encoding='utf-8'))
    return [r for r in rows if n(r['monthlyRent']) == 0 and 80 <= float(r['excluUseAr']) <= 86]
for lawd, name in sgg.items():
    if name not in ('서초구', '은평구', '도봉구'): continue
    A, B = load(lawd, '2025'), load(lawd, '2026')
    def by(R):
        d = {}
        for r in R: d.setdefault(r['aptSeq'], {'nm': r.get('aptNm'), 'v': []})['v'].append(n(r['deposit']))
        return d
    a, b = by(A), by(B)
    print(f'\n== {name} 84㎡ 순수 전세: 2025 {len(A)}건 가운데 {st.median([n(r["deposit"]) for r in A])/1e4:.2f}억 · 2026 {len(B)}건 가운데 {st.median([n(r["deposit"]) for r in B])/1e4:.2f}억')
    allp = [v for x in a.values() for v in x['v']]
    # 비싼 쪽(2025 가운데 위) 단지의 거래 몫
    medA = st.median(allp)
    hiA = sum(len(x['v']) for x in a.values() if st.median(x['v']) >= medA)
    hiB = sum(len(b[k]['v']) for k in b if k in a and st.median(a[k]['v']) >= medA)
    print(f'2025 가운데({medA/1e4:.2f}억) 이상 단지의 거래 몫: 2025 {hiA}/{len(A)}={hiA/len(A)*100:.0f}% → 2026 {hiB}/{len(B)}={hiB/len(B)*100:.0f}%')
    keys = sorted(set(a) | set(b), key=lambda k: -(len(a.get(k, {'v': []})['v']) + len(b.get(k, {'v': []})['v'])))[:12]
    print('단지 | 2025 건·가운데 | 2026 건·가운데')
    for k in keys:
        x, y = a.get(k), b.get(k)
        nm = (x or y)['nm']
        f = lambda z: f"{len(z['v'])}건 {st.median(z['v'])/1e4:.2f}억" if z else '0건'
        print(f'{nm} | {f(x)} | {f(y)}')
