import sys,json,datetime as dt
sys.path.insert(0,'C:/Users/강영준/Documents/GitHub/retire-age-kr/work')
import ytupload
yt=ytupload.service()
qs=sys.argv[1:]
out=[]
for q in qs:
    r=yt.search().list(part='id',q=q,type='video',maxResults=25,order='viewCount',publishedAfter='2025-12-01T00:00:00Z',regionCode='KR',relevanceLanguage='ko').execute()
    ids=[i['id']['videoId'] for i in r['items']]
    v=yt.videos().list(part='snippet,statistics,contentDetails',id=','.join(ids)).execute()['items']
    chs=list({x['snippet']['channelId'] for x in v})
    subs={c['id']:int(c['statistics'].get('subscriberCount',0) or 0) for c in yt.channels().list(part='statistics',id=','.join(chs)).execute()['items']}
    for x in v:
        vc=int(x['statistics'].get('viewCount',0)); s=subs.get(x['snippet']['channelId'],0)
        out.append(dict(q=q,id=x['id'],t=x['snippet']['title'],ch=x['snippet']['channelTitle'],pub=x['snippet']['publishedAt'][:10],views=vc,subs=s,mult=round(vc/s,2) if s else None,dur=x['contentDetails']['duration']))
json.dump(out,open(sys.argv[0].replace('.py','.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
for o in out: print(o['q'][:12],o['views'],o['subs'],o['mult'],o['dur'],o['pub'],o['ch'][:10],o['t'][:50])
