# 12/20 칸 후보 A 사전 셈: 서울 아파트 전월세 2025-10 vs 2026-10 (국토부 RTMSDataSvcAptRent, 계약일 기준 10월분)
# 2026-10은 신고 기한(30일) 지나 거의 다 참 · 2025-10은 1년 뒤 받은 값이라 다 참 → 건수 비교는 '신고 늦은 몫' 한계
import sys, os, json, glob, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__))
sgg = json.load(open(os.path.join(H, '..', '..', '..', 'seoul_sgg.json'), encoding='utf-8'))
def n(s): return int(str(s).replace(',', '') or 0)
def load(ym):
    out = {}
    for lawd in sgg:
        p = os.path.join(H, 'raw', f'{lawd}_{ym}_rent.json')
        out[lawd] = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else []
    return out
A, B = load('202510'), load('202610')
def summ(rows):
    tot = len(rows); wol = [r for r in rows if n(r['monthlyRent']) > 0]; jeon = [r for r in rows if n(r['monthlyRent']) == 0]
    j84 = [n(r['deposit']) for r in jeon if 80 <= float(r['excluUseAr']) <= 86]
    w84 = [n(r['monthlyRent']) for r in wol if 80 <= float(r['excluUseAr']) <= 86]
    return tot, len(wol), (len(wol) / tot * 100 if tot else 0), (st.median(j84) if j84 else 0), len(j84), (st.median(w84) if w84 else 0)
allA = sum(A.values(), []); allB = sum(B.values(), [])
for lab, rows in (('2025-10', allA), ('2026-10', allB)):
    t, w, p, j, jn, wm = summ(rows)
    print(f'서울 {lab}: 계약 {t:,} · 월세 낀 {w:,} ({p:.1f}%) · 84㎡ 전세 가운데 보증금 {j:,}만원(n {jn}) · 84㎡ 월세 가운데 {wm}만원')
print('\n구별 (2025-10 → 2026-10): 계약 수 · 월세 비중 · 84㎡ 전세 가운데')
rows = []
for lawd, name in sgg.items():
    a, b = summ(A[lawd]), summ(B[lawd])
    rows.append((name, a, b))
for name, a, b in sorted(rows, key=lambda x: -(x[2][2] - x[1][2])):
    ch = (b[3] / a[3] - 1) * 100 if a[3] and b[3] else float('nan')
    print(f'{name:5} {a[0]:>5}→{b[0]:>5} ({(b[0]/a[0]-1)*100:+.0f}%) · 월세 {a[2]:.1f}→{b[2]:.1f}%p · 84전세 {a[3]:,}→{b[3]:,} ({ch:+.1f}%)')
# 갱신 계약 비율(contractType '갱신')
for lab, rows_ in (('2025-10', allA), ('2026-10', allB)):
    g = sum(1 for r in rows_ if r.get('contractType') == '갱신'); u = sum(1 for r in rows_ if r.get('useRRRight') == '사용')
    print(f'{lab}: 갱신 {g:,} ({g/len(rows_)*100:.1f}%) · 갱신요구권 사용 {u:,}')
