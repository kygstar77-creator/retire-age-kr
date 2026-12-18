# WS-1 경쟁 14편 댓글(관련순 100개씩) — 날짜 붙은 새 파일로만 쓴다(12/9 교훈), 원본은 git add 금지
import sys, json, re, datetime, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.stdout.reconfigure(encoding='utf-8')
import f2_coupang as ytupload
yt = ytupload.service()
toc = open(os.path.join(os.path.dirname(__file__), 'toc_compare.md'), encoding='utf-8').read()
ids = sorted(set(re.findall(r'watch\?v=([A-Za-z0-9_-]{11})', toc)))
out = []
for v in ids:
    try:
        r = yt.commentThreads().list(part='snippet', videoId=v, order='relevance', maxResults=100, textFormat='plainText').execute()
    except Exception as e:
        print('skip', v, str(e)[:80]); continue
    for it in r.get('items', []):
        s = it['snippet']['topLevelComment']['snippet']
        out.append({'video': v, 'id': it['id'], 'likes': s.get('likeCount', 0), 'text': s.get('textDisplay', '')})
stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M')
p = os.path.join(os.path.dirname(__file__), 'raw', f'comments_{stamp}.json')
json.dump(out, open(p, 'w', encoding='utf-8'), ensure_ascii=False)
print(len(out), p)
keys = ['전환', '월세로', '반전세', '이율', '%', '수익률', '얼마', '보증금']
for c in sorted(out, key=lambda c: -c['likes']):
    t = c['text']
    if any(k in t for k in keys) and re.search(r'\?|나요|까요|건가|인가', t):
        print(c['likes'], f"https://www.youtube.com/watch?v={c['video']}&lc={c['id']}", t[:160].replace('\n', ' '))
