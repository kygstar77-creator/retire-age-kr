# BD-1(12/14 칸 잠정) 경쟁 표본: 유튜브 Data API 검색 4회(조회순, KR, 최근 12개월) → 조회·구독 배수·길이·설명란 시간표
import sys, os, json, re
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','..'))
import ytupload
yt=ytupload.service(); H=os.path.dirname(os.path.abspath(__file__))
ids={}
for q in ['분당 아파트 실거래','분당 선도지구','분당 재건축','1기신도시 재건축']:
    r=yt.search().list(part='snippet',q=q,type='video',order='viewCount',regionCode='KR',relevanceLanguage='ko',publishedAfter='2025-12-07T00:00:00Z',maxResults=25).execute()
    for it in r['items']: ids.setdefault(it['id']['videoId'],q)
v=[]; L=list(ids)
for i in range(0,len(L),50):
    v+=yt.videos().list(part='snippet,statistics,contentDetails',id=','.join(L[i:i+50])).execute()['items']
ch={}; C=list({x['snippet']['channelId'] for x in v})
for i in range(0,len(C),50):
    for c in yt.channels().list(part='statistics',id=','.join(C[i:i+50])).execute()['items']: ch[c['id']]=int(c['statistics'].get('subscriberCount',0) or 0)
def sec(d):
    m=re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?',d); h,mi,s=(int(x or 0) for x in m.groups()); return h*3600+mi*60+s
out=[]
for x in v:
    s=sec(x['contentDetails']['duration'])
    if s<240: continue  # 쇼츠·짧은 것 뺌
    vc=int(x['statistics'].get('viewCount',0)); sub=ch.get(x['snippet']['channelId'],0)
    ts=re.findall(r'^\s*\(?(\d{1,2}:\d{2}(?::\d{2})?)\)?\s*[-–:]?\s*(.+)$',x['snippet']['description'],re.M)
    out.append(dict(id=x['id'],ch=x['snippet']['channelTitle'],title=x['snippet']['title'],views=vc,subs=sub,ratio=round(vc/sub,2) if sub else None,len=f'{s//60}:{s%60:02d}',pub=x['snippet']['publishedAt'][:10],q=ids[x['id']],chapters=[f'{a} {b.strip()[:40]}' for a,b in ts][:14]))
out.sort(key=lambda o:-o['views'])
json.dump(out,open(os.path.join(H,'compete_1207.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
for o in out[:25]: print(o['views'],o['ratio'],o['len'],o['pub'],o['ch'],'|',o['title'][:50],'| 장',len(o['chapters']))
