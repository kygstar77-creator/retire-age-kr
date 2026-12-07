import sys,json,datetime,statistics
sys.stdout.reconfigure(encoding='utf-8')
import ytupload
yt=ytupload.service()
out={}
now=datetime.datetime.now(datetime.timezone.utc)
for q in sys.argv[1:]:
    s=yt.search().list(part='id',q=q,type='video',maxResults=15,relevanceLanguage='ko',regionCode='KR',publishedAfter='2025-12-01T00:00:00Z',order='viewCount').execute()
    ids=[i['id']['videoId'] for i in s['items']]
    v=yt.videos().list(part='statistics,snippet,contentDetails',id=','.join(ids)).execute()['items']
    chs=list({x['snippet']['channelId'] for x in v})
    c={x['id']:int(x['statistics'].get('subscriberCount',0) or 0) for x in yt.channels().list(part='statistics',id=','.join(chs)).execute()['items']}
    rows=[]
    for x in v:
        vc=int(x['statistics'].get('viewCount',0)); sub=c.get(x['snippet']['channelId'],0)
        rows.append(dict(id=x['id'],t=x['snippet']['title'],ch=x['snippet']['channelTitle'],pub=x['snippet']['publishedAt'][:10],views=vc,subs=sub,ratio=round(vc/sub,2) if sub else None,dur=x['contentDetails']['duration']))
    out[q]=rows
    rs=[r['ratio'] for r in rows if r['ratio']]
    print('==',q,'n',len(rows),'배수중앙',round(statistics.median(rs),2) if rs else '-')
    for r in sorted(rows,key=lambda r:-r['views'])[:8]: print(f"  {r['views']:>9,} x{r['ratio']} {r['dur']:>10} {r['pub']} {r['ch'][:12]} | {r['t'][:55]}")
json.dump(out,open(sys.argv[0].replace('.py','.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
