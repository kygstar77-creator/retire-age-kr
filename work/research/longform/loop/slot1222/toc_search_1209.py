# SP-1 toc 표본: 최근 12개월, 4분 넘는 영상, 조회순 (검색 3회) + 댓글 물음
import sys,json,re
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,'C:/Users/강영준/Documents/GitHub/retire-age-kr/work')
import ytupload
yt=ytupload.service()
Q=[('미국 S&P500 ETF 비교 TIGER KODEX','any'),('S&P500 ETF 어떤 걸 사야','any'),('S&P500 환헤지 환노출','any')]
def sec(d):
    m=re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?',d); h,mi,s=[int(x or 0) for x in m.groups()]; return h*3600+mi*60+s
out={}
for q,dur in Q:
    kw=dict(part='id',q=q,type='video',maxResults=25,relevanceLanguage='ko',regionCode='KR',publishedAfter='2025-12-09T00:00:00Z',order='viewCount')
    s=yt.search().list(**kw).execute()
    ids=[i['id']['videoId'] for i in s['items']]
    v=yt.videos().list(part='statistics,snippet,contentDetails',id=','.join(ids)).execute()['items']
    chs=list({x['snippet']['channelId'] for x in v})
    c={x['id']:int(x['statistics'].get('subscriberCount',0) or 0) for x in yt.channels().list(part='statistics',id=','.join(chs)).execute()['items']}
    rows=[]
    for x in v:
        vc=int(x['statistics'].get('viewCount',0)); sub=c.get(x['snippet']['channelId'],0); L=sec(x['contentDetails']['duration'])
        if L<240: continue
        d=x['snippet']['description']
        rows.append(dict(id=x['id'],t=x['snippet']['title'],ch=x['snippet']['channelTitle'],pub=x['snippet']['publishedAt'][:10],views=vc,subs=sub,ratio=round(vc/sub,2) if sub else None,min=round(L/60),ts=len(re.findall(r'\d{1,2}:\d\d',d)),desc=d[:2000]))
    out[q]=rows
    print('==',q,len(rows))
    for r in sorted(rows,key=lambda r:-r['views'])[:16]: print(f"  {r['id']} {r['views']:>9,} x{r['ratio']} {r['min']}분 {r['pub']} ts{r['ts']} {r['ch'][:12]} | {r['t'][:58]}")
json.dump(out,open('C:/Users/강영준/Documents/GitHub/retire-age-kr/work/research/longform/ep/SP-1/raw/toc_search_1209.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
