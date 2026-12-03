# 조회수 높은 영상 학습 루프 ① — 우리 주제(배당·지수·부동산) 경쟁 채널에서 '채널 평소보다 잘된 영상'과 '못된 영상'의
# 첫 구간 말·화면 구조를 같은 자(features.py)로 재고, 위·아래 차이가 통계로 유의한 특징만 rules.json candidates에 넣는다(2026-12-03).
#   py -3.12 work/gen/craft/outlier.py collect [--max 40]   # 채널 목록 → 영상 고르기 → 첫 구간 받아쓰기(캐시, 이어 하기)
#   py -3.12 work/gen/craft/outlier.py stats                # 통계 → stats/outlier_<형식>_<날짜>.json + rules.json candidates
#   py -3.12 work/gen/craft/outlier.py show                 # 캐시에 모인 수만
# 방법(출처는 SOURCES.md 번호):
#   채널 목록   = work/gen/queue.json channelId(topics.py가 우리 검색어 9개로 고른 경쟁 채널 — 범위는 topics.QUERIES 그대로)
#   아웃라이어  = 조회 ÷ 같은 채널 최근 영상 조회 중앙값(자기 영상 뺌). C16: vidIQ·1of10 '채널 평균 대비 배수', 1of10 '최근 10~20편',
#                Vamos '채널 중앙값·10편 이상'. → 최근 RECENT=20편, 10편 미만 채널은 뺌, 중앙값.
#   형식        = 롱폼 4분 이상(topics.MIN_SEC=240) · 쇼츠 3분 이하(A3: 2024-10-15 뒤 세로 3분까지 쇼츠)
#   나이        = 공개 7일 지난 것만(optimize.py 쇼츠 d7·Beyond Views 7일 — survey-improve 0절 3번)
#   표본        = 채널마다 배수 위 K편·아래 K편(극단 집단 설계 — 차이를 보기 쉬운 대신 효과 크기가 부풀 수 있다, SOURCES C17)
#   받아쓰기    = 유튜브 자막 받기는 이 PC에서 IpBlocked·429(12/3 시험) → Gemini API YouTube URL 입력(구글 공식 기능, ytbreak.py와 같은 길)으로
#                처음 WINDOW초만(video_metadata 구간, 1fps·저해상도) 말+화면 전환 시각을 받는다. 남의 영상 파일은 내려받지 않는다.
#   비교        = 특징마다 '위−아래 평균 차'를 채널 안에서만 꼬리표를 섞는 층화 순열 검정(C14b) → 두 꼬리 p → Benjamini-Hochberg q(C14)
#                + Cliff's δ(C15). 후보 조건 = q < 0.05 그리고 |δ| ≥ 0.147(Romano 2006 'small' 하한). 두 숫자 모두 출처 숫자다.
# 저장: 받아쓰기·제목은 cache/(gitignore) 에만. 커밋하는 stats/*.json에는 특징 이름·표본 수·중앙값·δ·p·q만 넣는다(영상 ID·제목·문장 없음).
import datetime, json, os, random, statistics, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
CRAFT = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.dirname(CRAFT); WORK = os.path.dirname(GEN)
sys.path.insert(0, CRAFT); sys.path.insert(0, GEN); sys.path.insert(0, WORK)
import features as F

CACHE = os.path.join(CRAFT, 'cache'); TX = os.path.join(CACHE, 'tx'); CH = os.path.join(CACHE, 'channels')
STATS = os.path.join(CRAFT, 'stats'); RULES = os.path.join(GEN, 'rules.json')
for d in (TX, CH, STATS): os.makedirs(d, exist_ok=True)
KST = datetime.timezone(datetime.timedelta(hours=9))
RECENT, MIN_N = 20, 10          # C16 1of10 '최근 10~20편', Vamos '10편 이상'
LONG_MIN_SEC, SHORT_MAX_SEC = 240, 180   # topics.MIN_SEC · A3 쇼츠 3분
MIN_AGE_DAYS = 7
K = 3                           # 채널마다 위·아래 몇 편(비용 값 — 기준 아님)
WINDOW = 90                     # 받아쓸 첫 구간(초). A1 '인트로 = 첫 30초'를 다 담고 분당 비율을 잴 만큼(비용 값 — 기준 아님)
Q_MAX, DELTA_MIN = 0.05, 0.147  # C14 관례 FDR 0.05 · C15 Romano 2006 small 하한
PERM = 10000
CHANNEL_REFRESH_DAYS = 7


def now(): return datetime.datetime.now(KST)


def _j(p, d=None):
    try: return json.load(open(p, encoding='utf-8'))
    except (OSError, ValueError): return d


def _w(p, obj):
    tmp = p + '.tmp'; json.dump(obj, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(tmp, p)


# ───────── 1. 채널·영상 ─────────
def channel_ids():
    q = _j(os.path.join(GEN, 'queue.json'), {'items': []})
    seen = []
    for it in q['items']:
        if it.get('channelId') and it['channelId'] not in seen: seen.append(it['channelId'])
    return seen


def channel_videos(yt, cid):
    """채널 최근 업로드 50편의 조회·길이·공개일·설명란(캐시 7일). Data API: channels 1 + playlistItems 1 + videos 1 단위."""
    p = os.path.join(CH, cid + '.json'); c = _j(p)
    if c and (now() - datetime.datetime.fromisoformat(c['at'])).days < CHANNEL_REFRESH_DAYS: return c['videos']
    from topics import iso_sec
    ch = yt.channels().list(part='contentDetails', id=cid).execute().get('items', [])
    if not ch: return []
    pl = ch[0]['contentDetails']['relatedPlaylists']['uploads']
    ids = [i['contentDetails']['videoId'] for i in yt.playlistItems().list(part='contentDetails', playlistId=pl, maxResults=50).execute().get('items', [])]
    vids = []
    for i in range(0, len(ids), 50):
        for v in yt.videos().list(part='snippet,statistics,contentDetails', id=','.join(ids[i:i + 50])).execute().get('items', []):
            vids.append({'id': v['id'], 'title': v['snippet']['title'], 'pub': v['snippet']['publishedAt'], 'dur': iso_sec(v['contentDetails'].get('duration')),
                         'views': int(v.get('statistics', {}).get('viewCount', 0) or 0), 'description': v['snippet'].get('description', '')})
    _w(p, {'at': now().isoformat(timespec='minutes'), 'videos': vids})
    return vids


def label(vids, fmt):
    """형식·나이로 거른 최근 RECENT편에서 배수(조회 ÷ 나머지 중앙값). 10편 미만이면 []."""
    cut = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=MIN_AGE_DAYS)
    ok = [v for v in vids if datetime.datetime.fromisoformat(v['pub'].replace('Z', '+00:00')) <= cut
          and ((fmt == 'long' and v['dur'] >= LONG_MIN_SEC) or (fmt == 'shorts' and 0 < v['dur'] <= SHORT_MAX_SEC))]
    ok = sorted(ok, key=lambda v: v['pub'], reverse=True)[:RECENT]
    if len(ok) < MIN_N: return []
    out = []
    for v in ok:
        med = statistics.median([o['views'] for o in ok if o['id'] != v['id']])
        if med > 0: out.append(dict(v, x=round(v['views'] / med, 3)))
    return sorted(out, key=lambda v: -v['x'])


def picks(yt, fmts=('long', 'shorts')):
    """[(형식, 채널, 'top'|'bottom', 영상)] — 채널마다 배수 위 K·아래 K(겹치면 뺌)."""
    out = []
    for cid in channel_ids():
        try: vids = channel_videos(yt, cid)
        except Exception as e: print(f'  채널 {cid[:8]} 못 읽음: {str(e)[:100]}'); continue
        for fmt in fmts:
            L = label(vids, fmt)
            if len(L) < 2 * K: continue
            out += [(fmt, cid, 'top', v) for v in L[:K]] + [(fmt, cid, 'bottom', v) for v in L[-K:]]
    return out


# ───────── 2. 받아쓰기(Gemini, 첫 WINDOW초) ─────────
# 12/3 실측: '이 영상 구간에서'만 쓰면 lite 모델이 인트로를 건너뛰고 52초부터 적었다(2wQLUV69QwI) → 0:00부터·인트로 포함을 못 박는다
ASK = ('이 영상의 0:00부터 시작하는 구간입니다. ① 0:00 첫 소리부터 빠짐없이(인트로·예고·인사 포함) 말한 내용을 요약하지 말고 그대로 받아 적고 '
       '② 화면이 다른 장면으로 바뀐 시각(컷·전환)을 모두 적으세요. 시각은 영상 시작 기준 분:초. '
       '아래 JSON 하나만 답하세요. 숫자는 들린 대로 아라비아 숫자로. 안 들리면 "(불명확)".\n'
       '{"lines":[{"t":"분:초","text":"문장"}],"cuts":["분:초"]}')


def transcribe(vid, fmt):
    p = os.path.join(TX, vid + '.json'); c = _j(p)
    if c: return c
    import gemini, second_opinion as so
    win = WINDOW
    parts = [{'file_data': {'file_uri': f'https://www.youtube.com/watch?v={vid}'},
              'video_metadata': {'start_offset': '0s', 'end_offset': f'{win}s', 'fps': 1}}, {'text': ASK}]
    m, r = gemini.call(parts, so.MODELS, {'maxOutputTokens': 8000, 'responseMimeType': 'application/json', 'mediaResolution': 'MEDIA_RESOLUTION_LOW'},
                       tag=f'craft {vid}', timeout=300)
    t, fin = gemini.text_of(r)
    try: j = json.loads(t[t.index('{'):t.rindex('}') + 1])
    except ValueError: raise RuntimeError(f'JSON 아님({fin}): {t[:120]!r}')
    lines = [[F.mmss(x.get('t')), x.get('text', '')] for x in j.get('lines', []) if F.mmss(x.get('t')) is not None]
    cuts = [F.mmss(x) for x in j.get('cuts', []) if F.mmss(x) is not None]
    out = {'vid': vid, 'fmt': fmt, 'window': win, 'model': m, 'at': now().isoformat(timespec='minutes'), 'lines': lines, 'cuts': cuts,
           'tokens': (r.get('usageMetadata') or {}).get('totalTokenCount')}
    _w(p, out); return out


def collect(max_new=40, fmts=('long', 'shorts')):
    import ytupload, gemini
    yt = ytupload.service()
    P = picks(yt, fmts)
    _w(os.path.join(CACHE, 'picks.json'), {'at': now().isoformat(timespec='minutes'),
                                           'rows': [{'fmt': f, 'ch': c, 'g': g, 'id': v['id'], 'x': v['x'], 'views': v['views'], 'dur': v['dur'],
                                                     'title': v['title'], 'description': v['description']} for f, c, g, v in P]})
    todo = [(f, c, g, v) for f, c, g, v in P if not os.path.exists(os.path.join(TX, v['id'] + '.json'))]
    # 채널·형식마다 위1·아래1·위2·아래2… 차례, 그 묶음들을 돌아가며(한도로 끊겨도 위·아래 짝이 남게)
    rr = {}
    for key in dict.fromkeys((r[1], r[0]) for r in todo):
        t = [r for r in todo if (r[1], r[0]) == key and r[2] == 'top']; b = [r for r in todo if (r[1], r[0]) == key and r[2] == 'bottom']
        rr[key] = [x for pair in zip(t, b) for x in pair] + t[len(b):] + b[len(t):]
    order = []
    while any(rr.values()):
        for k in list(rr):
            if rr[k]: order.append(rr[k].pop(0))
    done = fail = 0
    for f, c, g, v in order[:max_new]:
        try:
            transcribe(v['id'], f); done += 1
            print(f'  받음 {f:6} {g:6} x{v["x"]:<6} ({done}/{min(max_new, len(order))})', flush=True)
        except gemini.Exhausted as e: print('  Gemini 하루 한도 — 다음 실행에서 이어 감:', str(e)[:160]); break
        except Exception as e: fail += 1; print(f'  실패 {v["id"]}: {str(e)[:140]}')
        time.sleep(4)   # 무료 등급 분당 요청 한도 — 연달아 보내지 않는다
    print(f'고른 영상 {len(P)} · 이번에 받음 {done} · 실패 {fail} · 남음 {max(0, len(order) - done - fail)}')
    return done


# ───────── 3. 통계 ─────────
def cliffs_delta(a, b):
    """C15: δ = (#(a>b) − #(a<b)) / (|a||b|)"""
    if not a or not b: return None
    gt = sum(1 for x in a for y in b if x > y); lt = sum(1 for x in a for y in b if x < y)
    return (gt - lt) / (len(a) * len(b))


def strat_perm(rows, B=PERM, seed=0):
    """C14b 층화 순열 검정: rows=[(채널, 꼬리표 1/0, 값)]. 통계 = 위 평균 − 아래 평균. 채널 안에서만 꼬리표를 섞는다. 두 꼬리 p=(≥ 수+1)/(B+1)."""
    def stat(lbl):
        t = [v for (_, _, v), l in zip(rows, lbl) if l]; b = [v for (_, _, v), l in zip(rows, lbl) if not l]
        return statistics.mean(t) - statistics.mean(b)
    obs = stat([l for _, l, _ in rows])
    idx = {}
    for i, (c, _, _) in enumerate(rows): idx.setdefault(c, []).append(i)
    rnd = random.Random(seed); lbl = [l for _, l, _ in rows]; hit = 0
    for _ in range(B):
        new = lbl[:]
        for c, ii in idx.items():
            ls = [lbl[i] for i in ii]; rnd.shuffle(ls)
            for i, l in zip(ii, ls): new[i] = l
        if abs(stat(new)) >= abs(obs) - 1e-12: hit += 1
    return obs, (hit + 1) / (B + 1)


def bh(ps):
    """C14 Benjamini-Hochberg 보정 q값(단조화 포함)."""
    m = len(ps); order = sorted(range(m), key=lambda i: ps[i]); q = [0.0] * m; prev = 1.0
    for rank in range(m, 0, -1):
        i = order[rank - 1]; prev = min(prev, ps[i] * m / rank); q[i] = prev
    return q


def dataset(fmt):
    pk = _j(os.path.join(CACHE, 'picks.json'), {'rows': []})['rows']
    rows = []
    for r in pk:
        if r['fmt'] != fmt: continue
        tx = _j(os.path.join(TX, r['id'] + '.json'))
        if not tx or not tx.get('lines'): continue
        win = tx['window'] if fmt == 'long' else min(tx['window'], r['dur'])
        f = F.compute([(t, s) for t, s in tx['lines']], win, r['title'], {'dur': r['dur'], 'description': r['description']}, tx.get('cuts'))
        rows.append({'ch': r['ch'], 'g': 1 if r['g'] == 'top' else 0, 'x': r['x'], 'f': f})
    return rows


def stats(fmt):
    rows = dataset(fmt)
    res = []
    for name in F.FEATURES:
        R = [(r['ch'], r['g'], r['f'][name]) for r in rows if name in r['f']]
        chans = {c for c, _, _ in R}
        both = {c for c in chans if {g for cc, g, _ in R if cc == c} == {0, 1}}   # 위·아래가 다 있는 채널만(층화 비교가 되게)
        R = [x for x in R if x[0] in both]
        top = [v for _, g, v in R if g]; bot = [v for _, g, v in R if not g]
        if len(top) < 3 or len(bot) < 3 or len(set(top + bot)) < 2: continue
        diff, p = strat_perm(R)
        res.append({'feature': name, 'what': F.FEATURES[name][0], 'why': F.FEATURES[name][1], 'n_top': len(top), 'n_bottom': len(bot), 'n_channels': len(both),
                    'median_top': round(statistics.median(top), 3), 'median_bottom': round(statistics.median(bot), 3),
                    'mean_top': round(statistics.mean(top), 3), 'mean_bottom': round(statistics.mean(bot), 3), 'mean_diff': round(diff, 3),
                    'cliffs_delta': round(cliffs_delta(top, bot), 3), 'p': round(p, 4),
                    'channels_top_higher': sum(1 for c in both if statistics.mean([v for cc, g, v in R if cc == c and g]) > statistics.mean([v for cc, g, v in R if cc == c and not g]))})
    for r, q in zip(res, bh([r['p'] for r in res])):
        r['q'] = round(q, 4); r['significant'] = q < Q_MAX and abs(r['cliffs_delta']) >= DELTA_MIN
    out = {'format': fmt, 'date': now().date().isoformat(), 'n_videos': len(rows), 'n_channels': len({r['ch'] for r in rows}),
           'window_sec': WINDOW, 'method': 'outlier.py 머리 주석 — 채널 중앙값 대비 배수 위·아래 K편, 층화 순열(10,000) 두 꼬리 p, BH q, Cliff δ; 후보 = q<0.05 & |δ|≥0.147',
           'features': sorted(res, key=lambda r: r['p'])}
    _w(os.path.join(STATS, f'outlier_{fmt}_{out["date"]}.json'), out)
    return out


# ───────── 4. rules.json candidates ─────────
BINARY = {'first_question', 'greet_15s', 'title_question'}


def rule_text(r, fmt):
    up = r['mean_diff'] > 0; v = r['median_top']; f = r['feature']
    where = '롱폼' if fmt == 'long' else '쇼츠'
    if f == 'first_question': return f'{where} 첫 문장을 ' + ('시청자에게 묻는 물음으로 시작한다' if up else '물음이 아닌 문장으로 시작한다')
    if f == 'greet_15s': return f'{where} 첫 15초 안에 ' + ('인사를 한다' if up else '인사(안녕하세요)를 하지 않는다')
    if f == 't_first_number': return f'{where} 첫 숫자를 ' + (f'{v:.0f}초 뒤에 꺼낸다' if up else f'{v:.0f}초 안에 말한다')
    if f == 'title_question': return f'{where} 제목을 ' + ('물음으로 끝낸다' if up else '물음이 아닌 꼴로 끝낸다')
    if f == 'topic_5s': return f'{where} 첫 5초 안에 제목의 낱말을 ' + ('말한다' if up else '꺼내지 않는다') + f'(잘된 영상 중앙 {v:.0%})'
    return f"{where} {r['what']}: 잘된 영상 쪽({'더 많이/길게' if up else '더 적게/짧게'}, 중앙 {v})으로 쓴다"


def update_rules(results):
    """유의한 특징 → candidates(있으면 근거만 갈아 끼움). 다시 재서 유의하지 않게 된 CRAFT 후보는 시험 중(arm)이 아니면 뺀다."""
    R = _j(RULES); R.setdefault('candidates', [])
    before = json.dumps(R, sort_keys=True, ensure_ascii=False)
    keep_ids = set(); added = []
    for out in results:
        fmt = out['format']
        for r in out['features']:
            cid = f"CRAFT-{'L' if fmt == 'long' else 'S'}-{r['feature']}"
            if not r['significant']: continue
            keep_ids.add(cid); up = r['mean_diff'] > 0
            chk = {'feature': r['feature'], 'op': '>=' if up else '<=',
                   'value': (1.0 if up else 0.0) if r['feature'] in BINARY else r['median_top'], 'window_sec': out['window_sec'], 'format': fmt}
            ev = (f"경쟁 {out['n_channels']}채널 {fmt} 채널 평소 대비 위 {r['n_top']}편 vs 아래 {r['n_bottom']}편: {r['what']} 중앙 {r['median_top']} vs {r['median_bottom']}, "
                  f"평균 차 {r['mean_diff']}, Cliff δ {r['cliffs_delta']}, 층화 순열 p {r['p']}, BH q {r['q']}, 위가 높은 채널 {r['channels_top_higher']}/{r['n_channels']} ({out['date']})")
            rule = {'id': cid, 'tag': r['feature'], 'kind': 'candidate', 'source': 'gen/craft/outlier.py', 'format': fmt, 'text': rule_text(r, fmt),
                    'evidence': [ev], 'why': r['why'], 'check': chk, 'stats': f"work/gen/craft/stats/outlier_{fmt}_{out['date']}.json", 'date': out['date']}
            old = next((c for c in R['candidates'] if c.get('id') == cid), None)
            if old: old.update({k: v for k, v in rule.items() if k not in ('arm',)}); old.pop('stale', None)
            else: R['candidates'].append(rule); added.append(cid)
    for c in list(R['candidates']):
        if c.get('source') == 'gen/craft/outlier.py' and c['id'] not in keep_ids:
            if c.get('arm'): c['stale'] = f'{now().date()} 다시 잰 통계에서 유의하지 않음 — 시험 중이라 남김'
            else: R['candidates'].remove(c)
    if json.dumps(R, sort_keys=True, ensure_ascii=False) != before:   # 바뀐 게 없으면 안 쓴다(retention.py 등 남의 변경과 섞이지 않게)
        R['updated'] = now().isoformat(timespec='minutes'); _w(RULES, R)
    return added, sorted(keep_ids)


def show():
    pk = _j(os.path.join(CACHE, 'picks.json'), {'rows': []})['rows']
    for fmt in ('long', 'shorts'):
        rs = [r for r in pk if r['fmt'] == fmt]
        got = [r for r in rs if os.path.exists(os.path.join(TX, r['id'] + '.json'))]
        print(f'{fmt}: 고른 {len(rs)}편({len({r["ch"] for r in rs})}채널) · 받아쓴 {len(got)}편 (위 {sum(r["g"] == "top" for r in got)} / 아래 {sum(r["g"] == "bottom" for r in got)})')


def report(out):
    print(f"[{out['format']}] 영상 {out['n_videos']} · 채널 {out['n_channels']}")
    for r in out['features']:
        print(f"  {'★' if r['significant'] else ' '} {r['feature']:18} 위 {r['median_top']:>7} 아래 {r['median_bottom']:>7}  δ {r['cliffs_delta']:+.3f}  p {r['p']:.4f}  q {r['q']:.4f}  (n {r['n_top']}/{r['n_bottom']}, 채널 {r['channels_top_higher']}/{r['n_channels']})")


if __name__ == '__main__':
    a = sys.argv[1:]; cmd = a[0] if a else 'show'
    if cmd == 'collect': collect(int(a[a.index('--max') + 1]) if '--max' in a else 40)
    elif cmd == 'stats':
        outs = [stats(f) for f in ('long', 'shorts')]
        for o in outs: report(o)
        print('rules.json candidates', update_rules(outs))
    else: show()
