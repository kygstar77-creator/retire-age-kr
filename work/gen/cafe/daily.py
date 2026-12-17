# 카페·블로그 하루치 — gen/daily.py '만들기·카페 블로그' 단계가 부르는 입구.
#   py -3.12 work/gen/cafe/daily.py              # 시험(dry): 주제 → 카페판(run.py)·블로그판(blog.py) 생성 → 관문까지. research/에 안 옮김
#   py -3.12 work/gen/cafe/daily.py --live       # 만들기만: 관문 다 통과한 묶음을 research/<item>/(블로그는 <item>_blog)에 대기시키고 칸 장부 TBD 칸에 적는다. 발행은 하지 않는다
#   py -3.12 work/gen/cafe/daily.py --slot       # 칸 발행(dry): 지금 칸에 낼 묶음을 고르고 무엇을 할지 찍기만 한다
#   py -3.12 work/gen/cafe/daily.py --slot --live  # 칸 발행: 지금 칸이 비었으면 그 칸 묶음 → 시각 지난 대기 묶음(빈칸 메우기) → 없으면 그 자리에서 만들어 naverpost.py(관문 그대로)로 낸다
#   [--max N] 카페 주제 N개까지(시험용) · [--budget 초] 전체 시간(기본 5400 = gen/daily.py 이 단계 제한)
# 12/3 감사(work/gen/CUTOVER.md D10·D11·D23): 묶음 slot.txt가 다음 날 칸 시각이라 바로 부르면 naverpost가 'early'로 거부했고,
#   칸 시각에 다시 내는 코드가 없었다. 발행 대기(jitter 최대 52분 + 잠금 15분 + 간격 25분 = 92분)가 1800초 timeout에 끊겼다.
#   → 만들기(하루 한 번)와 발행(--slot, 칸 시각마다)을 나눴다. --slot은 칸 시각마다(또는 매시) 기계 밖 예약이 불러야 한다.
# 주제: work/gen/topicfind/out/cafe_topics.json items[](argv를 run.py에 그대로, item 이름 그대로) — 오늘 날짜 파일일 때.
#        오늘 파일이 없으면 먼저 topicfind/run.py를 부른다(ensure_topics — 12/17, gen/daily.py를 부르는 예약이 12/3 뒤 없어 주제가 멈췄다).
#        블로그: blog_topics.json items[] rank 순서 첫 칸(블로그 하루 1편 = naverpost DAY_CAP['blog']).
#        오늘 파일이 없으면: 칸 장부(work/research/slots.json)의 다가오는 TBD 카페 칸 시각에, 마지막 cafe_topics.json 주제 중 아직 안 만든 것.
# 사실표 멈춤: run.py·blog.py가 공식 원문 문서가 비면 SystemExit — 그 주제는 '사실표 비어 멈춤'으로 적고 다음 주제.
# 되먹임: 시작할 때 feedback.cycle(카페·블로그 실측 → optimize record·decide·step). dry에서는 상태 파일을 안 건드린다.
#        --slot --live 발행 뒤 published.txt의 글 번호로 optimize.link('cafe_post'|'blog_post', item, 글번호).
# 시간: 남은 시간이 지금까지 잰 한 편 최대 소요보다 짧으면 새 주제를 시작하지 않는다(기록 out/daily/<날짜>.json — 처음엔 잰 값이 없어 시작한다).
# 종료 코드: 0 = 한 편 이상 관문 통과(live면 대기 자리까지) / 1 = 주제 없음·전부 실패. --slot: 0 = 할 일 없음·고름·발행됨 / 1 = naverpost 실패.
import datetime, glob, json, os, re, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.dirname(HERE); WORK = os.path.dirname(GEN); REPO = os.path.dirname(WORK)
sys.path.insert(0, HERE)
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
KST = datetime.timezone(datetime.timedelta(hours=9))
PY = [sys.executable, '-u']
LIVE = '--live' in sys.argv
if LIVE: os.environ['FIREMAP_LIVE'] = '1'   # 12/18: 자식 run.py가 물려받아 legacy.pairs '같은 영상 하루 3편' 몫을 --live 실행만 센다(dry run은 안 셈)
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


NOT_TICKER = {'ETF', 'ETN', 'IRP', 'ISA', 'REIT', 'REITS', 'FIRE', 'KOSPI', 'KOSDAQ', 'DART', 'AI',
              'DSR', 'LTV', 'DTI', 'PER', 'PBR', 'ROE', 'EPS'}   # 상품·제도 이름(기호 아님) — 12/3 '배당금 ETF 파이어족'이 --us ETF로 잡혔다 · 12/17 중급 주제(스트레스 DSR·PER 가치 함정)가 --us로 잡히지 않게


def ensure_topics():
    """오늘 주제 파일이 없으면 topicfind/run.py(=tfbuild.build)를 먼저 부른다. 12/17 실측: tfbuild를 부르던 곳은 gen/daily.py
    '고르기·주제 키워드' 단계뿐인데, gen/daily.py를 부르는 예약이 12/3 밤(유튜브 루프를 옛 방식으로 되돌림) 뒤 하나도 없어
    cafe_topics.json이 12/3 04:51에 멈췄고, 칸 발행(--slot)은 12/6부터 '만들 주제도 없음'으로 빈칸이었다.
    칸 발행(firemap-write·firemap-write-b, 하루 6번)이 이 함수를 지나므로 그날 첫 칸이 주제를 만든다. 같은 날 두 번째부터는 파일만 읽는다.
    실패해도(예외·시간 초과) 원래 길(지난 주제 중 안 만든 것)로 계속 — 이유는 출력에 남는다."""
    day = now().strftime('%Y-%m-%d')
    if (load(os.path.join(TF, 'cafe_topics.json'), {}) or {}).get('date') == day: return None
    try:
        p = subprocess.run(PY + [os.path.join(GEN, 'topicfind', 'run.py')], cwd=REPO, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=1800)
        msg = f"topicfind/run.py 종료 코드 {p.returncode}: " + ' | '.join(((p.stdout or '') + (p.stderr or '')).strip().splitlines()[-2:])[:200]
    except subprocess.TimeoutExpired:
        msg = 'topicfind/run.py 1800초 넘김'
    print('오늘 주제 파일 없음 →', msg, flush=True)
    return msg


def topics():
    """(카페 주제 목록, 블로그 주제, 출처 설명)."""
    day = now().strftime('%Y-%m-%d')
    ensure_topics()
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


def today_slots(taken=()):
    """오늘 남은 칸 시각('YYYY-MM-DD HH', slot.txt·--slot과 같은 꼴) 중 대기 묶음(research/*/pkg/slot.txt, 발행 안 됨)·taken이 안 쓴 것.
    CUTOVER D10(12/3 이식 담당 실측): topicfind argv의 --slot이 다음 날 칸이라 새 묶음이 'early'로 거부됐다 → 오늘 남은 칸이 있으면 그 칸."""
    t = now(); used = set(taken)
    for f in glob.glob(os.path.join(WORK, 'research', '*', 'pkg', 'slot.txt')):
        if os.path.exists(os.path.join(os.path.dirname(f), 'published.txt')): continue
        try: used.add(open(f, encoding='utf-8').read().strip()[:13])
        except Exception: pass
    day = t.strftime('%Y-%m-%d')
    return [f'{day} {s[:2]}' for s in SLOTS if datetime.datetime.combine(t.date(), datetime.time(int(s[:2]), int(s[3:])), KST) > t and f'{day} {s[:2]}' not in used]


def retarget(x, at):
    """주제 argv의 --slot을 at으로(없으면 붙임) — slot_hint도 같이(장부 ledger_fill이 이 칸 TBD를 찾는다)."""
    a = list(x['argv']); i = a.index('--slot') if '--slot' in a else None
    if i is not None: a[i + 1] = at
    else: a += ['--slot', at]
    return dict(x, argv=a, slot_hint=at)


# 짝 글(CUTOVER B36·C7): 어제·오늘 공개한 우리 영상 제목 → 카페 주제. 범위는 배당·지수·부동산만(사장님 11/19 — 기억 decide-by-stats).
#   게시판 이름은 topicfind cafe_topics.json에 실제로 쓰인 것(배당→배당주·ETF, 부동산→부동산)만.
PAIR_SCOPE = [('부동산', re.compile(r'부동산|아파트|실거래|전세|월세|청약|집값|분양|재건축|노도강|강남|평')),
              ('ETF', re.compile(r'ETF|지수|코스피|코스닥|S&P|나스닥|QQQ|SCHD|SPY|VOO|인덱스')),
              ('배당주', re.compile(r'배당|분배금|주주환원'))]
def pair_items():
    try:
        (GEN in sys.path or sys.path.append(GEN)); P = __import__('legacy.pairs', fromlist=['x']).pair_topics()
    except Exception as e:
        print('legacy.pairs.pair_topics 예외(짝 글 없이 계속):', repr(e)[:200]); return []
    out = []
    for v in P:
        term = re.sub(r'\s*#\S+', '', v['title']).strip()
        board = next((b for b, r in PAIR_SCOPE if r.search(term)), None)
        if not board: print('  짝 글 범위 밖(배당·지수·부동산 아님) 뺌:', term[:40]); continue
        item = 'pair' + now().strftime('%m%d') + '-' + re.sub(r'[^A-Za-z0-9]', '', v['videoId'])[:6]
        out.append({'term': term, 'item': item, 'board': board, 'pair': v,
                    'argv': ['--topic', term, '--item', item, '--query', term, '--board', board]})
    return out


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


# 칸 시각 — 옛 지시문 두 개에서 옮김(12/3). 바꾸면 여기 한 곳만.
#   ~/.claude/scheduled-tasks/firemap-write/SKILL.md   description: "발행 칸(10:10·12:40·16:10·18:40)"
#   ~/.claude/scheduled-tasks/firemap-write-b/SKILL.md description: "발행 칸(07:40·22:40)"
#   (두 지시문 본문 '카페 하루 6편 07:40·10:10·12:40·16:10·18:40·22:40' · research/slots.json cadence.cafe와 같다)
SLOTS = ('07:40', '10:10', '12:40', '16:10', '18:40', '22:40')
PUB_TIMEOUT = 100 * 60   # naverpost.py jitter 주석: 바깥 timeout 60분 이상 — 대기 최대 92분(jitter 52 + 잠금 15 + 간격 25, CUTOVER D23)


def stage(item, medium):
    """out/<item>(raw 빼고) → research/<item>/(블로그 <item>_blog/) — naverpost pending이 보는 대기 자리. 발행은 하지 않는다."""
    src = os.path.join(OUT, item); dst = os.path.join(WORK, 'research', item if medium == 'cafe' else item + '_blog')
    os.makedirs(dst, exist_ok=True)
    shutil.copytree(os.path.join(src, 'pkg' if medium == 'cafe' else 'pkg_blog'), os.path.join(dst, 'pkg'), dirs_exist_ok=True)
    for f in ('understand.md', 'facts.txt', 'research.md', 'checklist_q.json'):   # 12/17: 고정 점검 질문 목록도 함께(발행 칸 판정이 같은 목록으로)
        if os.path.exists(os.path.join(src, f)): shutil.copy2(os.path.join(src, f), os.path.join(dst, f))
    return dst


def ledger_fill(item, at, title=''):
    """칸 장부(research/slots.json)의 그 시각 TBD 카페 칸에 item·gates_ok를 적는다 — naverpost ledger_mismatch·ledger_published가 item 이름으로 칸을 찾는다.
    TBD가 아닌 칸(이미 배정됨)은 덮지 않는다."""
    path = os.path.join(WORK, 'research', 'slots.json')
    try:
        sl = json.load(open(path, encoding='utf-8'))
        x = next((x for x in sl.get('slots', []) if x.get('kind') == 'cafe' and x.get('at', '')[:13] == at[:13] and str(x.get('item', '')).startswith('TBD')), None)
        if not x: return '장부: TBD 칸 없음(그대로)'
        x.update(item=item, gates_ok=now().strftime('%Y-%m-%d %H:%M'), owner='gen/cafe/daily.py',
                 note=f"gen/cafe/daily.py {now().strftime('%Y-%m-%d %H:%M')} 채움: {item} '{title[:30]}' — 이전: {x.get('note', '')[:60]}")
        tmp = path + '.tmp'; json.dump(sl, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(tmp, path)
        return f"장부: {x['at']} 칸에 적음"
    except Exception as e:
        return '장부: 못 적음 ' + repr(e)[:120]


def kill_tree(pid):
    """naverpost 손자(크로미움)까지 끊는다 — work/watchdog.py와 같은 방법(Popen.kill은 파이썬 하나만 죽인다)."""
    try: subprocess.run(['taskkill', '/PID', str(pid), '/T', '/F'], capture_output=True, timeout=60)
    except Exception:
        try: os.kill(pid, 9)
        except Exception: pass


def publish(pkg, medium):
    """naverpost.py <medium> <pkg> 그대로(강제 인자·NAVER_FORCE 없음). 출력은 파일로 받는다 — 파이프는 크로미움 손자가 물고 있어
    timeout 뒤에도 안 닫혀 무한 대기했다(work/watchdog.py 2026-09-25 실측). 발행되면 우리 기계가 만든 묶음만 optimize.link."""
    item = os.path.basename(os.path.dirname(os.path.abspath(pkg)))
    logp = os.path.join(LOGD, f"post_{medium}_{item}.log"); os.makedirs(LOGD, exist_ok=True)
    t = time.time(); rc = None
    with open(logp, 'w', encoding='utf-8') as fh:
        pr = subprocess.Popen(PY + [os.path.join(WORK, 'naverpost.py'), medium, pkg], cwd=REPO, stdout=fh, stderr=subprocess.STDOUT,
                              env={**os.environ, 'PYTHONUNBUFFERED': '1', 'PYTHONIOENCODING': 'utf-8'})
        try: rc = pr.wait(timeout=PUB_TIMEOUT)
        except subprocess.TimeoutExpired: kill_tree(pr.pid); rc = 'timeout'
    out = open(logp, encoding='utf-8', errors='replace').read().strip()
    pub = os.path.join(pkg, 'published.txt'); aid = None
    if os.path.exists(pub):
        m = re.search(r'cafe\.naver\.com/firemap/(\d+)' if medium == 'cafe' else r'blog\.naver\.com/\w+/(\d+)', open(pub, encoding='utf-8').read())
        base = item[:-5] if item.endswith('_blog') else item
        aid = m.group(1) if m else None   # 12/3 helio1203(firemap/509): research/ 묶음엔 run_log가 없어 '글 None' — 글 번호는 주소에서 늘 읽는다
        if m and os.path.exists(os.path.join(OUT, base, 'raw', 'run_log.json' if medium == 'cafe' else 'blog_run_log.json')):
            import feedback as FB
            FB.O.link('cafe_post' if medium == 'cafe' else 'blog_post', base, aid)   # 성과 되먹임 잇기 — item 이름 그대로
    return {'naverpost': rc, 'tail': out.splitlines()[-4:], 'article': aid, 'sec': round(time.time() - t), 'log': logp}


def due_slot(t):
    """지금(t) 기준 가장 최근에 시작한 칸 시각(오늘 또는 어제 마지막 칸)."""
    ts = [datetime.datetime.combine((t - datetime.timedelta(days=k)).date(), datetime.time(int(s[:2]), int(s[3:])), KST) for k in (1, 0) for s in SLOTS]
    return max(x for x in ts if x <= t)


def slot_main():
    """칸 발행. 옛 firemap-write(-b)의 '칸 시각에 대기 묶음 발행'과 work/watchdog.py의 '빈칸 메우기'를 한 길로:
    ① 지금 칸이 이미 채워졌으면(우리 카페 마지막 글이 그 칸 시(時) 이후) 아무것도 안 한다
    ② 대기 묶음(naverpost list_pending·pending_block 그대로) 중 막힘 없는 것: 이 칸 slot.txt → 장부상 이 칸 item → 시각 지난 묶음(naverpost 순서, 메우기)
    ③ 없으면 오늘 주제로 그 자리에서 만들어(run.py --slot 이 칸) 관문 통과하면 낸다
    ④ 블로그: STOP_blog·블로그 시각·하루 1편을 naverpost 함수로 보고, 이 기계가 만든 대기 묶음(<item>_blog)만 낸다
    dry는 고르기까지만 찍는다."""
    sys.path.insert(0, WORK)
    import naverpost as N
    t = now(); due = due_slot(t); rec = {'at': t.isoformat(timespec='minutes'), 'live': LIVE, 'slots': SLOTS, 'due': due.strftime('%Y-%m-%d %H:%M'), 'did': []}
    print(f"칸 시각 {' · '.join(SLOTS)} · 지금 {t.strftime('%m-%d %H:%M')} · 이번 칸 {rec['due']}")
    say = lambda s: (rec['did'].append(s), print(' ', s))
    auth = N.auth_fail_seen()
    if auth: say('네이버 글쓰기 인증 막힘 기록(6시간 안) — live여도 발행하지 않는다: ' + auth[:100])
    # 카페
    sf = N.stop_flag('cafe'); m = N.last_published_minutes('cafe'); n_today = N.published_today('cafe')
    last = (t - datetime.timedelta(minutes=m)) if m is not None else None
    filled = last is not None and last >= due.replace(minute=0)   # slot.txt가 시(時) 단위라 같은 기준
    rec.update(cafe_last=last and last.strftime('%m-%d %H:%M'), cafe_today=n_today, filled=filled)
    print(f"  카페: 마지막 우리 글 {rec['cafe_last']} · 오늘 {n_today}편(상한 {N.DAY_CAP['cafe']})")
    if sf: say('카페 정지 스위치: ' + ' '.join(sf.split())[:80])
    elif filled: say(f"이번 칸({rec['due'][11:]}) 이미 채워짐 — 카페 할 일 없음")
    elif n_today is not None and n_today >= N.DAY_CAP['cafe']: say('카페 하루 상한 도달 — 내일')
    else:
        ledger = {x.get('item') for x in ((load(os.path.join(WORK, 'research', 'slots.json'), {}) or {}).get('slots') or []) if x.get('kind') == 'cafe' and x.get('at', '')[:16] == rec['due']}
        rows = [x for x in N.list_pending() if x['kind'] == 'cafe' and not x.get('expired')]
        cand = []
        for x in rows:
            b = N.pending_block('cafe', x['pkg'], x['title']); item = os.path.basename(os.path.dirname(x['pkg']))
            st = N.slot_of(x['pkg'])
            pri = 0 if st and st.strftime('%Y-%m-%d %H') == rec['due'][:13] else 1 if item in ledger else 2
            print(f"    대기 {item} · 칸 {st and st.strftime('%m-%d %H')}시({x.get('slot')}) · " + (f"막힘: {' '.join(b.split())[:70]}" if b else '낼 수 있음'))
            if not b: cand.append((pri, len(cand), x, item))
        cand.sort(key=lambda c: (c[0], c[1]))
        rec['candidates'] = [c[3] for c in cand]
        if cand:
            pri, _, x, item = cand[0]
            why = ['이 칸 묶음(slot.txt)', '장부상 이 칸 item', '시각 지난 대기 묶음(빈칸 메우기)'][pri]
            say(f"낼 묶음: {item} '{x['title']}' — {why}")
            if LIVE and not auth: rec['cafe'] = publish(x['pkg'], 'cafe'); say(f"naverpost → {rec['cafe']['naverpost']} · 글 {rec['cafe']['article']} · {rec['cafe']['sec']}초")
        else:
            cafe, _, why = topics()
            made = [c for c in cafe if not os.path.exists(os.path.join(WORK, 'research', c['item']))]   # 이미 대기·발행된 주제는 빼고
            # 12/17 07:40 칸: 관문에 걸린 tf1217-1을 칸마다 첫 주제로 다시 만들었다(걸린 주제는 research/에 안 가서 늘 made[0]). 관문을 다 통과한 기록이 있는 주제 →
            #   아직 안 만든 주제 → 걸린 기록이 있는 주제 순으로(같은 순위 안은 주제 파일 순서). 관문 기록은 gates_of(run.py가 남긴 run_log) 그대로
            made.sort(key=lambda c: (lambda g: 1 if g == ['관문 기록 없음'] else 0 if not g else 2)(gates_of(c['item'], 'cafe')[1]))
            if not made: say(f'낼 묶음 없음 · 만들 주제도 없음({why}) — 빈칸')
            else:
                x = made[0]; a = list(x['argv']); i = a.index('--slot') if '--slot' in a else None
                if i is not None: a[i + 1] = rec['due'][:13]
                else: a += ['--slot', rec['due'][:13]]
                cmd = [os.path.join(HERE, 'run.py')] + a; tk = us_ticker(x['term'])
                if tk and '--us' not in cmd: cmd += ['--us', tk]
                say(f"낼 묶음 없음 → 그 자리에서 만든다: {x['term']} ({x['item']}) · {why}")
                if LIVE and not auth:
                    rc, tail, sec = run_one(cmd, arg('--budget', 5400)); ok, bad = gates_of(x['item'], 'cafe') if rc == 0 else (False, [f'종료 코드 {rc}'])
                    say(f"만들기 {sec}초 → " + ('관문 통과' if ok else f'걸림 {bad}'))
                    if ok:
                        pkg = os.path.join(stage(x['item'], 'cafe'), 'pkg'); rec['cafe'] = publish(pkg, 'cafe')
                        say(f"naverpost → {rec['cafe']['naverpost']} · 글 {rec['cafe']['article']} · {rec['cafe']['sec']}초")
    # 블로그
    bs = N.stop_flag('blog') or N.blog_time_block()
    if bs: say('블로그: ' + ' '.join(bs.split())[:80])
    else:
        nb = N.published_today('blog')
        if nb is not None and nb >= N.DAY_CAP['blog']: say(f'블로그: 오늘 {nb}편 — 상한')
        else:
            rows = [x for x in N.list_pending() if x['kind'] == 'blog' and os.path.basename(os.path.dirname(x['pkg'])).endswith('_blog')]
            rows = [x for x in rows if not N.pending_block('blog', x['pkg'], x['title'])]
            if not rows: say('블로그: 이 기계가 만든 대기 묶음 없음')
            else:
                say(f"블로그 낼 묶음: {os.path.basename(os.path.dirname(rows[0]['pkg']))} '{rows[0]['title']}'")
                if LIVE and not auth: rec['blog'] = publish(rows[0]['pkg'], 'blog'); say(f"naverpost → {rec['blog']['naverpost']} · 글 {rec['blog']['article']}")
    os.makedirs(LOGD, exist_ok=True); logf = os.path.join(LOGD, 'slot_' + t.strftime('%Y-%m-%d') + '.json')
    log = load(logf, []) or []; log.append(rec); json.dump(log, open(logf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    if not LIVE: print('  (dry — 발행·만들기 안 함)')
    sys.exit(1 if any((rec.get(k) or {}).get('naverpost') not in (None, 0) for k in ('cafe', 'blog')) else 0)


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
    pairs = [p for p in pair_items() if not os.path.exists(os.path.join(OUT, p['item'], 'raw', 'run_log.json'))]   # 이미 만든 짝 글은 다시 안 만든다
    cafe = pairs + cafe
    if mx: cafe = cafe[:mx]
    # D10: 오늘 남은 칸이 있으면 오늘 칸을 쓴다(다음 날 칸이면 naverpost가 'early'로 거부). 칸이 모자라면 원래 argv 칸 그대로
    free = today_slots(); cafe = [retarget(x, free.pop(0)) if free else x for x in cafe]
    run['slots'] = [x.get('slot_hint') for x in cafe]
    print('주제', why, '· 카페', [x['term'] for x in cafe], '· 블로그', blog and blog['term'])
    if not cafe and not blog:
        run['result'] = '주제 없음'; save(); print('주제 없음 — 멈춤'); sys.exit(1)
    # 시간 재기: 지난 기록의 한 편 최대 소요
    past = [d['sec'] for r in log['runs'][:-1] for d in r['done'] if isinstance(d.get('sec'), int)]
    for f in glob.glob(os.path.join(LOGD, '*.json')):
        j = load(f, {}) if f != logf else None   # 12/17: slot_*.json(칸 발행 기록)은 목록이라 .get에서 죽었다(slot_2026-12-03.json이 생긴 뒤 daily.py 생성(main)이 주제 다음 줄에서 멈춤, 12/17 dry 실측) — 생성 기록(사전)만 센다
        if isinstance(j, dict): past += [d['sec'] for r in j.get('runs', []) for d in r['done'] if isinstance(d.get('sec'), int)]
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
                if LIVE:   # 만들기만 — 대기 자리에 두고 칸 장부에 적는다. 발행은 --slot(칸 시각)
                    rec['staged'] = stage(item, medium)
                    if medium == 'cafe' and x.get('slot_hint'):
                        rec['ledger'] = ledger_fill(item, x['slot_hint'], open(os.path.join(OUT, item, 'pkg', 'title.txt'), encoding='utf-8').read().strip())
        else:
            rec['stop'] = next((l for l in tail if '사실표' in l), None) or f'종료 코드 {rc}'
        run['done'].append(rec); save()
        print(f'[{medium}] {x["term"]} → ' + ('통과' if rec.get('pass') else f"걸림 {rec.get('blocked') or rec.get('stop')}") + f' · {sec}초', flush=True)
    run['end'] = now().isoformat(timespec='minutes'); run['passed'] = ok_n; save()
    print(f'끝 · 통과 {ok_n}/{len(jobs)} · {round(time.time() - t0)}초 · 기록 {logf}')
    sys.exit(0 if ok_n else 1)


def cleanup_after():
    """12/6 사장님 "응": 디스크 정리(cleanup.py --live)를 칸 발행 뒤에 붙인다 — 05:00 정리 작업이 12/3에 꺼진 뒤 멈춰 있었다.
    발행이 끝난 뒤에만, 실패해도 발행 결과(종료 코드)는 바꾸지 않는다. 지우는 규칙은 cleanup.py 그대로(다시 만들 수 있는 것만)."""
    if not LIVE: return
    try:
        p = subprocess.run(PY + [os.path.join(GEN, 'cleanup.py'), '--live'], cwd=REPO, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=900)
        print('정리:', ((p.stdout or '').strip().splitlines() or ['출력 없음'])[-1])
    except Exception as e:
        print('정리 실패(발행과 무관):', repr(e)[:200])


if __name__ == '__main__':
    if '--slot' in sys.argv:
        try: slot_main()
        finally: cleanup_after()
    else: main()
