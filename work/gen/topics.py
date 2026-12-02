# 롱폼 생성기 1단계 ① 주제 큐 — 바깥 신호(경쟁 아웃라이어)로 주제를 기계가 고른다(2026-12-02, 사장님 "100% 기계화").
#   py -3.12 work/gen/topics.py            # 검색 → work/gen/queue.json 갱신(이미 본 영상은 건너뜀)
#   py -3.12 work/gen/topics.py --show     # 큐만 보여 준다(API 안 부름)
#   py -3.12 work/gen/topics.py --prune    # API 없이 한국어 아닌 제목 빼기
#   py -3.12 work/gen/topics.py --dry      # 오늘 남은 검색 횟수와 쓸 검색어만
# 근거: work/research/quality/ai-pipeline-research-1202.md ④ — 우리 롱폼 조회(12~649)로는 자기 데이터 판정이 거의 안 된다.
#   1of10·vidIQ 방식: 남의 '조회÷구독' 큰 영상에서 주제·포장을 가져온다. 같은 보고서 기준선 = 조회÷구독 10배 이상(STRONG_X).
# 범위(11/19 사장님): 배당·지수 ETF·부동산 실거래만.
# 한도: search.list 1회 = 100단위, 업로드 1회 = 1,600단위, 프로젝트 하루 10,000단위(유튜브 Data API 문서).
#   검색은 하루 SEARCH_CAP(20)회 이하 = 2,000단위 — 업로드 몫을 지킨다. videos.list·channels.list는 1단위씩.
#   토큰은 ytupload.service()(youtube.readonly 포함)를 그대로 쓴다. 키·토큰 내용은 출력하지 않는다.
# 질문은 기계가 짓지 않는다: 시청자가 실제로 누른 제목을 그대로 둔다(clicked_title). 물음 꼴 제목이면 is_question=true.
import datetime, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE)
QUEUE = os.path.join(HERE, 'queue.json')
STATE = os.path.join(HERE, 'state'); os.makedirs(STATE, exist_ok=True)
QUOTA = os.path.join(STATE, 'search_quota.json')   # {날짜: 횟수} — 커밋 안 함
SEARCH_CAP = 20
DAYS = 30
MIN_SEC = 240        # 롱폼만(쇼츠 3분 이하 빼고 4분 이상)
STRONG_X = 10.0      # 보고서 ④: 조회÷구독 10배 이상
KEEP_PER_QUERY = 5   # 검색어마다 큐에 넣는 수(배수 순)
QUERIES = [          # (범위, 검색어) — 범위 밖 검색어는 넣지 않는다
    ('배당', '배당 ETF'), ('배당', '월배당 ETF'), ('배당', 'SCHD'),
    ('지수', 'S&P500 ETF'), ('지수', '나스닥100 ETF'), ('지수', '코스피 지수'),
    ('부동산', '아파트 실거래가'), ('부동산', '아파트 값 하락 실거래'), ('부동산', '서울 아파트 매매'),
]
KST = datetime.timezone(datetime.timedelta(hours=9))
QMARK = re.compile(r'[?？]|(일까|할까|을까|ㄹ까|나요|는가|인가|까요|뭘까|얼마|몇\s*[%번개억만년등위])')


def today(): return datetime.datetime.now(KST).date().isoformat()


def used_today():
    try: return json.load(open(QUOTA, encoding='utf-8')).get(today(), 0)
    except (OSError, ValueError): return 0


def count_search():
    try: d = json.load(open(QUOTA, encoding='utf-8'))
    except (OSError, ValueError): d = {}
    d = {k: v for k, v in d.items() if k >= (datetime.date.fromisoformat(today()) - datetime.timedelta(days=14)).isoformat()}
    d[today()] = d.get(today(), 0) + 1
    json.dump(d, open(QUOTA, 'w', encoding='utf-8'))


def korean(t):   # 한국어 제목만(SCHD 검색에 영어·일본어 영상이 섞여 들어왔다 12/2)
    return len(re.findall('[가-힣]', t or '')) >= 4


def iso_sec(s):
    m = re.match(r'P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', s or '')
    if not m: return 0
    d, h, mi, se = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + se


def load_queue():
    try: return json.load(open(QUEUE, encoding='utf-8'))
    except (OSError, ValueError): return {'updated': None, 'items': []}


def chunks(xs, n):
    for i in range(0, len(xs), n): yield xs[i:i + n]


def run(dry=False):
    left = SEARCH_CAP - used_today()
    qs = QUERIES[:max(0, left)]
    if dry:
        print(f'오늘 검색 {used_today()}/{SEARCH_CAP}회 — 이번에 쓸 검색어 {len(qs)}개:', ', '.join(q for _, q in qs)); return 0
    if not qs:
        print(f'멈춤: 오늘 검색 {SEARCH_CAP}회를 이미 썼다(업로드 할당량 보호). 내일 다시.'); return 3
    sys.path.insert(0, WORK); import ytupload
    yt = ytupload.service()
    me = yt.channels().list(part='id', mine=True).execute().get('items', [{}])[0].get('id')
    after = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=DAYS)).strftime('%Y-%m-%dT%H:%M:%SZ')
    q = load_queue(); seen = {it['videoId'] for it in q['items']}
    found = {}   # videoId → (범위, 검색어)
    for scope, term in qs:
        try:
            r = yt.search().list(part='id', q=term, type='video', publishedAfter=after, regionCode='KR', relevanceLanguage='ko',
                                 order='viewCount', maxResults=50).execute()
        except Exception as e:
            print(f'검색 실패 "{term}": {str(e)[:160]}'); count_search(); continue
        count_search()
        for it in r.get('items', []):
            v = it['id'].get('videoId')
            if v and v not in found: found[v] = (scope, term)
    if not found: print('검색 결과 0건 — 큐 그대로'); return 1
    vids = {}
    for part in chunks(list(found), 50):
        for v in yt.videos().list(part='snippet,statistics,contentDetails', id=','.join(part)).execute().get('items', []):
            vids[v['id']] = v
    chans = {}
    cids = sorted({v['snippet']['channelId'] for v in vids.values()})
    for part in chunks(cids, 50):
        for c in yt.channels().list(part='statistics,snippet', id=','.join(part)).execute().get('items', []):
            st = c.get('statistics', {})
            chans[c['id']] = None if st.get('hiddenSubscriberCount') else int(st.get('subscriberCount', 0) or 0)
    rows = []
    for vid, v in vids.items():
        sn, st = v['snippet'], v.get('statistics', {})
        if sn['channelId'] == me: continue
        sec = iso_sec(v['contentDetails'].get('duration'))
        subs = chans.get(sn['channelId'])
        views = int(st.get('viewCount', 0) or 0)
        if sec < MIN_SEC or not subs or not korean(sn['title']): continue
        scope, term = found[vid]
        rows.append({'videoId': vid, 'scope': scope, 'query': term, 'clicked_title': sn['title'], 'is_question': bool(QMARK.search(sn['title'])),
                     'channel': sn['channelTitle'], 'channelId': sn['channelId'], 'published': sn['publishedAt'][:10],
                     'views': views, 'subs': subs, 'x': round(views / subs, 2), 'sec': sec,
                     'strong': views / subs >= STRONG_X, 'found': today(), 'status': 'new'})
    add = []
    for term in {r['query'] for r in rows}:
        mine = sorted([r for r in rows if r['query'] == term], key=lambda r: -r['x'])
        add += [r for r in mine[:KEEP_PER_QUERY] if r['videoId'] not in seen]
    # 이미 있던 항목은 최신 숫자로 갱신(상태는 유지)
    fresh = {r['videoId']: r for r in rows}
    for it in q['items']:
        if it['videoId'] in fresh:
            for k in ('views', 'subs', 'x', 'strong'): it[k] = fresh[it['videoId']][k]
    q['items'] = [it for it in q['items'] if korean(it['clicked_title'])]
    q['items'] = sorted(q['items'] + add, key=lambda r: (r.get('status') != 'new', not r['strong'], not r['is_question'], -r['x']))
    q['updated'] = datetime.datetime.now(KST).isoformat(timespec='minutes')
    q['basis'] = {'days': DAYS, 'min_sec': MIN_SEC, 'strong_x': STRONG_X, 'source': 'ai-pipeline-research-1202.md ④',
                  'searches_today': used_today(), 'search_cap': SEARCH_CAP}
    json.dump(q, open(QUEUE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    strong = sum(1 for r in add if r['strong'])
    print(f'큐 +{len(add)}개(10배 이상 {strong}) · 전체 {len(q["items"])}개 · 오늘 검색 {used_today()}/{SEARCH_CAP} → {QUEUE}')
    return 0


def show(n=15):
    q = load_queue()
    print('갱신', q.get('updated'))
    for r in q['items'][:n]:
        print(f"{r['status']:4} {r['x']:7.1f}배 {'★' if r['strong'] else ' '}{'?' if r['is_question'] else ' '} [{r['scope']}] {r['clicked_title'][:60]} ({r['views']:,}회/구독 {r['subs']:,}) {r['videoId']}")


def take(scope=None):
    """다음 단계가 부를 때: 상태 new 중 맨 앞 하나를 꺼내 'taken'으로 표시하고 돌려준다."""
    q = load_queue()
    for it in q['items']:
        if it.get('status') == 'new' and (scope is None or it['scope'] == scope):
            it['status'] = 'taken'; it['taken'] = today()
            json.dump(q, open(QUEUE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); return it
    return None


if __name__ == '__main__':
    a = sys.argv[1:]
    if '--show' in a: show(); sys.exit(0)
    if '--prune' in a:   # API 없이 큐에서 한국어 아닌 제목만 뺀다
        q = load_queue(); n = len(q['items']); q['items'] = [it for it in q['items'] if korean(it['clicked_title'])]
        json.dump(q, open(QUEUE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(f'뺌 {n - len(q["items"])}개'); sys.exit(0)
    sys.exit(run(dry='--dry' in a))
