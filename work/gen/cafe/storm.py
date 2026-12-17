# STORM 조사 단계(§3.1 관점 찾기 → §3.2 관점별 질문-답 대화 → 정보표)를 롱폼·카페가 함께 부르는 자리.
#   롱폼: work/gen/fix.py facts_for()가 `from cafe import storm; storm.fill_facts(it, d)`로 부른다(work/gen 기준 import, 12/2 지휘자).
#   카페: work/gen/cafe/run.py가 research()로 같은 조사를 받아 글까지 이어 쓴다.
# 단계 코드는 storm_ko.py(STORM 원 프롬프트 한국어 판), 검색기는 rm.py. 여기서 새로 정한 것은 두 가지뿐이고 출처는 각 줄에:
#   ① 공식 원문 고르기(OFFICIAL 표) ② 숫자 검증 — 숫자는 공식 원문에 있거나, 2차 글 2곳 이상에 같은 값이 있을 때만 사실표에 넣는다.
import datetime, json, os, re, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rm as RMmod
import storm_ko as K

KST = datetime.timezone(datetime.timedelta(hours=9))
FACTS_HEAD = '# 대조\n{note}\n| 원문 | 원값 | 대본 값 | 출처 |\n|---|---|---|---|\n'   # = fix.py FACTS_HEAD 꼴(research/longform/ep/NDX-1/facts.txt)
NUM = re.compile(r'(?<![\w.])-?\d[\d,]*(?:\.\d+)?')   # = work/scriptnum.py NUM (대본 숫자 대조와 같은 기준)

# ① 공식 원문 고르기 — 주제 글자에 낱말이 있으면 그 시계열을 붙인다. 시계열은 기존 편·기존 코드가 쓰던 것만:
#    FRED NASDAQ100(research/longform/ep/NDX-1/facts.txt S1) · FRED SP500(apis.fred) · ECOS 802Y001 KOSPI/KOSDAQ(apis.ecos, 12/3 호출 확인)
#    ECOS 901Y089 아파트 매매 실거래가격지수(한국부동산원 값, ECOS 목록 12/3 확인). 낱말→시계열 대응은 내가 정한 것(임시 — 출처 없음).
OFFICIAL = [
    (r'나스닥|NASDAQ|QQQ', ('fred', 'NASDAQ100', '나스닥100 지수')),
    (r'S&P|에스앤피|SPY|VOO', ('fred', 'SP500', 'S&P500 지수')),
    (r'코스피|KOSPI|KODEX\s?200|코덱스\s?200', ('ecos', '802Y001', 'D', '0001000', '코스피 지수', '19800104')),
    (r'코스닥|KOSDAQ', ('ecos', '802Y001', 'D', '0089000', '코스닥 지수', '19960701')),
    # 12/17 짝 글 'S&P500·나스닥100, 원화로 세면 승자가 바뀔까?': 사실표에 환율이 없어 원화 수익을 못 쓰고 checklist '제목이 본문을 대표' 아니오.
    #   ECOS 731Y001 항목 0000001 = 원/달러 매매기준율(일) — 12/17 apis.ecos 호출로 2015-12-01~2026-12-16 2,719개 값 받음 확인
    (r'원화|환율|환헤지|환노출|달러\s?환산', ('ecos', '731Y001', 'D', '0000001', '원/달러 환율(매매기준율)', '20151201')),
]
APT_REGION = {'서울': '200', '수도권': '300', '경기': 'C00', '인천': '700', '부산': '500', '대구': '600', '광주': '800', '대전': '900',
              '울산': 'A00', '세종': 'B00', '지방': '400'}   # ECOS 901Y089 항목 목록(StatisticItemList, 12/3 확인)
APT_PAT = r'아파트|집값|매매가'
FRED_CYCLE = {'NASDAQ100': 'D', 'SP500': 'D'}          # FRED 시리즈 페이지 Frequency: Daily
CYCLE_RANK = {'D': 0, 'W': 1, 'M': 2, 'Q': 3, 'A': 4}  # ECOS 주기 기호(D·M·Q·A) + 주간 W — 왼쪽일수록 촘촘
PERIOD_WORDS = [(r'일간|일별|실시간|오늘', 'D'), (r'주간|주별|이번\s?주|금주', 'W'), (r'월간|월별|이번\s?달', 'M')]


def data_cycles(text, scope=None):
    """official_for가 이 주제 글자에 붙일 공식 시계열의 주기들(네트워크 안 부름 — 아래 official_for와 같은 낱말 규칙)."""
    out = {FRED_CYCLE[src[1]] if src[0] == 'fred' else src[2] for pat, src in OFFICIAL if re.search(pat, text, re.I)}
    if scope == '부동산' or re.search(APT_PAT, text): out.add('M')   # ECOS 901Y089는 월(M)
    return out


def period_mismatch(text, scope=None):
    """주제가 '주간 아파트값'처럼 자료보다 촘촘한 주기를 말하면 그 까닭(문자열), 맞으면 None.
       12/3 tf1203-1: 주제는 부동산원 주간 동향인데 붙는 자료는 ECOS 월간 → 글이 주간 숫자 없이 '주간'을 말하게 된다."""
    need = [c for pat, c in PERIOD_WORDS if re.search(pat, text)]
    if not need: return None
    have = data_cycles(text, scope)
    fin = min((CYCLE_RANK[c] for c in have), default=None)
    bad = [c for c in need if fin is None or fin > CYCLE_RANK[c]]
    return f"주제 주기 {'·'.join(bad)} · 공식 자료 주기 {'·'.join(sorted(have)) or '없음'}" if bad else None


def official_for(item):
    """item 값에서 공식 원문 문서들을 받아 OfficialRM으로. item에 'dart'·'us'·'fred'·'ecos'가 있으면 그것을 먼저 쓴다."""
    o = RMmod.OfficialRM(); text = ' '.join(str(item.get(k, '')) for k in ('topic', 'clicked_title', 'query'))
    if item.get('dart'):
        c, n, y = item['dart']; o.dart_dividend(c, n, int(y))
        for f in (lambda: o.dart_change_reason(n), lambda: o.kr_dividend_10m(c, n)):   # 12/17 변화 사유·1,000만 원 계산(없으면 안 넣음)
            try: f()
            except Exception as e: print('  공식 원문 실패(배당 사유·1,000만 원):', repr(e)[:120])
        decs = o.dart_decisions(c, n, datetime.datetime.now(KST).year)   # 올해 분기 배당결정 공시(기준일·지급일·1주당 금액)
        # 12/3 사장님 기준: 3분기 4,601원이 1·2분기(372·374원)의 12배인데 '왜'가 글에 없었다. 배당결정 공시엔 사유가 없어서
        #   그 결의일이 적힌 정기보고서 '배당에 관한 사항' 문장을 사실표로 가져온다(공식 출처만). 직전 분기 대비 배수는 코드가 계산.
        o.krx_settlement()   # 매수 기한 근거(한국거래소 T+2 설명) — 12/3 카페 img/02가 경쟁 그림보다 '못함: 매수 기한이 크게'
        if decs:
            o.dart_dividend_reason(c, n, datetime.datetime.now(KST).year, decs[-1][4])
            if len(decs) >= 2:
                (q0, d0, *_), (q1, d1, *_) = decs[-2], decs[-1]
                a, b = int(d0.replace(',', '')), int(d1.replace(',', ''))
                if a: o.add([d for d in o.docs if '배당결정' in d['title']][-1]['url'],
                            f'{n} 직전 분기 대비 배당 변화(파이어맵 계산)',
                            [f'{q1} 1주 {d1}원은 {q0} {d0}원의 약 {b / a:.1f}배(파이어맵 계산)'], kind='계산')
        # 배당 세금: 소득세법 제129조 ①2나 '100분의 14' · 지방세법 제103조의13 '소득세의 100분의 10'(지난 묶음 samdiv1103 출처 줄과 같은 조문)
        o.law_article('소득세법', '제129조', ['배당소득에 대해서는', '그 밖의 배당소득'])
        o.law_article('지방세법', '제103조의13', ['100분의 10'])
        dec = [d for d in o.docs if '배당결정' in d['title']]
        if dec:
            last = dec[-1]; dps = int(re.search(r'보통주 ([\d,]+)원', last['snippets'][0]).group(1).replace(',', ''))
            g = dps * 100; it_ = g * 14 // 100; lt = it_ // 10
            o.add(last['url'], f'{n} 마지막 배당 100주 세금 계산(파이어맵 계산)', [
                f'배당소득 원천징수 14%(소득세법 제129조) + 지방소득세 소득세의 10%(지방세법 제103조의13) = 15.4%',
                f'1주 {dps:,}원 × 100주 = 세전 {g:,}원 · 소득세 14% {it_:,}원 · 지방소득세 {lt:,}원 · 세금 합계 {it_ + lt:,}원 · 세후 {g - it_ - lt:,}원',
                # 12/3 b19~b21: 블로그 checklist '해당하는 보유 주식 수별 계산'이 100주 하나로는 8회 중 7회 아니오, 10주·1,000주 세후 줄을 넣은 판은 4회 모두 예(scratchpad tcl 실측)
                #   → 같은 식(1원 미만 버림)으로 10주·1,000주 세후. '세금 합계' 말은 쓰지 않는다(pack·blog 정규식이 마지막 '세금 합계 … 세후'를 100주 값으로 읽음)
                '같은 계산으로 보유 주식 수별 세후: ' + ' · '.join(f'{n:,}주 {dps * n - dps * n * 14 // 100 - dps * n * 14 // 100 // 10:,}원' for n in (10, 1000)) + '(파이어맵 계산)',
                # 12/17 sam18 끝 판정: 본문 '10주면 세전 46,010원에서 소득세 6,441원과 지방소득세 644원이 빠져 세후 38,925원'(pack 계산 한계 줄, sam13 이해도 판정 때문에 둠)을
                #   checklist가 '사실표에 없는 값'으로 한 회 7개 아니오 → 그 10주 계산을 같은 식 그대로 사실표에도 적는다('세금 합계' 말은 안 씀, 위 주석)
                f'10주 계산: 1주 {dps:,}원 × 10주 = 세전 {dps * 10:,}원 · 소득세 14% {dps * 10 * 14 // 100:,}원 · 지방소득세 {dps * 10 * 14 // 100 // 10:,}원 · 세후 {dps * 10 - dps * 10 * 14 // 100 - dps * 10 * 14 // 100 // 10:,}원(파이어맵 계산)',
                # 12/17 sam20 이해도 판정 미달: 66세 독자가 1,000주 세후를 100주 값×10(3,892,450원)으로 셈 → 1,000주도 같은 식 그대로 사실표에(본문 줄은 pack이 이 값으로)
                f'1,000주 계산: 1주 {dps:,}원 × 1,000주 = 세전 {dps * 1000:,}원 · 소득세 14% {dps * 1000 * 14 // 100:,}원 · 지방소득세 {dps * 1000 * 14 // 100 // 10:,}원 · 세후 {dps * 1000 - dps * 1000 * 14 // 100 - dps * 1000 * 14 // 100 // 10:,}원(파이어맵 계산)',
                '원 단위 처리는 단순 계산(1원 미만 버림)이라 실제 입금액과 몇 원 다를 수 있음'], kind='계산')
    if item.get('us'): o.us_dividend(item['us'])
    for sid, name in item.get('fred', []): o.fred_series(sid, name)
    for stat, cyc, it, name, start in item.get('ecos', []): o.ecos_series(stat, cyc, it, name, start)
    if not o.docs:
        for pat, src in OFFICIAL:
            if re.search(pat, text, re.I):
                try:
                    o.fred_series(src[1], src[2]) if src[0] == 'fred' else o.ecos_series(*src[1:])
                except Exception as e:
                    print('  공식 원문 실패', src[2], type(e).__name__)
        if item.get('scope') == '부동산' or re.search(APT_PAT, text):
            regs = [r for r in APT_REGION if r in text]
            for r in ['전국'] + regs:
                try: o.ecos_series('901Y089', 'M', '100' if r == '전국' else APT_REGION[r], f'아파트 매매 실거래가격지수({r})', '200601')
                except Exception as e: print('  공식 원문 실패', r, type(e).__name__)
    try:   # 옛 담당 장점(CUTOVER D2): 대출 금리(금감원)·서울 구 실거래(국토부) 원천 — 주제 글자에 해당 말이 있을 때만, 실패는 찍고 넘어감
        (os.path.dirname(HERE) in sys.path or sys.path.append(os.path.dirname(HERE))); __import__('legacy.research_src', fromlist=['x']).add_sources(o, text, item.get('scope'))
    except Exception as e: print('  legacy.research_src 예외:', repr(e)[:200])
    return o


def resolve(item, out_dir):
    """fix.py는 item=None으로 부른다 → out_dir/plan.json의 queue_item(plan.py make_plan이 넣음). 문자열이면 주제 그대로."""
    if item is None:
        p = os.path.join(out_dir, 'plan.json')
        item = json.load(open(p, encoding='utf-8')).get('queue_item') if os.path.exists(p) else None
        if not item: raise RuntimeError('fill_facts: item 없음, plan.json queue_item도 없음')
    if isinstance(item, str): item = {'topic': item}
    item = dict(item); item.setdefault('topic', item.get('clicked_title') or item.get('query'))
    return item


def research(item, out_dir):
    """STORM 조사 단계 — engine.py run_knowledge_curation_module 자리. 결과는 out_dir/raw/storm_research.json에 두고 다시 부르면 읽기만."""
    raw = os.path.join(out_dir, 'raw'); os.makedirs(raw, exist_ok=True)
    cf = os.path.join(raw, 'storm_research.json')
    official = official_for(item)
    if os.path.exists(cf):
        c = json.load(open(cf, encoding='utf-8'))
        return official, [(p, t) for p, t in c['convs']], c['related']
    topic = item['topic']
    # §3.1 FindRelatedTopic 자리: 위키 관련 문서 대신 네이버 통합검색 1페이지의 블로그 글(KO_WHY)
    hits = RMmod.naver_search_any(item.get('query') or topic, 10)   # 12/17 문장 꼴 검색어(짝 글 영상 제목)는 결과 0 → 줄인 검색어로(rm.search_terms)
    related = [b for b in (RMmod.blog_post(h['url']) for h in hits if 'blog.naver.com' in h['url']) if b and b['paras']][:3]
    ps = K.personas(topic, related)
    convs = K.curate(topic, ps, RMmod.RM(official, K.D['search_top_k']))
    json.dump({'topic': topic, 'convs': convs, 'related': [{k: r[k] for k in ('url', 'title', 'date', 'chars', 'imgs')} for r in related]},
              open(cf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return official, convs, related


def _nums(s): return {(m.group(0).replace(',', '').lstrip('-').lstrip('0') or '0') for m in NUM.finditer(s)}   # 05 = 5(scriptnum은 Decimal로 같게 본다)


def verify(convs, official):
    """② 숫자 검증(STORM 밖 덧붙임 — 사장님 12/2 '숫자는 원문 출처 없으면 쓰지 않는다'):
    전문가 답 문장마다 숫자를 뽑아 ㉠ 공식 원문 문서에 전부 있으면 그 주소 ㉡ 아니면 2차 글(네이버 결과) 서로 다른 2곳 이상의 조각에 전부 있으면 '2차' 두 주소.
    둘 다 아니면 버린다. 반환 [(문장, 원값 숫자들, 출처 문자열)]."""
    docs = [d for d in official.docs]; sec = {}
    for _, ts in convs:
        for t in ts:
            for r in t['results']:
                if not r.get('official'): sec.setdefault(r['url'], ' '.join(r['snippets']))
    out, seen = [], set()
    for _, ts in convs:
        for t in ts:
            for sent in re.split(r'(?<=[.다요])\s+|\n', K.remove_citations(t['a'])):
                sent = sent.strip(' -*•'); ns = _nums(sent)
                if not ns or len(sent) < 10 or sent in seen: continue
                # 12/3 롱폼 시험(ff_LPsHlB3x_KE): '모은 정보에 없다' 같은 답변 군말, '제 주변' 1인칭, 숫자가 '1'·'3'·'50'(나이)뿐인 문장이 줄로 들어갔다 → 뺀다(내 판단, 출처 없음)
                if re.search(r'모은 정보|포함되어 있지 않|한계와 빈틈|^제 |^다만 ', sent) or not any(len(n.replace('.', '')) >= 3 for n in ns): continue
                seen.add(sent)
                hit = [d['url'] for d in docs if ns <= _nums(' '.join(d['snippets']))]
                if hit: out.append((sent, ns, 'S ' + hit[0])); continue
                h2 = [u for u, s in sec.items() if ns <= _nums(s)]
                if len(h2) >= 2: out.append((sent, ns, '2차 ' + h2[0] + ' · ' + h2[1]))
    return out


def _status(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, headers=RMmod.MUA), timeout=15).status
    except Exception as e: return getattr(e, 'code', type(e).__name__)


def fill_facts(item, out_dir):
    """STORM 조사 → 사실표. 반환: facts.txt 경로(out_dir/facts.txt).
    item: None(out_dir/plan.json queue_item을 읽음) · 큐 항목 dict(clicked_title·query·scope) · 주제 문자열 ·
          dict에 'dart': (corp_code, 이름, 첫해) / 'us': 기호 / 'fred': [(id, 이름)] / 'ecos': [(stat, 주기, 항목, 이름, 시작)]를 주면 그 공식 원문을 쓴다.
    이미 행이 있는 facts.txt는 손대지 않고 그 경로를 돌려준다(사람이 '대본 값'을 채운 표를 덮지 않게)."""
    f = os.path.join(out_dir, 'facts.txt')
    # 사람이 '대본 값' 칸을 하나라도 채운 표만 지킨다. 전부 '대본 전'인 표는 기계가 만든 것이라 새 조사(사유·T+2 등)로 다시 쓴다.
    if os.path.exists(f) and any(l.startswith('| ') and not l.startswith('| 원문') and l.split(' | ')[2:3] != ['대본 전'] for l in open(f, encoding='utf-8')): return f
    item = resolve(item, out_dir)
    official, convs, _ = research(item, out_dir)
    today = datetime.datetime.now(KST).strftime('%Y-%m-%d')
    rows, srcs = [], {}
    def sid(u):
        if u not in srcs: srcs[u] = f'S{len(srcs) + 1}'
        return srcs[u]
    # 공식 원문 줄(숫자가 든 줄마다 한 행). '계산' 문서는 파이어맵이 원문 값으로 계산한 것이라 출처 칸에 '계산'을 붙인다.
    for d in official.docs:
        for ln in d['snippets'][0].split('\n'):
            if not _nums(ln): continue
            label, _, val = ln.partition(': ') if ': ' in ln else (d['title'], '', ln)
            rows.append((label.strip()[:60], (val or ln).strip().replace('|', '/'), f"{sid(d['url'])} {d['url']}" + (' (원문 값으로 계산)' if d['kind'] == '계산' else '')))
    # STORM 대화에서 나온 문장 중 검증된 것
    for sent, ns, src in verify(convs, official):
        kind, us = src.split(' ', 1)
        cite = ' · '.join(f'{sid(u)} {u}' for u in us.split(' · '))
        rows.append((sent[:80].replace('|', '/'), ' · '.join(sorted(ns, key=len)), ('2차 ' if kind == '2차' else '') + cite))
    note = f'STORM 조사 단계(work/gen/cafe/storm.py) {today} · 주제: {item["topic"][:60]} · 대본 값 칸은 대본을 쓴 뒤 채운다 · 2차는 주소 2개'
    with open(f, 'w', encoding='utf-8') as w:
        w.write(FACTS_HEAD.format(note=note))
        for a, b, c in rows: w.write(f'| {a} | {b} | 대본 전 | {c} |\n')
        w.write(f'\n# 올리기 전 확인\n기준일: {today}\n')
        for u, s in srcs.items(): w.write(f'{s} {u} — 다시 열어 봄 {_status(u)}\n')
    return f


if __name__ == '__main__':
    # py -3.12 work/gen/cafe/storm.py <out 폴더> ["주제"]   — 시험용
    sys.stdout.reconfigure(encoding='utf-8')
    a = sys.argv[1:]
    print(fill_facts(a[1] if len(a) > 1 else None, a[0]))
