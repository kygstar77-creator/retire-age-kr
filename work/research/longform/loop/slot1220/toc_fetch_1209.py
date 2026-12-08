import sys,json,re,os
sys.stdout.reconfigure(encoding='utf-8')
from youtube_transcript_api import YouTubeTranscriptApi
IDS=sys.argv[1].split(',')
D='C:/Users/강영준/Documents/GitHub/retire-age-kr/work/research/longform/ep/JS-1/raw/'
meta={}
for k,rows in json.load(open(D+'toc_search_1209.json',encoding='utf-8')).items():
    for r in rows: meta[r['id']]=r
api=YouTubeTranscriptApi()
for i in IDS:
    m=meta.get(i,{})
    ch=[l for l in m.get('desc','').splitlines() if re.match(r'\s*\(?\d{1,2}:\d{2}',l)]
    try:
        t=api.fetch(i,languages=['ko'])
        segs=[(s.start,s.text) for s in t]
        json.dump(segs,open(D+f'tr_{i}.json','w',encoding='utf-8'),ensure_ascii=False)
        n=len(' '.join(x[1] for x in segs))
    except Exception as e:
        n='ERR '+type(e).__name__
    print(i,m.get('ch'),m.get('min'),'자막',n,'챕터',len(ch))
    for l in ch[:14]: print('   ',l.strip()[:80])
