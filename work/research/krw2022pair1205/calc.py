"""krw2022pair1205 계산: 달마다 (QQQ 수정종가 × 그 달 마지막 영업일 매매기준율). 세금·환전 수수료 빼지 않음. 지난 값이지 앞날 아님."""
import json, datetime
rows=json.load(open('raw/ecos_usdkrw_1202.json',encoding='utf-8'))
fx={}
for r in rows: fx[(int(r['TIME'][:4]),int(r['TIME'][4:6]))]=(r['TIME'],float(r['DATA_VALUE']))
def ym(t):
    d=json.load(open(f'raw/{t}_1mo_1202.json'))['chart']['result'][0]
    out={}
    for ts,a in zip(d['timestamp'],d['indicators']['adjclose'][0]['adjclose']):
        if a is None: continue
        dt=datetime.datetime.fromtimestamp(ts+43200, datetime.UTC); out[(dt.year,dt.month)]=a
    return out
Q=ym('QQQ'); T=ym('133690.KS'); H=ym('304940.KS')
last=max(Q); print('QQQ 마지막 달',last,'환율',fx[last])
print('== 해마다(전년 12월말 → 그해 12월말) QQQ 달러 · 원화 · 환율')
res=[]
for y in range(2012,2027):
    a,b=(y-1,12),((y,12) if (y,12) in Q else last)
    if a not in Q or b not in Q: continue
    usd=Q[b]/Q[a]-1; f=fx[b][1]/fx[a][1]-1; krw=(1+usd)*(1+f)-1
    res.append((y,usd,f,krw))
    print(f'{y}{"(11월까지)" if b!=(y,12) else ""}: 달러 {usd*100:+.1f}% · 환율 {fx[a][1]:,.1f}→{fx[b][1]:,.1f} ({f*100:+.1f}%) · 원화 {krw*100:+.1f}% · 차 {(krw-usd)*100:+.1f}%p')
dn=[r for r in res if r[2]<0]; up=[r for r in res if r[2]>0]
print('환율 내린 해',len(dn),[r[0] for r in dn],'원화가 달러보다 낮은 해',sum(1 for r in dn if r[3]<r[1]))
print('환율 오른 해',len(up),[r[0] for r in up])
print('QQQ 달러로 빠진 해',[ (r[0],round(r[1]*100,1),round(r[3]*100,1)) for r in res if r[1]<0])
print('== 2022 국내 상장(원화 값, 분배 포함 수정종가)')
for n,S in [('TIGER 미국나스닥100(환노출)',T),('KODEX 미국나스닥100선물(H)',H)]:
    print(f'{n}: 2021-12 → 2022-12 {(S[(2022,12)]/S[(2021,12)]-1)*100:+.1f}%')
print(f'QQQ 원화 환산 같은 기간 {( Q[(2022,12)]*fx[(2022,12)][1]/(Q[(2021,12)]*fx[(2021,12)][1]) -1)*100:+.1f}%')
# 환율 2022 중 최고 월말
mx=max(((m,fx[m][1]) for m in fx if m[0]==2022),key=lambda x:x[1]); print('2022 월말 환율 최고',mx, '2021-12',fx[(2021,12)],'2022-12',fx[(2022,12)])
print('== 2021-12 고점 → 바닥 → 회복(월말)')
for n,S,cv in [('QQQ 달러',Q,False),('QQQ 원화',Q,True),('TIGER 환노출',T,False),('KODEX (H)',H,False)]:
    v=lambda m:S[m]*(fx[m][1] if cv else 1)
    ms=sorted(m for m in S if m>=(2021,12))
    pk=v((2021,12)); lo=min(ms,key=v); rec=next((m for m in ms if m>lo and v(m)>=pk),None)
    print(f'{n}: 바닥 {lo} {(v(lo)/pk-1)*100:.1f}% · 회복 {rec} · 지금 {last} {(v(last)/pk-1)*100:+.1f}%')
# 최근 1년 두 상품
a=(last[0]-1,last[1])
for n,S in [('TIGER 환노출',T),('KODEX (H)',H)]:
    print(f'{n} 최근 1년 {a}→{last}: {(S[last]/S[a]-1)*100:+.1f}%')
print('QQQ 달러 1년',f'{(Q[last]/Q[a]-1)*100:+.1f}%','환율',fx[a],fx[last])
# 그림용 값(mkimg.py가 읽음)
idx={}
for n,S,cv in [('QQQ 원화',Q,True),('QQQ 달러',Q,False),('TIGER 환노출',T,False),('KODEX (H)',H,False)]:
    v=lambda m:S[m]*(fx[m][1] if cv else 1)
    ms=sorted(m for m in S if (2021,12)<=m<=last)
    idx[n]=[[f'{m[0]}-{m[1]:02d}',round(v(m)/v((2021,12))*100,2)] for m in ms]
json.dump({'years':[[y,round(u*100,1),round(f*100,1),round(k*100,1)] for y,u,f,k in res],
 'y2022':{'QQQ 달러':round((Q[(2022,12)]/Q[(2021,12)]-1)*100,1),'QQQ 원화':round((Q[(2022,12)]*fx[(2022,12)][1]/(Q[(2021,12)]*fx[(2021,12)][1])-1)*100,1),
          'TIGER 환노출':round((T[(2022,12)]/T[(2021,12)]-1)*100,1),'KODEX (H)':round((H[(2022,12)]/H[(2021,12)]-1)*100,1)},
 'idx':idx,'last':f'{last[0]}-{last[1]:02d}'},open('calc_1202.json','w',encoding='utf-8'),ensure_ascii=False)
