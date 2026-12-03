# 옛 롱폼(새 기계 전 편들)의 범위별 성과를 topic_yt 범위 사후분포에 넣는다 — legacy 이식(2026-12-03).
# 왜: 12/3 재분석 — 옛 롱폼 7일 조회 배당·배당ETF 편 631(5편) vs 나머지 85.5(20편), p=0.029 · 7일 클릭률 6.74% vs 4.26%, p=0.021
#   (주제·시기 겹침 있음). 그런데 tffeed.posteriors('yt')는 새 기계 편(gen/out)만 보아 범위 셋이 모두 같은 분포에서 시작했다.
# 점수 꼴은 tffeed._ys와 같다: y = log(7일 조회) ÷ 옛 편 log(7일 조회) 중앙값, 관측 분산 = 그 y들의 분산.
# 7일 = 공개일(유튜브 분석은 태평양 시간 날짜)부터 7일 — youtube-loop SKILL '7일 조회'와 같은 창. 받은 값은 state/legacy_views.json에 둔다(다시 안 받음).
#   py -3.12 work/gen/topicfind/legacy_prior.py      # 받기 + 범위별 표
import datetime, json, math, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.dirname(HERE); WORK = os.path.dirname(GEN)
for p in (GEN, WORK):
    if p not in sys.path: sys.path.insert(0, p)
CACHE = os.path.join(HERE, 'state', 'legacy_views.json')
UPL = os.path.join(WORK, 'research', 'longform', 'loop', 'uploads.jsonl')
DAYS = 7
# 범위 가르기 낱말(사장님 11/19 범위 셋: 배당·지수 ETF·부동산 실거래). 어느 것에도 안 걸리면 범위 밖 → 넣지 않는다.
SCOPE_RX = [('배당', r'배당|분배금|SCHD|JEPI|JEPQ|커버드콜|QQQI|SPYI'),
            ('부동산', r'아파트|전세|월세|실거래|집값|부동산|평\b|\d+평'),
            ('지수', r'나스닥|S&P|코스피|코스닥|지수|QQQ|VOO|SPY|ETF')]


def scope_of(title):
    for s, rx in SCOPE_RX:
        if re.search(rx, title or '', re.I): return s
    return None


def _pt_date(iso):
    from zoneinfo import ZoneInfo
    return datetime.datetime.fromisoformat(iso.replace('Z', '+00:00')).astimezone(ZoneInfo('America/Los_Angeles')).date()


def fetch(refresh=False):
    """{videoId: {ep, title, scope, views7}} — 공개 7일이 지난 옛 편만."""
    try: C = json.load(open(CACHE, encoding='utf-8'))
    except Exception: C = {}
    gen_eps = {os.path.basename(d) for d in os.listdir(os.path.join(GEN, 'out'))} if os.path.isdir(os.path.join(GEN, 'out')) else set()
    rows = []
    for l in open(UPL, encoding='utf-8'):
        try: r = json.loads(l)
        except ValueError: continue
        if r.get('videoId') and r.get('publishAt') and not r.get('replaced') and r.get('ep') not in gen_eps: rows.append(r)
    import ytanalytics as A
    for r in rows:
        v = r['videoId']
        if v in C and not refresh: continue
        d0 = _pt_date(r['publishAt']); d1 = d0 + datetime.timedelta(days=DAYS - 1)
        if d1 >= datetime.date.today(): continue
        try: views = int(sum(x[0] for x in A.q('views', filters='video==' + v, start=d0.isoformat(), end=d1.isoformat()).get('rows') or []))
        except Exception as e: print('  7일 조회 실패', r['ep'], type(e).__name__, str(e)[:80]); continue
        C[v] = {'ep': r['ep'], 'title': r.get('title'), 'scope': scope_of(r.get('title')), 'views7': views, 'from': d0.isoformat()}
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    json.dump(C, open(CACHE, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return C


def scope_obs(C=None):
    """{범위: [(y, 분산)]} — tffeed.posteriors가 범위 관측에 더한다. 받아 둔 값만 쓴다(네트워크 안 부름)."""
    if C is None:
        try: C = json.load(open(CACHE, encoding='utf-8'))
        except Exception: return {}
    xs = [(r['scope'], math.log(max(r['views7'], 1))) for r in C.values() if r.get('scope') and isinstance(r.get('views7'), int)]
    if len(xs) < 2: return {}
    s = sorted(x for _, x in xs); md = s[len(s) // 2]
    if md <= 0: return {}
    ys = [x / md for _, x in xs]; m = sum(ys) / len(ys); var = sum((y - m) ** 2 for y in ys) / (len(ys) - 1)
    out = {}
    for (sc, x) in xs: out.setdefault(sc, []).append((x / md, var))
    return out


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    C = fetch()
    by = {}
    for r in C.values(): by.setdefault(r['scope'], []).append(r['views7'])
    for s, v in by.items(): print(s, len(v), '편 · 7일 조회 중앙', sorted(v)[len(v) // 2])
    print({k: len(v) for k, v in scope_obs(C).items()})
