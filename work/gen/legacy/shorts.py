# 쇼츠 두 가지 — CUTOVER C5(제목 35자·숫자 1~2)·C6(편마다 경쟁 5편) (2026-12-03 이식)
#   C5: firemap-video-producer SKILL 202행 "쇼츠 제목은 해시태그를 빼고 35자 이하, 숫자 1~2개로 쓴다. 답 숫자는 제목이 아니라 영상 0초 화면에."
#   C6: firemap-shorts·copywriter SKILL 경쟁 조사 관문(10/01 사장님 "경쟁사 조사도 하나도 안 하고 기계적으로 쇼츠 5개 만들고"):
#       "같은 주제 최근 30일 경쟁 쇼츠·영상 상위 5개 … 이 파일이 없거나 5개 미만이면 만들지 않는다."
#       → 여기서는 숫자로 잴 수 있는 앞부분(최근 30일·상위 5개·조회·길이·제목)만. '잘된 이유 3개·우리만 다른 한 가지'는 LLM 판단이라 안 함.
#       경쟁 제목은 공개 저장소에 올리지 않는다 — gen/yt/cache/(.gitignore *)에만 둔다.
# 쓰는 곳(shorts 담당 파일 gen/shorts/make.py, 한 줄씩):
#   meta() 에서 제목을 정한 뒤:  bad = __import__('legacy.shorts', fromlist=['x']).title_check(title); if bad: raise RuntimeError('; '.join(bad))
#   편을 만들기 전(재료 고른 직후):  ok, why = __import__('legacy.shorts', fromlist=['x']).compete(name, query); if not ok: raise RuntimeError(why)
import datetime, json, os, re, sys
GEN = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); WORK = os.path.dirname(GEN)
for p in (GEN, WORK):
    if p not in sys.path: sys.path.insert(0, p)
TITLE_MAX = 35            # video-producer SKILL 202행
NUM_MIN, NUM_MAX = 1, 2   # 같은 줄
N_COMP, DAYS = 5, 30      # shorts SKILL 100행 '최근 30일 … 상위 5개, 5개 미만이면 만들지 않는다'
SHORTS_MAX_SEC = 180      # watch.py·shortsdaily와 같은 쇼츠 판정
NUM = re.compile(r'\d[\d,.]*')


def title_check(title):
    """[문제 문장] — 빈 목록이면 통과."""
    t = re.sub(r'#[^\s#]+', '', title or '').strip()
    out = []
    if len(t) > TITLE_MAX: out.append(f'쇼츠 제목 {len(t)}자 — 해시태그 빼고 {TITLE_MAX}자 이하(video-producer SKILL 202행): {t}')
    n = len(NUM.findall(t))
    if not NUM_MIN <= n <= NUM_MAX: out.append(f'쇼츠 제목 숫자 {n}개 — {NUM_MIN}~{NUM_MAX}개(같은 줄): {t}')
    return out


def compete(name, query, refresh=False):
    """(5편 이상인가, 이유). 결과는 gen/yt/cache/<name>/compete_shorts.json(공개 저장소 밖)."""
    from yt import pair
    d = pair._cache(name); cj = os.path.join(d, 'compete_shorts.json')
    if os.path.exists(cj) and not refresh:
        C = json.load(open(cj, encoding='utf-8'))
        if C.get('query') == query: return len(C['top']) >= N_COMP, f"경쟁 쇼츠 {len(C['top'])}편(캐시 {C['at']})"
    import ytupload
    yt = ytupload.service(); me = pair.my_channel(yt)
    after = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=DAYS)).strftime('%Y-%m-%dT%H:%M:%SZ')
    r = yt.search().list(part='id', q=query, type='video', videoDuration='short', regionCode='KR', relevanceLanguage='ko',
                         order='viewCount', publishedAfter=after, maxResults=pair.N_SEARCH).execute()
    ids = [i['id']['videoId'] for i in r.get('items', [])]
    V = yt.videos().list(part='snippet,statistics,contentDetails', id=','.join(ids)).execute().get('items', []) if ids else []
    V = [v for v in V if v['snippet']['channelId'] != me and pair._dur(v['contentDetails'].get('duration')) <= SHORTS_MAX_SEC]
    V.sort(key=lambda v: -int(v['statistics'].get('viewCount', 0)))
    top = [{'id': v['id'], 'views': int(v['statistics'].get('viewCount', 0)), 'sec': pair._dur(v['contentDetails'].get('duration')),
            'channel': v['snippet']['channelTitle'], 'title': v['snippet']['title'], 'at': v['snippet']['publishedAt']} for v in V[:N_COMP]]
    json.dump({'query': query, 'at': datetime.datetime.now().isoformat(timespec='minutes'), 'top': top}, open(cj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if len(top) < N_COMP: return False, f'최근 {DAYS}일 경쟁 쇼츠 {len(top)}편 — {N_COMP}편 미만이면 만들지 않는다(shorts SKILL 경쟁 조사 관문). 검색어를 넓힌다: {query}'
    return True, f'경쟁 쇼츠 {len(top)}편 · 조회 중앙 {sorted(x["views"] for x in top)[len(top) // 2]:,}'


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1:2] == ['title']: print(title_check(' '.join(sys.argv[2:])) or '통과')
    elif sys.argv[1:2] == ['compete']: print(compete(sys.argv[2], ' '.join(sys.argv[3:])))
