# sn1s_half 12/18 PD (md1s_count 사본): 같은 주제 최근 30일 쇼츠(75초 이하) 조회순 — h6s_gangnam compete 방법(유튜브 Data API)
import sys, os, json, re, statistics
sys.stdout.reconfigure(encoding='utf-8'); W = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work'; sys.path.insert(0, W); os.chdir(W)
import ytupload
yt = ytupload.service()
def dur(s):
    m = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', s); h, mi, se = [int(x or 0) for x in m.groups()]; return h*3600+mi*60+se
Q = ['S&P500 나스닥100 반반', '나스닥100 S&P500 비교', 'S&P500 나스닥 반반 투자', 'QQQ VOO 반반', '나스닥100 S&P500 뭐 살까', 'S&P500 나스닥100 10년', '미국 지수 ETF 반반', 'S&P500 나스닥 둘 다']
seen, rows = set(), []
for q in Q:
    r = yt.search().list(part='id', q=q, type='video', order='viewCount', publishedAfter='2026-11-18T00:00:00Z', videoDuration='short', regionCode='KR', relevanceLanguage='ko', maxResults=15).execute()
    ids = [i['id']['videoId'] for i in r['items'] if i['id']['videoId'] not in seen]
    if not ids: continue
    for v in yt.videos().list(part='snippet,statistics,contentDetails', id=','.join(ids)).execute()['items']:
        d = dur(v['contentDetails']['duration'])
        if d > 75: continue
        seen.add(v['id'])
        rows.append(dict(q=q, id=v['id'], ch=v['snippet']['channelTitle'], cid=v['snippet']['channelId'], t=v['snippet']['title'], d=v['snippet']['publishedAt'][:10], sec=d, views=int(v['statistics'].get('viewCount', 0))))
# 구독자 수
cids = list({r['cid'] for r in rows})
subs = {}
for i in range(0, len(cids), 50):
    for c in yt.channels().list(part='statistics', id=','.join(cids[i:i+50])).execute()['items']:
        subs[c['id']] = int(c['statistics'].get('subscriberCount', 0) or 0)
for r in rows: r['subs'] = subs.get(r['cid']); r['x'] = round(r['views'] / r['subs'], 2) if r['subs'] else None
rows.sort(key=lambda r: -r['views'])
json.dump(rows, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'compete_raw.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for r in rows[:25]: print(r['views'], r['x'], r['sec'], r['d'], r['id'], r['ch'][:12], '|', r['t'][:60])
