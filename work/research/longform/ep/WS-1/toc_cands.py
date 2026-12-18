# WS-1 목차 대조 후보 — 유튜브 Data API 조회순 검색(최근 12개월, KR, 4분 넘는 영상)
import sys, json, re
sys.path.insert(0, 'C:/Users/강영준/Documents/GitHub/retire-age-kr/work')
import ytupload
yt = ytupload.service()
Q = ['전세 월세화', '전세 월세 전환', '서울 아파트 월세', '반전세 아파트', '전세 소멸 월세']
ids = {}
for q in Q:
    for dur in ('medium', 'long'):
        r = yt.search().list(q=q, part='id', type='video', order='viewCount', maxResults=25, regionCode='KR',
                             relevanceLanguage='ko', publishedAfter='2025-12-19T00:00:00Z', videoDuration=dur).execute()
        for it in r['items']: ids.setdefault(it['id']['videoId'], q)
vids = list(ids)
out = []
for i in range(0, len(vids), 50):
    r = yt.videos().list(id=','.join(vids[i:i+50]), part='snippet,statistics,contentDetails').execute()
    out += r['items']
chs = list({v['snippet']['channelId'] for v in out}); subs = {}
for i in range(0, len(chs), 50):
    for c in yt.channels().list(id=','.join(chs[i:i+50]), part='statistics').execute()['items']:
        subs[c['id']] = int(c['statistics'].get('subscriberCount', 0) or 0)
rows = []
for v in out:
    s = v['snippet']; vc = int(v['statistics'].get('viewCount', 0)); sb = subs.get(s['channelId'], 0)
    rows.append(dict(id=v['id'], title=s['title'], ch=s['channelTitle'], views=vc, subs=sb, ratio=round(vc/sb, 2) if sb else None,
                     dur=v['contentDetails']['duration'], date=s['publishedAt'][:10], q=ids[v['id']],
                     chapters=len(re.findall(r'^\s*\(?\d{1,2}:\d{2}', s.get('description', ''), re.M)), desc=s.get('description', '')))
rows.sort(key=lambda r: -r['views'])
json.dump(rows, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False)
for r in rows[:60]:
    print(r['views'], r['ratio'], r['dur'], r['date'], r['chapters'], r['ch'], '|', r['title'][:60], r['id'])
