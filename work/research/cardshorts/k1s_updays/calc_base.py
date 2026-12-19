# 거꾸로 셈: -5% 이상 빠진 날 84번 뒤 7거래일 안에 +5% 이상 오른 날이 온 횟수 (kospi_ecos_1219.json)
import json
rows=json.load(open('kospi_ecos_1219.json'))
ch=[(rows[i][0],(rows[i][1]/rows[i-1][1]-1)*100,i) for i in range(1,len(rows))]
D=[x for x in ch if x[1]<=-5]; U=[x for x in ch if x[1]>=5]; ui={x[2] for x in U}; di={x[2] for x in D}
for w in (1,4,7):
    k=sum(1 for t,c,i in D if any(i<j<=i+w for j in ui)); print(f'-5% 날 {len(D)}번 중 {w}거래일 안에 +5% 날 옴 {k}')
    k2=sum(1 for t,c,i in U if any(i-w<=j<i for j in di)); print(f'+5% 날 {len(U)}번 중 앞 {w}거래일 안에 -5% 날 있음 {k2}')
dn=sorted(ch,key=lambda x:x[1])[:8]
print('하락 상위8 중 앞뒤 7거래일 안 +5% 날', sum(1 for t,c,i in dn if any(abs(i-j)<=7 for j in ui)))
for y in ('2026',):
    Dy=[x for x in D if x[0][:4]==y]; print(y,'-5% 날',len(Dy),'그중 7거래일 안 +5% 옴',sum(1 for t,c,i in Dy if any(i<j<=i+7 for j in ui)))
