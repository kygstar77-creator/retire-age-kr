# SQ-1 쇼츠 sq1s_5yr용 (PD 11/30): calc_mix.py run() 그대로 최근 5년 끝값을 만원 단위로 — 화면 '둘의 차이' 칸 근거
import runpy, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path('calc_mix.py')
a = g['run'](0.5, start=(2021, 10))[0]; b = g['run'](0.0, start=(2021, 10))[0]
print(f'최근 5년 1억 → 반반 {a*1e4:,.0f}만원 · QQQ만 {b*1e4:,.0f}만원 · 차이 {(b-a)*1e4:,.0f}만원')
e = lambda x: f'{int(round(x*1e4))//10000}억 {int(round(x*1e4))%10000:,}만원'
print(f'  억 표기: 반반 {e(a)} · QQQ만 {e(b)}')
