"""② 보조: 같은 단지·같은 넓이끼리 1년 전(2025.10~12)↔요즘(2026.10~11) 가운데 값 변화 — 대치동·강남구, 단지×전용면적(반올림 — 은마 76.79㎡→77, 84.43㎡→84) 묶음이 두 기간 모두 거래 있는 것만. 해제 뺌. 원자료 ep/H-6/raw/rt1201(11/30 받음)."""
import json, os, sys, glob, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
H=os.path.dirname(os.path.abspath(__file__))
RAW=os.path.join(H,'..','longform','ep','H-6','raw','rt1201')
rows=[]
for f in sorted(glob.glob(os.path.join(RAW,'11680_*_trade.json'))):
    for r in json.load(open(f,encoding='utf-8')):
        if r.get('cdealType'): continue
        d=f"{r['dealYear']}.{int(r['dealMonth']):02d}"
        rows.append((d,r['umdNm'],r['aptSeq'],r['aptNm'],round(float(r['excluUseAr'])),int(r['dealAmount'].replace(',',''))/10000))
def run(label,flt,minn=1):
    g={}
    for d,dong,seq,nm,ar,p in rows:
        if not flt(dong): continue
        k=(seq,nm,ar); g.setdefault(k,[[],[]])
        if d<'2026.01': g[k][0].append(p)
        elif d>='2026.10': g[k][1].append(p)
    ch=[(k,len(a),len(b),(st.median(b)/st.median(a)-1)*100) for k,(a,b) in g.items() if len(a)>=minn and len(b)>=minn]
    c=[x[3] for x in ch]
    print(f'{label} (각 기간 {minn}건 이상): 묶음 {len(c)}개 · 변화율 가운데 {st.median(c):+.1f}% · 내림 {sum(x<0 for x in c)} · 오름 {sum(x>0 for x in c)} · 같음 {sum(x==0 for x in c)}')
    return ch
for m in (1,2):
    run('대치동',lambda d:d=='대치동',m); run('강남구',lambda d:True,m)
ch=run('강남구',lambda d:True,2)
em=[x for x in ch if x[0][1]=='은마']; print('은마 줄:',em)
rank=sorted(ch,key=lambda x:x[3]); print('강남구 2건 이상 묶음 중 은마 84 순위(많이 내린 순):',[i+1 for i,x in enumerate(rank) if x[0][1]=='은마' and x[0][2]==84], '/', len(rank))
print('가장 많이 내린 5:',[(x[0][1],x[0][2],round(x[3],1)) for x in rank[:5]])
print('\n대치동 10묶음 자세히')
g={}
for d,dong,seq,nm,ar,p in rows:
    if dong!='대치동': continue
    k=(nm,ar); g.setdefault(k,[[],[]])
    if d<'2026.01': g[k][0].append(p)
    elif d>='2026.10': g[k][1].append(p)
for k,(a,b) in sorted(g.items(),key=lambda kv:(st.median(kv[1][1])/st.median(kv[1][0]) if kv[1][0] and kv[1][1] else 9)):
    if a and b: print(f'  {k[0]} {k[1]}㎡: 1년 전 {len(a)}건 {st.median(a):.2f}억 → 요즘 {len(b)}건 {st.median(b):.2f}억 ({(st.median(b)/st.median(a)-1)*100:+.1f}%)')
