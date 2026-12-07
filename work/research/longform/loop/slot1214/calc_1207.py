# 12/14 칸(분당 아파트 2년 실거래) 계산: 단지별 ㎡당 가운데 값, 1년차(2024-12~2025-11) vs 2년차(2025-12~2026-11)
# 선도지구 단지 = 국토부 2024-11-27 보도자료 참고1(raw/sd_1127.txt 172~200행). 해제 거래(cdealType) 뺌. youtube-loop 12/7
import sys, os, json, glob, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
H=os.path.dirname(os.path.abspath(__file__))
SD={'샛별':['동성','라이프','우방','삼부','현대'],'양지':['금호1','청구2','한양3','금호한양','한양5','금호청구6','한양6'],'시범':['우성','현대']}
# 12/7 20:5x 바로잡음: 원문(sd_1127.txt 190~192행)은 '장안타운건영 3차'(연립) — 실거래 아파트 '장안타운(건영)'(분당동 66)은 다른 단지. 토지이음 분당동 66 = 특별정비구역 지정 없음(서현동 92·96은 23구역 지정) → 1차에서 뺌
# 12/7 17시 바로잡음(레드팀): 실거래 단지명은 '양지마을(2단지)(청구)'꼴이라 '청구2'로는 안 잡혔다 → 원문 7곳을 실거래 이름으로 직접 맞춤
#  금호1=양지마을(금호1) · 청구2=(2단지)(청구) · 금호한양3·5=(3단지)(금호)+(5단지)(한양515-529) · 한양5=(5단지)(한양501-514) · 금호청구6=(6단지)(금호,청구) · 한양6=(6단지)(한양603동)
YANGJI=['양지마을(금호1)','양지마을(2단지)(청구)','양지마을(3단지)(금호)','양지마을(5단지)(한양501-514)','양지마을(5단지)(한양515-529)','양지마을(6단지)(금호,청구)','양지마을(6단지)(한양603동)']
def sd(nm,umd):
    if nm.startswith('양지마을'): return '양지' if nm in YANGJI else ''
    for k,subs in SD.items():
        if k in nm and any(s in nm for s in subs): return k
    return ''
rows=[]
for p in sorted(glob.glob(os.path.join(H,'raw','41135_*_trade.json'))):
    for r in json.load(open(p,encoding='utf-8')):
        if r.get('cdealType','').strip(): continue
        ym=int(r['dealYear'])*100+int(r['dealMonth'])
        amt=int(r['dealAmount'].replace(',',''))  # 만원
        ar=float(r['excluUseAr'])
        rows.append(dict(nm=r['aptNm'],umd=r.get('umdNm',''),ym=ym,ppm=amt/ar,amt=amt,ar=ar,by=int(r['buildYear'] or 0)))
print('거래(해제 뺌)',len(rows))
from collections import defaultdict
g=defaultdict(lambda:[[],[]])
for r in rows:
    g[(r['nm'],r['umd'],r['by'])][0 if r['ym']<=202511 else 1].append(r['ppm'])
out=[]
for (nm,umd,by),(a,b) in g.items():
    if len(a)>=10 and len(b)>=10:
        m1,m2=st.median(a),st.median(b); out.append((m2/m1-1,nm,umd,by,len(a),len(b),m1,m2,sd(nm,umd)))
out.sort(reverse=True)
print('두 해 모두 10건 이상 단지',len(out))
ch=[o[0] for o in out]; print('오른 폭 가운데 %.1f%%'%(st.median(ch)*100), '오른 단지',sum(c>0 for c in ch))
for i,o in enumerate(out):
    if i<15 or o[8] or i>=len(out)-5:
        print(f'{i+1:3d} {o[0]*100:+6.1f}% {o[1]}({o[2]},{o[3]}) {o[4]}/{o[5]}건 ㎡당 {o[6]:.0f}→{o[7]:.0f}만 {"[선도:"+o[8]+"]" if o[8] else ""}')
sdc=[o[0] for o in out if o[8]]; ns=[o[0] for o in out if not o[8]]
old=[o[0] for o in out if not o[8] and o[3] and o[3]<=1996]
print('선도 단지 %d 가운데 %.1f%% · 그밖 %d 가운데 %.1f%% · 그밖 1996년 이전 지은 %d 가운데 %.1f%%'%(len(sdc),st.median(sdc)*100,len(ns),st.median(ns)*100,len(old),st.median(old)*100))
mon=defaultdict(int)
for r in rows: mon[r['ym']]+=1
print('월별 거래',dict(sorted(mon.items())))
