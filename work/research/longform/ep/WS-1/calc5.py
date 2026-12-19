# WS-1 셈5(12/19 youtube-loop) — 특수 임대 뺀 실제 전환율을 넓이별·보증금 비중별(반전세 vs 월세 위주)로
import sys, os, collections, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
here=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(here,'calc.py'),encoding='utf-8').read().split('def pct')[0]; exec(src)
GAP=int(sys.argv[1]) if len(sys.argv)>1 else 1000
def q(v,p): v=sorted(v); return v[int(len(v)*p)]
for y in (2025,2026):
    D=load(y)
    jeon=collections.defaultdict(list); gu=collections.defaultdict(list)
    for r in D:
        if r['_rent']==0: jeon[(r['aptSeq'],r['_band'])].append(r['_dep']); gu[(r['sggCd'],r['_band'])].append(r['_dep'])
    gm={k:st.median(v) for k,v in gu.items()}
    area=collections.defaultdict(list); ratio=collections.defaultdict(list); jm_all=collections.defaultdict(list)
    for r in D:
        k=(r['aptSeq'],r['_band'])
        if r['_rent']>0 and k in jeon:
            jm=st.median(jeon[k]); gap=jm-r['_dep']
            if gap<GAP: continue
            g=gm.get((r['sggCd'],r['_band']))
            if g and jm<g*0.5: continue
            c=r['_rent']*12/gap*100
            a=r['_ar']; ab='60㎡ 이하' if a<=60 else ('60~85㎡' if a<=85 else '85㎡ 넘음')
            area[ab].append(c)
            rr=r['_dep']/jm; rb='보증금이 전세의 절반 이상(반전세)' if rr>=0.5 else '보증금이 전세의 절반 미만(월세 위주)'
            ratio[rb].append(c); jm_all[ab].append(jm)
    print(f'[{y}]')
    for k in ('60㎡ 이하','60~85㎡','85㎡ 넘음'):
        v=area[k]; print(f'   {k}: {len(v):,}건 중앙 {st.median(v):.2f}% (사분위 {q(v,.25):.2f}~{q(v,.75):.2f}) · 같은 칸 전세 중앙의 중앙 {st.median(jm_all[k]):,.0f}만원')
    for k,v in ratio.items(): print(f'   {k}: {len(v):,}건 중앙 {st.median(v):.2f}% (사분위 {q(v,.25):.2f}~{q(v,.75):.2f})')
