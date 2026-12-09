# sn1s_won 12/9 16시 PD: 이해 시험 5/5 'S&P500만 왜 28→48번' — SN-1 calc.py 앞부분(원문 읽기·10년 행 만들기) 그대로 돌려 원화로 새로 손해가 된 시작 달의 달러 배수를 본다
import os, sys, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
EP = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'longform', 'ep', 'SN-1'))
src = open(os.path.join(EP, 'calc.py'), encoding='utf-8').read()
src = src[:src.index("print('S1 FRED")]   # 자료 읽기까지만
g = {'__file__': os.path.join(EP, 'calc.py')}; exec(src, g)
N, S, FX = g['N'], g['S'], g['FX']
ms = [m for m in sorted(N) if m in S]; H = 10; n = H * 12; rows = []
for i in range(len(ms) - n):
    a, b = ms[i], ms[i + n]
    if b != (a[0] + H, a[1]) or a not in FX or b not in FX: continue
    f = FX[b] / FX[a]; rows.append((a, N[b] / N[a], S[b] / S[a], f))
print('10년 시작', len(rows))
for nm, k in (('나스닥100', 1), ('S&P500', 2)):
    d = sum(r[k] < 1 for r in rows); w = sum(r[k] * r[3] < 1 for r in rows)
    new = [r for r in rows if r[k] >= 1 and r[k] * r[3] < 1]
    print(f'{nm}: 달러 손해 {d} · 원화 손해 {w} · 원화로 새로 손해 {len(new)} · 그 달들 달러 배수 {min(r[k] for r in new):.2f}~{max(r[k] for r in new):.2f} · 환율 배수 {min(r[3] for r in new):.2f}~{max(r[3] for r in new):.2f}' if new else f'{nm}: 달러 {d} 원화 {w}')
    print('   시작 달:', ', '.join(f'{r[0][0]}-{r[0][1]:02d}' for r in new))
    near = [r for r in rows if 1 <= r[k] < 1.3]; print(f'   달러로 원금~1.3배 사이로 끝난 시작 달 {len(near)}')
    print(f'   10년 배수 가운데 {st.median(r[k] for r in rows):.2f}')
