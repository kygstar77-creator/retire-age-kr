# Yahoo ^KS11 ↔ 한국은행 ECOS 802Y001/0001000(원자료 KRX) 같은 날 종가 대조. 키는 출력하지 않는다.
import json,sys,datetime as dt
sys.path.insert(0, r'C:/Users/강영준/Documents/GitHub/retire-age-kr/work')
import apis
e={t:float(v) for t,v,_ in apis.ecos('802Y001','D','20251201','20261231','0001000',3000)}
json.dump(e,open('ecos_kospi_1219.json','w'),ensure_ascii=False)
KST=dt.timezone(dt.timedelta(hours=9))
r=json.load(open('yh_KS11_1219.json',encoding='utf-8'))['chart']['result'][0]
y={dt.datetime.fromtimestamp(t,KST).strftime('%Y%m%d'):v for t,v in zip(r['timestamp'],r['indicators']['quote'][0]['close']) if v}
common=sorted(set(e)&set(y)); diffs=[(d,e[d],y[d],y[d]/e[d]-1) for d in common]
big=[x for x in diffs if abs(x[3])>0.001]
print('ECOS 일수',len(e),'마지막',max(e),e[max(e)],'| 겹친 날',len(common),'| 0.1% 넘게 다른 날',len(big))
for d in ['20251230','20260102','20260622','20261125',max(e)]:
    print(d,'ECOS',e.get(d),'Yahoo',round(y.get(d,0),2))
for x in big[:10]: print('차이',x)
