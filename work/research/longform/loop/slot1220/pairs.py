# JS-1 research 확인 3(참모): 구 가운데 값 방향 vs 같은 단지(aptSeq)·같은 면적(전용 1㎡ 반올림) 짝 방향
# 국토부 전월세 실거래(RTMSDataSvcAptRent) 7~10월 2025 ↔ 2026, 순수 전세(월세 0)만. 짝 = 두 해 모두 2건 이상인 (단지,면적)
import sys, os, json, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__))
sgg = json.load(open(os.path.join(H, '..', '..', '..', 'seoul_sgg.json'), encoding='utf-8'))
def n(s): return int(str(s).replace(',', '') or 0)
def load(lawd, y):
    rows = []
    for m in ('07', '08', '09', '10'): rows += json.load(open(os.path.join(H, 'raw', f'{lawd}_{y}{m}_rent.json'), encoding='utf-8'))
    return rows
tot_pairs = []; tot_w = {}
print('구 | 84㎡ 전세 가운데 25→26 | 짝 수 | 짝 변화 가운데 | 짝 중 오른 비율 | 같은 단지 묶음 월세 낀 비율 25→26 | 구 전체 월세 낀 25→26 | 방향 같음?')
for lawd, name in sgg.items():
    A, B = load(lawd, '2025'), load(lawd, '2026')
    def med84(R): 
        j = [n(r['deposit']) for r in R if n(r['monthlyRent']) == 0 and 80 <= float(r['excluUseAr']) <= 86]
        return st.median(j) if j else None
    def grp(R):
        d = {}
        for r in R:
            if n(r['monthlyRent']) == 0: d.setdefault((r['aptSeq'], round(float(r['excluUseAr']))), []).append(n(r['deposit']))
        return d
    ga, gb = grp(A), grp(B)
    ch = [st.median(gb[k]) / st.median(ga[k]) - 1 for k in ga if k in gb and len(ga[k]) >= 2 and len(gb[k]) >= 2]
    tot_pairs += ch
    # 월세 낀 비율: 두 해 모두 계약 있는 단지만
    sa = {r['aptSeq'] for r in A}; sb = {r['aptSeq'] for r in B}; both = sa & sb
    wa = [n(r['monthlyRent']) > 0 for r in A if r['aptSeq'] in both]; wb = [n(r['monthlyRent']) > 0 for r in B if r['aptSeq'] in both]
    WA, WB = sum(n(r['monthlyRent']) > 0 for r in A) / len(A), sum(n(r['monthlyRent']) > 0 for r in B) / len(B)
    ma, mb = med84(A), med84(B)
    g84 = (mb / ma - 1) if ma and mb else None
    pm = st.median(ch) if ch else None
    same = '-' if (g84 is None or pm is None) else ('같음' if (g84 >= 0) == (pm >= 0) else '다름')
    wsame = '같음' if ((WB - WA) >= 0) == ((sum(wb)/len(wb) - sum(wa)/len(wa)) >= 0) else '다름'
    print(f"{name} | {ma and f'{ma/1e4:.2f}'}→{mb and f'{mb/1e4:.2f}'}억 ({g84*100:+.1f}%) | {len(ch)} | {pm*100:+.1f}% | {sum(c>0 for c in ch)/len(ch)*100:.0f}% | {sum(wa)/len(wa)*100:.1f}→{sum(wb)/len(wb)*100:.1f}% | {WA*100:.1f}→{WB*100:.1f}% | 전세 {same}·월세 {wsame}")
print(f'서울 전체 짝 {len(tot_pairs)} · 변화 가운데 {st.median(tot_pairs)*100:+.1f}% · 오른 짝 {sum(c>0 for c in tot_pairs)/len(tot_pairs)*100:.0f}%')
