# C-39 포장 짝 비교 + 경쟁 해시태그 실측 — 2026-12-03. gen/yt/meta.py가 부른다.
#   registry.md C-39: "공개 전 같은 주제 경쟁 상위 썸네일 5장 옆에 놓고 '무엇을 누르겠나' 짝 비교에서 이겨야 공개."
#   재는 법은 이미 있는 것 그대로:
#     판 = work/thumbpair.py board(412·168, C-08) · 물음 = thumbpair.THUMB_Q · 판정 줄 = thumbpair.verdict
#     짝 = 우리 후보 vs 같은 주제 경쟁 1위(조회 순), 나머지 경쟁 4장은 판 아래 비교판(C-22). 자리 바꿔 2번, 2번 다 우리가 이겨야 이김(C-21·C-20)
#     — research/copy/kospi1/c36/decision.md 'C-39: 경쟁 1위 vs qc → qc 2/2 통과'와 같은 꼴.
#   심사 엔진: codexllm.ask(prompt, images) 먼저 → 못 부르면 thumbpair.ask(Gemini, C-23 모델 고정). 어느 엔진이었는지 기록에 남긴다.
#   자리 편향(두 번 다 같은 자리를 고름 = 1:1)은 이긴 것이 아니다(top1202/result.md: '판단 못 함').
# 경쟁 썸네일·제목·설명은 저작물 — work/gen/yt/cache/<편>/ 에만 둔다(이 폴더 .gitignore '*', 커밋 금지). 커밋되는 meta_gen.json에는 영상 ID·조회 수·판정만.
# 해시태그(answer/6390658 + 경쟁 실측): 같은 검색 결과 상위 영상의 실제 해시태그를 세어 개수·꼴을 그대로 따른다(hashtag_stats).
import json, os, re, statistics, sys, urllib.request
YT = os.path.dirname(os.path.abspath(__file__)); HERE = os.path.dirname(YT); WORK = os.path.dirname(HERE)
for p in (WORK, HERE):
    if p not in sys.path: sys.path.insert(0, p)
CACHE = os.path.join(YT, 'cache')
N_COMP = 5          # C-39·C-22 '경쟁 상위 5'
N_SEARCH = 25       # 검색 한 번에 받는 수(search.list maxResults 최대 50 중) — 해시태그 실측 표본. 조회 순 상위 5는 이 안에서 고른다


def _cache(ep):
    d = os.path.join(CACHE, ep); os.makedirs(d, exist_ok=True)
    gi = os.path.join(CACHE, '.gitignore')
    if not os.path.exists(gi): open(gi, 'w', encoding='utf-8').write('*\n')
    return d


def my_channel(yt):
    return yt.channels().list(part='id', mine=True).execute()['items'][0]['id']


def channel_title():
    import ytupload
    return ytupload.service().channels().list(part='snippet', mine=True).execute()['items'][0]['snippet']['title']


MIN_SEC = 240       # 롱폼으로 셀 길이 — work/ytcompete.py 'if d < 240: continue'와 같은 값(새 기준 아님)


def _dur(s):
    m = re.match(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?', s or '')
    return int(m[1] or 0) * 3600 + int(m[2] or 0) * 60 + int(m[3] or 0) if m else 0


def competitors(ep, queries, refresh=False):
    """검색어 후보마다 search.list(KR·ko, 조회 순, 100 유닛씩) → 합쳐 videos.list → 우리 채널·4분 미만 뺌 → 조회 순.
    12/3: 검색어 하나(네이버 검색수가 모두 '10 미만'이라 순서가 안 갈림)로는 경쟁이 6편·조회 7회짜리까지 끼었다 → 후보 검색어를 모두 합친다.
    돌려줌: (상위 N_COMP [{id, views, channel, path}], 받은 전체 [{id, views, channelTitle, title, hashtags}]) — 썸네일 jpg는 캐시에."""
    queries = [queries] if isinstance(queries, str) else list(queries)
    d = _cache(ep); cj = os.path.join(d, 'comp.json')
    if os.path.exists(cj) and not refresh:
        C = json.load(open(cj, encoding='utf-8'))
        if C.get('query') == queries: return C['top'], C['all']
    import ytupload
    yt = ytupload.service(); me = my_channel(yt); ids = []
    for q in queries:
        r = yt.search().list(part='id', q=q, type='video', regionCode='KR', relevanceLanguage='ko',
                             order='viewCount', maxResults=N_SEARCH).execute()
        ids += [i['id']['videoId'] for i in r.get('items', [])]
    ids = list(dict.fromkeys(ids)); V = []
    for k in range(0, len(ids), 50):
        V += yt.videos().list(part='snippet,statistics,contentDetails', id=','.join(ids[k:k + 50])).execute().get('items', [])
    V = [v for v in V if v['snippet']['channelId'] != me and _dur(v['contentDetails'].get('duration')) >= MIN_SEC]
    V.sort(key=lambda v: -int(v['statistics'].get('viewCount', 0)))
    allv = [{'id': v['id'], 'views': int(v['statistics'].get('viewCount', 0)), 'channelTitle': v['snippet']['channelTitle'],
             'title': v['snippet']['title'],
             'hashtags': re.findall(r'#[^\s#]+', v['snippet']['title']) + re.findall(r'#[^\s#]+', v['snippet'].get('description', ''))} for v in V]
    top = []
    for v in V:
        if len(top) == N_COMP: break
        th = v['snippet'].get('thumbnails') or {}
        url = next((th[k]['url'] for k in ('maxres', 'standard', 'high', 'medium') if th.get(k, {}).get('url')), None)
        if not url: continue
        p = os.path.join(d, v['id'] + '.jpg')
        if not os.path.exists(p): open(p, 'wb').write(urllib.request.urlopen(url, timeout=30).read())
        top.append({'id': v['id'], 'views': int(v['statistics'].get('viewCount', 0)), 'channel': v['snippet']['channelTitle'], 'path': p})
    json.dump({'query': queries, 'top': top, 'all': allv}, open(cj, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return top, allv


# ───────── C-39 짝 비교 ─────────
def _judge_ask(q, imgs):
    import codexllm
    a = codexllm.ask(q, imgs)
    if a: return a, 'codex'
    import thumbpair
    return thumbpair.ask(q, imgs), f'gemini {thumbpair.MODEL}'


def c39(ep, png, comps, ctx=''):
    """우리 후보 png vs 경쟁 1위, 나머지 경쟁은 비교판. 자리 바꿔 2번. 돌려줌 dict(win, w1, w2, engine, why)."""
    import thumbpair
    if len(comps) < 2: return {'win': None, 'why': f'경쟁 썸네일 {len(comps)}장 — 판을 못 만듦'}
    d = _cache(ep); rival, rest = comps[0]['path'], [c['path'] for c in comps[1:]]
    q = thumbpair.THUMB_Q + ('\n영상 내용: ' + ctx if ctx else '')
    tag = os.path.splitext(os.path.basename(png))[0]
    def once(a, b, k):
        ps = [thumbpair.board(a, b, rest, W, os.path.join(d, f'board_{tag}_{k}_{W}.png')) for W in thumbpair.SIZES]
        return _judge_ask(q, ps)
    a1, e1 = once(png, rival, 1)      # A=우리, B=경쟁 1위
    a2, e2 = once(rival, png, 2)      # A=경쟁 1위, B=우리
    w1 = {'A': '우리', 'B': '경쟁'}.get(thumbpair.verdict(a1)); w2 = {'A': '경쟁', 'B': '우리'}.get(thumbpair.verdict(a2))
    open(os.path.join(d, f'c39_{tag}.md'), 'w', encoding='utf-8').write(f'# C-39 {tag} vs {comps[0]["id"]}\n1번째(A=우리) {w1} · {e1}\n{a1}\n\n2번째(A=경쟁) {w2} · {e2}\n{a2}\n')
    win = w1 == '우리' and w2 == '우리'
    why = '2번 다 우리' if win else ('자리 편향(두 번 같은 자리) — 판단 못 함, 이긴 것 아님' if (w1 and w2 and w1 != w2) else f'1번째 {w1} · 2번째 {w2}')
    # 진 쪽 이유(경쟁 쪽 한 줄 평)는 다음 후보 프롬프트에 넣는다 — 원문 그대로가 아니라 우리 후보 평만
    mine = []
    for ans, pos in ((a1, 'A'), (a2, 'B')):
        m = re.search(rf'^\s*\**{pos}\**\s*[:：/·-]?\s*(.+)$', ans or '', re.M)
        if m: mine.append(m.group(1).strip()[:200])
    return {'win': win, 'w1': w1, 'w2': w2, 'engine': sorted({e1, e2}), 'rival': comps[0]['id'], 'rival_views': comps[0]['views'],
            'board_comps': [c['id'] for c in comps[1:]], 'why': why, 'our_note': mine}


# ───────── 해시태그(경쟁 실측) ─────────
def hashtag_stats(allv):
    """같은 검색 상위 영상의 실제 해시태그: 쓰는 영상 비율, 개수 중앙값, 글자 수 분위, 제목에 넣는 비율, 자기 채널 이름 태그 비율, 자주 쓴 태그."""
    use = [v for v in allv if v['hashtags']]
    if not use: return {'n': len(allv), 'using': 0}
    L = sorted(len(h) - 1 for v in use for h in v['hashtags'])
    own = sum(1 for v in use if any(re.sub(r'\W', '', h[1:]).lower() in re.sub(r'\W', '', v['channelTitle']).lower()
                                     or re.sub(r'\W', '', v['channelTitle']).lower() in re.sub(r'\W', '', h[1:]).lower() for h in v['hashtags']))
    freq = {}
    for v in use:
        for h in dict.fromkeys(v['hashtags']): freq[h] = freq.get(h, 0) + 1
    return {'n': len(allv), 'using': len(use), 'count_median': statistics.median(len(v['hashtags']) for v in use),
            'len_median': statistics.median(L), 'len_p90': L[int(len(L) * 0.9)] if L else None,
            'in_title': sum(1 for v in allv if re.search(r'#[^\s#]+', v['title'])), 'own_channel_tag': own,
            'freq': sorted(freq.items(), key=lambda x: -x[1])[:40]}
