# calc_1207k: 생존자 편향 점검(editor·제미나이 12/7 17:08) — 145곳 거름(네 해 모두 5건 이상)에서 빠진 단지는 어땠나.
# 빠진 단지 중 Y1(발표 전 1년)·Y3(최근 1년)에 각 1건·3건 이상 있는 곳의 ㎡당 가운데 변화. 묶음은 calc_1207e와 같음. youtube-loop 12/7 18시
import sys, os, statistics as st, importlib.util
sys.stdout.reconfigure(encoding='utf-8')
H=os.path.dirname(os.path.abspath(__file__))
spec=importlib.util.spec_from_file_location('e',os.path.join(H,'calc_1207e.py')); e=importlib.util.module_from_spec(spec)
_o=sys.stdout; sys.stdout=open(os.devnull,"w",encoding="utf-8"); spec.loader.exec_module(e); sys.stdout=_o
g=e.g; keep={(o['nm'],o['umd'],o['by']) for o in e.out}
print('네 해에 거래가 한 건이라도 있는 단지',len(g),'· 145곳 표본',len(keep),'· 빠진 단지',len(g)-len(keep))
drop=[k for k in g if k not in keep]
print('빠진 단지 거래 건수 합',sum(sum(len(y) for y in g[k]) for k in drop),'· 표본 거래',sum(sum(len(y) for y in g[k]) for k in keep))
nz=[k for k in drop if len(g[k][3])==0]; print('빠진 단지 중 최근 1년 거래 0건',len(nz))
for mn in (1,3):
    L=[k for k in drop if len(g[k][1])>=mn and len(g[k][3])>=mn]
    ch=[st.median(g[k][3])/st.median(g[k][1])-1 for k in L]
    if ch: print(f'빠진 단지 중 발표 전 1년·최근 1년 각 {mn}건 이상 {len(L)}곳 · 가운데 {st.median(ch)*100:+.1f}% · 내린 곳 {sum(1 for x in ch if x<0)}곳 · 최저 {min(ch)*100:+.1f}%')
    S1=e.c.sd; 
    for grp in ('1차','2차','그밖'):
        LL=[k for k in L if (('1차' if S1(k[0],k[1]) else ('2차' if k[0] in e.S2 else '그밖'))==grp)]
        cc=[st.median(g[k][3])/st.median(g[k][1])-1 for k in LL]
        if cc: print(f'   {grp} {len(LL)}곳 가운데 {st.median(cc)*100:+.1f}% · 내린 곳 {sum(1 for x in cc if x<0)}')
by_d=[k[2] for k in drop if k[2]]; by_k=[k[2] for k in keep if k[2]]
print(f'준공연도 가운데 · 빠진 {st.median(by_d)} · 표본 {st.median(by_k)} · 빠진 단지 1996년 이전 {sum(1 for b in by_d if b<=1996)}곳 / 1997년 이후 {sum(1 for b in by_d if b>1996)}곳')
print('빠진 단지 네 해 거래 가운데(건)',st.median([sum(len(y) for y in g[k]) for k in drop]),'· 표본',st.median([sum(len(y) for y in g[k]) for k in keep]))
