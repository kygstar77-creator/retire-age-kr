# JS-1 경쟁 영상 댓글 중 질문(물음표) 좋아요 순 — 숫자·짧은 인용만 research.md로, 원문은 raw/(git add 금지)
import sys, os, json
sys.stdout.reconfigure(encoding='utf-8')
W = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..')); sys.path.insert(0, W)
import f2_coupang
yt = f2_coupang.service()
ids = sys.argv[1:]
out = []
for v in ids:
    try:
        r = yt.commentThreads().list(part='snippet', videoId=v, order='relevance', maxResults=100, textFormat='plainText').execute()
    except Exception as e:
        print(v, '실패', str(e)[:80]); continue
    for it in r.get('items', []):
        s = it['snippet']['topLevelComment']['snippet']
        t = s['textDisplay'].replace('\n', ' ')
        if '?' in t or '나요' in t or '까요' in t:
            out.append((s['likeCount'], v, it['id'], t[:160]))
out.sort(reverse=True)
json.dump(out, open(os.path.join(os.path.dirname(__file__), 'raw', 'comments_1209.json'), 'w', encoding='utf-8'), ensure_ascii=False)
for o in out[:30]: print(o[0], f'https://www.youtube.com/watch?v={o[1]}&lc={o[2]}', o[3])
