# 12/1 PD: 설명란에 12/1 자료 값 한 줄 추가 (화면·녹음은 11/30 자료 그대로). 예약 비공개일 때만, snippet만.
import os, sys, json, datetime
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.normpath(os.path.join(HERE, '..', '..', '..')))
import f2_coupang
add = open(os.path.join(HERE, 'desc_add_1201.txt'), encoding='utf-8').read().strip()
yt = f2_coupang.service(); vid = '_vxpi4wTGl8'
it = yt.videos().list(part='snippet,status', id=vid).execute()['items'][0]
st, sn = it['status'], it['snippet']
if st.get('privacyStatus') != 'private' or not st.get('publishAt'): sys.exit(f'중단: 예약 비공개 아님 {st}')
d = sn['description']
if add in d: sys.exit('이미 적용됨')
marker = '\n\n은마아파트를 사거나 팔라는 뜻이 아닙니다.'
if marker not in d: sys.exit('중단: 끼울 자리 없음')
new = d.replace(marker, '\n' + add + marker, 1)
body = {k: sn[k] for k in ('title', 'description', 'tags', 'categoryId', 'defaultLanguage', 'defaultAudioLanguage') if k in sn}
body['description'] = new
yt.videos().update(part='snippet', body={'id': vid, 'snippet': body}).execute()
back = yt.videos().list(part='snippet,status', id=vid).execute()['items'][0]
print('확인' if add in back['snippet']['description'] else '실패', back['status'].get('privacyStatus'), back['status'].get('publishAt'))
print(back['snippet']['description'])
