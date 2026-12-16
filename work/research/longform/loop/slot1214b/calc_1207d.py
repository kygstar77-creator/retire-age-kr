# calc_1207d: 댓글 질문 답 재료 — 동별·준공 1996 전/후 2년 오른 폭 가운데(calc_1207 out 그대로, 130곳). youtube-loop 12/7 07시
import sys, os, statistics as st, importlib.util
sys.stdout.reconfigure(encoding='utf-8')
H=os.path.dirname(os.path.abspath(__file__))
spec=importlib.util.spec_from_file_location('c',os.path.join(H,'calc_1207.py')); c=importlib.util.module_from_spec(spec)
_o=sys.stdout; sys.stdout=open(os.devnull,"w",encoding="utf-8"); spec.loader.exec_module(c); sys.stdout=_o
from collections import defaultdict
D=defaultdict(list)
for o in c.out: D[o[2]].append(o)
print('동별 2년 오른 폭 가운데(단지 3곳 이상) · 2년차 ㎡당 가운데의 가운데')
for k,L in sorted(D.items(), key=lambda kv:-st.median([o[0] for o in kv[1]])):
    if len(L)>=3: print(f'  {k} {len(L)}곳 {st.median([o[0] for o in L])*100:+.1f}%')
a=[o[0] for o in c.out if o[3] and o[3]<=1996]; b=[o[0] for o in c.out if o[3] and o[3]>1996]
print(f'준공 1996 이전 {len(a)}곳 {st.median(a)*100:+.1f}% · 1997 이후 {len(b)}곳 {st.median(b)*100:+.1f}%')
