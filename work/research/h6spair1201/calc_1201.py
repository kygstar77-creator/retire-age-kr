"""h6spair1201 — 쇼츠 h6s_before 짝 글 계산. 국토부 아파트 매매 실거래(서울 강남구 11680) 11/30 받은 것(ep/H-6/raw/rt1201), 해제 뺌.
① 은마 84㎡(전용 76~85 중 84대) 계약 기간 4묶음 가운데 값 ② 대치동 다른 아파트 전용 80~86㎡: 1년 전 묶음(2025.10~12)과 요즘 묶음(2026.10~11)에 둘 다 거래 있는 단지만 가운데 값 비교."""
import json, os, sys, glob, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
H=os.path.dirname(os.path.abspath(__file__))
RAW=os.path.join(H,'..','longform','ep','H-6','raw','rt1201')
rows=[]
for f in sorted(glob.glob(os.path.join(RAW,'11680_*_trade.json'))):
    for r in json.load(open(f,encoding='utf-8')):
        if r.get('cdealType'): continue
        d=f"{r['dealYear']}.{int(r['dealMonth']):02d}.{int(r['dealDay']):02d}"
        rows.append(dict(d=d,nm=r['aptNm'],dong=r['umdNm'],ar=float(r['excluUseAr']),p=int(r['dealAmount'].replace(',',''))/10000,fl=int(r['floor']),gbn=r['dealingGbn'],buyer=r['buyerGbn'],y=r['buildYear']))
G=[('2025.10~12',lambda d:d<'2026.01'),('2026.01~06',lambda d:'2026.01'<=d<'2026.07'),('2026.07~09',lambda d:'2026.07'<=d<'2026.10'),('2026.10~11',lambda d:d>='2026.10')]
em=[r for r in rows if r['nm']=='은마' and r['dong']=='대치동' and 84<=r['ar']<85]
print(f'은마 84㎡ 해제 뺀 매매 {len(em)}건 (면적 {sorted(set(r["ar"] for r in em))})')
meds=[]
for lab,f in G:
    v=[r['p'] for r in em if f(r['d'])]; meds.append(st.median(v))
    print(f'  {lab}: {len(v)}건 가운데 {st.median(v):.2f}억 최저 {min(v):.2f} 최고 {max(v):.2f}')
print(f'  처음→끝 {meds[0]:.2f}→{meds[-1]:.2f} ({meds[-1]-meds[0]:+.2f}억, {(meds[-1]/meds[0]-1)*100:+.1f}%) · 1~6월부터 {meds[1]:.2f}→{meds[-1]:.2f} ({meds[-1]-meds[1]:+.2f}억, {(meds[-1]/meds[1]-1)*100:+.1f}%)')
print('  최근 5건:',[(r['d'],r['p'],r['fl']) for r in sorted(em,key=lambda r:r['d'])[-5:]])
# ② 대치동 다른 단지
print('\n대치동 전용 80~86㎡ 단지별 (1년 전 2025.10~12 vs 요즘 2026.10~11, 둘 다 거래 있는 곳)')
dc={}
for r in rows:
    if r['dong']!='대치동' or not (80<=r['ar']<=86): continue
    dc.setdefault(r['nm'],[]).append(r)
out=[]
for nm,v in dc.items():
    a=[r['p'] for r in v if r['d']<'2026.01']; b=[r['p'] for r in v if r['d']>='2026.10']
    if a and b: out.append((nm,v[0]['y'],len(a),st.median(a),len(b),st.median(b),(st.median(b)/st.median(a)-1)*100))
for o in sorted(out,key=lambda x:x[6]): print(f'  {o[0]}({o[1]}년) 1년 전 {o[2]}건 {o[3]:.2f}억 → 요즘 {o[4]}건 {o[5]:.2f}억 ({o[6]:+.1f}%)')
print(f'  단지 수 {len(out)} · 변화율 가운데 {st.median([o[6] for o in out]):+.1f}% · 내림 {sum(o[6]<0 for o in out)} 오름 {sum(o[6]>0 for o in out)}')
