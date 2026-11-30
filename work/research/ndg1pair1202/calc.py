# ndg1pair1202 — NDG-1(12/2 11:30) 짝 글 '노도강 460곳 전체 표'. NDG-1 calc.py ③②와 같은 정의·같은 파일(work/research/rt, 12/1 00:44 받음)로 전체 목록을 뽑는다(firemap-write-b 12/1)
# ③ 같은 단지·같은 면적(전용 ㎡ 반올림): 2021년 최고가 vs 2026-07~11 가운데 값(그 기간 거래 3건 이상) · ② 2026 신고가(2021~2025 최고 넘은 2026 거래)
import json, os, glob, sys, statistics as st, collections
sys.stdout.reconfigure(encoding='utf-8')
RT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'rt')
GU = {'11350': '노원구', '11320': '도봉구', '11305': '강북구'}
def num(s): return float(str(s or '0').replace(',', '') or 0) / 10000
rows = []
for code, gname in GU.items():
    for p in sorted(glob.glob(os.path.join(RT, f'{code}_*_trade.json'))):
        if 'offi' in p: continue
        try: d = json.load(open(p, encoding='utf-8'))
        except Exception: continue
        for r in d:
            if not isinstance(r, dict) or 'aptNm' not in r: continue
            if r.get('cdealType') or r.get('buyerGbn') == '공공기관': continue
            ym = f"{r['dealYear']}{str(r['dealMonth']).zfill(2)}"
            rows.append(dict(gu=gname, apt=(r.get('aptNm') or '').strip(), dong=r.get('umdNm'), a=round(float(r['excluUseAr'])), ym=ym, amt=num(r['dealAmount'])))
print(f'# 노도강 아파트 매매 {len(rows)}건 · 계약월 {min(r["ym"] for r in rows)}~{max(r["ym"] for r in rows)} (해제·공공기관 매수 뺌)')
g = collections.defaultdict(list)
for r in rows: g[(r['gu'], r['dong'], r['apt'], r['a'])].append(r)
res = []
for k, v in g.items():
    p21 = [r['amt'] for r in v if r['ym'][:4] == '2021']
    now = [r['amt'] for r in v if '202607' <= r['ym'] <= '202611']
    if p21 and len(now) >= 3: res.append((k, max(p21), st.median(now), len(now), st.median(now) / max(p21)))
rat = [x[4] for x in res]
over = sum(1 for x in rat if round(x, 9) >= 1); u80 = sum(1 for x in rat if round(x, 9) < 0.8)
print(f'\n## 요약 묶음 {len(res)}개 · 가운데 {st.median(rat)*100:.1f}% · 넘은 {over} · 80~100% {len(res)-over-u80} · 80% 밑 {u80}')
for gname in GU.values():
    rr = [x[4] for x in res if x[0][0] == gname]
    print(f'  {gname}: 묶음 {len(rr)} · 가운데 {st.median(rr)*100:.1f}% · 넘은 {sum(1 for x in rr if round(x,9)>=1)} · 80% 밑 {sum(1 for x in rr if round(x,9)<0.8)}')
dd = collections.defaultdict(list)
for x in res: dd[(x[0][0], x[0][1])].append(x[4])
print('\n## 동별(묶음 5개 이상) 가운데')
for (gu, dong), rr in sorted(dd.items(), key=lambda z: -st.median(z[1])):
    if len(rr) >= 5: print(f'  {gu} {dong} · 묶음 {len(rr)} · 가운데 {st.median(rr)*100:.1f}% · 넘은 {sum(1 for x in rr if round(x,9)>=1)}')
hi = {}
for k, v in g.items():
    before = [r['amt'] for r in v if r['ym'] < '202601']; new = [r for r in v if r['ym'] >= '202601']
    if before and new:
        top = max(before); o = [r for r in new if r['amt'] > top]
        if o: hi[k] = (top, max(r['amt'] for r in o), len(o))
print(f'\n## 신고가 묶음 {len(hi)}개 · 460 목록 안 {sum(1 for x in res if x[0] in hi)}개')
print('\n## 전체 목록(구→동→단지→면적, 2021 최고 → 2026-07~11 가운데, 건수, 비율, *=2026 신고가 묶음)')
for x in sorted(res, key=lambda x: (list(GU.values()).index(x[0][0]), x[0][1], x[0][2], x[0][3])):
    (gu, dong, apt, a), mx, md, n, q = x
    print(f'L|{gu}|{dong}|{apt}|{a}|{mx:.2f}|{md:.3f}|{n}|{q*100:.1f}|{"*" if x[0] in hi else ""}')
