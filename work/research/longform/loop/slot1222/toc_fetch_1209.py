# SP-1: 표본 자막(장 나누기용)·댓글 물음 받기 — 원문은 ep/SP-1/raw(git add 금지, rawclean 3일)
import sys,json,time
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0,'C:/Users/강영준/Documents/GitHub/retire-age-kr/work')
from youtube_transcript_api import YouTubeTranscriptApi as Y
import f2_coupang as ytupload
yt=ytupload.service()
IDS=sys.argv[1].split(',')
R='C:/Users/강영준/Documents/GitHub/retire-age-kr/work/research/longform/ep/SP-1/raw/'
out={}
for v in IDS:
    d={}
    try:
        t=Y().fetch(v,languages=['ko']); d['tx']=[(round(s.start),s.text) for s in t.snippets]
    except Exception as e: d['tx_err']=type(e).__name__
    try:
        c=yt.commentThreads().list(part='snippet',videoId=v,maxResults=100,order='relevance',textFormat='plainText').execute()
        d['cm']=[(x['snippet']['topLevelComment']['id'],x['snippet']['topLevelComment']['snippet']['likeCount'],x['snippet']['topLevelComment']['snippet']['textDisplay'][:300]) for x in c['items']]
    except Exception as e: d['cm_err']=type(e).__name__
    out[v]=d; print(v,len(d.get('tx',[])),d.get('tx_err',''),len(d.get('cm',[])),d.get('cm_err','')); time.sleep(1)
json.dump(out,open(R+'toc_fetch_1209.json','w',encoding='utf-8'),ensure_ascii=False)
