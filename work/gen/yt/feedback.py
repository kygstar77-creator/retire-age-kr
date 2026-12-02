# 유튜브 포장(제목·썸네일·태그) 실측 되먹임 — 2026-12-03. 영상 본편 밖 요소가 "스스로 나아지는" 길.
#   py -3.12 work/gen/yt/feedback.py sync            # 노출·클릭률 받기(ytreach) → 편마다 지금 걸린 제목·썸네일이 어느 후보(갈래)인지 맞춤 → optimize.collect·decide
#   py -3.12 work/gen/yt/feedback.py ctr <videoId>   # 한 편 노출 수·클릭률(받아 둔 날 전부 합)
#   py -3.12 work/gen/yt/feedback.py terms <videoId> # 그 편으로 들어온 유튜브 검색어(Analytics insightTrafficSourceDetail, YT_SEARCH)
# 점수 원천(새 숫자 기준 없음, 전부 이미 저장소에 있는 실측 길):
#   클릭률 = Reporting API channel_reach_basic_a1(work/ytreach.py가 받는 csv) video_thumbnail_impressions·_ctr, 공개 뒤 받은 날 전부를 노출 수로 가중 합.
#     Analytics API impressions·impressionsClickThroughRate는 2026-12-03 실측 400(이 계정에서 못 받음) → Reporting API만 쓴다.
#   지속률 = gen/retention.py가 쓰는 ytanalytics.q(averageViewPercentage) — 점수는 아니고 기록(extra)으로만 붙인다(제목이 약속을 지켰나 볼 때).
#   검색어 = YouTube Analytics dimensions 문서 insightTrafficSourceDetail: "YT_SEARCH … The search term that led viewers to the video".
# 갈래 맞추기: Studio 'A/B 테스트'(answer/16391400, API 없음)나 사람이 제목·썸네일을 바꾸면 배정한 갈래와 실제 걸린 것이 달라진다.
#   제목 = videos.list snippet.title을 후보 글자와 맞춤(같은 글자일 때만 그 갈래에 점수, 아무 후보와도 다르면 점수 안 붙임).
#   썸네일 = 걸린 그림(snippet.thumbnails)과 후보 png의 평균 해시(aHash, imagehash average_hash 꼴, BSD-2) 거리 — 가장 가까운 후보, 거리는 기록에 남김.
import csv, datetime, glob, json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
YT = os.path.dirname(os.path.abspath(__file__)); HERE = os.path.dirname(YT); WORK = os.path.dirname(HERE)
for p in (WORK, HERE):
    if p not in sys.path: sys.path.insert(0, p)
REACH = os.path.join(WORK, 'research', 'longform', 'loop', 'reach')
UPL = os.path.join(WORK, 'research', 'longform', 'loop', 'uploads.jsonl')
EPS = os.path.join(WORK, 'research', 'longform', 'ep')
OUT = os.path.join(YT, 'out')
STATE = os.path.join(YT, 'state'); os.makedirs(STATE, exist_ok=True)
TASKS = ('yt_title', 'yt_thumb')


# ───────── 실측 읽기 ─────────
def uploads(live_only=True):
    out = []
    for l in open(UPL, encoding='utf-8'):
        try: r = json.loads(l)
        except ValueError: continue
        if r.get('ep') and r.get('videoId') and not (live_only and r.get('replaced')): out.append(r)
    return out


def ctr_all():
    """{videoId: (노출 수, 클릭률 0~1)} — ytreach.day()와 같은 셈(노출 가중)을 받아 둔 csv 전부에."""
    agg = {}
    for f in sorted(glob.glob(os.path.join(REACH, '*.csv'))):
        for r in csv.DictReader(open(f, encoding='utf-8')):
            i = int(r.get('video_thumbnail_impressions') or 0)
            a = agg.setdefault(r['video_id'], [0, 0.0]); a[0] += i; a[1] += i * float(r.get('video_thumbnail_impressions_ctr') or 0)
    return {v: (i, c / i if i else 0.0) for v, (i, c) in agg.items()}


def fetch_reach():
    """새 보고서 받기(읽기 전용 토큰). 실패해도 받아 둔 csv로 계속."""
    try:
        import ytreach; return ytreach.fetch()
    except Exception as e:
        print('  reach 받기 실패(받아 둔 csv로 계속):', type(e).__name__, str(e)[:120]); return []


def search_terms(vid, n=10):
    import ytanalytics
    r = ytanalytics.q('views', dims='insightTrafficSourceDetail', filters=f'video=={vid};insightTrafficSourceType==YT_SEARCH', sort='-views', maxResults=n)
    return [(t, int(v)) for t, v in r.get('rows') or []]


def avg_view_pct(vid):
    import ytanalytics
    rows = ytanalytics.q('views,averageViewPercentage', filters='video==' + vid).get('rows') or [[0, 0]]
    return int(rows[0][0] or 0), float(rows[0][1] or 0)


# ───────── 갈래 맞추기 ─────────
def gen_of(ep):
    f = os.path.join(OUT, ep, 'meta_gen.json')
    return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else None


def _norm(t): return (t or '').replace('<', '＜').replace('>', '＞').strip()   # ytlong.up()과 같은 바꿈


def ahash(img, size=8):
    """imagehash.average_hash 꼴(github.com/JohannesBuchner/imagehash, BSD-2-Clause): 회색 8×8로 줄여 평균보다 밝은 칸 = 1."""
    from PIL import Image
    im = (img if hasattr(img, 'convert') else Image.open(img)).convert('L').resize((size, size), Image.LANCZOS)
    px = list(im.getdata()); m = sum(px) / len(px)
    return [p > m for p in px]


def hamming(a, b): return sum(x != y for x, y in zip(a, b))


def live_thumb_hash(snip):
    import io, urllib.request
    from PIL import Image
    th = snip.get('thumbnails') or {}
    for k in ('maxres', 'standard', 'high', 'medium', 'default'):
        if th.get(k, {}).get('url'):
            raw = urllib.request.urlopen(th[k]['url'], timeout=20).read()
            return ahash(Image.open(io.BytesIO(raw))), th[k]['url']
    return None, None


def reattribute(task, S, snippets):
    """S['assign'] 각 편의 arm을 지금 걸린 후보의 갈래로 맞춘다. 못 맞추면 x['live']=False(점수 안 붙임)."""
    for x in S['assign']:
        g = gen_of(x['unit']); sn = snippets.get(x.get('ext') or '')
        if not g or not sn: continue
        if task == 'yt_title':
            hit = next((v for v in g['title_variants'] if _norm(v['text']) == _norm(sn.get('title'))), None)
            x['live'] = bool(hit); x['live_text'] = sn.get('title')
            if hit and hit['arm'] != x['arm']: x['arm_assigned'] = x.get('arm_assigned') or x['arm']; x['arm'] = hit['arm']
        else:
            try: h, url = live_thumb_hash(sn)
            except Exception as e: print('  썸네일 못 받음', x['unit'], type(e).__name__); continue
            if not h: continue
            d = sorted((hamming(h, ahash(os.path.join(OUT, x['unit'], v['png']))), v) for v in g['thumb_variants'] if os.path.exists(os.path.join(OUT, x['unit'], v['png'])))
            if not d: continue
            x['live'] = True; x['live_hash_dist'] = d[0][0]; x['live_url'] = url
            if d[0][1]['arm'] != x['arm']: x['arm_assigned'] = x.get('arm_assigned') or x['arm']; x['arm'] = d[0][1]['arm']


def value(task, x, ctr):
    """optimize.collect가 부르는 점수 함수: (클릭률, extra) 또는 (None, {}). 걸린 것이 우리 후보가 아니면(x['live'] False) 점수 없음."""
    if x.get('live') is False or not x.get('ext'): return None, {}
    n, c = ctr.get(x['ext'], (0, 0.0))
    if not n: return None, {}
    return c, {'impressions': n, 'videoId': x['ext']}


def legacy():
    """사전분포·OPRO 예시용: 지금까지 올린 롱폼 [(ep, videoId, 제목, 썸네일 글, 클릭률, 노출)] — 노출 0인 편은 뺌."""
    ctr = ctr_all(); out = []
    for u in uploads():
        n, c = ctr.get(u['videoId'], (0, 0.0))
        if not n: continue
        mp = os.path.join(EPS, u['ep'], 'meta.json'); m = json.load(open(mp, encoding='utf-8')) if os.path.exists(mp) else {}
        th = ' / '.join(x for x in [m.get('thumb_text_top'), m.get('thumb_text')] if isinstance(x, str) and x)
        out.append(dict(ep=u['ep'], vid=u['videoId'], title=u.get('title') or m.get('title') or '', thumb=th,
                        desc2=' '.join((u.get('desc') or m.get('desc') or '').splitlines()[:2])[:300], ctr=c, n=n))
    return out


def exemplars(task):
    """optimize.EXEMPLARS 자리: OPRO few-shot 문제·결과(정답 없음 → 우리 결과와 실측, optimize 바꾼 곳 c)."""
    out = []
    for r in legacy():
        if task == 'yt_title':
            q = f'Write the YouTube title for our Korean longform video. What the video covers: {r["desc2"]}'
            o = f'Our title: "{r["title"]}". Measured: thumbnail-impression click-through rate {r["ctr"] * 100:.1f}% over {r["n"]} impressions.'
        else:
            if not r['thumb']: continue
            q = f'Write the thumbnail text (top line / big lines) for our Korean longform video titled "{r["title"]}".'
            o = f'Our thumbnail text: "{r["thumb"]}". Measured: thumbnail-impression click-through rate {r["ctr"] * 100:.1f}% over {r["n"]} impressions.'
        out.append({'ep': r['ep'], 'question': q, 'outcome': o, 'score': r['ctr'], 'views': r['n']})
    return out


def legacy_scores():
    """observations()용 [(클릭률, 노출)]."""
    return [(r['ctr'], r['n']) for r in legacy()]


# ───────── 한 바퀴 ─────────
def sync(fetch=True):
    import optimize
    if fetch: print('reach 새로 받음:', fetch_reach() or '없음')
    ups = {u['ep']: u['videoId'] for u in uploads()}
    import ytupload
    yt = ytupload.service()
    for task in TASKS:
        if not os.path.exists(optimize.path(task)): print(f'[{task}] 기록 없음'); continue
        S = optimize.load(task)
        for x in S['assign']:
            if not x.get('ext') and ups.get(x['unit']): x['ext'] = ups[x['unit']]
        ids = [x['ext'] for x in S['assign'] if x.get('ext')]
        sn = {}
        for k in range(0, len(ids), 50):
            for v in yt.videos().list(part='snippet', id=','.join(ids[k:k + 50])).execute().get('items', []): sn[v['id']] = v['snippet']
        reattribute(task, S, sn); optimize.save(task, S)
        print(f'[{task}] 모음', optimize.collect(task), '·', optimize.decide(task))
    # 검색어는 다음 편 태그 후보로(meta.tag_candidates가 읽음)
    terms = {}
    for ep, vid in ups.items():
        try: terms[ep] = search_terms(vid)
        except Exception as e: print('  검색어 못 받음', ep, type(e).__name__); break
    if terms:
        json.dump({'at': datetime.datetime.now().isoformat(timespec='minutes'), 'terms': terms},
                  open(os.path.join(STATE, 'search_terms.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('검색어 저장', sum(len(v) for v in terms.values()), '개')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] == 'sync': sync('--no-fetch' not in a)
    elif a[0] == 'ctr': print(ctr_all().get(a[1]))
    elif a[0] == 'terms': print(search_terms(a[1]))
    elif a[0] == 'legacy':
        for r in legacy(): print(f"{r['ep']:<9} {r['ctr'] * 100:5.1f}% {r['n']:>6} | {r['title'][:50]} | {r['thumb'][:40]}")
