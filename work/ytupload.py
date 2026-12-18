# 유튜브 업로드 — 사장님 OAuth(데스크톱 앱) 1회 승인 후 토큰(Documents\youtube_token.json)으로 무인 업로드.
#   python work/ytupload.py auth                                  # 처음 한 번: 브라우저가 열리고 사장님이 허용
#   python work/ytupload.py upload <mp4> "<제목>" "<설명>" [공개=private|unlisted|public] [태그,쉼표]
#   python work/ytupload.py stats                                 # 내 채널 최근 영상 조회수
import sys, os, json, re
sys.stdout.reconfigure(encoding='utf-8')
DOCS = r'C:\Users\강영준\Documents'; CLIENT = os.path.join(DOCS, 'youtube_client.json'); TOKEN = os.path.join(DOCS, 'youtube_token.json')
SCOPES = ['https://www.googleapis.com/auth/youtube.upload', 'https://www.googleapis.com/auth/youtube.readonly']

def creds():
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    c = Credentials.from_authorized_user_file(TOKEN, SCOPES) if os.path.exists(TOKEN) else None
    if c and c.expired and c.refresh_token: c.refresh(Request()); open(TOKEN, 'w').write(c.to_json())
    return c

def auth():
    from google_auth_oauthlib.flow import InstalledAppFlow
    flow = InstalledAppFlow.from_client_secrets_file(CLIENT, SCOPES)
    c = flow.run_local_server(port=0, prompt='consent', access_type='offline')
    open(TOKEN, 'w').write(c.to_json()); print('승인 완료 → 토큰 저장:', TOKEN)

def service():
    from googleapiclient.discovery import build
    c = creds()
    if not c: print('토큰 없음 — python work/ytupload.py auth'); sys.exit(2)
    return build('youtube', 'v3', credentials=c)

COUPANG_NOTE = '이 게시물은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.'

def upload(path, title, desc, privacy='private', tags='', paid=False, cover=None, props=None):
    # 유튜브는 제목·설명의 < > 를 받지 않는다(400 invalidDescription, 2026-09-28 나이키 숏폼). 전각으로 바꾼다.
    title, desc = [x.replace('<', '＜').replace('>', '＞') for x in (title, desc)]
    # 정지 스위치(12/3): research/STOP_youtube(·STOP_shorts)는 shortsdaily.gate()에만 있었는데 새 기계(gen/shorts/make.py)는 그걸 안 부른다 — 길목에서 본다.
    for nm in ('STOP_youtube', 'STOP_shorts'):
        f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'research', nm)
        if os.path.exists(f): print('올리지 않는다: 정지 스위치', nm, open(f, encoding='utf-8', errors='ignore').readline().strip()[:120]); sys.exit(16)
    # 쿠팡 파트너스 관문(2026-09-30, work/research/coupang-policy.md 체크리스트 9·10):
    # 설명란에 쿠팡 링크가 있으면 ① 첫 줄이 대가성 문구 ② '유료 프로모션 포함'(paid=True → 영상에 '유료 광고 포함' 표시)이 둘 다 있어야 올린다.
    if 'coupang.com' in desc:
        first = desc.strip().splitlines()[0]
        if COUPANG_NOTE not in first or not paid:
            print('올리지 않는다: 쿠팡 링크가 있으면 설명 첫 줄에 대가성 문구 + paid=True 필요'); sys.exit(5)
    # AI 티 검사(10/1) — 제목·설명. 편집자가 본 것은 FIREMAP_EDITOR_OK=1 로 통과시킨다.
    import aitell
    plain = re.sub(r'https?://\S+', ' ', title + '\n\n' + desc.replace(COUPANG_NOTE, ''))
    ok_ai, msg_ai, hits_ai = aitell.gate_text(plain, os.environ.get('FIREMAP_EDITOR_OK') == '1')
    if not ok_ai: aitell.refuse(msg_ai, hits_ai); sys.exit(6)
    print(msg_ai)
    # 사장님 금지 말 관문(12/18 관문 구멍): 쯤·정도·가까이·세는 과정·예고 — 제목·설명 + props(말·자막, 넘겨 준 경우) 모두. 편집 통과(FIREMAP_EDITOR_OK)로도 못 넘긴다.
    if isinstance(props, str): props = json.load(open(props, encoding='utf-8'))
    ok_o, m_o = aitell.upload_owner_gate(title, desc.replace(COUPANG_NOTE, ''), props, cover=cover, mp4=path)   # 12/18 표지 글자(OCR)·표지 새것인지도
    for x in m_o: print(x)
    if not ok_o: print('올리지 않는다: 사장님 금지 말'); sys.exit(6)
    # 자리표시자 관문(10/5, DBCBWToNFCs가 utm_campaign=VIDEOID로 공개됨). VIDEOID는 올린 뒤 실제 ID로 바꾸고, 나머지는 막는다.
    import ytplaceholder
    other = [x for x in ytplaceholder.find(title + '\n' + desc) if x != 'VIDEOID']
    if other: print('올리지 않는다: 자리표시자', other); sys.exit(7)
    # 화면 관문(10/11 U5): 롱폼 렌더본은 같은 화면 8초 이하·숫자 겹침 0 기록(out/<편>.screen.json)이 있어야 올린다.
    import lfrender
    ok_sc, msg_sc = lfrender.screen_ok_for_upload(path)
    if not ok_sc: print('올리지 않는다:', msg_sc); sys.exit(8)
    print(msg_sc)
    # 안전 영역 관문(10/16): 세로 영상은 글자 상자가 유튜브 버튼·제목 밑이나 화면 끝에 있으면 올리지 않는다(work/safezone.py · research/cardshorts/safe-zone-1016.md). 가로 영상은 재지 않음.
    import safezone
    ok_sz, msg_sz = safezone.gate(path)
    print(msg_sz)
    if not ok_sz: print('올리지 않는다: 안전 영역 관문'); sys.exit(11)
    # 0초 글자 관문(10/21 A51, research/longform/thumb-gap-1021.md ③): 세로 영상 0초 장에 페이드·떠오르기 중인 글자 금지 — 10/23부터 거부, 그 전엔 경고
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'research', 'cardshorts')); import emptyscan
    ok_f0, msg_f0 = emptyscan.gate_fade0(path); print(msg_f0)
    if not ok_f0: print('올리지 않는다: 0초 글자 관문'); sys.exit(14)
    # A-49 쇼츠 관문(11/19 판정, registry A-49): 세로 영상은 review.md 'A-49: 답 첫 등장 N초 · 곁가지 N줄' — 답 ≤5초·곁가지 0(또는 'A-49 예외:')
    if safezone.is_vertical(path):
        import shortsdaily
        ok_49, msg_49 = shortsdaily.a49_check(path); print(msg_49)
        if not ok_49: print('올리지 않는다: A-49 관문'); sys.exit(15)
    # 디자인 관문(work/bgcheck.py): 쇼츠 = v3(10/16) 실사 배경 + 자막 한 줄 72px 기준 · 롱폼 = 10/17 기준(실사 10%↑·컷 분당 3↑·판 큰 글자 9%↑·판 8줄↓, visual-gap-1017)
    #   같은 판 20·40초는 12/3 사장님 결정('필요해서 오래 떠 있으면 괜찮다')으로 참고만 — bgcheck.judge_long이 warn으로 찍고 거부 사유에서 뺀다
    import bgcheck
    ok_bg, msg_bg = bgcheck.gate(path)
    print(msg_bg)
    if not ok_bg: print('올리지 않는다: 디자인 관문(쇼츠 배경·자막 / 롱폼 실사·컷·판 글자)'); sys.exit(12)
    # 음량 관문(기준 리뉴얼 B-42 10/19): 통합 −16~−18 LUFS·참 피크 −1 dBTP 이하 — 2026-10-23부터 올리는 것(소급 없음). 고치기: py -3.12 work/video/loudnorm.py <mp4> --fix
    import datetime as _dt
    if _dt.date.today().isoformat() >= '2026-10-23':
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'video')); import loudnorm
        ok_ln, msg_ln = loudnorm.gate(path); print(msg_ln)
        if not ok_ln: print('올리지 않는다: 음량 관문'); sys.exit(13)
    from googleapiclient.http import MediaFileUpload
    yt = service()
    body = {'snippet': {'title': title[:100], 'description': desc[:5000], 'tags': [t.strip() for t in tags.split(',') if t.strip()][:30], 'categoryId': '22', 'defaultLanguage': 'ko', 'defaultAudioLanguage': 'ko'},
            'status': {'privacyStatus': privacy, 'selfDeclaredMadeForKids': False}}
    part = 'snippet,status'
    if paid:
        body['paidProductPlacementDetails'] = {'hasPaidProductPlacement': True}
        part += ',paidProductPlacementDetails'
    req = yt.videos().insert(part=part, body=body, media_body=MediaFileUpload(path, chunksize=8 * 1024 * 1024, resumable=True))
    res = None
    while res is None:
        status, res = req.next_chunk()
        if status: print(f'업로드 {int(status.progress() * 100)}%', flush=True)
    print('완료 https://youtu.be/' + res['id'])
    fill_videoid(yt, res['id'], body['snippet'])
    if cover: set_cover(yt, res['id'], cover)
    return res['id']

def set_cover(yt, vid, png):
    """쇼츠 표지(11/2 PD, today 10/27 [지시]): thumbnails.set으로 0초 화면 png(1080×1920)를 건다.
    근거(11/2 확인): 도움말 72431 'Custom thumbnails for Shorts are currently only available ... in YouTube Studio on a computer'(인증 계정, 9:16 권장) ·
    thumbnails.set 문서(2026-10-15 판)는 Shorts를 말하지 않음 — API로 되는지·쇼츠 피드에 보이는지는 원문 없음 → 첫 편에서 실측(공개 뒤 i.ytimg oardefault·oar2 비교).
    실패해도 업로드는 그대로 두고 이유만 찍는다(403이면 'Studio 수동' 결정 필요)."""
    from googleapiclient.http import MediaFileUpload
    import aitell   # 12/18 마지막 길목: 표지 글자(OCR)에 사장님 금지 말이 있으면 걸지 않는다(유튜브 기본 프레임으로 남음)
    ok_c, m_c = aitell.upload_owner_gate('', '', None, cover=png)
    if not ok_c:
        for x in m_c: print(x)
        print('표지 걸지 않음 — 금지 말·못 읽음'); return False
    try:
        r = yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(png, mimetype='image/png')).execute()
        print('표지 걸음', vid, (r.get('items') or [{}])[0].get('default', {}).get('url', ''))
        return True
    except Exception as e:
        print('표지 실패 —', str(e)[:200]); return False

def fill_videoid(yt, vid, snippet):
    """설명란 VIDEOID를 올린 뒤 실제 ID로(10/5). 설명 수정은 youtube.force-ssl 토큰(f2_coupang)."""
    if 'VIDEOID' not in snippet['description']: return
    import f2_coupang
    snippet = dict(snippet, description=snippet['description'].replace('VIDEOID', vid))
    f2_coupang.service().videos().update(part='snippet', body={'id': vid, 'snippet': snippet}).execute()
    back = yt.videos().list(part='snippet', id=vid).execute()['items'][0]['snippet']['description']
    print('VIDEOID → 실제 ID', '바꿈' if 'VIDEOID' not in back else '실패 — 설명란 직접 고칠 것')

def stats():
    yt = service()
    ch = yt.channels().list(part='snippet,statistics,contentDetails', mine=True).execute()['items'][0]
    pl = ch['contentDetails']['relatedPlaylists']['uploads']
    # 2026-09-29: 채널 statistics.viewCount 는 며칠씩 늦게 갱신된다 — 3556 이 여섯 회차(12시간) 그대로인데
    # 같은 시간에 공개 쇼츠 두 편이 104회·162회로 올랐다(영상 수도 8로 멈춰 있었다). loop.py·health.py 가 이 숫자로
    # '늘어난 조회 0회'라 판정해 루프가 멈춰 있었다. 올린 영상 전부의 조회를 더한 값을 '총조회'로 찍는다(큰 쪽).
    all_ids, tok = [], None
    while True:
        r = yt.playlistItems().list(part='contentDetails', playlistId=pl, maxResults=50, pageToken=tok).execute()
        all_ids += [i['contentDetails']['videoId'] for i in r.get('items', [])]
        tok = r.get('nextPageToken')
        if not tok: break
    vsum = 0
    for k in range(0, len(all_ids), 50):
        for v in yt.videos().list(part='statistics', id=','.join(all_ids[k:k + 50])).execute()['items']:
            vsum += int(v['statistics'].get('viewCount', 0))
    chv = int(ch['statistics'].get('viewCount', 0))
    print('채널:', ch['snippet']['title'], '| 구독', ch['statistics'].get('subscriberCount'), '| 영상', len(all_ids),
          '| 총조회', max(vsum, chv), f'(영상별 합 {vsum} · 채널 통계 {chv})')
    items = yt.playlistItems().list(part='snippet', playlistId=pl, maxResults=10).execute().get('items', [])
    ids = [i['snippet']['resourceId']['videoId'] for i in items]
    if ids:
        # 영상 id와 공개상태도 같이 찍는다 — loop.py가 회차 사이에 같은 영상을 짝지어 재려면 id가 있어야 하고,
        # 비공개(private)면 조회가 영영 0이라 조회로는 디자인 조정을 판정할 수 없다(2026-09-24).
        for v in yt.videos().list(part='snippet,statistics,status', id=','.join(ids)).execute()['items']:
            print(' ', v['snippet']['publishedAt'][:10], v['statistics'].get('viewCount', '0'), '회 |',
                  v['status'].get('privacyStatus', '?'), '|', v['id'], '|', v['snippet']['title'][:50])

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'stats'
    if cmd == 'auth': auth()
    elif cmd == 'upload': upload(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5] if len(sys.argv) > 5 else 'private', sys.argv[6] if len(sys.argv) > 6 else '')
    else: stats()
