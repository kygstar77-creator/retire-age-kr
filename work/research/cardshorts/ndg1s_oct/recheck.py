# ndg1s_oct 올리기 전 확인 — 노원·도봉·강북 2026년 계약분을 오늘 다시 받아 calc.py를 다시 돌림(2021~2025는 research/rt 그대로)
import sys, os, json, shutil, glob, time
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); W = os.path.normpath(os.path.join(H, '..', '..', '..'))
sys.path.insert(0, W); import rtmolit
RT = os.path.join(W, 'research', 'rt'); OUT = os.path.join(H, 'rt')
for lawd in ('11350', '11320', '11305'):
    for p in glob.glob(os.path.join(RT, lawd + '_202[1-5]??_trade.json')): shutil.copy2(p, OUT)
    for m in range(1, 13):
        ym = f'2026{m:02d}'
        json.dump(rtmolit.fetch('trade', lawd, ym), open(os.path.join(OUT, f'{lawd}_{ym}_trade.json'), 'w', encoding='utf-8'), ensure_ascii=False); time.sleep(0.2)
src = open(os.path.join(W, 'research', 'longform', 'ep', 'NDG-1', 'calc.py'), encoding='utf-8').read()
a = "RT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'rt')"
assert a in src
import io, contextlib
b = io.StringIO()
class O(io.StringIO):
    def reconfigure(self, **k): pass
b = O()
with contextlib.redirect_stdout(b): exec(compile(src.replace(a, f'RT = r"{OUT}"'), 'calc', 'exec'), {'__file__': os.path.join(H, 'calc.py')})
open(os.path.join(H, 'calc_out_1217.txt'), 'w', encoding='utf-8').write(b.getvalue())
