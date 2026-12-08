"""SN-1 자료조사 계산 (youtube-loop 2026-12-03)
S1 FRED NASDAQ100 일별 → 월말 종가(1986-01~) · S2 Yahoo ^GSPC 월봉 종가(2차) · S3 Shiller ie_data.xls 월평균(2차 대조)
S4 FRED DEXKOUS 일별 → 월말(원화) · S5 Yahoo QQQ·SPY adjclose(분배 재투자, 2차)
규칙: 시작 달 말 종가에 사서 H년 뒤 같은 달 말 종가에 판다. 시작 달은 두 지수 모두 값이 있는 달."""
import csv, json, datetime as dt, statistics as st, xlrd, os
os.chdir(r'C:/Users/강영준/Documents/GitHub/retire-age-kr/work/research/longform/ep/SN-1')
SL = 'raw/pre1209/'

def fred_monthly(path):
    o = {}
    for a, b in csv.reader(open(path)):
        if a[:1].isdigit() and b not in ('', '.'):
            d = dt.date.fromisoformat(a); o[(d.year, d.month)] = (d, float(b))  # 마지막 날이 남음
    return o

def yh(sym, adj=False):
    r = json.load(open(f'{SL}yh_{sym}_1202.json', encoding='utf-8'))['chart']['result'][0]
    q = r['indicators']['adjclose'][0]['adjclose'] if adj else r['indicators']['quote'][0]['close']
    o = {}
    for t, a in zip(r['timestamp'], q):
        if a is None: continue
        d = dt.datetime.fromtimestamp(t, dt.UTC); o[(d.year, d.month)] = a
    return o

N = {k: v[1] for k, v in fred_monthly('raw/pre1209/fred_NASDAQ100.csv').items()}
Ndate = {k: v[0] for k, v in fred_monthly('raw/pre1209/fred_NASDAQ100.csv').items()}
FX = {k: v[1] for k, v in fred_monthly('raw/pre1209/fred_DEXKOUS.csv').items()}
S = yh('GSPC'); NY = yh('NDX')
# 마지막 달(진행 중) 빼기: FRED 마지막 날이 그 달 말이 아니면 제외
last = max(N);
if Ndate[last].day < 25: N.pop(last)
S = {k: v for k, v in S.items() if k <= max(N)}

print('S1 FRED NASDAQ100 월말', min(N), max(N), len(N))
# 대조 1: Yahoo ^NDX 월봉 종가 vs FRED 월말
diffs = [abs(NY[k] / N[k] - 1) for k in N if k in NY]
print(f'대조 Yahoo ^NDX vs FRED 월말: {len(diffs)}달, 차이 가운데 {st.median(diffs)*100:.3f}% · 최대 {max(diffs)*100:.2f}% · 0.5% 넘는 달 {sum(d>0.005 for d in diffs)}')
# 대조 2: Shiller 월평균 vs Yahoo ^GSPC 월말 (방향 확인용 — 평균 vs 말이라 같을 수 없음)
sh = xlrd.open_workbook('raw/shiller_ie_data.xls').sheet_by_name('Data'); SH = {}
for i in range(8, sh.nrows):
    v = sh.row_values(i)
    if isinstance(v[0], float) and isinstance(v[1], float):
        y = int(v[0]); m = int(round((v[0] - y) * 100)); SH[(y, m)] = v[1]

ms = [m for m in sorted(N) if m in S]
print('공통 달', ms[0], ms[-1], len(ms))
res = {}
for H in (5, 10, 15, 20):
    n = H * 12; rows = []
    for i in range(len(ms) - n):
        a, b = ms[i], ms[i + n]
        if b != (a[0] + H, a[1]): continue
        rn, rs = N[b] / N[a], S[b] / S[a]
        rk_n = rn * FX[b] / FX[a] if a in FX and b in FX else None
        rk_s = rs * FX[b] / FX[a] if a in FX and b in FX else None
        rows.append((a, rn, rs, rk_n, rk_s))
    res[H] = rows
    w = sum(r[1] > r[2] for r in rows)
    print(f'\n[{H}년] 시작 {len(rows)}번 ({rows[0][0]}~{rows[-1][0]}) · 나스닥100 더 남음 {w} · S&P500 더 남음 {len(rows)-w} ({(len(rows)-w)/len(rows)*100:.1f}%)')
    print(f'  배수 가운데 나스닥100 {st.median(r[1] for r in rows):.2f} · S&P500 {st.median(r[2] for r in rows):.2f}')
    print(f'  손해(배수<1) 나스닥100 {sum(r[1]<1 for r in rows)}번 · S&P500 {sum(r[2]<1 for r in rows)}번')
    worstN = min(rows, key=lambda r: r[1]); worstS = min(rows, key=lambda r: r[2])
    print(f'  나스닥100 최악 시작 {worstN[0]} x{worstN[1]:.2f} (그때 S&P500 x{worstN[2]:.2f}) · S&P500 최악 {worstS[0]} x{worstS[2]:.2f}')
    bestN = max(rows, key=lambda r: r[1]); print(f'  나스닥100 최고 시작 {bestN[0]} x{bestN[1]:.2f} (S&P500 x{bestN[2]:.2f})')
    sw = [r[0] for r in rows if r[2] > r[1]]
    # S&P500이 이긴 시작 달을 이어진 덩어리로
    runs = [];
    for m in sw:
        if runs and (m[0]*12+m[1]) - (runs[-1][-1][0]*12+runs[-1][-1][1]) == 1: runs[-1].append(m)
        else: runs.append([m])
    print('  S&P500이 이긴 시작 달 덩어리:', '; '.join(f'{r[0][0]}-{r[0][1]:02d}~{r[-1][0]}-{r[-1][1]:02d}({len(r)})' for r in runs))
    # 원화
    kr = [r for r in rows if r[3] is not None]
    print(f'  원화(DEXKOUS) {len(kr)}번: 손해 나스닥100 {sum(r[3]<1 for r in kr)} · S&P500 {sum(r[4]<1 for r in kr)} · 승패 뒤집힘 {sum((r[1]>r[2])!=(r[3]>r[4]) for r in kr)}')
    kl = [r for r in kr if (r[1] >= 1) != (r[3] >= 1) or (r[2] >= 1) != (r[4] >= 1)]
    print(f'  달러론 이익인데 원화론 손해(또는 반대)인 시작 달 {len(kl)}:', ', '.join(f'{r[0][0]}-{r[0][1]:02d}' for r in kl[:12]))
    # 대조: Shiller 월평균으로 센 S&P500 vs Yahoo 월말 — 승패 같은 비율
    sc = [r for r in rows if r[0] in SH and (r[0][0]+H, r[0][1]) in SH]
    agree = sum((r[1] > r[2]) == (r[1] > SH[(r[0][0]+H, r[0][1])] / SH[r[0]]) for r in sc)
    print(f'  대조 Shiller 월평균 S&P500로 바꿔 센 승패 일치 {agree}/{len(sc)}')

# 10년 표: 연도별 시작 12달 중 S&P500 이긴 수
print('\n[10년] 시작 연도별 S&P500 이긴 달 수 / 그 해 시작 달 수 · 나스닥100·S&P500 배수 가운데')
by = {}
for r in res[10]: by.setdefault(r[0][0], []).append(r)
for y, rs in sorted(by.items()):
    print(f'  {y}: {sum(r[2]>r[1] for r in rs)}/{len(rs)} · N x{st.median(r[1] for r in rs):.2f} S x{st.median(r[2] for r in rs):.2f}')

# 분배 재투자(QQQ·SPY adjclose) 10년
Q, P = yh('QQQ', True), yh('SPY', True)
qm = [m for m in sorted(Q) if m in P and m <= max(N)]
for H in (5, 10, 15):
    rows = [(qm[i], Q[qm[i+H*12]]/Q[qm[i]], P[qm[i+H*12]]/P[qm[i]]) for i in range(len(qm)-H*12)]
    w = sum(r[1] > r[2] for r in rows)
    print(f'\n[분배 재투자 {H}년] QQQ vs SPY {rows[0][0]}~{rows[-1][0]} {len(rows)}번 · QQQ 더 남음 {w} · SPY {len(rows)-w} · 가운데 QQQ x{st.median(r[1] for r in rows):.2f} SPY x{st.median(r[2] for r in rows):.2f}')
    # 같은 시작 달의 가격지수 승패와 다른 수
    same = [r for r in rows if r[0] in N and (r[0][0]+H, r[0][1]) in N and r[0] in S]
    flip = sum((r[1] > r[2]) != (N[(r[0][0]+H, r[0][1])]/N[r[0]] > S[(r[0][0]+H, r[0][1])]/S[r[0]]) for r in same)
    print(f'  같은 시작 달 가격지수 승패와 다른 것 {flip}/{len(same)}')

# 가장 최근 시작(10년 전) 예시: 1억 넣었다면
for a in [(2015, 10), (2016, 11), (2000, 3), (1999, 12), (2007, 10)]:
    b = (a[0]+10, a[1])
    if a in N and b in N and a in S and b in S:
        print(f'\n예시 {a}→{b}: 1억 → 나스닥100 {N[b]/N[a]:.2f}억 · S&P500 {S[b]/S[a]:.2f}억' + (f' · 원화 N {N[b]/N[a]*FX[b]/FX[a]:.2f} S {S[b]/S[a]*FX[b]/FX[a]:.2f} (환율 {FX[a]:.1f}→{FX[b]:.1f})' if a in FX and b in FX else ''))

# 시작 달에 나스닥100이 그때까지 최고 월말 종가보다 몇 % 아래였나 → 10년 승패 (댓글 질문 '떨어졌을 땐 나스닥?')
print('\n[10년] 시작 때 나스닥100 고점 대비 깊이별 S&P500 이긴 수')
mx = 0; dd = {}
for m in sorted(N): mx = max(mx, N[m]); dd[m] = N[m] / mx - 1
B = [(-0.0001, 0.01, '고점(0%)'), (-0.10, -0.0001, '0~-10%'), (-0.30, -0.10, '-10~-30%'), (-1, -0.30, '-30% 넘게')]
for lo, hi, name in B:
    rs = [r for r in res[10] if lo < dd[r[0]] <= hi]
    if rs: print(f'  {name}: {len(rs)}번 중 S&P500 이김 {sum(r[2]>r[1] for r in rs)}')
for r in res[10]:
    if r[2] > r[1] and r[0] in [(1998, 11), (2000, 3), (2000, 10), (2001, 1)]:
        print(f'  예 {r[0]} 시작 때 깊이 {dd[r[0]]*100:.1f}% · N x{r[1]:.2f} S x{r[2]:.2f}')
sw = [r for r in res[10] if r[2] > r[1]]
print(f'  S&P500 이긴 27번 시작 때 깊이 범위 {min(dd[r[0]] for r in sw)*100:.1f}% ~ {max(dd[r[0]] for r in sw)*100:.1f}%')
nx = [r for r in res[10] if r[0] > (2001, 1)]
print(f'  2001-02 뒤 시작 {len(nx)}번 · S&P500 이김 {sum(r[2]>r[1] for r in nx)}')
# 반반(처음에 반씩, 그대로 둠) 10년: 배수 = (N+S)/2
hh = [(r[1] + r[2]) / 2 for r in res[10]]
print(f'\n[10년 반반 그대로] 가운데 x{st.median(hh):.2f} · 손해 {sum(h<1 for h in hh)}번')
