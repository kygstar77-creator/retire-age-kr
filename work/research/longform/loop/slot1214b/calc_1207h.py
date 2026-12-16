# calc_1207h: BD-1 v1.1 재료 — 같은 표본(calc_1207e 145곳·네 해)에서 ① 묶음별 거래 건수 ② 2차 14곳 단지별 ③ 해마다 20건 넘는 단지 하위 ④ 면적대별 ⑤ 84㎡ 환산 금액. youtube-loop 12/7 14시
import sys, os, statistics as st, importlib.util
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')
H=os.path.dirname(os.path.abspath(__file__))
spec=importlib.util.spec_from_file_location('e',os.path.join(H,'calc_1207e.py')); e=importlib.util.module_from_spec(spec)
_o=sys.stdout; sys.stdout=open(os.devnull,"w",encoding="utf-8"); spec.loader.exec_module(e); sys.stdout=_o
out=e.out; rows=e.rows; yr=e.yr
def ch(o,i,j): return (o['m'][j]/o['m'][i]-1)*100
print(f'표본 {len(out)}곳 · 거래 {len(rows)}건')
print('① 묶음별 거래 건수(해제 뺌) Y0/Y1/Y2/Y3 · 단지당 가운데')
for k in ['1차','2차','그밖']:
    L=[o for o in out if o['grp']==k]
    tot=[sum(o['n'][i] for o in L) for i in range(4)]
    print(f"  {k} {len(L)}곳 합 {tot} · Y1→Y2 {(tot[2]/tot[1]-1)*100:+.1f}% · Y2→Y3 {(tot[3]/tot[2]-1)*100:+.1f}% · 단지당 가운데 {[st.median(o['n'][i] for o in L) for i in range(4)]}")
print('② 2차 14곳 단지별 (3년 Y1→Y3 · 최근 1년 Y2→Y3 · 건수)')
for o in sorted([o for o in out if o['grp']=='2차'],key=lambda o:-ch(o,1,3)):
    print(f"  {o['nm']}({o['umd']},{o['by']}) 3년 {ch(o,1,3):+.1f}% · 최근 1년 {ch(o,2,3):+.1f}% · ㎡당 Y1 {o['m'][1]:.0f} → Y3 {o['m'][3]:.0f} · {o['n']}{' ★20+' if min(o['n'])>20 else ''}")
big=[o for o in out if min(o['n'])>20]
print(f'③ 해마다 20건 넘는 단지 {len(big)}곳 — 3년 상위 5 · 하위 5')
for o in sorted(big,key=lambda o:-ch(o,1,3))[:5]: print(f"  상 {o['nm']}({o['umd']},{o['by']},{o['grp']}) {ch(o,1,3):+.1f}% · {o['n']}")
for o in sorted(big,key=lambda o:ch(o,1,3))[:5]: print(f"  하 {o['nm']}({o['umd']},{o['by']},{o['grp']}) {ch(o,1,3):+.1f}% · {o['n']}")
print(f"  20건+ {len(big)}곳 가운데 3년 {st.median(ch(o,1,3) for o in big):+.1f}%")
# ④ 면적대별 — 145곳 단지 안 같은 면적대 거래만, 단지·면적대마다 네 해 5건 이상일 때
keys={(o['nm'],o['umd'],o['by']):o['grp'] for o in out}
def band(a): return '60㎡ 이하' if a<=60 else ('60~85㎡' if a<=85 else '85㎡ 넘음')
gb=defaultdict(lambda:[[],[],[],[]])
for r in rows:
    k=(r['nm'],r['umd'],r['by'])
    if k in keys: gb[(k,band(r['ar']))][yr(r['ym'])].append(r['ppm'])
print('④ 면적대별(단지×면적대 네 해 모두 5건 이상) 3년 Y1→Y3 · 최근 1년 가운데')
bb=defaultdict(list)
for (k,b),Y in gb.items():
    if all(len(y)>=5 for y in Y):
        m=[st.median(y) for y in Y]; bb[b].append((m[3]/m[1]-1, m[3]/m[2]-1, keys[k]))
for b in ['60㎡ 이하','60~85㎡','85㎡ 넘음']:
    L=bb[b]; print(f"  {b} {len(L)}칸 3년 {st.median(x[0] for x in L)*100:+.1f}% · 최근 1년 {st.median(x[1] for x in L)*100:+.1f}% · 1차 {sum(x[2]=='1차' for x in L)}칸")
# ⑤ 84㎡ 환산(묶음 ㎡당 가운데 × 84, 억원) — 묶음 안 단지별 ㎡당 가운데의 가운데
print('⑤ 묶음 ㎡당 가운데×84㎡(억원) Y0/Y1/Y2/Y3')
for k in ['1차','2차','그밖']:
    L=[o for o in out if o['grp']==k]
    v=[st.median(o['m'][i] for o in L)*84/10000 for i in range(4)]
    print(f"  {k} "+' / '.join(f'{x:.2f}' for x in v)+f"  · Y1→Y3 차 {v[3]-v[1]:+.2f}억")
print('④-2 면적대별, 1996 이전 준공 단지만(나이 섞임 빼기)')
old={k for k in keys if k[2] and k[2]<=1996}
bo=defaultdict(list)
for (k,b),Y in gb.items():
    if k in old and all(len(y)>=5 for y in Y):
        m=[st.median(y) for y in Y]; bo[b].append(m[3]/m[1]-1)
for b in ['60㎡ 이하','60~85㎡','85㎡ 넘음']:
    print(f"  {b} {len(bo[b])}칸 3년 {st.median(bo[b])*100:+.1f}%")
print('④-3 같은 단지 안 작은 면적(60㎡ 이하) vs 큰 면적(85㎡ 넘음) 둘 다 있는 단지')
pair=[]
for k in keys:
    a=gb.get((k,'60㎡ 이하')); c=gb.get((k,'85㎡ 넘음'))
    if a and c and all(len(y)>=5 for y in a) and all(len(y)>=5 for y in c):
        ra=st.median(a[3])/st.median(a[1])-1; rc=st.median(c[3])/st.median(c[1])-1; pair.append((k,ra,rc))
print(f"  {len(pair)}곳 · 작은 쪽 가운데 {st.median(p[1] for p in pair)*100:+.1f}% · 큰 쪽 {st.median(p[2] for p in pair)*100:+.1f}% · 작은 쪽이 더 오른 곳 {sum(p[1]>p[2] for p in pair)}곳")
