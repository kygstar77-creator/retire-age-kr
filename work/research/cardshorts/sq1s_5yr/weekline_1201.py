# 12/1 copywriter(benchmark shorts-gap-1201 ②4): 설명란 첫 줄에 이번 주 확인 값 1줄.
# 업로더 관문(c1clips_up·w1g1clips_up 90/100행)이 첫 줄을 '전체 계산: <롱폼>'으로 시작하라고 막고,
# 화면도 '설명란 첫 줄 링크'라 말하므로 링크는 그대로 두고 같은 줄 뒤에 붙인다. 다른 줄 그대로.
import sys, os, json
sys.stdout.reconfigure(encoding='utf-8')
D = os.path.dirname(os.path.abspath(__file__))
W = os.path.abspath(os.path.join(D, '../../..'))
sys.path.insert(0, W)
import ytupload, f2_coupang
VID = 'FY_AcnJSvFU'
OLD = '전체 계산: https://youtu.be/qXwnz1RbLRk\n'
ADD = ' · 이번 주 값: 11월 30일 종가 QQQ 658.15달러, SCHD 35.44달러(야후 파이낸스, 12/1 확인)'
NEW = OLD.rstrip('\n') + ADD + '\n'
yt = ytupload.service()
sn = yt.videos().list(part='snippet', id=VID).execute()['items'][0]['snippet']
if ADD in sn['description']: print('이미 있음'); sys.exit()
assert sn['description'].startswith(OLD), '첫 줄 못 찾음'
json.dump(sn, open(os.path.join(D, 'desc_before_1201.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
live = NEW + sn['description'][len(OLD):]
snip = {k: sn[k] for k in ('title', 'categoryId', 'tags', 'defaultLanguage', 'defaultAudioLanguage') if k in sn}
snip['description'] = live
if '--dry' in sys.argv: print(live[:300]); sys.exit()
f2_coupang.service().videos().update(part='snippet', body={'id': VID, 'snippet': snip}).execute()
back = yt.videos().list(part='snippet,status', id=VID).execute()['items'][0]
ok = ADD in back['snippet']['description']
print('설명란', '바뀜' if ok else '실패', '·', back['status'].get('privacyStatus'), back['status'].get('publishAt'),
      '· 제목 그대로' if back['snippet']['title'] == sn['title'] else '· 제목 달라짐!')
if ok:
    p = os.path.join(D, 'upload.json'); up = json.load(open(p, encoding='utf-8'))
    up['description'] = back['snippet']['description']
    json.dump(up, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
