# WS-1 셈3(12/19) — 데시앙 1.05% 같은 특수 임대 빼는 기준: 같은 칸 전세 중앙 대비 보증금·월세 분포, 계약 표 확인
import sys, os, collections, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
here=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(here,'calc.py'),encoding='utf-8').read().split('def pct')[0]; exec(src)
for y in (2025,2026):
    D=load(y)
    jeon=collections.defaultdict(list)
    for r in D:
        if r['_rent']==0: jeon[(r['aptSeq'],r['_band'])].append(r['_dep'])
    rows=[]
    for r in D:
        k=(r['aptSeq'],r['_band'])
        if r['_rent']>0 and k in jeon:
            gap=st.median(jeon[k])-r['_dep']
            if gap>=1000: rows.append((r,r['_rent']*12/gap*100,st.median(jeon[k]),len(jeon[k])))
    if y==2025:
        ds=[x for x in rows if '데시앙' in x[0]['aptNm'] and x[0]['sggCd']=='11260']
        print(f'[{y}] 데시앙(중랑) {len(ds)}건')
        for r,c,jm,jn in ds[:12]: print(f"   {r['excluUseAr']}㎡ 보증{r['_dep']} 월{r['_rent']} 전세중앙{jm}({jn}건) 전환{c:.2f}% 계약구분:{r.get('contractType','')} 갱신:{r.get('useRRRight','')}")
    c=[x[1] for x in rows]; c.sort()
    q=lambda p:c[int(len(c)*p)]
    print(f'[{y}] 전체 {len(c):,} 하위1% {q(.01):.2f} 5% {q(.05):.2f} 중앙 {q(.5):.2f} 95% {q(.95):.2f} 99% {q(.99):.2f}')
    # 단지별: 그 단지 전세 중앙이 같은 구 같은 넓이칸 전세 중앙의 절반 아래 = 공공·특수 임대 의심
    gu=collections.defaultdict(list)
    for r in D:
        if r['_rent']==0: gu[(r['sggCd'],r['_band'])].append(r['_dep'])
    gm={k:st.median(v) for k,v in gu.items()}
    sus=collections.Counter(); keep=[]
    for r,cv,jm,jn in rows:
        g=gm.get((r['sggCd'],r['_band']))
        if g and jm < g*0.5: sus[r['aptNm']]+=1
        else: keep.append(cv)
    print(f'   전세 중앙이 같은 구·넓이 절반 아래인 단지 계약 {sum(sus.values())}건 ({len(sus)}곳) 상위:',sus.most_common(6))
    print(f'   뺀 뒤 {len(keep):,}건 중앙 {st.median(keep):.2f}%')
