# WS-1 셈 — 서울 25개 구 아파트 전월세 실거래(국토부 RTMSDataSvcAptRent, raw/ 12/18 받음)
# 계약월 10~11월, 2025 vs 2026. 월세 계약 = monthlyRent > 0, 전세 = 0.
# 실제 전환율 = 월세×12 ÷ (같은 칸 전세 보증금 중앙 − 그 월세 계약 보증금) — 칸 = 같은 단지(aptSeq)·전용 5㎡ 단위·같은 해.
import sys, os, json, glob, re, statistics as st, collections
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.abspath(os.path.join(H, '..', '..', '..', '..'))
SGG = json.load(open(os.path.join(W, 'research', 'seoul_sgg.json'), encoding='utf-8'))
def num(s): return int(re.sub(r'[^\d]', '', s or '0') or 0)
def load(y, months=(10, 11)):
    out = []
    for m in months:
        for f in glob.glob(os.path.join(H, 'raw', f'*_{y}{m:02d}_rent.json')):
            for r in json.load(open(f, encoding='utf-8')):
                r['_rent'] = num(r['monthlyRent']); r['_dep'] = num(r['deposit']); r['_ar'] = float(r['excluUseAr'] or 0)
                r['_band'] = int(r['_ar'] // 5) * 5; out.append(r)
    return out
def pct(a, b): return 100 * a / b if b else 0
for months, lab in (((10, 11), '10~11월'), ((10,), '10월만(11월 신고 덜 들어옴 대조)')):
    print(f'\n######## 계약월 {lab}')
    for y in (2025, 2026):
        D = load(y, months); w = [r for r in D if r['_rent'] > 0]
        ct = collections.Counter(r['contractType'] or '(빈칸)' for r in D)
        new = [r for r in D if r['contractType'] == '신규']; nw = [r for r in new if r['_rent'] > 0]
        print(f'{y}: 전체 {len(D):,} · 월세 {len(w):,} ({pct(len(w), len(D)):.1f}%) · 계약구분 {dict(ct)} · 신규 중 월세 {len(nw):,}/{len(new):,} ({pct(len(nw), len(new)):.1f}%)')
        if w: print(f'   월세 중앙 {st.median(r["_rent"] for r in w):g}만원 · 월세 보증금 중앙 {st.median(r["_dep"] for r in w):,}만원 · 100만원 이상 {pct(sum(r["_rent"]>=100 for r in w), len(w)):.1f}%')
    if months != (10, 11): continue
    for y in (2025, 2026):
        D = load(y)
        jeon = collections.defaultdict(list)
        for r in D:
            if r['_rent'] == 0: jeon[(r['aptSeq'], r['_band'])].append(r['_dep'])
        rates, rates_gu, ex = [], collections.defaultdict(list), []
        for r in D:
            k = (r['aptSeq'], r['_band'])
            if r['_rent'] > 0 and k in jeon:
                jd = st.median(jeon[k]); gap = jd - r['_dep']
                if gap >= 1000:   # 보증금 차 1천만원 미만은 비율이 튀어서 뺀다(뺀 수 따로 셈)
                    cr = r['_rent'] * 12 / gap * 100; rates.append(cr); rates_gu[r['sggCd']].append(cr)
                    ex.append((r['aptNm'], r['_ar'], jd, r['_dep'], r['_rent'], cr))
        print(f'\n[{y}] 같은 칸 전세 있는 월세 계약 {len(rates):,}건 · 실제 전환율 중앙 {st.median(rates):.2f}% · 사분위 {st.quantiles(rates, n=4)[0]:.2f}~{st.quantiles(rates, n=4)[2]:.2f}%')
        print(f'   1억당 월세(중앙) {st.median(rates)*1e4/12/100:.0f}만원')
        g = sorted(((SGG[c], len(v), st.median(v)) for c, v in rates_gu.items() if len(v) >= 30), key=lambda x: -x[2])
        print('   구별(30건 이상) 높은 순:', ', '.join(f'{n} {m:.2f}%({k})' for n, k, m in g[:5]))
        print('   낮은 순:', ', '.join(f'{n} {m:.2f}%({k})' for n, k, m in g[-5:]))
        print('   30건 미만 구:', [SGG[c] for c, v in rates_gu.items() if len(v) < 30])
