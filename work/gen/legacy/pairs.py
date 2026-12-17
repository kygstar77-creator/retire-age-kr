# 카페 글 ↔ 우리 영상 짝 — CUTOVER D19(관련 영상 한 줄)·B36(롱폼 1편 = 카페 긴 글 1편)·C7(쇼츠 1편 = 카페 짧은 글 1편) (2026-12-03 이식)
# 옛 규칙(firemap-write SKILL 328~331행 · registry D-16 '모든 글, 같은 영상 하루 3편까지'):
#   - 카페 글 끝에 주제가 같은 **공개된** 롱폼(없으면 쇼츠) 1개를 '관련 영상' 한 줄로.
#   - 채널 업로드 목록(videos.list, privacyStatus=public만)에서 제목·주제어가 맞는 편. 비공개·예약 영상은 링크하지 않는다.
#   - 맞는 영상이 없으면 넣지 않는다(억지 연결 금지). 같은 영상을 하루 3편 넘게 걸지 않는다.
#   - 영상 주소는 끝 한 줄만(aitell.video_check A83·A36 — 이 줄은 그 관문을 지나는 꼴로 만든다).
# 쓰는 곳(cafe 담당 파일, 한 줄씩):
#   D19 gen/cafe/pack.py 마지막 조각을 쓸 때: line = __import__('legacy.pairs', fromlist=['x']).video_line(title)  → line이 있으면 마지막 조각 끝에 붙임
#   B36·C7 gen/cafe/daily.py 그날 주제 고를 때: items = __import__('legacy.pairs', fromlist=['x']).pair_topics() + items   (어제·오늘 공개한 영상 제목 = 짝 글 주제)
#   py -3.12 work/gen/legacy/pairs.py "<카페 제목>"    # 시험: 고른 영상 줄(오늘 몫 기록 안 함)
import datetime, json, os, re, sys, time
GEN = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); WORK = os.path.dirname(GEN)
for p in (GEN, WORK):
    if p not in sys.path: sys.path.insert(0, p)
STATE = os.path.join(GEN, 'state'); CACHE = os.path.join(STATE, 'legacy_pubvids.json'); USED = os.path.join(STATE, 'legacy_pairs.json')
KST = datetime.timezone(datetime.timedelta(hours=9))
DAY_CAP = 3              # registry D-16 '같은 영상 하루 3편까지'
SHORTS_MAX_SEC = 180     # watch.py·shortsdaily.channel_today와 같은 값(쇼츠 판정)
CACHE_H = 6              # 목록 다시 받는 간격(쿼터 아끼기 — 기준 아님)
TOKEN = re.compile(r'[가-힣A-Za-z][가-힣A-Za-z0-9&]+')
# 주제어가 아닌 말(제목 뼈대) — 이 말만 겹치면 같은 주제로 보지 않는다
FRAME = {'얼마', '얼마일까', '실제로', '실제', '비교', '정리', '이유', '방법', '지금', '올해', '만원', '억원', '이면', '하면', '받으려면', '우리', '전부', '정말', '진짜', '가지', '총정리',
         '기준', '얼마일까요', '얼마나', '왜', '어떻게'}   # 12/18 dry: '삼성전자 100주 기준 세후…'가 '기준' 한 낱말로 '나스닥100 … 원화 기준 고점' 쇼츠에 붙어 '실용 예시' 아니오


def _iso_sec(d):
    m = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', d or '')
    return sum(int(x or 0) * k for x, k in zip(m.groups(), (3600, 60, 1))) if m else 0


def public_videos(refresh=False):
    """[{id, title, sec, at}] — 지금 공개(public)인 우리 영상만. 못 받으면 [](= 링크 안 넣음)."""
    try:
        c = json.load(open(CACHE, encoding='utf-8'))
        if not refresh and time.time() - c['t'] < CACHE_H * 3600: return c['videos']
    except Exception: pass
    try:
        import ytupload
        yt = ytupload.service()
        ch = yt.channels().list(part='contentDetails', mine=True).execute()['items'][0]
        pl = ch['contentDetails']['relatedPlaylists']['uploads']
        ids, tok = [], None
        while True:
            r = yt.playlistItems().list(part='contentDetails', playlistId=pl, maxResults=50, pageToken=tok).execute()
            ids += [i['contentDetails']['videoId'] for i in r.get('items', [])]
            tok = r.get('nextPageToken')
            if not tok: break
        out = []
        for k in range(0, len(ids), 50):
            for v in yt.videos().list(part='snippet,status,contentDetails', id=','.join(ids[k:k + 50])).execute()['items']:
                if v['status'].get('privacyStatus') != 'public': continue
                out.append({'id': v['id'], 'title': v['snippet']['title'], 'sec': _iso_sec(v['contentDetails'].get('duration')),
                            'at': v['snippet'].get('publishedAt')})
        os.makedirs(STATE, exist_ok=True)
        json.dump({'t': time.time(), 'videos': out}, open(CACHE, 'w', encoding='utf-8'), ensure_ascii=False)
        return out
    except Exception as e:
        print('legacy.pairs: 공개 영상 목록 못 받음 —', type(e).__name__, str(e)[:100]); return []


def _words(t): return {w for w in TOKEN.findall(t or '') if w not in FRAME and not w.isdigit()}


def best_video(title, vids=None, day=None):
    """제목 주제어가 가장 많이 겹치는 공개 롱폼(없으면 쇼츠). 겹침 0이면 None. 오늘 이미 3편에 건 영상은 뺀다."""
    vids = public_videos() if vids is None else vids
    day = day or datetime.datetime.now(KST).strftime('%Y-%m-%d')
    used = _load_used().get(day, {}); pc = published_counts(day)   # 12/18: 실제 발행 기록이 기준, 파일은 --live 실행이 센 것만
    used = {k: max(used.get(k, 0), pc.get(k, 0)) for k in set(used) | set(pc)}
    me = _words(title); best = None
    for v in vids:
        if used.get(v['id'], 0) >= DAY_CAP: continue
        n = len(me & _words(v['title']))
        if not n: continue
        key = (v['sec'] > SHORTS_MAX_SEC, n, v.get('at') or '')   # 롱폼 먼저 → 겹침 많은 것 → 최근
        if best is None or key > best[0]: best = (key, v)
    return best and best[1]


def _load_used():
    try: return json.load(open(USED, encoding='utf-8'))
    except Exception: return {}


RESEARCH = os.path.join(WORK, 'research'); YT_IN = re.compile(r'youtu\.be/([A-Za-z0-9_-]{11})')
def published_counts(day=None):
    """그날(KST) 실제로 발행한 묶음(research/*/pkg·*_blog/pkg에 published.txt, 그날 수정)의 글에 건 영상 id → 편수."""
    import glob
    day = day or datetime.datetime.now(KST).strftime('%Y-%m-%d'); out = {}
    for d in glob.glob(os.path.join(RESEARCH, '*', 'pkg')):
        p = os.path.join(d, 'published.txt')
        if not os.path.exists(p) or datetime.datetime.fromtimestamp(os.path.getmtime(p), KST).strftime('%Y-%m-%d') != day: continue
        ids = set()
        for f in glob.glob(os.path.join(d, '[bc][0-9][0-9].txt')):
            try: ids |= set(YT_IN.findall(open(f, encoding='utf-8').read()))
            except Exception: pass
        for v in ids: out[v] = out.get(v, 0) + 1
    return out


def fix_today(day=None):
    """12/18: dry run이 오늘 몫을 세어 버린 기록을 실제 발행 기록으로 다시 센 값으로 덮는다(그날 칸만)."""
    day = day or datetime.datetime.now(KST).strftime('%Y-%m-%d'); U = _load_used(); U[day] = published_counts(day)
    os.makedirs(STATE, exist_ok=True); json.dump(U, open(USED, 'w', encoding='utf-8'), ensure_ascii=False); return U[day]


def video_line(title, record=True):
    """카페 글 끝에 붙일 '관련 영상' 한 줄, 맞는 영상이 없으면 ''. record=True면 오늘 몫(하루 3편)에 센다."""
    v = best_video(title)
    if not v: return ''
    # 12/18 코디네이터: dry run(시험·대기 묶음 만들기)이 '하루 3편' 몫을 세어 실제 발행 글이 영상을 못 걸었다 → --live로 부른 실행(daily.py가 FIREMAP_LIVE=1)만 센다
    if record and os.environ.get('FIREMAP_LIVE') != '1': record = False
    if record:
        U = _load_used(); day = datetime.datetime.now(KST).strftime('%Y-%m-%d')
        U = {d: x for d, x in U.items() if d >= (datetime.datetime.now(KST) - datetime.timedelta(days=7)).strftime('%Y-%m-%d')}
        U.setdefault(day, {})[v['id']] = U.get(day, {}).get(v['id'], 0) + 1
        os.makedirs(STATE, exist_ok=True); json.dump(U, open(USED, 'w', encoding='utf-8'), ensure_ascii=False)
    # 12/17 dry(pair1217-VrAdu8): '관련 영상: <긴 제목> https://youtu.be/…'는 앞말이 30자를 넘어 readcheck.PLANNED_LINK(계획된 링크 한 줄)에 안 맞아
    #   '본문에 URL을 그대로 두면 링크 카드' 걸림 → 제목 줄과 '영상 보기: <주소>' 줄로 나눈다. youtu.be/<id>는 쇼츠도 열린다(PLANNED_LINK가 받는 꼴은 youtu.be뿐).
    return f"관련 영상: {v['title']}\n영상 보기: https://youtu.be/{v['id']}"


def pair_topics(days=1):
    """어제·오늘 공개한 우리 영상 → 짝 글 주제 후보 [{'title', 'videoId', 'format'}] (B36 롱폼=긴 글, C7 쇼츠=짧은 글)."""
    cut = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days + 1)).isoformat()
    return [{'title': v['title'], 'videoId': v['id'], 'format': 'long' if v['sec'] > SHORTS_MAX_SEC else 'short'}
            for v in public_videos() if (v.get('at') or '') >= cut[:19]]


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1:2] == ['--fix-today']: print('오늘 몫(발행 기록으로 다시 셈):', fix_today()); sys.exit(0)
    if len(sys.argv) > 1: print(video_line(sys.argv[1], record=False) or '(맞는 공개 영상 없음 — 넣지 않음)')
    print('짝 글 후보:', pair_topics())
