# MD-1: 목동신시가지 1~14단지 국토부 매매 실거래 — 최근 1년(2025-12~2026-11) vs 그 전 1년(2024-12~2025-11), ㎡당 가운데 값
# 단지 = 정비몽땅 대표지번(stage_cleanup_1201.md)과 같은 본번. 해제(cdealType 있음) 뺌. (youtube-loop 12/1)
import sys, os, json, glob, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
HERE=os.path.dirname(os.path.abspath(__file__))
D={1:('목동',901),2:('목동',902),3:('목동',903),4:('목동',904),5:('목동',912),6:('목동',911),7:('목동',925),
   8:('신정동',314),9:('신정동',312),10:('신정동',311),11:('신정동',325),12:('신정동',326),13:('신정동',327),14:('신정동',329)}
STAGE={k:'조합설립인가' for k in D}; STAGE[3]='추진위원회승인'
key={(u,b):k for k,(u,b) in D.items()}
rows=[]
for f in sorted(glob.glob(os.path.join(HERE,'raw','rt1207all','11470_*_trade.json'))):
    for r in json.load(open(f,encoding='utf-8')):
        if (r.get('cdealType') or '').strip(): continue
        k=key.get((r['umdNm'].strip(),int(r['bonbun'] or 0)))
        if not k or '목동신시가지' not in r['aptNm']: continue
        ym=int(r['dealYear'])*100+int(r['dealMonth'])
        amt=int(r['dealAmount'].replace(',',''))*10000; ar=float(r['excluUseAr'])
        rows.append(dict(k=k,ym=ym,amt=amt,ar=ar,ppm=amt/ar,nm=r['aptNm']))
new=lambda r: r['ym']>=202512
print('목동신시가지 1~14단지 거래(해제 뺌):',len(rows),'· 최근 1년',sum(new(r) for r in rows),'· 그 전 1년',sum(not new(r) for r in rows))
print('이름 확인:',sorted({(r['k'],r['nm']) for r in rows}))
out=[]
for k in D:
    a=[r['ppm'] for r in rows if r['k']==k and not new(r)]; b=[r['ppm'] for r in rows if r['k']==k and new(r)]
    if not a or not b: print(k,'표본 없음',len(a),len(b)); continue
    ma,mb=st.median(a),st.median(b)
    out.append((k,STAGE[k],len(a),len(b),ma,mb,mb/ma-1))
print('단지|단계|전1년 건|최근1년 건|전 ㎡당(만원)|최근 ㎡당(만원)|변화')
for k,s,na,nb,ma,mb,c in out: print(f'{k}|{s}|{na}|{nb}|{ma/1e4:,.0f}|{mb/1e4:,.0f}|{c*100:+.1f}%')
cs=[c for *_,c in out]
print('단지 가운데 변화',f'{st.median(cs)*100:+.1f}%','· 오른 곳',sum(c>0 for c in cs),'/',len(cs),'· 최대',max(out,key=lambda x:x[6])[0],'· 최소',min(out,key=lambda x:x[6])[0])
# 84㎡ 안팎(80~90㎡) 최근 1년 가운데 거래값
for k in D:
    b=[r['amt'] for r in rows if r['k']==k and new(r) and 80<=r['ar']<=90]
    if b: print(f'{k}단지 84㎡대 최근1년 {len(b)}건 가운데 {st.median(b)/1e8:.2f}억')
# 월별 거래 수(14단지 합)
from collections import Counter
c=Counter(r['ym'] for r in rows); print('월별',sorted(c.items()))
# (12/2 덧붙임) 84㎡대 그 전 1년 가운데 거래값 — 최근 1년과 같은 단지
for k in D:
    a=[r['amt'] for r in rows if r['k']==k and not new(r) and 80<=r['ar']<=90]
    b=[r['amt'] for r in rows if r['k']==k and new(r) and 80<=r['ar']<=90]
    if a: print(f'{k}단지 84㎡대 그전1년 {len(a)}건 가운데 {st.median(a)/1e8:.2f}억 · 최근1년 {len(b)}건')
