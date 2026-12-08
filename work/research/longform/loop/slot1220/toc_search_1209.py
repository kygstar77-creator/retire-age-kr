# JS-1 toc 표본: 최근 12개월, 4분 넘는 영상, 조회순 (검색 4회)
import sys,json,datetime,statistics,re
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,'C:/Users/강영준/Documents/GitHub/retire-age-kr/work')
import ytupload
yt=ytupload.service()
Q=[('서울 아파트 전세','medium'),('서울 아파트 전세','long'),('전세 월세 전환 서울','any'),('월세화 전세','any')]
def sec(d):
    m=re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?',d); h,mi,s=[int(x or 0) for x in m.groups()]; return h*3600+mi*60+s
out={}
for q,dur in Q:
    kw=dict(part='id',q=q,type='video',maxResults=25,relevanceLanguage='ko',regionCode='KR',publishedAfter='2025-12-09T00:00:00Z',order='viewCount')
    if dur!='any': kw['videoDuration']=dur
    s=yt.search().list(**kw).execute()
    ids=[i['id']['videoId'] for i in s['items']]
    v=yt.videos().list(part='statistics,snippet,contentDetails',id=','.join(ids)).execute()['items']
    chs=list({x['snippet']['channelId'] for x in v})
    c={x['id']:int(x['statistics'].get('subscriberCount',0) or 0) for x in yt.channels().list(part='statistics',id=','.join(chs)).execute()['items']}
    rows=[]
    for x in v:
        vc=int(x['statistics'].get('viewCount',0)); sub=c.get(x['snippet']['channelId'],0); L=sec(x['contentDetails']['duration'])
        if L<240: continue
        rows.append(dict(id=x['id'],t=x['snippet']['title'],ch=x['snippet']['channelTitle'],pub=x['snippet']['publishedAt'][:10],views=vc,subs=sub,ratio=round(vc/sub,2) if sub else None,min=round(L/60),desc=x['snippet']['description'][:1500]))
    out[f'{q}|{dur}']=rows
    print('==',q,dur,len(rows))
    for r in sorted(rows,key=lambda r:-r['views'])[:14]: print(f"  {r['id']} {r['views']:>9,} x{r['ratio']} {r['min']}분 {r['pub']} {r['ch'][:14]} | {r['t'][:60]}")
json.dump(out,open('C:/Users/강영준/Documents/GitHub/retire-age-kr/work/research/longform/ep/JS-1/raw/toc_search_1209.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
