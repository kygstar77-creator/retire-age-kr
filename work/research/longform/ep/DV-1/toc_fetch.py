# DV-1 경쟁 상위 롱폼 설명란·자막 받기 (원본 raw/ 는 git add 금지)
import sys, os, json, re
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work')
import f2_coupang
from youtube_transcript_api import YouTubeTranscriptApi
here = os.path.dirname(os.path.abspath(__file__))
def sec(d):
    m = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', d); h, mi, s = (int(x or 0) for x in m.groups()); return h*3600+mi*60+s
rows = [r for r in json.load(open(os.path.join(here, 'compete.json'), encoding='utf-8')) if sec(r['dur']) >= 240][:22]
items = f2_coupang.service().videos().list(part='snippet', id=','.join(r['id'] for r in rows)).execute()['items']
desc = {x['id']: x['snippet']['description'] for x in items}
api = YouTubeTranscriptApi(); blocked = False
for r in rows:
    v = r['id']
    json.dump(dict(r, desc=desc.get(v, '')), open(os.path.join(here, 'raw', f'd_{v}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    p = os.path.join(here, 'raw', f'tx_{v}.txt'); st = 'have' if os.path.exists(p) else 'skip'
    if st == 'skip' and not blocked:
        try:
            tr = api.list(v).find_transcript(['ko']).fetch()
            open(p, 'w', encoding='utf-8').write(''.join(f'{int(x.start)//60}:{int(x.start)%60:02d} {x.text}\n' for x in tr)); st = 'ok'
        except Exception as e:
            st = type(e).__name__; blocked = 'Block' in st
    t = open(p, encoding='utf-8').read() if os.path.exists(p) else ''
    hit = {k: len(re.findall(k, t)) for k in ['직장', '지역 ?가입', '피부양', '분리과세']}
    print(f"\n## {v} {r['views']} x{r['ratio']} {r['dur']} {r['pub']} {r['ch']} | {r['t'][:60]} [{st}] {hit if t else ''}")
    d = desc.get(v, '')
    ch = [l for l in d.splitlines() if re.match(r'\s*\(?\d{1,2}:\d{2}', l)]
    print(' / '.join(ch) if ch else d[:250].replace('\n', ' '))
