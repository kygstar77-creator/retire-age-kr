import sys,json,re
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,'C:/Users/강영준/Documents/GitHub/retire-age-kr/work')
import ytupload
yt=ytupload.service()
D='C:/Users/강영준/Documents/GitHub/retire-age-kr/work/research/longform/ep/JS-1/raw/'
Q=[('전세 갱신 계약 월세','any'),('아파트 전세 매물 부족','any')]
def sec(d):
    m=re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?',d); return sum(int(x or 0)*k for x,k in zip(m.groups(),(3600,60,1)))
out=json.load(open(D+'toc_search_1209.json',encoding='utf-8'))
seen={r['id'] for rows in out.values() for r in rows}
for q,dur in Q:
    s=yt.search().list(part='id',q=q,type='video',maxResults=30,relevanceLanguage='ko',regionCode='KR',publishedAfter='2025-12-09T00:00:00Z',order='viewCount').execute()
    ids=[i['id']['videoId'] for i in s['items']]
    v=yt.videos().list(part='statistics,snippet,contentDetails',id=','.join(ids)).execute()['items']
    c={x['id']:int(x['statistics'].get('subscriberCount',0) or 0) for x in yt.channels().list(part='statistics',id=','.join({x['snippet']['channelId'] for x in v})).execute()['items']}
    rows=[]
    for x in v:
        L=sec(x['contentDetails']['duration'])
        if L<240: continue
        vc=int(x['statistics'].get('viewCount',0)); sub=c.get(x['snippet']['channelId'],0); d=x['snippet']['description']
        nch=len([l for l in d.splitlines() if re.match(r'\s*\(?\d{1,2}:\d{2}',l)])
        rows.append(dict(id=x['id'],t=x['snippet']['title'],ch=x['snippet']['channelTitle'],pub=x['snippet']['publishedAt'][:10],views=vc,subs=sub,ratio=round(vc/sub,2) if sub else None,min=round(L/60),desc=d[:2500],nch=nch))
    out[f'{q}|{dur}']=rows
    print('==',q,len(rows))
    for r in sorted(rows,key=lambda r:-r['views'])[:15]: print(f"  {'*' if r['id'] in seen else ' '}{r['id']} {r['views']:>9,} x{r['ratio']} {r['min']}분 ch{r['nch']} {r['pub']} {r['ch'][:12]} | {r['t'][:55]}")
json.dump(out,open(D+'toc_search_1209.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
