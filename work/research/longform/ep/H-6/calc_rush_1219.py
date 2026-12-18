# h6s_rush 12/19 PD: 은마(대치동) 매매 월별 건수 — raw/rt1219(국토교통부 실거래, 12/19 받음), 해제·공공기관 매수 뺌
# 창: 계약월 2025-12 ~ 2026-11(12달, 신고 기한 30일 지난 11월까지) · 비교용으로 1130판 창(2025-10~2026-11)도 같이
import json, os, sys, collections
sys.stdout.reconfigure(encoding='utf-8')
RT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'raw','rt1219')
def load(ms):
    out=[]
    for m in ms:
        d=json.load(open(os.path.join(RT,f'11680_{m}_trade.json'),encoding='utf-8')); out+=[r for r in d if isinstance(r,dict) and 'aptNm' in r]
    return out
def ms(a,b):
    y,m=a; out=[]
    while (y,m)<=b: out.append(f'{y}{m:02d}'); m+=1; y,m=(y+1,1) if m>12 else (y,m)
    return out
for name,win in [('12달 2025-12~2026-11',ms((2025,12),(2026,11))),('1130판 창 2025-10~2026-11',ms((2025,10),(2026,11))),('12월 진행 중 2026-12',['202612'])]:
    T=[r for r in load(win) if r['aptNm'].replace(' ','')=='은마' and r['umdNm']=='대치동']
    canc=[r for r in T if r.get('cdealType')]
    T=[r for r in T if not r.get('cdealType') and r.get('buyerGbn')!='공공기관']
    c=collections.Counter(f"{r['dealYear']}.{str(r['dealMonth']).zfill(2)}" for r in T)
    print(f'\n## {name}: {len(T)}건(해제 {len(canc)}건 뺌)')
    for k in sorted(c): print(k,c[k])
    so=c.get('2026.09',0)+c.get('2026.10',0)
    if len(T): print(f'9·10월 합 {so}건 = {so/len(T)*100:.1f}% · 나머지 {len(c)-2 if so else len(c)}달 합 {len(T)-so}건 · 9·10월 뺀 달 최대 {max([v for k,v in c.items() if k not in ("2026.09","2026.10")] or [0])}건')
    d=collections.Counter(f"{r['dealYear']}.{str(r['dealMonth']).zfill(2)}.{str(r['dealDay']).zfill(2)}" for r in T)
    top=d.most_common(3); print('하루 최다', top)
    a=collections.Counter(round(float(r['excluUseAr'])) for r in T if f"{r['dealYear']}.{str(r['dealMonth']).zfill(2)}.{str(r['dealDay']).zfill(2)}"=='2026.10.31'); print('10/31 면적별', dict(a))
