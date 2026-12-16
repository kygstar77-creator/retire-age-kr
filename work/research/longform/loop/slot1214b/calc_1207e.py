# calc_1207e: 발표 전 2년까지 넣어 네 해(Y0 2022-12~2023-11 · Y1 2023-12~2024-11 · Y2 2024-12~2025-11 · Y3 2025-12~2026-11) 단지별 ㎡당 가운데.
# 물음: 1차 선도 단지는 발표(2024-11-27) 전 해에 먼저 올랐나? 단지 묶음은 calc_1207c와 같음. 해제 거래 뺌. youtube-loop 12/7 08시
import sys, os, json, glob, statistics as st, importlib.util
from collections import defaultdict
sys.stdout.reconfigure(encoding='utf-8')
H=os.path.dirname(os.path.abspath(__file__))
spec=importlib.util.spec_from_file_location('c',os.path.join(H,'calc_1207.py')); c=importlib.util.module_from_spec(spec)
_o=sys.stdout; sys.stdout=open(os.devnull,"w",encoding="utf-8"); spec.loader.exec_module(c); sys.stdout=_o
S2={'시범삼성','시범한신','시범한양','파크타운(대림)','파크타운(롯데)','푸른마을(쌍용)','푸른마을(신성)','한솔마을(1단지)(청구)','한솔마을(2단지)(LG)','이매촌(삼성)','이매촌(삼환)','파크타운(삼익)','파크타운(서안)','한솔마을(3단지)(한일)'}
rows=list(c.rows)
for p in sorted(glob.glob(os.path.join(H,'raw_pre','41135_*_trade.json'))):
    for r in json.load(open(p,encoding='utf-8')):
        if r.get('cdealType','').strip(): continue
        ym=int(r['dealYear'])*100+int(r['dealMonth'])
        amt=int(r['dealAmount'].replace(',','')); ar=float(r['excluUseAr'])
        rows.append(dict(nm=r['aptNm'],umd=r.get('umdNm',''),ym=ym,ppm=amt/ar,amt=amt,ar=ar,by=int(r['buildYear'] or 0)))
def yr(ym): return 0 if ym<=202311 else 1 if ym<=202411 else 2 if ym<=202511 else 3
g=defaultdict(lambda:[[],[],[],[]])
for r in rows: g[(r['nm'],r['umd'],r['by'])][yr(r['ym'])].append(r['ppm'])
print('거래(해제 뺌) 네 해',len(rows))
N=5
out=[]
for (nm,umd,by),Y in g.items():
    if all(len(y)>=N for y in Y):
        m=[st.median(y) for y in Y]
        grp='1차' if c.sd(nm,umd) else ('2차' if nm in S2 else '그밖')
        out.append(dict(nm=nm,umd=umd,by=by,m=m,n=[len(y) for y in Y],grp=grp))
print(f'네 해 모두 {N}건 이상 단지 {len(out)}곳')
def med(L,i,j): return st.median([o['m'][j]/o['m'][i]-1 for o in L])*100
for k in ['1차','2차','그밖','그밖1996전']:
    L=[o for o in out if (o['grp']==k) or (k=='그밖1996전' and o['grp']=='그밖' and o['by'] and o['by']<=1996)]
    if not L: continue
    print(f'{k} {len(L)}곳 · 발표 전 해(Y0→Y1) {med(L,0,1):+.1f}% · 발표 뒤 1년(Y1→Y2) {med(L,1,2):+.1f}% · 그다음 해(Y2→Y3) {med(L,2,3):+.1f}% · 3년 통틀어(Y1→Y3) {med(L,1,3):+.1f}% · 4해(Y0→Y3) {med(L,0,3):+.1f}%')
print('1차 단지 하나하나 (㎡당 만원, Y0/Y1/Y2/Y3, 건수)')
for o in sorted(out,key=lambda o:o['grp']):
    if o['grp']=='1차': print(f"  {o['nm']}({o['umd']},{o['by']}) "+' / '.join(f'{x:.0f}' for x in o['m'])+f"  {o['n']}  Y0→Y1 {(o['m'][1]/o['m'][0]-1)*100:+.1f}%")
# 월별 1차·그밖 ㎡당 가운데 (발표 앞뒤 흐름)
mon=defaultdict(lambda:defaultdict(list))
keys={(o['nm'],o['umd'],o['by']):o['grp'] for o in out}
for r in rows:
    k=keys.get((r['nm'],r['umd'],r['by']))
    if k: q=(r['ym']//100, (r['ym']%100-1)//3+1); mon[q][k].append(r['ppm'])
print('분기별 ㎡당 가운데(만원) 1차 / 2차 / 그밖 (건수)')
for q in sorted(mon):
    d=mon[q]; print(f'  {q[0]}Q{q[1]} '+' / '.join(f"{st.median(d[k]):.0f}({len(d[k])})" if d[k] else '-' for k in ['1차','2차','그밖']))
