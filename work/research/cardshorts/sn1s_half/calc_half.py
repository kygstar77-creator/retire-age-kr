# sn1s_half 반반 추가 셈 (PD 12/18) — SN-1 calc.py를 그대로 돌리고(같은 원자료) 반반 줄만 더 찍음: 2000-02 반반 배수·가장 나쁜 반반·손해 비율
#   cd work/research/longform/ep/SN-1 && py -3.12 ../../../cardshorts/sn1s_half/calc_half.py > ../../../cardshorts/sn1s_half/calc_half_1218.txt
import runpy, io, sys, contextlib, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    g = runpy.run_path('calc.py')
res = g['res']
hh = {r[0]: (r[1] + r[2]) / 2 for r in res[10]}
print('[calc.py 그대로 다시 돌린 반반 줄]', [l for l in buf.getvalue().splitlines() if '반반' in l])
print(f'[10년 반반] 시작 {len(hh)}번 · 가운데 x{st.median(hh.values()):.2f} · 손해 {sum(h < 1 for h in hh.values())}번 = {sum(h < 1 for h in hh.values()) / len(hh) * 100:.1f}%')
r = [x for x in res[10] if x[0] == (2000, 2)][0]
print(f'  2000-02 시작: 나스닥100 x{r[1]:.3f} · S&P500 x{r[2]:.3f} · 반반 x{(r[1] + r[2]) / 2:.3f}')
w = min(hh, key=hh.get); print(f'  반반 가장 나쁜 시작 {w} x{hh[w]:.3f}')
print(f'  1억 → 가운데 {st.median(hh.values()) * 1e4:,.0f}만원 · 2000-02 반반 {(r[1] + r[2]) / 2 * 1e4:,.0f}만원')
