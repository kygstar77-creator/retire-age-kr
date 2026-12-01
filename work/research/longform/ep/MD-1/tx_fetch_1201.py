# MD-1 목차 포화 13번~ 공개 자막 받기 (youtube-loop 2026-12-01 20:5x) — 원본 raw/ 는 git add 금지
import sys, os
from youtube_transcript_api import YouTubeTranscriptApi
api = YouTubeTranscriptApi()
for vid in sys.argv[1:]:
    p = os.path.join(os.path.dirname(__file__), 'raw', f'tx_{vid}.txt')
    if os.path.exists(p): print(vid, 'have'); continue
    try:
        tr = api.list(vid).find_transcript(['ko']).fetch()
        with open(p, 'w', encoding='utf-8') as f:
            for x in tr: f.write(f'{int(x.start)//60}:{int(x.start)%60:02d} {x.text}\n')
        print(vid, 'ok', len(tr))
    except Exception as e: print(vid, 'fail', type(e).__name__)
