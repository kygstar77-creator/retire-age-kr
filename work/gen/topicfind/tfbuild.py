# 주제·키워드 기계 — 씨앗(범위 이름 3개)만 두고 매일 유튜브 검색어·카페 주제·블로그 주제를 기계가 고른다(2026-12-03, 사장님 "100% 기계화").
#   py -3.12 work/gen/topicfind/tfbuild.py           # 만들기 → out/yt_queries.json · out/cafe_topics.json · out/blog_topics.json
#   py -3.12 work/gen/topicfind/tfbuild.py --show    # 오늘 결과만 보기(API 안 부름)
# topics.py는 QUERIES = topicfind.yt_queries() 한 줄로 이 결과를 쓴다(오늘 것이 없으면 topics.py 실행 때 여기를 한 번 돌린다).
# 방법·출처·약관: SOURCES.md. 새로 정한 숫자 규칙은 없다 — 아래 상수는 전부 출처가 있는 값이다.
#
# 흐름
#   ① 되먹임: tffeed.collect() — 낸 편·글의 실측을 신호별로 optimize.record
#   ② 후보(신호 6갈래, 갈래마다 자기 순서로 줄 세움)
#      related : 네이버 검색광고 키워드도구 연관어(공식 API, kwvol.call) — 힌트 = 씨앗 + 어제까지 잘된 편의 검색어(tffeed.good_terms) · 월간 검색수 순
#      kei     : 같은 연관어를 KEI = 검색수² ÷ 경쟁(Sumantra Roy) 순 — 경쟁 = 네이버 블로그 문서 수(API HUB 키가 있을 때) 없으면 광고 깊이 plAvgDepth(WebCEO 변형)
#      trend   : 네이버 데이터랩 검색어 트렌드(API HUB 키가 있을 때) — 지난주 ÷ 그 전주(Google Trends 'Rising' 정의: 앞 기간 대비 증가율)
#      season  : 공식 일정 — calendar.json(출처 달린 일정) + 거래소·지수사·부동산원 정기 일정(아래 RECUR) · 일정까지 남은 날 순
#      popular : 유튜브 인기 차트(videos.list chart=mostPopular regionCode=KR, 1단위) 제목 → 범위 안 제목의 검색어(LLM, 제목 낱말만)
#      outlier : queue.json의 10배(STRONG_X) 영상 제목 → 검색어(LLM, 제목 낱말만) · 배수 순 — 1of10 방식
#   ③ 범위 판정: LLM(codexllm.ask 먼저)이 검색어마다 배당/지수/부동산/X — 예시는 손 목록 시절 QUERIES 9개 그대로. 결과는 state/scope.json에 쌓아 다시 묻지 않는다.
#   ③' 주기 맞추기: 주제·일정 이름이 '주간·일간·월간'을 말하는데 카페가 붙일 공식 자료(cafe/storm.data_cycles)가 그보다 성기면 버린다(12/3 tf1203-1 '주간 아파트값' ↔ ECOS 월간).
#   ④ 고르기: 칸마다 Thompson sampling(Russo 외 arXiv 1707.02038) — 신호별·범위별 사후분포에서 한 번씩 뽑아 가장 큰 신호·범위,
#      그 안에서 MMR(Carbonell·Goldstein 1998, KeyBERT 구현 diversity 기본값 0.5)로 이미 고른 것과 겹치지 않는 후보. 칸을 여러 개 한꺼번에 채우는
#      것은 병렬 Thompson(Kandasamy 외 AISTATS 2018, arXiv 1705.09236 — 칸마다 따로 뽑는다).
import datetime, json, math, os, random, re, statistics, sys, time, urllib.parse, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.dirname(HERE); WORK = os.path.dirname(GEN)
for p in (HERE, GEN, WORK):
    if p not in sys.path: sys.path.insert(0, p)
import tffeed as F
OUT = os.path.join(HERE, 'out'); STATE = os.path.join(HERE, 'state'); os.makedirs(OUT, exist_ok=True); os.makedirs(STATE, exist_ok=True)
SCOPE_CACHE = os.path.join(STATE, 'scope.json')
KST = datetime.timezone(datetime.timedelta(hours=9))
SEEDS = [('배당', '배당'), ('지수', '지수투자'), ('부동산', '부동산')]    # 씨앗 = 범위 이름만(사장님 11/19 범위 · 12/3 지시)
HAND_EXAMPLES = {'배당': ['배당 ETF', '월배당 ETF', 'SCHD'], '지수': ['S&P500 ETF', '나스닥100 ETF', '코스피 지수'],
                 '부동산': ['아파트 실거래가', '아파트 값 하락 실거래', '서울 아파트 매매']}   # 12/2까지의 손 목록 topics.QUERIES 그대로 — 범위 판정 예시로만
N_YT = len(sum(HAND_EXAMPLES.values(), []))   # 유튜브 검색어 수 = 손 목록 시절 개수(9) 그대로 — 검색 할당량 쓰는 양을 바꾸지 않는다
DIVERSITY = 0.5                               # KeyBERT extract_keywords(diversity=0.5) 기본값
HINTS_PER_CALL = 5                            # 검색광고 keywordstool hintKeywords 최대 5개(kwvol.py 주석·API 문서)
LLM_CHUNK = 100                               # 한 번에 판정할 검색어 수(호출 단위일 뿐 고르는 기준이 아니다)
APIHUB = r'C:\Users\강영준\Documents\naver_apihub.txt'   # CLIENT_ID=… / CLIENT_SECRET=… (사장님이 NAVER API HUB에서 받아 저장하면 trend·kei 문서 수가 켜진다)
HUB = 'https://naverapihub.apigw.ntruss.com'

# ───────── 12/17 사장님 "카페 글도 이 기준으로 바꿔" = research/longform/loop/RULES.md 5-1 '원론 금지·중급 이상만' ①~⑧ ─────────
# ① 원론·용어·길찾기 주제 거르기. 근거: reports/시장 수요 주제 조사.md 3-1(용어를 묻는 댓글 1,442개 중 18개) ·
#    4절 마지막 줄(사람들은 짧은 공식 용어로 검색하고 자세한 고민은 댓글에 남긴다 → 머리 낱말·조회 사이트 이름은 글 주제가 아니다).
#    패턴은 12/3 candidates.json 실제 후보(부동산실거래가조회·배당금계산기·배당주·고배당ETF·지수투자 …)에서 뽑았다.
BASIC = [re.compile(p) for p in (
    r'(?:이)?란$|뜻|기초|초보|입문|개념|총정리|용어|정의|하는\s?법|방법|무엇|뭐야|쉽게|가이드|101',     # 원론·용어 설명
    r'조회$|계산기$|사이트|앱$|홈페이지|바로가기',                                                       # 길찾기(도구·사이트 찾는 검색)
    r'^(?:고?배당(?:주|금|ETF)?|미국\s?배당(?:주|ETF|주\s?ETF)?|(?:미국)?월배당\s?ETF|배당\s?ETF|지수\s?투자|ETF|부동산|아파트|실거래가?|'
    r'부동산\s?실거래가?|아파트\s?실거래가?|주식|S&P500|나스닥|코스피)$',                                  # 머리 낱말만(무엇을 따질지 없음)
    r'^[A-Z]{2,5}\s?(?:배당금?|분배금|주가|ETF)?$')]                                                       # 기호만(12/3 후보 'SCHD'·'SCHD 배당금')
def basic(term):
    t = re.sub(r'\s+', '', term or '')
    return any(p.search(t) or p.search(term or '') for p in BASIC)

# ② 중급 이상 주제 — 시장 수요 근거(보고서 5절 10개·차점 + 7~9절)만, 그리고 카페 생성기가 붙일 공식 원문이 있는 것만
#    (run.py는 공식 사실표가 비면 멈춘다: 미국 기호 → 분배금 이력, DART → 배당·세금 계산, S&P·나스닥 → FRED, 서울 구 → 국토부 실거래·ECOS, 주담대 → 금감원 금리).
#    ISA·연금저축·IRP, 재건축 분담금, 국민연금 조기·연기, 주식 가치 함정(이익·부채 원문)은 지금 붙일 공식 원문 부품이 없어 넣지 않았다.
MID_TOPICS = [
    dict(scope='배당', term='SCHD 분배금 10년 추이와 배당 지속성 점검', why='시장 5절 10위 "SCHD 계속 모아도 되나" 질문 41/18 · 월 검색 SCHD 43,100 · RULES 5-1 ③ 지속성'),
    dict(scope='배당', term='JEPQ 커버드콜 분배금 월별 변동폭 점검', why='시장 5절 2위 커버드콜 분배금 재원 질문 59/29 · 월 검색 JEPQ 27,220 · 커버드콜 9,230'),
    dict(scope='배당', term='삼성전자 배당 세후 수령액과 분기 배당 변화', why='시장 5절 1위 배당 세후·건보료 질문 104/40 · 금융소득종합과세 10,460 · RULES 5-1 ③',
         extra=['--dart', '00126380', '--name', '삼성전자']),
    dict(scope='지수', term='S&P500 나스닥100 전고점 대비 하락폭과 1년 수익 비교', why='시장 5절 4위 국내상장 vs 직투 질문 38/21 · S&P500ETF 16,190 · 8위 리밸런싱 67/21 · RULES 5-1 ⑥'),
    dict(scope='부동산', term='서울 강남구 노원구 아파트 실거래 중앙값 급지 간 격차', why='RULES 5-1 ⑦ 급지 간 가격 차 · 시장 5절 9위 같은 생활권 가격 차 63/22 · 아파트실거래가 42,500'),
    dict(scope='부동산', term='서울 마포구 서대문구 아파트 실거래 같은 생활권 비교', why='시장 5절 9위 같은 생활권 가격 차 질문 63/22 · 아파트실거래가 42,500 · RULES 5-1 ④'),
    dict(scope='부동산', term='서울 아파트 주담대 금리와 실거래 중앙값으로 본 대출 부담', why='시장 5절 차점 대출·DSR·갈아타기 질문 98/33 · 스트레스DSR 2,130 · RULES 5-1 ⑦ 비용'),
]
# 검색광고 연관어 힌트: 씨앗 + 시장 보고서 5절의 검색어(우리 채널 성과 good_terms 대신 — 12/17 '우리 성과 말고 시장 근거로')
MARKET_HINTS = ['금융소득종합과세', '배당 건강보험료', 'JEPQ', '커버드콜', 'SCHD', 'S&P500ETF', '환헤지', '리밸런싱', '아파트실거래가', '스트레스DSR']


def today(): return datetime.datetime.now(KST).date()


def _j(p, d):
    try: return json.load(open(p, encoding='utf-8'))
    except (OSError, ValueError): return d


def _dump(p, v):
    tmp = p + '.tmp'; json.dump(v, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(tmp, p)


# ───────── LLM: codexllm.ask 먼저(12/3 지시), 안 되면 Gemini ─────────
CALLS = []


def llm(prompt, tag):
    import codexllm
    t0 = time.time(); a = codexllm.ask(prompt, timeout=600)
    if a: CALLS.append((tag, 'codex', round(time.time() - t0))); return a
    try:
        import gemini, second_opinion as so
        m, r = gemini.call([{'text': prompt}], so.MODELS, None, tag=tag, timeout=300)
        t, _ = gemini.text_of(r)
        if t.strip(): CALLS.append((tag, m, round(time.time() - t0))); return t
    except Exception as e: print(f'  [{tag}] Gemini 실패 {type(e).__name__}: {str(e)[:100]}')
    return None


def _json_in(t):
    if not t: return None
    for o, c in (('{', '}'), ('[', ']')):
        i, k = t.find(o), t.rfind(c)
        if 0 <= i < k:
            try: return json.loads(t[i:k + 1])
            except ValueError: pass
    return None


SCOPE_TEXT = ('우리 채널 범위는 세 가지뿐이다(사장님 11/19: 배당·지수 ETF·부동산 실거래만).\n' +
              '\n'.join(f'- {k}: 예시 검색어 {", ".join(v)}' for k, v in HAND_EXAMPLES.items()))


def classify(terms):
    """검색어 → '배당'|'지수'|'부동산'|'X'. 모르는 것만 LLM에 묻고 state/scope.json에 쌓는다. LLM이 못 하면 그 검색어는 None(쓰지 않는다)."""
    cache = _j(SCOPE_CACHE, {})
    need = [t for t in dict.fromkeys(terms) if t and F.norm(t) not in cache]
    for i in range(0, len(need), LLM_CHUNK):
        part = need[i:i + LLM_CHUNK]
        a = _json_in(llm(SCOPE_TEXT + '\n\n아래 검색어마다 위 범위 셋 중 어디에 드는지 고른다. 셋 다 아니면 X. '
                         '회사·증권사·은행·중개업소 이름만 있는 검색어, 로그인·고객센터·앱 같은 길찾기 검색어도 X.\n'
                         'JSON 객체 하나로만 답한다: {"검색어": "배당"|"지수"|"부동산"|"X"}\n\n' + '\n'.join(part), 'scope'))
        if not isinstance(a, dict): print(f'  범위 판정 실패({len(part)}개) — 이번엔 쓰지 않음'); continue
        for t in part:
            v = a.get(t)
            if v in F.SCOPES or v == 'X': cache[F.norm(t)] = v
        _dump(SCOPE_CACHE, cache)
    return {t: cache.get(F.norm(t)) for t in terms}


# ───────── 네이버 검색광고(공식 API, kwvol.py) ─────────
_KV = []


def searchad(hints):
    """힌트들 → {정규화 키: {'kw','vol','comp','depth'}}. 힌트는 공백 없이 5개씩(API 규칙)."""
    import kwvol
    if not _KV:
        try: _KV.append(kwvol.load())
        except SystemExit as e: print('  검색광고 키 없음:', e); _KV.append(None)
    if not _KV[0]: return {}
    out = {}
    hs = list(dict.fromkeys(h.replace(' ', '') for h in hints if h))
    for i in range(0, len(hs), HINTS_PER_CALL):
        for tryn in range(3):
            try:
                for r in kwvol.call(_KV[0], hs[i:i + HINTS_PER_CALL]):
                    pc, mo = kwvol.num(r['monthlyPcQcCnt']), kwvol.num(r['monthlyMobileQcCnt'])
                    out[F.norm(r['relKeyword'])] = {'kw': r['relKeyword'], 'vol': pc + mo, 'comp': r.get('compIdx', ''), 'depth': r.get('plAvgDepth') or 0,
                                                    'hint': ','.join(hs[i:i + HINTS_PER_CALL])}
                break
            except Exception as e:
                if tryn == 2: print(f'  검색광고 실패 {hs[i:i + HINTS_PER_CALL]}: {str(e)[:80]}')
                time.sleep(1.5)
        time.sleep(0.4)
    return out


# ───────── NAVER API HUB(키 있을 때만): 데이터랩 검색어 트렌드 · 블로그 문서 수 ─────────
def _hub_key():
    if not os.path.exists(APIHUB): return None
    kv = {}
    for l in open(APIHUB, encoding='utf-8-sig'):
        if '=' in l: k, v = l.strip().split('=', 1); kv[k.strip().upper()] = v.strip()
    return (kv.get('CLIENT_ID'), kv.get('CLIENT_SECRET')) if kv.get('CLIENT_ID') and kv.get('CLIENT_SECRET') else None


def _hub(path, body=None, q=None):
    k = _hub_key()
    h = {'X-NCP-APIGW-API-KEY-ID': k[0], 'X-NCP-APIGW-API-KEY': k[1]}
    url = HUB + path + ('?' + urllib.parse.urlencode(q) if q else '')
    if body is not None: h['Content-Type'] = 'application/json'; body = json.dumps(body).encode()
    return json.load(urllib.request.urlopen(urllib.request.Request(url, data=body, headers=h), timeout=20))


def trend_rising(terms):
    """{검색어: 지난주 ÷ 그 전주}. 데이터랩 ratio는 한 요청 안 최댓값=100 상대값이라 같은 검색어의 두 주를 나누면 척도가 지워진다.
    약관(NAVER API 서비스 이용약관 7.3 ③): 받은 값을 따로 쌓아 두지 않는다 — 이 비율만 오늘 결과 파일에 남긴다."""
    if not _hub_key(): return {}
    end = today() - datetime.timedelta(days=today().weekday() + 1)          # 지난 일요일(주간 단위가 끝난 주만)
    start = end - datetime.timedelta(days=20)
    out = {}
    for i in range(0, len(terms), 5):                                         # keywordGroups 최대 5개(API 문서)
        grp = terms[i:i + 5]
        try:
            r = _hub('/search-trend/v1/search', {'startDate': start.isoformat(), 'endDate': end.isoformat(), 'timeUnit': 'week',
                                                 'keywordGroups': [{'groupName': t, 'keywords': [t]} for t in grp]})
        except Exception as e: print('  데이터랩 실패:', str(e)[:80]); break
        for res in r.get('results', []):
            d = [x['ratio'] for x in res.get('data', [])]
            if len(d) >= 2 and d[-2] > 0: out[res['title']] = d[-1] / d[-2]
        time.sleep(0.1)
    return out


def blog_total(terms):
    if not _hub_key(): return {}
    out = {}
    for t in terms:
        try: out[t] = _hub('/search/v1/blog', q={'query': t, 'display': 1}).get('total')
        except Exception as e: print('  블로그 문서 수 실패:', str(e)[:80]); break
        time.sleep(0.05)
    return out


# ───────── 공식 일정(season) ─────────
def nth_weekday(y, m, wd, n):
    d = datetime.date(y, m, 1); return d + datetime.timedelta(days=(wd - d.weekday()) % 7 + 7 * (n - 1))


# (이름, 범위, 달, 날짜 함수, 검색어, 출처) — 검색어는 그 일정의 공식 이름 그대로. 휴장일 당김은 계산하지 않는다(SOURCES.md '확인 안 한 것').
RECUR = [
    ('S&P500 분기 리밸런싱', '지수', (3, 6, 9, 12), lambda y, m: nth_weekday(y, m, 4, 3), ['S&P500 리밸런싱'],
     'S&P DJI — 3·6·9·12월 셋째 금요일 장 마감 뒤(indexologyblog 2025-06-23 "Quarterly Changes May Not Be Constant")'),
    ('나스닥100 연례 재구성', '지수', (12,), lambda y, m: nth_weekday(y, m, 4, 3), ['나스닥100 리밸런싱', '나스닥100 편입'],
     'Nasdaq — 해마다 12월 셋째 금요일 장 마감 뒤 재구성, 편입·편출은 12월 초 발표(nasdaq.com 2025 NDX reconstitution)'),
    ('코스피200 정기변경', '지수', (6, 12), lambda y, m: nth_weekday(y, m, 3, 2) + datetime.timedelta(days=1), ['코스피200 정기변경'],
     '한국거래소 — 6·12월 선물옵션 만기(둘째 목요일) 다음 날 적용(비즈워치 2026-11-17 보도)'),
]
WEEKLY = [('한국부동산원 주간 아파트 가격동향', '부동산', 3, ['주간 아파트값', '아파트값 동향'], '매주 목요일 14시 공표(머니투데이방송 2026-07-02 보도)')]


def season_events():
    cal = _j(os.path.join(WORK, 'calendar.json'), {'events': []})
    leads = [e['lead'] for e in cal['events'] if isinstance(e.get('lead'), (int, float))]
    lead0 = statistics.median(leads) if leads else 0      # 정기 일정의 lead = calendar.json lead 중앙값(데이터에서 꺼냄)
    t = today(); ev = []
    for e in cal['events']:
        ds = re.findall(r'(\d{4}-)?(\d{2})-(\d{2})', e.get('date', ''))
        if not ds: continue                                   # '매월 15일' 같은 꼴은 날짜 계산 안 함
        y = int(ds[0][0][:4]) if ds[0][0] else t.year
        try: st = datetime.date(y, int(ds[0][1]), int(ds[0][2])); en = datetime.date(y, int(ds[-1][1]), int(ds[-1][2]))
        except ValueError: continue
        if not ds[0][0] and en < t: st, en = st.replace(year=y + 1), en.replace(year=y + 1)
        ev.append({'name': e['name'], 'start': st, 'end': en, 'lead': e.get('lead') or 0, 'kw': e.get('kw') or [], 'src': 'calendar.json · ' + str(e.get('src', ''))[:80]})
    for name, sc, months, fn, kw, src in RECUR:
        for y in (t.year, t.year + 1):
            for m in months:
                d = fn(y, m); ev.append({'name': name, 'start': d, 'end': d, 'lead': lead0, 'kw': kw, 'src': src, 'scope': sc})
    for name, sc, wd, kw, src in WEEKLY:
        d = t + datetime.timedelta(days=(wd - t.weekday()) % 7)
        ev.append({'name': name, 'start': d, 'end': d, 'lead': lead0, 'kw': kw, 'src': src, 'scope': sc})
    live = [e for e in ev if e['start'] - datetime.timedelta(days=e['lead']) <= t <= e['end']]
    return sorted(live, key=lambda e: (max(0, (e['start'] - t).days)))


# ───────── 유튜브(공식 Data API): 인기 차트 · 큐 아웃라이어 제목 → 검색어 ─────────
def yt_popular_titles():
    import ytupload
    yt = ytupload.service()
    r = yt.videos().list(part='snippet', chart='mostPopular', regionCode='KR', maxResults=50).execute()   # 1단위
    return [(v['snippet']['title'], i) for i, v in enumerate(r.get('items', []))]


def outlier_titles():
    q = _j(os.path.join(GEN, 'queue.json'), {'items': []})
    rows = sorted([it for it in q['items'] if it.get('strong')], key=lambda it: -it.get('x', 0))
    return [(it['clicked_title'], it.get('x')) for it in rows]


def titles_to_queries(titled):
    """[(신호, 제목, 순서값)] → [(신호, 검색어, 범위, 제목, 순서값)]. 제목에 있는 낱말만 쓴다(사장님 원칙: 내 말을 짓지 않는다)."""
    if not titled: return []
    lines = '\n'.join(f'{i}. {t}' for i, (_, t, _) in enumerate(titled))
    a = _json_in(llm(SCOPE_TEXT + '\n\n아래는 유튜브 영상 제목이다. 제목마다 위 범위 셋 중 어디에 드는지 보고, 들면 이 영상을 찾으려고 사람이 유튜브 검색창에 칠 '
                     '검색어 하나를 제목에 나온 낱말만으로 만든다. 범위 밖이면 scope를 X로.\n'
                     'JSON 배열 하나로만 답한다: [{"i": 번호, "scope": "배당"|"지수"|"부동산"|"X", "query": "검색어"}]\n\n' + lines, 'titles'))
    out = []
    for x in a if isinstance(a, list) else []:
        try: sig, t, o = titled[int(x['i'])]
        except (KeyError, ValueError, IndexError, TypeError): continue
        q = (x.get('query') or '').strip()
        if x.get('scope') in F.SCOPES and q and all(w in t.replace(' ', '') or w in t for w in q.split()):   # 제목에 없는 낱말이 끼면 버림
            out.append((sig, q, x['scope'], t, o))
    return out


# ───────── 후보 모으기 ─────────
def candidates(need, exclude_yt):
    """{신호: [{'term','scope','score','why'}]} — 갈래마다 자기 순서. 범위 판정은 순서대로 필요한 만큼만(LLM 호출 아끼기)."""
    C = {s: [] for s in F.SIGNALS}; info = {'period_drop': []}
    from cafe import storm   # fix.py와 같은 import(gen/storm 폴더와 이름이 겹친다) — 주제가 말하는 주기 ↔ 카페가 붙일 공식 자료 주기(storm.data_cycles)

    def pok(text, scope, term):
        why = storm.period_mismatch(text, scope)
        if why: info['period_drop'].append(f'{term} — {why}')
        return not why
    good = MARKET_HINTS   # 12/17: 우리 채널 성과(F.good_terms) 대신 시장 수요 보고서 검색어 — RULES.md 5-1 ① '시장 기반'
    rel = searchad([t for _, t in SEEDS] + good)
    info['related_n'] = len(rel); info['hints'] = [t for _, t in SEEDS] + good

    def fill(sig, ordered, why):
        got = []
        for i in range(0, len(ordered), LLM_CHUNK):
            part = ordered[i:i + LLM_CHUNK]
            sc = classify([r['kw'] for r in part])
            for r in part:
                if sc.get(r['kw']) in F.SCOPES and pok(r['kw'], sc[r['kw']], r['kw']): got.append({'term': r['kw'], 'scope': sc[r['kw']], 'score': r['_s'], 'vol': r['vol'], 'why': why(r)})
            if len([g for g in got if F.norm(g['term']) not in exclude_yt]) >= need: break
        C[sig] = got

    for r in rel.values(): r['_s'] = r['vol']
    fill('related', sorted(rel.values(), key=lambda r: -r['vol']), lambda r: f"월 검색 {r['vol']:,}(연관어, 힌트 {r['hint'][:30]})")
    # kei: 상위 연관어(이미 범위 판정한 것) 중 문서 수를 잴 수 있으면 그걸로, 없으면 광고 깊이로
    inscope = [r for r in rel.values() if _j(SCOPE_CACHE, {}).get(F.norm(r['kw'])) in F.SCOPES]
    docs = blog_total([r['kw'] for r in inscope])
    for r in inscope:
        c = docs.get(r['kw']) if docs else r['depth']
        r['_s'] = (r['vol'] ** 2 / c) if c else None; r['_c'] = c
    fill('kei', sorted([r for r in inscope if r['_s']], key=lambda r: -r['_s']),
         lambda r: f"KEI {r['_s']:,.0f} = 검색 {r['vol']:,}² ÷ {'블로그 문서' if docs else '광고 깊이'} {r['_c']}")
    info['kei_competition'] = 'blog_total(API HUB)' if docs else 'plAvgDepth(검색광고)'
    # trend
    rise = trend_rising([r['kw'] for r in inscope])
    if rise:
        for r in inscope: r['_s'] = rise.get(r['kw'])
        fill('trend', sorted([r for r in inscope if r['_s']], key=lambda r: -r['_s']), lambda r: f"지난주÷전주 {r['_s']:.2f}(데이터랩)")
    info['trend'] = f'{len(rise)}개 잼' if rise else '꺼짐 — NAVER API HUB 키 없음(naver_apihub.txt)'
    # season
    ev = season_events(); terms = []
    for e in ev:
        for k in e['kw']: terms.append((k, e))
    vol = searchad([k for k, _ in terms]) if terms else {}
    sc = classify([k for k, _ in terms])
    for i, (k, e) in enumerate(terms):
        s = e.get('scope') or sc.get(k)
        if s in F.SCOPES and pok(k + ' ' + e['name'], s, k):   # 일정 이름의 주기까지 본다(부동산원 '주간' 동향 → 월 자료면 버림)
            v = vol.get(F.norm(k), {}).get('vol')
            C['season'].append({'term': k, 'scope': s, 'score': len(terms) - i, 'vol': v,
                                'why': f"{e['name']} {e['start'].isoformat()}(남은 {(e['start'] - today()).days}일, lead {e['lead']}) · {e['src'][:70]}"})
    info['season_events'] = [f"{e['name']} {e['start']}" for e in ev]
    # popular · outlier → 한 번에 LLM
    titled = []
    try: titled += [('popular', t, 50 - i) for t, i in yt_popular_titles()]
    except Exception as e: print('  유튜브 인기 차트 실패:', str(e)[:80])
    titled += [('outlier', t, x) for t, x in outlier_titles()]
    qs = titles_to_queries(titled)
    vol = searchad([q for _, q, _, _, _ in qs]) if qs else {}
    for sig, q, s, t, o in qs:
        if not pok(q, s, q): continue
        C[sig].append({'term': q, 'scope': s, 'score': o, 'vol': vol.get(F.norm(q), {}).get('vol'),
                       'why': f'유튜브 인기 차트 KR {51 - o}위(제목은 저장 안 함 — 개발자 정책 III.E.4)' if sig == 'popular' else f'아웃라이어 {o}배 「{t[:40]}」(queue.json)'})
    for s in C: C[s] = sorted(C[s], key=lambda c: -(c['score'] or 0))
    info['popular_n'] = sum(1 for x in titled if x[0] == 'popular'); info['outlier_n'] = sum(1 for x in titled if x[0] == 'outlier')
    return C, info


# ───────── 고르기: Thompson(신호·범위) + MMR ─────────
def _grams(t):
    t = F.norm(t); return {t[i:i + 2] for i in range(len(t) - 1)} or {t}


def sim(a, b):
    A, B = _grams(a), _grams(b); return len(A & B) / math.sqrt(len(A) * len(B)) if A and B else 0.0   # 글자 2-gram 코사인(0/1 벡터)


def allocate(C, n, medium, seed, exclude=(), past=(), market_only=False):
    """past = 지난 편 제목(B3 재탕 확인) — MMR 겹침 비교에 이미 고른 것과 같은 자리로 넣는다(새 문턱 없음, DIVERSITY 그대로).
       market_only = 12/17 카페·블로그: 우리 글 조회수 사후분포를 쓰지 않고 모두 같은 분포 — 신호 안 순서(검색수·KEI·상승률 = 시장 근거)만 남긴다."""
    if market_only:
        ps, pc = {k: (0.0, 1.0) for k in F.SIGNALS}, {k: (0.0, 1.0) for k in F.SCOPES}; why = f'{medium}: 시장 근거만(우리 조회수 사후분포 안 씀, 12/17 RULES.md 5-1 ①)'
    else:
        ps, pc, why = F.posteriors(medium)
    rnd = random.Random(seed)
    used = set(F.norm(x) for x in exclude); chosen = []
    while len(chosen) < n:
        live = {s: [c for c in C[s] if F.norm(c['term']) not in used] for s in C}
        live = {s: v for s, v in live.items() if v}
        if not live: break
        draw_s = {s: rnd.gauss(*ps[s]) for s in live}
        sig = max(draw_s, key=draw_s.get)
        scopes = {c['scope'] for c in live[sig]}
        draw_c = {s: rnd.gauss(*pc[s]) for s in scopes}
        scope = max(draw_c, key=draw_c.get)
        pool = [c for c in live[sig] if c['scope'] == scope]
        top = max(c['score'] or 0 for c in pool) or 1
        mmr = lambda c: (1 - DIVERSITY) * ((c['score'] or 0) / top) - DIVERSITY * max([sim(c['term'], x['term']) for x in chosen] + [sim(c['term'], t) for t in past] or [0])
        c = max(pool, key=mmr)
        used.add(F.norm(c['term']))
        chosen.append(dict(c, signal=sig, thompson={'signal': {k: round(v, 3) for k, v in draw_s.items()}, 'scope': {k: round(v, 3) for k, v in draw_c.items()}}))
    return chosen, why


def recent_yt(days):
    lim = (today() - datetime.timedelta(days=days)).isoformat()
    return {F.norm(r['term']) for r in F.picks('yt') if r.get('date', '') >= lim and r.get('date') != today().isoformat()}


def past_yt_titles(days):
    """B3(옛 youtube-loop '재탕 확인'): 최근 days일 우리 롱폼 제목(uploads.jsonl, 교체된 줄 뺌)."""
    lim = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=days)).isoformat()
    out = []
    try:
        for l in open(os.path.join(WORK, 'research', 'longform', 'loop', 'uploads.jsonl'), encoding='utf-8'):
            try: r = json.loads(l)
            except ValueError: continue
            if r.get('title') and not r.get('replaced') and (r.get('publishAt') or '') >= lim: out.append(re.sub(r'#\S+', '', r['title']).strip())
    except OSError: pass
    return out


def used_cafe_items():
    """이미 카페 묶음이 만들어진 주제(gen/cafe/out/<item>)는 다시 내지 않는다 — 같은 글 두 번 막기(숫자 규칙 아님)."""
    out = set()
    for r in F.picks('cafe'):
        if r.get('item') and os.path.isdir(os.path.join(GEN, 'cafe', 'out', r['item'])): out.add(F.norm(r['term']))
    return out


def build():
    t0 = time.time(); d = today().isoformat()
    import topics   # DAYS·SEARCH_CAP 그대로 쓰려고(QUERIES는 이 모듈 결과 — 오늘 것은 아직 없으니 topics.py가 씨앗으로 받는다)
    fb = F.collect(); print('되먹임', fb)
    excl = recent_yt(topics.DAYS)          # 검색 창(publishedAfter) 30일 안에 이미 쓴 검색어는 같은 영상만 다시 나온다
    cad = _j(os.path.join(WORK, 'research', 'slots.json'), {}).get('cadence', {})
    n_cafe = len(cad.get('cafe') or [])     # 카페 하루 칸 수(slots.json cadence)
    C, info = candidates(max(N_YT, n_cafe), excl)
    seed = int(today().strftime('%Y%m%d'))
    yt, why_yt = allocate(C, N_YT, 'yt', seed, excl, past_yt_titles(topics.DAYS))
    # 12/17 원론 금지: 카페·블로그 후보에서 원론·길찾기·머리 낱말을 빼고(유튜브 검색어는 경쟁 영상 찾기용이라 그대로), 중급 주제 목록을 맨 앞에
    Cm = {s: [c for c in v if not basic(c['term'])] for s, v in C.items()}
    info['basic_drop'] = sorted({c['term'] for v in C.values() for c in v if basic(c['term'])})
    used = used_cafe_items()
    mid = [dict(m, signal='market', vol=None, score=None, thompson={}) for m in MID_TOPICS if F.norm(m['term']) not in used][:n_cafe]
    cafe, why_cafe = allocate(Cm, n_cafe - len(mid), 'cafe', seed + 1, used | {F.norm(m['term']) for m in mid}, market_only=True)
    cafe = mid + cafe
    blog, why_blog = allocate(Cm, sum(len(v) for v in Cm.values()), 'blog', seed + 2, market_only=True)    # 블로그 칸은 cadence에 없다 → 전체를 줄 세움, 위에서부터 쓴다
    blog = [dict(m, signal='market', vol=None, score=None, thompson={}) for m in MID_TOPICS] + blog
    board = None
    try:
        import naverpost; board = naverpost.board_by_rule
    except Exception as e: print('  게시판 규칙(naverpost.board_by_rule) 못 읽음:', type(e).__name__)
    tomorrow = today() + datetime.timedelta(days=1)
    for i, c in enumerate(cafe):
        c['item'] = f"tf{today().strftime('%m%d')}-{i + 1}"
        c['board'] = board(c['term'], c['scope']) if board else None   # naverpost 제목 규칙 → 없으면 AXIS_BOARD(axis=범위) 그대로
        c['slot_hint'] = f"{tomorrow.isoformat()} {cad['cafe'][i][:2]}" if i < len(cad.get('cafe') or []) else None
        c['argv'] = ['--topic', c['term'], '--item', c['item'], '--query', c['term']] + (['--board', c['board']] if c['board'] else []) + \
                    (['--slot', c['slot_hint']] if c['slot_hint'] else []) + list(c.pop('extra', None) or [])   # extra = 중급 주제의 공식 원문 지정(--dart 등)
    meta = {'date': d, 'made': datetime.datetime.now(KST).isoformat(timespec='minutes'), 'seeds': SEEDS, 'info': info,
            'llm_calls': CALLS, 'sec': round(time.time() - t0), 'candidates': {s: len(v) for s, v in C.items()}}
    _dump(os.path.join(OUT, 'yt_queries.json'), dict(meta, posterior=why_yt, queries=[dict(scope=c['scope'], term=c['term'], signal=c['signal'], vol=c.get('vol'), why=c['why'], thompson=c['thompson']) for c in yt]))
    _dump(os.path.join(OUT, 'cafe_topics.json'), dict(meta, posterior=why_cafe, items=cafe))
    _dump(os.path.join(OUT, 'blog_topics.json'), dict(meta, posterior=why_blog, items=[dict(c, rank=i + 1) for i, c in enumerate(blog)]))
    _dump(os.path.join(OUT, 'candidates.json'), {'date': d, 'candidates': C})
    F.log_picks('yt', [{'date': d, 'term': c['term'], 'scope': c['scope'], 'signal': c['signal']} for c in yt])
    F.log_picks('cafe', [{'date': d, 'term': c['term'], 'scope': c['scope'], 'signal': c['signal'], 'item': c['item']} for c in cafe])
    F.log_picks('blog', [{'date': d, 'term': c['term'], 'scope': c['scope'], 'signal': c['signal']} for c in blog[:n_cafe]])
    return _j(os.path.join(OUT, 'yt_queries.json'), {})


def show():
    for name in ('yt_queries', 'cafe_topics', 'blog_topics'):
        x = _j(os.path.join(OUT, name + '.json'), {})
        print(f"== {name} {x.get('date')} · {x.get('posterior')}")
        for i, c in enumerate((x.get('queries') or x.get('items') or [])[:12]):
            print(f"  {i + 1:2}. [{c['scope']}] {c['term']}  ← {c['signal']} · 월검색 {c.get('vol')} · {c['why'][:70]}")


if __name__ == '__main__':
    if '--show' not in sys.argv[1:]: build()
    show()
