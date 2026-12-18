# 검색기 — STORM knowledge_storm/rm.py 꼴 그대로: forward(queries, exclude_urls) → [{'url','title','description','snippets'}].
# STORM 원래 검색기(You.com·Bing·Google 등)는 유료 키라 못 쓴다 → 두 갈래로 바꿈(사장님 지시 12/2: kwvol·네이버 공개 검색·공식 통계 원문만).
#   NaverRM    : 네이버 모바일 통합검색 1페이지(공개 페이지, 모바일 UA — 블로그 탭은 금방 막힘, memory naver-scrape-limits)
#   OfficialRM : 공식 원문을 코드로 받아 문서로 만든 것(DART 정기보고서 '배당에 관한 사항' · 야후/나스닥 분배금 — apis.py 기존 부품)
#                계산이 필요한 숫자(해마다 바뀐 폭 등)는 LLM이 하지 않게 코드가 원문 값으로 계산해 '계산' 문서로 넣는다(출처 주소는 원문 그대로).
# 검색 결과 원문은 cache/(gitignore) 에만 둔다 — 공개 저장소에 남의 글 본문을 올리지 않는다.
import datetime, hashlib, html, json, os, re, sys, time, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(os.path.dirname(HERE))
CACHE = os.path.join(HERE, 'cache')
MUA = {'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15 Mobile Safari/604.1'}
OUR_CAFE = 'cafe.naver.com/firemap'
PCUA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}


def _get(u, t=20):
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, hashlib.sha1(u.encode()).hexdigest()[:16] + '.html')
    if os.path.exists(p) and time.time() - os.path.getmtime(p) < 6 * 3600: return open(p, encoding='utf-8').read()
    try:
        s = urllib.request.urlopen(urllib.request.Request(u, headers=MUA), timeout=t).read().decode('utf-8', 'ignore')
    except Exception:
        return ''
    if len(s) > 1000: open(p, 'w', encoding='utf-8').write(s)
    time.sleep(1.2)
    return s


def _txt(x):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]*>?', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x)))).strip()


def _canon(u):
    u = html.unescape(u).split('?art=')[0].split('&tc=')[0]
    return re.sub(r'^https?://m\.', 'https://', u)


def naver_search(q, n=10):
    """통합검색 1페이지 → [{'url','title','description','snippets'}]. 블로그·카페·지식iN·뉴스 글만(사이트 첫 화면 주소는 뺌)."""
    s = _get('https://m.search.naver.com/search.naver?where=m&query=' + urllib.parse.quote(q))
    if not s: return []
    out, seen = [], set()
    # ① AI 브리핑·카드의 JSON 조각 {"title":..,"content":..,"url":..}
    for t, c, u in re.findall(r'"title":"((?:[^"\\]|\\.){4,300})","content":"((?:[^"\\]|\\.){10,800})".{0,1500}?"url":"(https?://[^"]+)"', s):
        try: t, c = json.loads('"' + t + '"'), json.loads('"' + c + '"')
        except Exception: continue
        cu = _canon(u)
        if cu in seen or OUR_CAFE in cu: continue
        seen.add(cu); out.append({'url': cu, 'title': _txt(t), 'description': _txt(c), 'snippets': [_txt(t) + ' — ' + _txt(c)]})
    # ② 결과 목록의 글 주소 + 바로 뒤 본문 미리보기(스크립트·스타일은 빼고 본다)
    s = re.sub(r'<(script|style)\b.*?</\1>', ' ', s, flags=re.S)
    for m in re.finditer(r'<a[^>]+href="(https://(?:m\.)?(?:blog|cafe|kin|n\.news)\.naver\.com/[^"]+)"[^>]*>(.*?)</a>', s, re.S):
        cu = _canon(m.group(1)); t = _txt(m.group(2))
        if cu in seen or OUR_CAFE in cu or len(t) < 8: continue
        if not re.search(r'/\d{5,}|/qna/|/article/|/docs/', cu): continue   # 블로그·카페 첫 화면 주소는 글이 아님
        after = _txt(s[m.end():m.end() + 2500])[:260]
        seen.add(cu); out.append({'url': cu, 'title': t, 'description': after, 'snippets': [t + ' — ' + after]})
    return out[:n]


def search_terms(q):
    """검색어 후보: 그대로 → 문장부호를 띄어쓰기로 → 끝 낱말을 하나씩 뺀 것(두 낱말까지).
    12/17 짝 글: 영상 제목 'S&P500·나스닥100, 원화로 세면 승자가 바뀔까?'를 그대로 검색하면 통합검색 결과 0개 → 경쟁 글 0편 → pack.bench가 죽었다.
    'S&P500 나스닥100 원화'는 12개(같은 날 실측)."""
    out = [q]
    w = re.sub(r'[^\w&%.+\-가-힣]+', ' ', q).split()
    for k in range(len(w), 1, -1): out.append(' '.join(w[:k]))
    return list(dict.fromkeys(x for x in out if x.strip()))


def naver_search_any(q, n=10):
    """naver_search를 search_terms 순서로 — n개가 찰 때까지 앞 검색어 결과부터 모은다(같은 주소는 한 번).
    첫 검색어로 n개가 나오면 예전과 같다. 12/17 짝 글: 줄인 검색어 첫 결과는 2개뿐이라 경쟁 글 3편(research_gate.cafe_bench_check)에 못 미쳤다."""
    out, seen = [], set()
    for t in search_terms(q):
        for r in naver_search(t, n):
            if r['url'] not in seen: seen.add(r['url']); out.append(r)
        if len(out) >= n: break
    return out[:n]


def bigrams(s):
    s = re.sub(r'\s+', '', s.lower())
    return {s[i:i + 2] for i in range(len(s) - 1)}


def overlap(q, d):
    a, b = bigrams(q), bigrams(d)
    return len(a & b) / (len(a) or 1)


class OfficialRM:
    def __init__(self): self.docs = []

    def add(self, url, title, lines, kind='원문'):
        self.docs.append({'url': url, 'title': title, 'description': kind, 'snippets': ['\n'.join(lines)], 'official': True, 'kind': kind})

    def forward(self, q, k):
        sc = sorted(((overlap(q, d['title'] + ' ' + d['snippets'][0]), i) for i, d in enumerate(self.docs)), reverse=True)
        return [self.docs[i] for s, i in sc[:k] if s > 0]

    # ── DART 정기보고서 '배당에 관한 사항'(opendart alotMatter) ──
    def dart_dividend(self, corp_code, name, first_year, last_year=None):
        sys.path.insert(0, WORK); import apis
        k = apis.key('dart')
        if not k: raise RuntimeError('dart 키 파일 없음')
        last_year = last_year or time.localtime().tm_year
        series = {}   # 연도 → (보통주 주당 현금배당금, 배당성향, 시가배당률, 보고서, 접수번호)
        reps = [(y, '11011') for y in range(first_year, last_year)] + [(last_year, r) for r in ('11014', '11012', '11013')]
        RN = {'11011': '사업보고서', '11014': '3분기보고서', '11012': '반기보고서', '11013': '1분기보고서'}
        got_last = False
        for y, r in reps:
            if y == last_year and got_last: break
            u = f'https://opendart.fss.or.kr/api/alotMatter.json?crtfc_key={k}&corp_code={corp_code}&bsns_year={y}&reprt_code={r}'
            try: d = json.load(urllib.request.urlopen(u, timeout=20))
            except Exception: continue
            if d.get('status') != '000' or not d.get('list'): continue
            rows = d['list']; rc = rows[0].get('rcept_no', ''); stlm = rows[0].get('stlm_dt', '')
            link = 'https://dart.fss.or.kr/dsaf001/main.do?rcpNo=' + rc
            lines = [f'{name} {y}년 {RN[r]}(결산 기준일 {stlm}, DART 접수번호 {rc}) 배당에 관한 사항 — 당기({y}) · 전기({y - 1}) · 전전기({y - 2})']
            for x in rows:
                if x.get('thstrm', '-') == '-' and x.get('frmtrm', '-') == '-': continue
                knd = f" {x['stock_knd']}" if x.get('stock_knd') not in (None, '', '-') else ''
                lines.append(f"{x['se']}{knd}: 당기 {x.get('thstrm')} · 전기 {x.get('frmtrm')} · 전전기 {x.get('lwfr')}")
            self.add(link, f'{name} {y}년 {RN[r]} 배당에 관한 사항(DART)', lines)
            def val(se, knd='보통주'):
                for x in rows:
                    if x['se'].startswith(se) and (x.get('stock_knd') in (knd, '-', None, '')): return x.get('thstrm')
            series[y] = (val('주당 현금배당금'), val('(연결)현금배당성향'), val('현금배당수익률'), RN[r], rc, link, stlm)
            if y == last_year: got_last = True
        self.series = series
        # 계산 문서 — 원문 값으로만(바뀐 폭·배수). 사람 손 계산 대신 코드(LLM에게 계산을 맡기지 않는다).
        ys = sorted(y for y in series if series[y][0] not in (None, '-'))
        num = lambda v: int(str(v).replace(',', ''))
        lines = [f'{name} 보통주 1주당 현금배당금 해마다(DART 정기보고서 당기 값, 파이어맵 계산은 아래 차이·배수만):']
        for y in ys:
            dps, po, yl, rn, rc, _, stlm = series[y]
            lines.append(f'{y}년({rn}, 결산 기준일 {stlm}까지): 1주 {dps}원 · 연결 배당성향 {po}% · 시가배당률 {yl}%' if rn == '사업보고서'
                         else f'{y}년 {stlm}까지 누적({rn}): 1주 {dps}원 · 연결 배당성향 {po}%')
        for a, b in zip(ys, ys[1:]):
            va, vb = num(series[a][0]), num(series[b][0])
            note = f'({b}년은 {series[b][6]}까지 누적)' if series[b][3] != '사업보고서' else ''
            lines.append(f'{a}년 → {b}년: {va:,}원 → {vb:,}원, {vb - va:+,}원 ({(vb / va - 1) * 100:+.1f}%){note}')
        if len(ys) >= 2:
            a, b = ys[0], ys[-1]; va, vb = num(series[a][0]), num(series[b][0])
            lines.append(f'{a}년 {va:,}원 대비 {b}년 {vb:,}원은 {vb / va:.1f}배' + (f'({b}년은 {series[b][6]}까지 누적)' if series[b][3] != '사업보고서' else ''))
            for n in (100, 1000):
                for y in ys[-3:]:
                    lines.append(f'{y}년 1주 {num(series[y][0]):,}원 × {n:,}주 = 세전 {num(series[y][0]) * n:,}원')
        self.add(series[ys[-1]][5], f'{name} 1주당 배당금 해마다 표(DART 값으로 파이어맵 계산)', lines, kind='계산')
        return series

    # 12/17 dry(tf1217-3) checklist '가장 크게 오르거나 내린 변화를 회사가 공시한 이유로 답하는가'(2020→2021 2,994→1,444원)가 아니오 —
    #   이유는 그 높았던 해 사업보고서 '6. 배당에 관한 사항'에 있다(2020년 사업보고서: '잔여 재원 10.7조원을 특별 배당금 성격으로 2020년 기말 정규 배당에 더해').
    #   온전한 해(사업보고서)끼리 바뀐 폭이 가장 큰 쌍의 높은 해 보고서에서 '특별·잔여 재원' 문장만 그대로 가져온다. 없으면 아무것도 넣지 않는다(이유를 짓지 않음).
    def dart_change_reason(self, name):
        S = getattr(self, 'series', None) or {}
        num = lambda v: int(str(v).replace(',', ''))
        ys = sorted(y for y in S if S[y][0] not in (None, '-') and S[y][3] == '사업보고서')
        pairs = [(abs(num(S[b][0]) / num(S[a][0]) - 1), a, b) for a, b in zip(ys, ys[1:]) if num(S[a][0])]
        if not pairs: return None
        ch, a, b = max(pairs)
        if ch < 0.3: return None
        hi = a if num(S[a][0]) > num(S[b][0]) else b
        rc, link = S[hi][4], S[hi][5]
        # 12/17 sam19: DART가 연결을 끊어(ConnectionResetError 10054) 사유 문서가 빠졌고 고정 질문 '가장 큰 변화의 이유' 아니오 — 지난 사업보고서 원문은 바뀌지 않으므로
        #   한 번 가져온 문장은 cache/dart_reason_<접수번호>.json에 두고 다음부터 그것을 쓴다(가져온 원문 그대로)
        cf = os.path.join(CACHE, f'dart_reason_{rc}.json')
        if os.path.exists(cf):
            c = json.load(open(cf, encoding='utf-8')); self.add(link, c['title'], c['lines']); return c['lines'][1:]
        page = None
        for _ in range(2):
            try: page = urllib.request.urlopen(urllib.request.Request(link, headers=PCUA), timeout=20).read().decode('utf-8', 'ignore'); break
            except Exception: time.sleep(3)
        if not page: return None
        for t, r, dcm, ele, off, ln, dtd in re.findall(r"\['text'\]\s*=\s*\"([^\"]+)\";.*?\['rcpNo'\]\s*=\s*\"(\d+)\";.*?\['dcmNo'\]\s*=\s*\"(\d+)\";.*?\['eleId'\]\s*=\s*\"(\d+)\";"
                                                       r".*?\['offset'\]\s*=\s*\"(\d+)\";.*?\['length'\]\s*=\s*\"(\d+)\";.*?\['dtd'\]\s*=\s*\"([^\"]+)\";", page, re.S):
            if '배당에 관한 사항' not in t: continue
            try: v = urllib.request.urlopen(urllib.request.Request(f'https://dart.fss.or.kr/report/viewer.do?rcpNo={r}&dcmNo={dcm}&eleId={ele}&offset={off}&length={ln}&dtd={dtd}',
                                                                   headers=PCUA), timeout=20).read().decode('utf-8', 'ignore')
            except Exception: continue
            hit = [x.strip() for x in re.split(r'(?<=다\.)\s+', _txt(v)) if re.search(r'특별|잔여 ?재원', x) and str(hi) in x and len(x) < 400]
            if not hit: continue
            nb = [y for y in (hi - 1, hi + 1) if y in ys]   # 높았던 해 앞뒤(오름·내림 둘 다 같은 사유)
            chg = ' · '.join(f'{min(y, hi)}년 {num(S[min(y, hi)][0]):,}원 → {max(y, hi)}년 {num(S[max(y, hi)][0]):,}원' for y in nb)
            title = f'{name} {hi}년 배당이 앞뒤 해보다 컸던 사유({hi}년 사업보고서 6. 배당에 관한 사항, DART)'
            lines = [f'{name} {hi}년 사업보고서(DART 접수번호 {rc}) 6. 배당에 관한 사항 원문 문장 — {chg}'] + hit
            self.add(link, title, lines)
            try: os.makedirs(CACHE, exist_ok=True); json.dump({'title': title, 'lines': lines}, open(cf, 'w', encoding='utf-8'), ensure_ascii=False)
            except Exception: pass
            return hit
        return None

    # 12/17 dry(tf1217-3) checklist '50대 독자 맥락에 맞는 활용 정보와 비교'가 시가배당률 두 줄로는 아니오 — 넣은 돈 → 받는 돈(us_dividend와 같은 꼴).
    #   마지막 사업보고서 1주 배당금 ÷ 최근 종가(Yahoo chart meta, 종목코드는 DART 기업개황) = 배당률, 1,000만 원어치 × 배당률. '세후' 말은 넣지 않는다 — pack이 '세후'가 든 첫 계산 문서를 100주 세금 계산으로 읽는다(12/17 sam9: 그림 02가 연도표로 바뀌어 img_text 걸림).
    def kr_dividend_10m(self, corp_code, name):
        sys.path.insert(0, WORK); import apis
        S = getattr(self, 'series', None) or {}
        num = lambda v: int(str(v).replace(',', ''))
        full = sorted(y for y in S if S[y][0] not in (None, '-') and S[y][3] == '사업보고서')
        if not full: return None
        try:
            sc = apis._j(f'https://opendart.fss.or.kr/api/company.json?crtfc_key={apis.key("dart")}&corp_code={corp_code}', t=20).get('stock_code', '').strip()
            ch = None
            for sfx in ('.KS', '.KQ'):
                try: ch = apis._j(f'https://query1.finance.yahoo.com/v8/finance/chart/{sc}{sfx}?range=10d&interval=1d', t=25)['chart']['result'][0]; break
                except Exception: continue
            # 12/17 순돌이: 장중 값(regularMarketPrice)은 글 만들 때와 checklist 잴 때 달라져(178,400원 vs 그때 값) '본문 숫자가 사실표와 일치' 아니오 → 오늘(KST) 앞의 마지막 일봉 종가(하루 내내 같은 값)
            off = ch['meta'].get('gmtoffset', 32400); today = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(seconds=off)).strftime('%Y-%m-%d')
            bars = [(datetime.datetime.fromtimestamp(t + off, datetime.timezone.utc).strftime('%Y-%m-%d'), c) for t, c in zip(ch['timestamp'], ch['indicators']['quote'][0]['close']) if c]
            pd, px = [b for b in bars if b[0] < today][-1]; px = float(round(px))
        except Exception as e:
            print('  종가 못 받음(1,000만 원 계산 뺌):', repr(e)[:120]); return None
        y1 = full[-1]; d1 = num(S[y1][0]); r = d1 / px; g = 1000 * r
        lines = [f'{name} 종가 {pd} {px:,.0f}원(Yahoo Finance, 종목코드 {sc})',
                 f'{name} {y1}년 1주 배당금 {d1:,}원(사업보고서) ÷ 종가 {px:,.0f}원 = 배당률 {r * 100:.2f}%',
                 f'{name} 1,000만 원어치면 {y1}년 배당 기준 연 {g:.1f}만 원(세전, 파이어맵 계산)']
        last = max(S)
        if last > y1 and S[last][0] not in (None, '-'):
            d2 = num(S[last][0]); g2 = 1000 * d2 / px
            _d = S[last][6]; _d = f'{int(_d[5:7])}월 {int(_d[8:10])}일' if re.match(r'\d{4}-\d\d-\d\d', _d or '') else _d
            lines.append(f'{name} 1,000만 원어치면 {last}년 {_d}까지 누적 1주 {d2:,}원 기준 {g2:.1f}만 원(세전, 파이어맵 계산)')
            # 12/17 checklist 합집합 '숫자가 사실표에 근거' — 본문의 비교 배수(올해 누적 ÷ 지난해)도 사실표에 계산으로 둔다
            if round(g, 1) > 0: lines.append(f'{name} {last}년 {_d}까지 누적 배당은 {y1}년 배당의 약 {round(g2, 1) / round(g, 1):.1f}배(파이어맵 계산)')
            # 12/18 코디네이터: checklist '50대 독자 맥락의 실용 예시' 아니오(소제목 '1,000만 원어치면…' 인용) — 1,000만 원 × 배당률은 살 수 없는 소수 주(57.47주) 값이라
            #   실제로 살 수 있는 주 수(내림)와 그 주 수의 누적 배당(세전), 본문 100주 예시가 지금 종가로 얼마어치인지를 계산해 둔다
            n = int(10_000_000 // px)
            if n > 0:
                lines.append(f'{name} 1,000만 원이면 종가 {px:,.0f}원 기준 {n}주({n * px / 10000:,.1f}만 원)를 살 수 있음(파이어맵 계산)')
                # sam56 understand 미달: 독자가 '세전 294,085원에서 15.4%를 빼면 248,796원인데 글은 248,797원'(소득세·지방세를 따로 버림한 값)을 계산 오류로 짚음
                #   → 문장이 말하는 '같은 15.4% 식' 그대로 세금 = 세전 × 15.4%(1원 미만 버림). 100주 줄(460,100원)은 두 방식이 같은 값
                g3 = n * d2; tx3 = g3 * 154 // 1000   # 12/18 실용 예시: 50대 독자에게는 세후가 실제 돈
                lines.append(f'{name} {n}주 × {last}년 {_d}까지 누적 1주 {d2:,}원 = 세전 {g3:,}원 · 같은 15.4% 식 세후 {g3 - tx3:,}원(배당은 여러 번 나눠 받아 몇 원 다를 수 있음, 파이어맵 계산)')
                lines.append(f'{name} 100주는 종가 {px:,.0f}원 기준 {100 * px / 10000:,.0f}만 원어치(파이어맵 계산)')
        self.add(f'https://finance.yahoo.com/quote/{sc}.KS', f'{name} 1,000만 원어치 배당(파이어맵 계산)', lines, kind='계산')
        return lines

    # ── DART 거래소공시 '현금ㆍ현물배당결정'(분기마다 1주당 배당금·배당기준일·지급 예정일) — opendart list.json으로 찾고 dart.fss.or.kr 뷰어 표를 읽는다 ──
    #    (document.xml은 거래소공시(접수번호 8…)에 없어 뷰어 HTML을 읽음, 12/3 확인. 뷰어는 EUC-KR.)
    def dart_decisions(self, corp_code, name, year):
        sys.path.insert(0, WORK); import apis
        k = apis.key('dart')
        u = f'https://opendart.fss.or.kr/api/list.json?crtfc_key={k}&corp_code={corp_code}&bgn_de={year}0101&end_de={year}1231&pblntf_ty=I&page_count=100'
        try: L = [x for x in json.load(urllib.request.urlopen(u, timeout=20)).get('list', []) if '배당결정' in x['report_nm']]
        except Exception: return []
        out = []
        for x in sorted(L, key=lambda x: x['rcept_no']):
            rc = x['rcept_no']; link = 'https://dart.fss.or.kr/dsaf001/main.do?rcpNo=' + rc
            try: page = urllib.request.urlopen(urllib.request.Request(link, headers=PCUA), timeout=20).read().decode('utf-8', 'ignore')   # 모바일 UA면 다른 쪽이 와서 문서 번호가 없다
            except Exception: continue
            m = re.search(r'viewDoc\("(\d+)",\s*"(\d+)"', page)
            if not m: continue
            try:
                v = urllib.request.urlopen(urllib.request.Request(f'https://dart.fss.or.kr/report/viewer.do?rcpNo={rc}&dcmNo={m.group(2)}&eleId=0&offset=0&length=0&dtd=HTML',
                                                                  headers=PCUA), timeout=20).read().decode('cp949', 'ignore')
            except Exception: continue
            cells = []
            for r in re.findall(r'<tr[^>]*>(.*?)</tr>', v, re.S):
                c = [_txt(c) for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, re.S)]
                cells.append([c for c in c if c])
            def get(label, kind=None):
                for i, c in enumerate(cells):
                    if c and label in c[0]:
                        if kind is None: return c[-1]
                        for cc in cells[i:i + 3]:
                            if kind in ' '.join(cc[:-1]): return cc[-1]
                return None
            dps, dpsp = get('1주당 배당금', '보통주'), get('1주당 배당금', '종류주')
            base, pay, board = get('배당기준일'), get('지급 예정'), get('이사회결의일')
            # 12/3 v12: 3분기 4,601원이 정기인지 특별인지 독자 셋 중 둘이 헷갈림(understand.md) — 공시 원문 '배당구분'·'배당금총액'·'시가배당률' 칸을 그대로 싣는다
            kind_, yl, ylp, tot = get('배당구분'), get('시가배당률', '보통주'), get('시가배당률', '종류주'), get('배당금총액')
            if not dps: continue
            q = {'03': '1분기', '06': '2분기', '09': '3분기', '12': '4분기(결산)'}.get((base or '----------')[5:7], '')
            md = lambda d: f'{d}({int(d[5:7])}월 {int(d[8:10])}일)' if d and re.match(r'\d{4}-\d\d-\d\d', d) else (d or '-')
            lines = [f'{name} 현금ㆍ현물배당결정(DART {x["rcept_dt"][:4]}-{x["rcept_dt"][4:6]}-{x["rcept_dt"][6:]} 공시, 접수번호 {rc}) {q}',
                     f'1주당 배당금 보통주 {dps}원 · 종류주(우선주) {dpsp or "-"}원',
                     f'배당기준일 {md(base)} · 배당금 지급 예정일 {md(pay)} · 이사회결의일 {md(board)}'
                     + (f' · 조회일 {datetime.date.today()} 기준 지급 예정일이 이미 지났음(실제 입금은 각자 계좌 확인)' if pay and pay[:10] < str(datetime.date.today()) else ''),
                     f'{q} 1주 {dps}원 × 100주 = 세전 {int(dps.replace(",", "")) * 100:,}원(파이어맵 계산)']
            if kind_ or yl: lines.append(f'배당구분 {kind_ or "-"}(공시 원문 칸) · 시가배당률 보통주 {yl or "-"}% · 종류주(우선주) {ylp or "-"}%')
            # 12/17 순돌이: checklist '분기 배당을 정규 분기 배당액과 구분' — 공시 원문 전체에 '특별'·'정규'가 있는지(없으면 1주 기준 정규·특별 몫이 공시에 없다는 사실)
            vt = _txt(v); lines.append('공시 원문에 정규·특별 배당 구분 ' + ('있음' if re.search(r'특별|정규', vt) else '없음(1주 기준 정규·특별 몫을 나누어 적지 않음)'))
            if tot and re.fullmatch(r'[\d,]+', tot):
                t = int(tot.replace(',', '')); lines.append(f'배당금총액 {tot}원' + (f'(약 {round(t / 1e12)}조 원, 파이어맵 계산)' if t >= 1e12 else ''))
            self.add(link, f'{name} {(base or str(year))[:4]}년 {q} 현금ㆍ현물배당결정(DART)', lines)
            out.append((q, dps, base, pay, board))
        return out

    KRX_EXDIV = 'https://global.krx.co.kr/contents/GLB/06/0602/0602010204/GLB0602010204T1.jsp'
    def krx_settlement(self):
        """매수 기한 근거: 한국거래소 공식 누리집(Global KRX) 'Ex-dividends·Ex-rights' 설명의 T+2 문장을 원문 그대로 + 그 문장만으로 옮긴 한국어 한 줄.
        12/3 확인: law.krx.co.kr(규정 원문)은 응답 없음, 특일정보(공휴일) API는 키 미신청 403 → 날짜 계산(휴장일)은 하지 않고 규칙만 싣는다."""
        try: v = urllib.request.urlopen(urllib.request.Request(self.KRX_EXDIV, headers=PCUA), timeout=20).read().decode('utf-8', 'ignore')
        except Exception: return None
        t = _txt(v)
        hit = [s.strip() for s in re.split(r'(?<=\.)\s+', t) if 'T+2' in s or '2 days before the book closing date' in s]
        if not any('T+2' in s for s in hit): return None
        self.add(self.KRX_EXDIV, '한국거래소 결제일(T+2)·배당락 설명(Global KRX, 매수 기한 근거)',
                 [f'한국거래소 원문: {s}' for s in hit] +
                 ['위 원문을 옮긴 것: 보통거래는 산 날을 포함해 3영업일째(T+2)에 결제되므로, 배당기준일에 주주로 오르려면 기준일 2영업일 전까지 사야 하고 '
                  '기준일 하루 전 영업일부터는 배당락(그날 산 주식은 배당 없음)이다. 휴장일에 따라 실제 날짜는 달라진다'])
        return hit

    def dart_dividend_reason(self, corp_code, name, year, board):
        """배당결정 공시 11번(기타 투자판단)은 상투문뿐이라 '왜 이만큼'이 없다(12/3 20261029800101 원문 확인).
        이사회결의일 뒤에 낸 정기보고서 '6. 배당에 관한 사항'에서 그 결의일이 들어간 문장을 그대로 가져온다 — 회사가 공시한 사유만, 말은 짓지 않는다.
        없으면 아무것도 넣지 않는다."""
        m = re.match(r'(\d{4})-(\d\d)-(\d\d)', board or '')
        if not m: return None
        day = f'{int(m.group(1))}년 {int(m.group(2))}월 {int(m.group(3))}일'
        sys.path.insert(0, WORK); import apis
        k = apis.key('dart')
        u = f'https://opendart.fss.or.kr/api/list.json?crtfc_key={k}&corp_code={corp_code}&bgn_de={board.replace("-", "")[:8]}&end_de={year}1231&pblntf_ty=A&page_count=100'
        try: L = json.load(urllib.request.urlopen(u, timeout=20)).get('list', [])
        except Exception: return None
        for x in sorted(L, key=lambda x: x['rcept_no'], reverse=True):
            rc = x['rcept_no']; link = 'https://dart.fss.or.kr/dsaf001/main.do?rcpNo=' + rc
            try: page = urllib.request.urlopen(urllib.request.Request(link, headers=PCUA), timeout=20).read().decode('utf-8', 'ignore')
            except Exception: continue
            for t, r, dcm, ele, off, ln, dtd in re.findall(r"\['text'\]\s*=\s*\"([^\"]+)\";.*?\['rcpNo'\]\s*=\s*\"(\d+)\";.*?\['dcmNo'\]\s*=\s*\"(\d+)\";.*?\['eleId'\]\s*=\s*\"(\d+)\";"
                                                           r".*?\['offset'\]\s*=\s*\"(\d+)\";.*?\['length'\]\s*=\s*\"(\d+)\";.*?\['dtd'\]\s*=\s*\"([^\"]+)\";", page, re.S):
                if '배당에 관한 사항' not in t: continue
                try: v = urllib.request.urlopen(urllib.request.Request(f'https://dart.fss.or.kr/report/viewer.do?rcpNo={r}&dcmNo={dcm}&eleId={ele}&offset={off}&length={ln}&dtd={dtd}',
                                                                       headers=PCUA), timeout=20).read().decode('utf-8', 'ignore')
                except Exception: continue
                sents = [s.strip() for s in re.split(r'(?<=다\.)\s+', _txt(v))]
                hit = [s for s in sents if day in s and len(s) < 400]
                if not hit: continue
                self.add(link, f'{name} 배당 사유({x["report_nm"].strip()} 6. 배당에 관한 사항, DART)',
                         [f'{name} {x["report_nm"].strip()}(DART {x["rcept_dt"][:4]}-{x["rcept_dt"][4:6]}-{x["rcept_dt"][6:]} 공시, 접수번호 {rc}) 6. 배당에 관한 사항 원문 문장'] + hit)
                return hit
        return None

    # ── 법령 조문(국가법령정보센터 웹 — work/lawweb.py 기존 부품 그대로 부름). 낱말이 든 줄만 문서로 ──
    def law_article(self, law, jo, words):
        import subprocess
        os.makedirs(CACHE, exist_ok=True)
        f = os.path.join(CACHE, f'law_{law}_{jo}.txt')
        if not (os.path.exists(f) and time.time() - os.path.getmtime(f) < 24 * 3600):
            subprocess.run([sys.executable, os.path.join(WORK, 'lawweb.py'), law, jo, f], capture_output=True, timeout=240)
        if not os.path.exists(f): return None
        t = open(f, encoding='utf-8').read()
        ef = (re.search(r'\[시행 [^\]]+\]', t) or [''])[0]
        body = [l.strip() for l in t.splitlines() if l.strip() and not l.startswith('#')]
        keep = [l for l in body if any(w in l for w in words)][:6]
        url = 'https://www.law.go.kr/' + urllib.parse.quote(f'법령/{law}/{jo}')
        self.add(url, f'{law} {jo} {ef}(국가법령정보센터)', [f'{law} {jo} {ef}'] + [l[:300] for l in keep])
        return keep

    # ── 미국 ETF·종목 분배금(apis.dividends: 나스닥 → 야후 chart events=div) ──
    def us_dividend(self, symbol, years=10):
        sys.path.insert(0, WORK); import apis
        rows = apis.dividends(symbol, years)
        if not rows: raise RuntimeError(f'{symbol} 분배금 못 받음')
        url = f'https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range={years}y&interval=1d&events=div'
        self.add(url, f'{symbol} 분배금 이력(배당락일·1주 달러)', [f'{symbol} 배당락일 {d} 1주 {a} 달러' for d, a in rows])
        by = {}
        for d, a in rows: by.setdefault(int(d[:4]), []).append(a)
        lines = [f'{symbol} 해마다 1주 분배금 합계(배당락일 기준, 파이어맵 계산):'] + [f'{y}년 {len(v)}번 합계 {sum(v):.4f}달러' for y, v in sorted(by.items())]
        self.add(url, f'{symbol} 해마다 분배금 합계(파이어맵 계산)', lines, kind='계산')
        # 12/17 dry(tf1217-1): 경쟁 대표 그림('월 30만 원 10년 적립 → 세후 월 13.7만 원')에 1주 달러 값 표지가 3번 중 3번 '못함 — 독자가 받을 금액이 안 보임'.
        #   독자 질문(넣은 돈 → 받는 돈)을 원문 값으로만: 마지막 온전한 해 1주 합계 ÷ 최근 종가(Yahoo chart meta) = 분배율, 1,000만 원어치 × 분배율.
        #   환율은 사고 받는 때가 같다고 보면 지워진다(원 → 달러 → 원) — 세금·환율 변동은 넣지 않고 '세전·환율 그대로'라고만 적는다
        mx = max(len(v) for v in by.values()); full = [y for y, v in sorted(by.items()) if len(v) == mx]
        try:
            m = apis._j(f'https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range=5d&interval=1d', t=25)['chart']['result'][0]['meta']
            px = float(m['regularMarketPrice']); pd = datetime.datetime.fromtimestamp(m['regularMarketTime'] + m.get('gmtoffset', 0), datetime.timezone.utc).strftime('%Y-%m-%d')
        except Exception as e:
            px = None; print('  종가 못 받음(1,000만 원 계산 뺌):', repr(e)[:120])
        if full and px:
            y1 = full[-1]; t1 = sum(by[y1]); r = t1 / px
            self.add(url, f'{symbol} 1,000만 원어치 분배금(파이어맵 계산)',
                     [f'{symbol} 종가 {pd} {px:.2f}달러(Yahoo Finance)',
                      f'{symbol} {y1}년 1주 분배금 합계 {t1:.4f}달러 ÷ 종가 {px:.2f}달러 = 분배율 {r * 100:.2f}%',
                      f'{symbol} 1,000만 원어치면 {y1}년 분배금 기준 연 {r * 1000:.1f}만 원(세전, 환율이 그대로라고 볼 때, 파이어맵 계산)'], kind='계산')
        self.series = {y: (round(sum(v), 4),) for y, v in by.items()}
        return by


    # ── 지수·가격지수 시계열(FRED·ECOS — apis.py 기존 부품). 계산은 코드가 원문 값으로만: 최근 값·기간 최고·최고 대비·최고 뒤 최저·1년 전 대비 ──
    def index_series(self, name, rows, url, src):
        """rows = [(날짜 'YYYY-MM-DD' 또는 'YYYYMM', 값 float)] 오름차순. 원문 값 문서 1개 + 계산 문서 1개."""
        rows = [(d, v) for d, v in rows if v is not None]
        if len(rows) < 2: raise RuntimeError(f'{name} 값 없음')
        fmt = lambda v: f'{v:,.2f}'
        last_d, last_v = rows[-1]; first_d, first_v = rows[0]
        hi_d, hi_v = max(rows, key=lambda r: r[1])
        after = [r for r in rows if r[0] >= hi_d]; lo_d, lo_v = min(after, key=lambda r: r[1])
        key = lambda d: int(d.replace('-', '')[:6]) if len(d.replace('-', '')) == 6 else int(d.replace('-', ''))
        monthly = len(last_d.replace('-', '')) == 6
        back = (key(last_d) - 100) if monthly else (key(last_d) - 10000)
        ago = [r for r in rows if key(r[0]) <= back]
        self.add(url, f'{name} 원문 값({src})', [f'{name} {d} {fmt(v)}' for d, v in rows[-15:]] +
                 [f'{name} 기간 첫 값 {first_d} {fmt(first_v)}', f'{name} 기간 최고 {hi_d} {fmt(hi_v)}'])
        lines = [f'{name} {first_d}~{last_d} {len(rows):,}개 값({src}) — 파이어맵 계산:',
                 f'마지막 값 {last_d} {fmt(last_v)}',
                 f'기간 최고 {hi_d} {fmt(hi_v)} · 마지막 값은 최고 대비 {(last_v / hi_v - 1) * 100:+.1f}%',
                 f'최고 뒤 가장 낮은 값 {lo_d} {fmt(lo_v)} · 최고 대비 {(lo_v / hi_v - 1) * 100:+.1f}%']
        if ago:
            a_d, a_v = ago[-1]
            lines.append(f'1년 전 {a_d} {fmt(a_v)} → 마지막 값 {(last_v / a_v - 1) * 100:+.1f}%')
        self.add(url, f'{name} 최고·최근·1년 변화(파이어맵 계산)', lines, kind='계산')
        self.series = {'last': (last_d, last_v), 'high': (hi_d, hi_v), 'low_after_high': (lo_d, lo_v)}
        return rows

    def fred_series(self, sid, name):
        sys.path.insert(0, WORK); import apis
        rows = sorted((d, float(v)) for d, v in apis.fred(sid, 20000))
        return self.index_series(name, rows, f'https://fred.stlouisfed.org/series/{sid}', f'FRED {sid}')

    def ecos_series(self, stat, cycle, item, name, start):
        sys.path.insert(0, WORK); import apis
        end = time.strftime('%Y%m%d' if cycle == 'D' else '%Y%m')
        raw = apis.ecos(stat, cycle, start, end, item, n=100000)
        f = (lambda t: f'{t[:4]}-{t[4:6]}-{t[6:]}') if cycle == 'D' else (lambda t: t)
        rows = sorted((f(t), float(v)) for t, v, _ in raw if v not in (None, ''))
        return self.index_series(name, rows, 'https://ecos.bok.or.kr/', f'한국은행 ECOS {stat} 항목 {item}')


class RM:
    """STORM TopicExpert가 부르는 검색기: 질문 하나의 검색어들 → 결과 목록(공식 문서 먼저, 그다음 네이버)."""
    def __init__(self, official, k=3):
        self.official, self.k, self.log = official, k, []

    def forward(self, queries, exclude_urls=()):
        out, seen = [], set(exclude_urls)
        for q in queries:
            for r in self.official.forward(q, self.k) + naver_search(q, self.k):
                if r['url'] + r['title'] in seen: continue
                seen.add(r['url'] + r['title']); out.append(r)
            self.log.append(q)
        return out


def blog_post(u):
    """경쟁 글 한 편(공개 모바일 페이지) → 제목·문단·사진 수·대표 그림 주소. 관점 찾기(§3.1)와 bench.md에 쓴다. 원문은 cache에만."""
    m = re.search(r'blog\.naver\.com/([A-Za-z0-9_-]+)/(\d+)', u)
    if not m: return None
    p = _get(f'https://m.blog.naver.com/{m.group(1)}/{m.group(2)}', 25)
    if not p: return None
    i = p.find('se-main-container'); body = p[i:] if i > 0 else p
    j = body.find('post_footer'); body = body[:j] if j > 0 else body
    paras = [_txt(x) for x in re.findall(r'<p class="se-text-paragraph[^>]*>(.*?)</p>', body, re.S)]
    paras = [x for x in paras if x and x != '​']
    ti = re.search(r'<meta property="og:title" content="([^"]*)"', p)
    og = re.search(r'<meta property="og:image" content="([^"]*)"', p)
    dt = re.search(r'"(?:addDate|publishDate)"\s*:\s*"?(\d{4}[.-]\s?\d{1,2}[.-]\s?\d{1,2})', p) or re.search(r'(\d{4}\.\s?\d{1,2}\.\s?\d{1,2}\.)', p)
    return {'url': f'https://blog.naver.com/{m.group(1)}/{m.group(2)}', 'title': html.unescape(ti.group(1)) if ti else '',
            'paras': paras, 'chars': sum(len(x) for x in paras), 'imgs': len(set(re.findall(r'data-lazy-src="([^"?]+)', body))),
            'og_image': html.unescape(og.group(1)) if og else '', 'date': dt.group(1) if dt else ''}
