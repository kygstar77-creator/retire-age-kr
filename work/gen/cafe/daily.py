# 카페·블로그 하루치 — gen/daily.py '만들기·카페 블로그' 단계가 부르는 입구.
#   py -3.12 work/gen/cafe/daily.py              # 시험(dry): 주제 → 카페판(run.py)·블로그판(blog.py) 생성 → 관문까지. 발행 안 함, research/에 안 옮김
#   py -3.12 work/gen/cafe/daily.py --live       # 관문 다 통과한 묶음만 research/<item>/로 옮겨 naverpost.py(관문 그대로, 강제 인자 없음)로 발행
#   [--max N] 카페 주제 N개까지(시험용) · [--budget 초] 전체 시간(기본 5400 = gen/daily.py 이 단계 제한)
# 주제: work/gen/topicfind/out/cafe_topics.json items[](argv를 run.py에 그대로, item 이름 그대로) — 오늘 날짜 파일일 때.
#        블로그: blog_topics.json items[] rank 순서 첫 칸(블로그 하루 1편 = naverpost DAY_CAP['blog']).
#        오늘 파일이 없으면: 칸 장부(work/research/slots.json)의 다가오는 TBD 카페 칸 시각에, 마지막 cafe_topics.json 주제 중 아직 안 만든 것.
# 사실표 멈춤: run.py·blog.py가 공식 원문 문서가 비면 SystemExit — 그 주제는 '사실표 비어 멈춤'으로 적고 다음 주제.
# 되먹임: 시작할 때 feedback.cycle(카페·블로그 실측 → optimize record·decide·step). dry에서는 상태 파일을 안 건드린다.
#        live 발행 뒤 published.txt의 글 번호로 optimize.link('cafe_post'|'blog_post', item, 글번호).
# 시간: 남은 시간이 지금까지 잰 한 편 최대 소요보다 짧으면 새 주제를 시작하지 않는다(기록 out/daily/<날짜>.json — 처음엔 잰 값이 없어 시작한다).
# 종료 코드: 0 = 한 편 이상 관문 통과(live면 발행 시도까지) / 1 = 주제 없음·전부 실패.
import datetime, glob, json, os, re, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.dirname(HERE); WORK = os.path.dirname(GEN); REPO = os.path.dirname(WORK)
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
KST = datetime.timezone(datetime.timedelta(hours=9))
PY = [sys.executable, '-u']
LIVE = '--live' in sys.argv
TF = os.path.join(GEN, 'topicfind', 'out')
OUT = os.path.join(HERE, 'out')
LOGD = os.path.join(OUT, 'daily')


def arg(name, d):
    return type(d)(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else d


def now(): return datetime.datetime.now(KST)


def load(f, d=None):
    try: return json.load(open(f, encoding='utf-8'))
    except Exception: return d


def us_ticker(term):
    """주제에 미국 기호(SCHD 등 영문 대문자 2~5자)가 있으면 run.py --us — storm.official_for가 그 공식 배당 원문을 받는다."""
    m = [w for w in re.findall(r'\b[A-Z]{2,5}\b', term) if w not in NOT_TICKER]
    return m[0] if m else None


NOT_TICKER = {'ETF', 'ETN', 'IRP', 'ISA', 'REIT', 'REITS', 'FIRE', 'KOSPI', 'KOSDAQ', 'DART', 'AI'}   # 상품·제도 이름(기호 아님) — 12/3 '배당금 ETF 파이어족'이 --us ETF로 잡혔다


def topics():
    """(카페 주제 목록, 블로그 주제, 출처 설명)."""
    day = now().strftime('%Y-%m-%d')
    ct, bt = load(os.path.join(TF, 'cafe_topics.json'), {}), load(os.path.join(TF, 'blog_topics.json'), {})
    blog = next(iter(sorted(bt.get('items') or [], key=lambda x: x.get('rank') or 1e9)), None)
    if ct.get('date') == day and ct.get('items'):
        return [x for x in ct['items'] if x.get('argv')], blog, f'topicfind cafe_topics.json {day}'
    # 오늘 주제 파일 없음 → TBD 칸 시각 + 지난 주제 중 안 만든 것
    sl = (load(os.path.join(WORK, 'research', 'slots.json'), {}) or {}).get('slots', [])
    tbd = sorted(x['at'] for x in sl if x.get('kind') == 'cafe' and x.get('item') == 'TBD' and x.get('at', '') >= now().strftime('%Y-%m-%d %H:%M'))
    left = [x for x in (ct.get('items') or []) if x.get('argv') and not os.path.exists(os.path.join(OUT, x['item'], 'raw', 'run_log.json'))]
    out = []
    for at, x in zip(tbd, left):
        a = list(x['argv']); i = a.index('--slot') if '--slot' in a else None
        if i is not None: a[i + 1] = at[:13]
        else: a += ['--slot', at[:13]]
        out.append(dict(x, argv=a, slot_hint=at[:13]))
    return out, (blog if bt.get('date') == day else None), f'오늘 주제 파일 없음 → slots.json TBD {len(tbd)}칸 · 지난 주제({ct.get("date")}) 안 만든 것 {len(left)}개'


def gates_of(item, medium):
    """run.py·blog.py가 남긴 관문 기록 → (모두 통과?, 걸린 관문 이름들)."""
    j = load(os.path.join(OUT, item, 'raw', 'run_log.json' if medium == 'cafe' else 'blog_run_log.json'))
    if not j: return False, ['관문 기록 없음']
    bad = [n for n, b in j['gates'] if b]
    return not bad, bad


def run_one(cmd, timeout):
    t = time.time()
    try:
        p = subprocess.run(PY + cmd, cwd=REPO, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=max(60, timeout))
        tail = (p.stdout + p.stderr).strip().splitlines()[-6:]
        return p.returncode, tail, round(time.time() - t)
    except subprocess.TimeoutExpired:
        return 'timeout', [], round(time.time() - t)


def publish(item, medium):
    """live만: out/<item>(raw 빼고) → research/<item>/ 로 옮기고 naverpost.py 그대로. 강제 인자(--same-ok·--cover-ok·--noimg-ok·--skip-read) 없음."""
    src = os.path.join(OUT, item); dst = os.path.join(WORK, 'research', item if medium == 'cafe' else item + '_blog')
    os.makedirs(dst, exist_ok=True)
    pk_src = os.path.join(src, 'pkg' if medium == 'cafe' else 'pkg_blog')
    shutil.copytree(pk_src, os.path.join(dst, 'pkg'), dirs_exist_ok=True)
    for f in ('understand.md', 'facts.txt', 'research.md'):
        if os.path.exists(os.path.join(src, f)): shutil.copy2(os.path.join(src, f), os.path.join(dst, f))
    rc, tail, sec = run_one([os.path.join(WORK, 'naverpost.py'), medium, os.path.join(dst, 'pkg')], 1800)
    pub = os.path.join(dst, 'pkg', 'published.txt'); aid = None
    if os.path.exists(pub):
        m = re.search(r'cafe\.naver\.com/firemap/(\d+)' if medium == 'cafe' else r'blog\.naver\.com/\w+/(\d+)', open(pub, encoding='utf-8').read())
        if m:
            aid = m.group(1)
            import feedback as FB
            FB.O.link('cafe_post' if medium == 'cafe' else 'blog_post', item, aid)   # 성과 되먹임 잇기 — item 이름 그대로
    return {'naverpost': rc, 'tail': tail, 'article': aid, 'research': dst}


def main():
    t0 = time.time(); budget = arg('--budget', 5400); mx = arg('--max', 0)
    os.makedirs(LOGD, exist_ok=True); day = now().strftime('%Y-%m-%d')
    logf = os.path.join(LOGD, day + '.json'); log = load(logf, {}) or {}
    log.setdefault('runs', []); run = {'start': now().isoformat(timespec='minutes'), 'live': LIVE, 'done': []}; log['runs'].append(run)
    save = lambda: json.dump(log, open(logf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # 1) 되먹임(실측 → optimize)
    try:
        import feedback as FB
        for t in ('cafe_post', 'blog_post'):
            r = FB.cycle(t, dry=not LIVE); run.setdefault('feedback', {})[t] = json.loads(json.dumps(r, default=str))
            print('되먹임', t, json.dumps(r, ensure_ascii=False, default=str)[:300])
    except Exception as e:
        run['feedback_error'] = repr(e)[:300]; print('되먹임 실패(생성은 계속):', repr(e)[:200])
    # 2) 주제
    cafe, blog, why = topics(); run['topics'] = why
    if mx: cafe = cafe[:mx]
    print('주제', why, '· 카페', [x['term'] for x in cafe], '· 블로그', blog and blog['term'])
    if not cafe and not blog:
        run['result'] = '주제 없음'; save(); print('주제 없음 — 멈춤'); sys.exit(1)
    # 시간 재기: 지난 기록의 한 편 최대 소요
    past = [d['sec'] for r in log['runs'][:-1] for d in r['done'] if isinstance(d.get('sec'), int)]
    for f in glob.glob(os.path.join(LOGD, '*.json')):
        if f != logf: past += [d['sec'] for r in (load(f, {}) or {}).get('runs', []) for d in r['done'] if isinstance(d.get('sec'), int)]
    longest = max(past) if past else 0
    jobs = [('cafe', x) for x in cafe]
    if blog: jobs.insert(1 if jobs else 0, ('blog', blog))   # 블로그는 첫 카페 다음(하루 1편이라 시간 끝에 밀려 빠지지 않게)
    ok_n = 0
    for medium, x in jobs:
        left = budget - (time.time() - t0)
        if left < longest:
            run['done'].append({'medium': medium, 'term': x['term'], 'skip': f'남은 {round(left)}초 < 잰 한 편 최대 {longest}초'}); continue
        if medium == 'cafe':
            item = x['item']; cmd = [os.path.join(HERE, 'run.py')] + list(x['argv'])
            tk = us_ticker(x['term'])
            if tk and '--us' not in cmd: cmd += ['--us', tk]
        else:
            item = 'tfb' + day.replace('-', '')[4:] + '-' + str(x.get('rank', 1))
            cmd = [os.path.join(HERE, 'blog.py'), '--topic', x['term'], '--item', item, '--query', x['term']]
            tk = us_ticker(x['term'])
            if tk: cmd += ['--us', tk]
            same = next((c['item'] for c in cafe if c['term'] == x['term']), None)   # 같은 주제 카페판이 있으면 그것과 겹침 검사
            if same: cmd += ['--cafe-pkg', os.path.join(OUT, same, 'pkg')]
        print(f'[{medium}] {x["term"]} ({item}) 시작 · 남은 {round(left)}초', flush=True)
        rc, tail, sec = run_one(cmd, left)
        rec = {'medium': medium, 'term': x['term'], 'item': item, 'rc': rc, 'sec': sec, 'tail': tail}
        if rc == 0:
            ok, bad = gates_of(item, medium); rec.update({'pass': ok, 'blocked': bad})
            if ok:
                ok_n += 1
                if LIVE:
                    if medium == 'blog' and os.path.exists(os.path.join(WORK, 'research', 'STOP_blog')): rec['publish'] = 'STOP_blog 있음 — 블로그 발행 안 함'
                    else: rec['publish'] = publish(item, medium)
        else:
            rec['stop'] = next((l for l in tail if '사실표' in l), None) or f'종료 코드 {rc}'
        run['done'].append(rec); save()
        print(f'[{medium}] {x["term"]} → ' + ('통과' if rec.get('pass') else f"걸림 {rec.get('blocked') or rec.get('stop')}") + f' · {sec}초', flush=True)
    run['end'] = now().isoformat(timespec='minutes'); run['passed'] = ok_n; save()
    print(f'끝 · 통과 {ok_n}/{len(jobs)} · {round(time.time() - t0)}초 · 기록 {logf}')
    sys.exit(0 if ok_n else 1)


if __name__ == '__main__': main()
