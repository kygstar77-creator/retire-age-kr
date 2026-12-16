import sys,json
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,'.')
import ytupload
yt=ytupload.service()
qs=['배당 건보료','금융소득 2천만원 건보료','배당금 세금 실수령','피부양자 배당 탈락','직장인 배당 건보료']
seen={}
for q in qs:
    s=yt.search().list(part='id',q=q,type='video',maxResults=15,relevanceLanguage='ko',regionCode='KR',publishedAfter='2025-12-17T00:00:00Z',order='viewCount').execute()
    for i in s['items']: seen.setdefault(i['id']['videoId'],q)
ids=list(seen); v=[]
for k in range(0,len(ids),50):
    v+=yt.videos().list(part='statistics,snippet,contentDetails',id=','.join(ids[k:k+50])).execute()['items']
chs=list({x['snippet']['channelId'] for x in v}); c={}
for k in range(0,len(chs),50):
    for x in yt.channels().list(part='statistics',id=','.join(chs[k:k+50])).execute()['items']: c[x['id']]=int(x['statistics'].get('subscriberCount',0) or 0)
rows=[]
for x in v:
    vc=int(x['statistics'].get('viewCount',0)); sub=c.get(x['snippet']['channelId'],0)
    rows.append(dict(id=x['id'],q=seen[x['id']],t=x['snippet']['title'],ch=x['snippet']['channelTitle'],pub=x['snippet']['publishedAt'][:10],views=vc,subs=sub,ratio=round(vc/sub,2) if sub else None,dur=x['contentDetails']['duration']))
rows.sort(key=lambda r:-r['views'])
json.dump(rows,open('research/longform/ep/DV-1/compete.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
long=[r for r in rows if 'M' in r['dur'] and not r['dur'].startswith(('PT1M','PT2M','PT3M'))]
for r in long[:22]: print(f"{r['views']:>8} x{r['ratio']} {r['dur']:>9} {r['pub']} {r['id']} {r['ch'][:12]} | {r['t'][:70]}")
# 댓글 질문
qs2=[]
for r in long[:10]:
    try:
        for t in yt.commentThreads().list(part='snippet',videoId=r['id'],maxResults=100,order='relevance').execute()['items']:
            s=t['snippet']['topLevelComment']['snippet']; tx=s['textOriginal'].replace('\n',' ')
            if ('?' in tx or '나요' in tx or '까요' in tx) and any(k in tx for k in ['건보','건강보험','배당','세금','피부양','종합']): qs2.append((s['likeCount'],r['id'],t['snippet']['topLevelComment']['id'],tx[:220]))
    except Exception as e: print('c',r['id'],str(e)[:80])
qs2.sort(reverse=True)
json.dump(qs2,open('research/longform/ep/DV-1/questions.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('Q',len(qs2))
for q in qs2[:30]: print(q[0],q[1],q[3])
