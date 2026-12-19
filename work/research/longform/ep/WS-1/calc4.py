# WS-1 셈4(12/19 10:5x youtube-loop) — 새 단지(준공 5년 안) 5.05%가 세이지움태릉입구역 한 곳 쏠림인지: 특수 임대 뺀 뒤, 그 단지 빼고 다시
import sys, os, collections, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
here=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(here,'calc.py'),encoding='utf-8').read().split('def pct')[0]; exec(src)
for y in (2025,2026):
    D=load(y)
    jeon=collections.defaultdict(list); gu=collections.defaultdict(list)
    for r in D:
        if r['_rent']==0: jeon[(r['aptSeq'],r['_band'])].append(r['_dep']); gu[(r['sggCd'],r['_band'])].append(r['_dep'])
    gm={k:st.median(v) for k,v in gu.items()}
    new=[];old=[];cnt=collections.Counter()
    for r in D:
        k=(r['aptSeq'],r['_band'])
        if r['_rent']>0 and k in jeon:
            jm=st.median(jeon[k]); gap=jm-r['_dep']
            if gap<1000: continue
            g=gm.get((r['sggCd'],r['_band']))
            if g and jm<g*0.5: continue
            c=r['_rent']*12/gap*100
            try: by=int(r.get('buildYear') or 0)
            except: by=0
            if by and y-by<=5: new.append((r['aptNm'],c)); cnt[r['aptNm']]+=1
            elif by: old.append(c)
    allnew=[c for _,c in new]
    print(f'[{y}] 새 단지(준공 5년 안) {len(allnew):,}건 중앙 {st.median(allnew):.2f}% · 넘은 단지 {len(old):,}건 중앙 {st.median(old):.2f}%')
    print('   새 단지 건수 상위:',cnt.most_common(5))
    top=cnt.most_common(1)[0][0]
    rest=[c for n,c in new if n!=top]
    print(f'   가장 많은 {top} 빼면 {len(rest):,}건 중앙 {st.median(rest):.2f}%')
    rest2=[c for n,c in new if '세이지움' not in n]
    print(f'   세이지움 빼면 {len(rest2):,}건 중앙 {st.median(rest2):.2f}%')
