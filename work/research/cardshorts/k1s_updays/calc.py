# k1s_updays — 코스피 크게 오른 날·크게 빠진 날 (ECOS 802Y001 일별 종가, 12/19 받음). 키는 apis로만.
import json, sys, os
sys.path.insert(0, r'C:/Users/강영준/Documents/GitHub/retire-age-kr/work')
if not os.path.exists('kospi_ecos_1219.json'):
    import apis
    rows=[]
    for y0,y1 in [(1995,2002),(2003,2010),(2011,2018),(2019,2026)]:
        r=apis.ecos('802Y001','D',f'{y0}0101',f'{y1}1231','0001000',3000)
        rows+=[(t,float(v)) for t,v,_ in r]
    json.dump(sorted(set(rows)),open('kospi_ecos_1219.json','w'))
rows=json.load(open('kospi_ecos_1219.json'))
print('일수',len(rows),rows[0],rows[-1])
ch=[(rows[i][0],(rows[i][1]/rows[i-1][1]-1)*100,i) for i in range(1,len(rows))]
up=sorted(ch,key=lambda x:-x[1])[:10]
print('상승 상위10'); [print(' ',t,f'{c:+.2f}%') for t,c,_ in up]
dn=sorted(ch,key=lambda x:x[1])[:10]
print('하락 상위10'); [print(' ',t,f'{c:+.2f}%') for t,c,_ in dn]
for y in ('2026','2025','2020','2008','1998'):
    u=[x for x in ch if x[0][:4]==y and x[1]>=5]; d=[x for x in ch if x[0][:4]==y and x[1]<=-5]
    print(y,'+5%이상',len(u),'-5%이하',len(d))
tot_u=[x for x in ch if x[1]>=5]; tot_d=[x for x in ch if x[1]<=-5]
print('1995~ 전체 +5%',len(tot_u),'-5%',len(tot_d), '2026 몫 +',sum(1 for x in tot_u if x[0][:4]=='2026'))
# 상위 8 상승일마다 가장 가까운 앞쪽 -5% 날까지 거래일
dset=[x[2] for x in tot_d]
print('상승 상위8: 앞쪽 가장 가까운 -5% 날까지 거래일')
for t,c,i in up[:8]:
    prev=[j for j in dset if j<i]; 
    k=i-max(prev) if prev else None
    print(' ',t,f'{c:+.2f}%','앞 -5%날',rows[max(prev)][0] if prev else '-', '거래일',k)
# 2026 +5% 날 각각 앞뒤 5거래일 안 -5% 날 있나
u26=[x for x in tot_u if x[0][:4]=='2026']
near=[x for x in u26 if any(abs(x[2]-j)<=5 for j in dset)]
print('2026 +5% 날',len(u26),'그중 앞뒤 5거래일 안에 -5% 날 있음',len(near))
