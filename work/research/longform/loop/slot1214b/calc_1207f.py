# calc_1207f: BD-1 표본 하나로 통일(145곳, 네 해 모두 5건 이상 = calc_1207e) — 동별·준공연도·가장 많이 오른 단지를 같은 표본·같은 창(Y1→Y3 3년, Y2→Y3 최근 1년)으로 다시 셈. youtube-loop 12/7 10시
import sys, os, statistics as st, importlib.util
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')
H=os.path.dirname(os.path.abspath(__file__))
spec=importlib.util.spec_from_file_location('e',os.path.join(H,'calc_1207e.py')); e=importlib.util.module_from_spec(spec)
_o=sys.stdout; sys.stdout=open(os.devnull,"w",encoding="utf-8"); spec.loader.exec_module(e); sys.stdout=_o
out=e.out
def ch(o,i,j): return (o['m'][j]/o['m'][i]-1)*100
print(f'표본 {len(out)}곳 · 거래 {len(e.rows)}건')
print(f"145곳 가운데 3년(Y1→Y3) {st.median([ch(o,1,3) for o in out]):+.1f}% · 4해(Y0→Y3) {st.median([ch(o,0,3) for o in out]):+.1f}% · 3년 오른 곳 {sum(ch(o,1,3)>0 for o in out)}곳")
print('준공연도(3년 Y1→Y3 · 최근 1년 Y2→Y3)')
for nm,f in [('1996 이전',lambda o:o['by'] and o['by']<=1996),('1997 이후',lambda o:o['by']>=1997)]:
    L=[o for o in out if f(o)]
    print(f"  {nm} {len(L)}곳 3년 {st.median([ch(o,1,3) for o in L]):+.1f}% · 최근 1년 {st.median([ch(o,2,3) for o in L]):+.1f}%")
print('동별(3곳 이상) 3년 Y1→Y3 가운데')
d=defaultdict(list)
for o in out: d[o['umd']].append(o)
for k,L in sorted(d.items(),key=lambda kv:-st.median([ch(o,1,3) for o in kv[1]])):
    if len(L)>=3: print(f"  {k} {len(L)}곳 {st.median([ch(o,1,3) for o in L]):+.1f}%")
print('3년 오른 폭 상위 8곳')
for o in sorted(out,key=lambda o:-ch(o,1,3))[:8]:
    print(f"  {o['nm']}({o['umd']},{o['by']},{o['grp']}) {ch(o,1,3):+.1f}% · 건수 {o['n']}")
print('3년 오른 폭 하위 3곳')
for o in sorted(out,key=lambda o:ch(o,1,3))[:3]:
    print(f"  {o['nm']}({o['umd']},{o['by']},{o['grp']}) {ch(o,1,3):+.1f}% · 건수 {o['n']}")
