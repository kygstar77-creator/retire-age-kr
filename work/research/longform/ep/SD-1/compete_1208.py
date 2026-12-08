import sys,json,re
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,'.')
import ytupload
yt=ytupload.service()
qs=[('SCHD 주가',('medium','long')),('SCHD 장기투자',('medium','long')),('SCHD',('long',))]
seen={}
for q,durs in qs:
  for dur in durs:
    s=yt.search().list(part='id',q=q,type='video',maxResults=12,relevanceLanguage='ko',regionCode='KR',publishedAfter='2025-12-08T00:00:00Z',order='viewCount',videoDuration=dur).execute()
    for i in s['items']: seen.setdefault(i['id']['videoId'],q)
ids=list(seen)
rows=[]
for k in range(0,len(ids),50):
  v=yt.videos().list(part='statistics,snippet,contentDetails',id=','.join(ids[k:k+50])).execute()['items']
  chs=list({x['snippet']['channelId'] for x in v})
  c={x['id']:int(x['statistics'].get('subscriberCount',0) or 0) for x in yt.channels().list(part='statistics',id=','.join(chs)).execute()['items']}
  for x in v:
    vc=int(x['statistics'].get('viewCount',0)); sub=c.get(x['snippet']['channelId'],0)
    rows.append(dict(id=x['id'],q=seen[x['id']],t=x['snippet']['title'],ch=x['snippet']['channelTitle'],pub=x['snippet']['publishedAt'][:10],views=vc,subs=sub,ratio=round(vc/sub,2) if sub else None,dur=x['contentDetails']['duration'],desc=x['snippet']['description'][:1500]))
rows.sort(key=lambda r:-r['views'])
json.dump(rows,open(sys.argv[0].replace('.py','.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
for r in rows[:30]:
  ch=len(re.findall(r'^\s*\(?\d{1,2}:\d{2}',r['desc'],re.M))
  print(f"{r['views']:>9,} x{r['ratio']} {r['dur']:>9} {r['pub']} chap{ch} {r['id']} {r['ch'][:12]} | {r['t'][:60]}")
