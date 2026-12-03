# 주제 기계 되먹임 — 우리가 실제로 낸 편·글의 성과를 '그 주제가 어느 신호에서 왔나'별로 optimize.record에 넣고,
# 다음 날 신호별 비중을 Thompson이 정하게 사후분포를 낸다(2026-12-03).
#   py -3.12 work/gen/topicfind/tffeed.py        # 모으기만 하고 신호·범위별 사후분포를 보여 준다
#
# 갈래(optimize.py 상태 파일 gen/opro/<task>.json 꼴 그대로 — arms·assign·scores, record()로만 점수를 붙인다)
#   topic_yt   : 단위 = 롱폼 편(gen/out/*/opt.json unit) · 갈래 = 그 편 queue_item.query를 낸 신호 · 값 = learn/<편>.json views(retention.py, 공개 48시간 뒤)
#   topic_cafe : 단위 = 카페 item(out/cafe_topics.json item) · 값 = 카페 readCount(optimize._cafe_list — 사흘 지난 글만)
#   topic_blog : 단위 = 블로그 글 · 값 = 글별 조회수 — 공개로 읽을 곳이 없어(블로그는 글별 조회수를 내주지 않는다) 지금은 record()로 넣을 때만 쌓인다.
# 점수 꼴(새로 정하지 않음): optimize.observations 카페 갈래와 같다 — y = log(조회) ÷ 우리 같은 매체 글 log(조회) 중앙값,
#   사전분포 = 그 y들의 평균·분산, 관측 분산 = 같은 분산, 정규-정규 켤레(optimize._post, Russo 외 arXiv 1707.02038 7절).
import datetime, glob, json, math, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.dirname(HERE); WORK = os.path.dirname(GEN)
sys.path.insert(0, GEN)
import optimize
OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
LOG = os.path.join(OUT, 'picks.jsonl')     # 날마다 고른 것 — (매체, 검색어/주제, 범위, 신호)
KST = datetime.timezone(datetime.timedelta(hours=9))
SIGNALS = ['related', 'kei', 'trend', 'season', 'popular', 'outlier']
SCOPES = ['배당', '지수', '부동산']
TASKS = {'yt': 'topic_yt', 'cafe': 'topic_cafe', 'blog': 'topic_blog'}
ABOUT = {
    'topic_yt': '유튜브 검색어(topics.py QUERIES)를 낸 신호별 롱폼 조회 — gen/topicfind',
    'topic_cafe': '카페 주제(out/cafe_topics.json)를 낸 신호별 카페 조회(사흘 지난 글) — gen/topicfind',
    'topic_blog': '블로그 주제(out/blog_topics.json)를 낸 신호별 블로그 조회 — 글별 조회 출처 없음, record()로만',
}


def norm(t): return (t or '').replace(' ', '').upper()


def state(task):
    """optimize 상태 파일. 처음이면 optimize.load가 TASKS에 없는 이름이라 직접 만든다(꼴은 optimize.load 기본값 그대로)."""
    if not os.path.exists(optimize.path(task)):
        S = {'task': task, 'about': ABOUT[task], 'step': 0, 'current': None, 'arms': {}, 'candidates': [], 'assign': [], 'meta_prompts': []}
        for s in SIGNALS: S['arms'][s] = {'id': s, 'text': s, 'step': -1, 'origin': 'topicfind 신호', 'scores': []}
        optimize.save(task, S)
    S = optimize.load(task)
    for s in SIGNALS: S['arms'].setdefault(s, {'id': s, 'text': s, 'step': -1, 'origin': 'topicfind 신호', 'scores': []})
    return S


def log_picks(medium, rows):
    """같은 날 다시 만들면 그날 그 매체 줄은 갈아 끼운다(되먹임이 한 검색어를 두 번 세지 않게)."""
    days = {r.get('date') for r in rows}
    keep = [r for r in picks() if not (r.get('medium') == medium and r.get('date') in days)]
    tmp = LOG + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        for r in keep + [dict(r, medium=medium) for r in rows]: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    os.replace(tmp, LOG)


def picks(medium=None):
    if not os.path.exists(LOG): return []
    out = []
    for l in open(LOG, encoding='utf-8'):
        try: r = json.loads(l)
        except ValueError: continue
        if medium is None or r.get('medium') == medium: out.append(r)
    return out


def signal_of(medium, term, on_or_before=None):
    """그 검색어를 마지막으로 낸 신호(그 날짜까지). 손 목록 시절 검색어는 None."""
    hit = None
    for r in picks(medium):
        if norm(r.get('term')) == norm(term) and (not on_or_before or r.get('date', '') <= on_or_before): hit = r
    return hit


def _assign(S, unit, arm, **extra):
    x = next((x for x in S['assign'] if x['unit'] == unit), None)
    if not x:
        S['assign'].append(dict({'unit': unit, 'arm': arm, 'at': datetime.datetime.now(KST).isoformat(timespec='minutes')}, **extra))


def _learn_views():
    out = {}
    for f in glob.glob(os.path.join(GEN, 'learn', '*.json')):
        try: L = json.load(open(f, encoding='utf-8'))
        except ValueError: continue
        if isinstance(L.get('views'), (int, float)): out[os.path.basename(f)[:-5]] = L['views']
    return out


def collect_yt():
    S = state(TASKS['yt']); views = _learn_views(); got = []
    S['ref'] = list(views.values())          # 우리 롱폼 전부(점수 기준선)
    for d in glob.glob(os.path.join(GEN, 'out', '*')):
        try:
            it = json.load(open(os.path.join(d, 'plan.json'), encoding='utf-8')).get('queue_item') or {}
            unit = json.load(open(os.path.join(d, 'opt.json'), encoding='utf-8')).get('unit')
        except (OSError, ValueError): continue
        p = signal_of('yt', it.get('query'), it.get('found'))
        if not unit or not p: continue
        _assign(S, unit, p['signal'], scope=p.get('scope'), term=p.get('term'), ext=it.get('videoId'))
        if unit in views:
            optimize.record(TASKS['yt'], unit, views[unit], 'gen', S, views=views[unit]); got.append((unit, p['signal'], views[unit]))
    optimize.save(TASKS['yt'], S)
    return got


def collect_cafe():
    S = state(TASKS['cafe']); got = []
    mine = {r['item']: r for r in picks('cafe') if r.get('item')}
    try: ref = optimize._cafe_list()
    except Exception as e: print('  카페 조회 목록 실패:', str(e)[:80]); ref = {}
    if ref: S['ref'] = list(ref.values())
    try: cp = optimize.load('cafe_post')
    except Exception: cp = {'assign': []}
    ext = {x['unit']: x.get('ext') for x in cp.get('assign', [])}
    for item, p in mine.items():
        _assign(S, item, p['signal'], scope=p.get('scope'), term=p.get('term'), ext=ext.get(item))
        v = ref.get(str(ext.get(item))) if ext.get(item) else None
        if isinstance(v, (int, float)):
            optimize.record(TASKS['cafe'], item, v, 'gen', S); got.append((item, p['signal'], v))
    optimize.save(TASKS['cafe'], S)
    return got


def collect():
    out = {}
    for k, fn in (('yt', collect_yt), ('cafe', collect_cafe)):
        try: out[k] = fn()
        except Exception as e: out[k] = f'실패 {type(e).__name__}: {str(e)[:80]}'
    state(TASKS['blog'])
    return out


def _ys(S):
    """optimize.observations 카페 갈래 꼴: y = log(v) ÷ 기준 log 중앙값."""
    ref = [v for v in S.get('ref') or [] if v]
    if len(ref) < 2: return None
    xs = sorted(math.log(max(v, 1)) for v in ref); md = xs[len(xs) // 2]
    if md <= 0: return None
    ys = [x / md for x in xs]; sb = optimize._var(ys)
    return md, optimize.mean(ys), sb


def posteriors(medium):
    """({신호: (평균, 표준편차)}, {범위: (평균, 표준편차)}, 설명). 잰 것이 없으면 모두 같은 분포 → 뽑기는 무작위(optimize.posteriors와 같음)."""
    S = state(TASKS[medium]); z = _ys(S)
    flat = lambda keys: {k: (0.0, 1.0) for k in keys}
    if not z: return flat(SIGNALS), flat(SCOPES), '기준 조회가 2개 미만 — 모두 같은 분포(무작위 뽑기)'
    md, m0, sb = z
    scope_of = {x['unit']: x.get('scope') for x in S['assign']}
    by_sig = {s: [] for s in SIGNALS}; by_scope = {s: [] for s in SCOPES}
    for a, arm in S['arms'].items():
        for s in arm['scores']:
            if s.get('source') != 'gen': continue
            y = (math.log(max(s['value'], 1)) / md, sb)
            if a in by_sig: by_sig[a].append(y)
            if scope_of.get(s['unit']) in by_scope: by_scope[scope_of[s['unit']]].append(y)
    nl = 0
    if medium == 'yt':   # legacy 이식: 옛 롱폼 7일 조회를 범위 관측에 더한다(각자 자기 중앙값으로 나눈 y — legacy_prior.py 머리말)
        try:
            if HERE not in sys.path: sys.path.insert(0, HERE)
            import legacy_prior
            for sc, obs in legacy_prior.scope_obs().items():
                if sc in by_scope: by_scope[sc] += obs; nl += len(obs)
        except Exception: pass
    post = lambda obs: {k: optimize._post(m0, sb, v) for k, v in obs.items()}
    n = sum(len(v) for v in by_sig.values())
    return post(by_sig), post(by_scope), f'{medium}: 잰 편 {n}개(옛 편 범위 관측 {nl}개), 기준 {len(S.get("ref") or [])}개 log 중앙값 {md:.2f}, 사전 평균 {m0:.3f} 분산 {sb:.4f}'


def good_terms(medium):
    """잰 편 중 y가 사전 평균보다 높았던 편의 검색어 — 다음 날 연관어 확장의 힌트로 되돌린다(눈덩이 확장)."""
    S = state(TASKS[medium]); z = _ys(S)
    if not z: return []
    md, m0, _ = z
    term = {x['unit']: x.get('term') for x in S['assign']}
    out = []
    for arm in S['arms'].values():
        for s in arm['scores']:
            if s.get('source') == 'gen' and math.log(max(s['value'], 1)) / md > m0 and term.get(s['unit']): out.append(term[s['unit']])
    return list(dict.fromkeys(out))


if __name__ == '__main__':
    print(collect())
    for m in ('yt', 'cafe', 'blog'):
        ps, pc, why = posteriors(m); print(why)
        print('  신호', {k: tuple(round(x, 3) for x in v) for k, v in ps.items()})
        print('  범위', {k: tuple(round(x, 3) for x in v) for k, v in pc.items()})
