# h6s_jeonse 12/19 PD: 은마(대치동) 전월세 신고 월별 건수 — raw/rt1219 rent(국토교통부 전월세 실거래, 12/19 받음)
# 11/30판(calc_out_1130 '전월세 893건')과 같은 걸름: aptNm 은마·umdNm 대치동
import json, os, sys, collections, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
RT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'raw','rt1219')
MS=['202510','202511','202512','202601','202602','202603','202604','202605','202606','202607','202608','202609','202610','202611','202612']
R=[]
for m in MS:
    d=json.load(open(os.path.join(RT,f'11680_{m}_rent.json'),encoding='utf-8')); R+=[r for r in d if isinstance(r,dict) and r.get('aptNm','').replace(' ','')=='은마' and r.get('umdNm')=='대치동']
print(f'## 은마 전월세 {len(R)}건(2025-10~2026-12 계약, 12/19 받음)')
def ym(r): return f"{r['dealYear']}.{str(r['dealMonth']).zfill(2)}"
def num(s): return int(str(s or '0').replace(',','').strip() or 0)
c=collections.Counter(ym(r) for r in R)
jw=collections.Counter(ym(r) for r in R if num(r.get('monthlyRent'))==0)
ww=collections.Counter(ym(r) for r in R if num(r.get('monthlyRent'))>0)
print('달 | 합 | 전세(월세 0) | 월세')
for k in sorted(c): print(k,c[k],jw[k],ww[k])
print('11/30판 값: 2025.12 162 · 2026.09 20 · 2026.10 3')
mx=max(c.items(),key=lambda x:x[1]); print('가장 많은 달',mx)
w=[k for k in sorted(c) if '2025.12'<=k<='2026.11']; print('12달 2025-12~2026-11 합',sum(c[k] for k in w))
for k in ['2026.09','2026.10','2026.11']: print(k,c[k], f'= 최다 달의 {c[k]/mx[1]*100:.1f}%')
print('2~6월',[c[k] for k in ['2026.02','2026.03','2026.04','2026.05','2026.06']])
print('갱신(contractType 갱신)', collections.Counter((ym(r), r.get('contractType','')) for r in R if r.get('contractType')).most_common(40))
print('샘플 키', list(R[0].keys()) if R else None)
