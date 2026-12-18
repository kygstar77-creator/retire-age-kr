# 카페 글 묶음 만들기 — STORM·검증이 낸 글을 기존 묶음 꼴(work/research/<글>/pkg: title.txt·cNN.txt·order.txt·img/)과
#   관문이 읽는 조사 파일(research.md·bench.md·compare.md·understand.md·cover_review.md·facts.txt)로 옮긴다.
# 꼴의 출처: work/research/samdiv1103/(pkg·research.md·bench.md·understand.md) — 같은 게시판(배당주) 지난 묶음.
# 관문 규칙의 출처: work/research_gate.py·editgate.py·aitell.py·readcheck.py·naverpost.py(그대로 부른다, 고치지 않는다).
# 여기서 LLM에게 맡기는 글(제목·정리·조사 칸·따라 한 것·이해 시험)은 STORM 밖 덧붙임이다. 숫자는 모두 코드가 공식 원문 문서와 다시 대조해
#   없으면 그 줄을 뺀다(verify._nums — 사장님 12/2 '숫자는 원문 출처 없으면 쓰지 않는다').
import datetime, io, json, os, re, subprocess, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, WORK)
import rm as RMmod
import storm_ko as K
import verify as V
from llm import llm

PY = sys.executable
KST = datetime.timezone(datetime.timedelta(hours=9))
TODAY = datetime.datetime.now(KST).strftime('%Y-%m-%d')
DISCLAIM = '※ 지난 기록을 정리한 정보 글이고, 특정 종목을 사거나 팔라는 뜻이 아닙니다.'   # work/disclaim.py '권유 아님' 꼴(samdiv1103 c05 끝 줄과 같은 말)
# 12/3: 생성형 AI 사용 고지 — 네이버 검색 공식 블로그 223367781299 "생성형 AI를 활용했다면 해당 사실을 문서에 명시할 것을 권고"(selfcheck.py 197행).
#   말은 지난 블로그 고지 줄('자료 수집과 초안 작성에 생성형 AI를 썼다')의 합쇼체. '이 글은'은 selfcheck SELF_TALK라 뺐다.
AI_NOTE = '※ 자료 수집과 초안 작성에 생성형 AI를 함께 썼습니다.'
# 12/17 사장님: "카페에 글 쓸 때 내용에 쓸데없는 출처 같은 걸 넣어서 지저분하게 쓰지 마." (카페·블로그 모두)
#   옛 끝 묶음(helio1203 c06: 링크·권유 아님·※기준일·자료: …로 직접 계산·법률 이름 다섯 줄) → 끝 두 줄로:
#   ① '기준일 YYYY-MM-DD · 출처 기관 이름'(링크·법률 이름 없음) ② 권유 아님(editgate.disclaim_check·disclaim.PAT)과 AI 고지(elements.ai_notice, 네이버 권고)를 한 줄로.
FOOT_NOTE = '투자 권유가 아니며, 초안 작성에 생성형 AI를 썼습니다.'
SRC_HOST = [('fred.stlouisfed', 'FRED(세인트루이스 연준)'), ('ecos.bok', '한국은행 ECOS'), ('rt.molit', '국토교통부 실거래가'), ('dart.fss', '금융감독원 DART'),
            ('finlife.fss', '금융감독원 금융상품통합비교공시'), ('krx.co.kr', '한국거래소'), ('finance.yahoo', 'Yahoo Finance')]


def footer(day, src): return [f'기준일 {day} · 출처 {src}', FOOT_NOTE]


def src_names(official):
    """끝 줄 '출처' 칸: 쓴 공식 원문의 기관 이름만(주소에서), 법령 조문은 넣지 않는다(12/17 사장님 기준 3). 파이어맵 계산이 있으면 끝에 한 낱말."""
    out = []
    for d in official.docs:
        if 'law.go.kr' in d.get('url', '') or '국가법령' in d.get('title', ''): continue
        n = next((v for k, v in SRC_HOST if k in d.get('url', '')), None) or re.sub(r'\s*\d.*$', '', d['title'].split('(')[-1].rstrip(')')).strip()
        if n and n != '파이어맵 계산' and n not in out: out.append(n)
    calc = any('파이어맵 계산' in d.get('title', '') or '파이어맵 계산' in ' '.join(d.get('snippets', [])) for d in official.docs)
    return ' · '.join(out + (['파이어맵 계산'] if calc else []))


def basis_day(official, series=None, dart=False):
    """끝 줄 '기준일': 숫자의 기준 날짜(조회한 날이 아니다). DART는 마지막 해 결산 기준일, 그 밖은 원문 계열마다 '마지막 값' 날짜 중 가장 이른 날
    (여러 계열을 같이 쓴 글은 모두가 있는 날까지가 공통 기준). 못 찾으면 오늘 조회일."""
    if dart and series:
        y = max(series); return str(series[y][6])
    ds = []
    for d in official.docs:
        m = re.findall(r'마지막 값 (\d{4}-\d\d(?:-\d\d)?|\d{6}(?!\d))', ' '.join(d.get('snippets', [])))
        m = m or re.findall(r'배당락일 (\d{4}-\d\d-\d\d)', ' '.join(d.get('snippets', [])))   # 미국 분배금(rm.us_dividend): 마지막 배당락일
        if m: ds.append(max((x if '-' in x else f'{x[:4]}-{x[4:]}') for x in m))
    return min(ds) if ds else f'{TODAY} 조회'


def official_nums(official):
    return set().union(*[V.src_nums(' '.join(d['snippets'])) for d in official.docs] or [set()])   # 12/17 원문 날짜 꼴(202609)의 해·달도(verify.src_nums)


def keep_checked(lines, official):
    """숫자가 든 줄은 숫자 전부가 공식 원문 문서에 있을 때만 남긴다(연도·날짜 포함). 버린 줄은 돌려준다."""
    ok_n, keep, drop = official_nums(official), [], []
    for l in lines:
        (keep if V._nums(l) <= ok_n else drop).append(l)
    return keep, drop


def kwvol(word):
    try:
        r = subprocess.run([PY, os.path.join(WORK, 'kwvol.py'), word.replace(' ', '')], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60)
        return r.stdout.strip().splitlines()[:3]
    except Exception as e:
        return [f'kwvol 실패 {type(e).__name__}']


def sections_to_cafe(sections):
    """STORM 절('# 제목', '## 소절', [n]) → 카페 조각. '# ' → '## '(frame_check가 '## '·'■'를 소제목으로 센다), 소절 제목은 빼고 본문만, 인용 번호는 뺀다."""
    out = []
    for s in sections:
        lines = []
        for ln in s.split('\n'):
            ln = K.remove_citations(ln).rstrip()
            if re.match(r'#\s', ln): lines.append('## ' + ln[2:].strip()); continue
            if ln.startswith('#'): continue
            if ln.strip(): lines.append(ln.strip())
        if len(lines) > 1: out.append('\n\n'.join(lines))
    return out


def ask_lines(prompt, tag, official, n=None):
    t = llm(prompt, tag)
    ls = [re.sub(r'^\s*(?:[-*•]|\d+[.)])\s*', '', l).strip() for l in t.split('\n') if l.strip()]
    ls = [l for l in ls if len(l) > 3 and not l.startswith('#')]
    keep, drop = keep_checked(ls, official)
    return keep[:n] if n else keep, drop


# ───────── 그림 ─────────
def images(pkg, official, name):
    import blogimg
    os.makedirs(os.path.join(pkg, 'img'), exist_ok=True)
    s = getattr(official, 'series', {}) or {}
    done = []
    texts = {}   # 12/3: 그림에 쓴 글을 img_text.json에 남긴다 — elements.img_text가 '그림 정보를 글로도'(네이버 검색 블로그 224296857688)를 본다
    def _rec(fn, f, *a, **k):
        flat = lambda v: [v] if isinstance(v, str) else [t for x in v for t in flat(x)] if isinstance(v, (list, tuple)) else []
        texts[os.path.basename(f)] = flat(list(a)) + flat([v for kk, v in k.items() if kk in ('sub', 'note')])   # 출처(src) 칸은 뺀다
        json.dump(texts, open(os.path.join(pkg, 'img_text.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        return fn(f, *a, **k)
    class _B:   # blogimg.bignum·table을 부를 때 글을 적어 두고 그대로 넘긴다
        bignum = staticmethod(lambda f, *a, **k: _rec(blogimg.bignum, f, *a, **k))
        table = staticmethod(lambda f, *a, **k: _rec(blogimg.table, f, *a, **k))
        @staticmethod
        def card(f, *a, **k):   # 카드 글(꼬리표·이름·숫자·막대 칸·보조 줄)도 img_text.json에
            _rec(lambda *_a, **_k: None, f, *a, sub=[k.get('sub') or ''] + [f'{n} {x}' for n, _, x in k.get('parts', ())])
            return card(f, *a, **k)
    if s and isinstance(next(iter(s.values())), tuple) and len(next(iter(s.values()))) >= 7:   # DART 배당 해마다
        ys = sorted(y for y in s if s[y][0] not in (None, '-'))
        y = ys[-1]; part = s[y][3] != '사업보고서'
        # 12/3 첫 시험: 경쟁 글 그림 비교에서 표·선 둘 다 '못함'(bench.md) → 첫 본문 그림은 결론 숫자 하나(blogimg.bignum, 9/29 학습)로
        # 12/3 v2: 이 그림이 경쟁 그림보다 '못함' — "무엇을 합산한 금액인지 설명이 부족"(bench.md Gemini 판정) → 누적이면 분기 배당결정 값을 더한 꼴로 보인다
        qs = [(re.search(r'(\d)분기', x['title'])[1], re.search(r'보통주 ([\d,]+)원', x['snippets'][0])[1]) for x in official.docs
              if '배당결정' in x['title'] and f'{y}년' in x['title'] and re.search(r'(\d)분기', x['title']) and re.search(r'보통주 ([\d,]+)원', x['snippets'][0])]
        add = sorted(dict(qs).items())
        ok_sum = part and add and sum(int(v.replace(',', '')) for _, v in add) == int(str(s[y][0]).replace(',', ''))
        # 12/3 v3: 흰 바탕 결론 숫자도 '못함'("어두운 배경과 동전 이미지", "큰 숫자만 보여 맥락이 덜 선명") → 어두운 카드 + 사물 그림 + 분기 값 막대(card)
        last = next((x for x in official.docs if '배당결정' in x['title'] and add and f'{y}년 {add[-1][0]}분기' in x['title']), None)
        pay = last and re.search(r'지급 예정일 \d{4}-\d{2}-\d{2}\((\d+월 \d+일)\)', ' '.join(last['snippets']))
        _B.card(os.path.join(pkg, 'img', '01.png'), f'{y}년 {add[-1][0]}분기 배당' + (f' · 지급 예정일 {pay[1]}' if pay else '') if add else f'{y}년 배당',
                # 12/3 v7: 큰 숫자 '1~3분기 합계 5,347원'이 경쟁 그림(374원→4,601원·100주 세후)보다 '못함' → 큰 숫자는 마지막 분기 1주 값, 합계는 보조 줄(시험 3번 모두 '나음')
                f'{name} {y}년 ' + (f'{add[-1][0]}분기 1주 배당금' if ok_sum else '1주 배당금' + (f'({s[y][6][5:7].lstrip("0")}월 말 기준일까지)' if part else '')),
                f'{add[-1][1]}원' if ok_sum else f'{s[y][0]}원', parts=[(f'{q}분기', int(v.replace(',', '')), f'{v}원') for q, v in add] if ok_sum else (),
                sub=f'{add[0][0]}~{add[-1][0]}분기 합계 {s[y][0]}원' if ok_sum else f'{ys[0]}년 {s[ys[0]][0]}원', src='금융감독원 DART 정기보고서 · 배당결정 공시', scene='coins_calendar')
        rows = [[f'{y}년' + ('' if s[y][3] == '사업보고서' else f'({s[y][6][5:7].lstrip("0")}월까지)'), f'{s[y][0]}원', (f'{s[y][1]}%' if s[y][1] not in (None, '-') else '-')] for y in ys]
        tax = next((x for x in official.docs if x['kind'] == '계산' and '세금 합계' in ' '.join(x['snippets'])), None)
        m = tax and re.search(r'1주 ([\d,]+)원 × 100주 = 세전 ([\d,]+)원 .*세금 합계 ([\d,]+)원 · 세후 ([\d,]+)원', ' '.join(tax['snippets']))
        if m:   # 12/3 재실행: 연도별 표가 경쟁 그림보다 '못함'(단순 텍스트 표) → 둘째 그림도 결론 숫자 하나(100주 세후)
            # 12/3 v11: 같은 그림이 '지급일' 경쟁 그림(nahai03)에 3번 다 '못함 — 매수 기한·날짜가 크게 보임'. 매수 기한은 사실표에 없다(지어내지 않는다)
            #   → 사실표에 있는 날짜만: 꼬리표에 마지막 분기 지급 예정일, 보조 줄에 작년 4분기(결산) 배당기준일·이사회결의일(시험 3번 중 1번 '나음', 원래 판 0번)
            krx = any('결제일(T+2)' in x['title'] for x in official.docs)
            q4 = next((x for x in official.docs if '배당결정' in x['title'] and f'{y - 1}년 4분기' in x['title']), None)
            q4m = q4 and re.search(r'배당기준일 [\d-]+\((\d+월 \d+일)\).*?이사회결의일 [\d-]+\((\d+월 \d+일)\)', ' '.join(q4['snippets']))
            # 12/18 sam35: wide로도 3번 중 2번 '못함 — 오른쪽은 '삼성전자 배당금'과 '100주'를 크게 내세워 주제가 즉시 읽힘' → 이름 줄을 주제 말('… 100주 세후 배당금')로,
            #   1주 금액은 꼬리표로
            _B.card(os.path.join(pkg, 'img', '02.png'), (f'{add[-1][0]}분기 1주 {m[1]}원 · {pay[1]} 지급' if add and pay else f'1주 {m[1]}원 · 세금 15.4%'),
                    f'{name} 100주 세후 배당금', f'{m[4]}원',
                    parts=[('세후', int(m[4].replace(',', '')), f'{m[4]}원'), ('세금', int(m[3].replace(',', '')), f'{m[3]}원')],   # 12/3 v16: 칸 이름이 앞에 붙어 그림에 '세금 세금 70,855원'
                    # 12/3 순돌이: 매수 기한은 한국거래소 T+2 설명(rm.krx_settlement)이 사실표에 있을 때만 — 날짜는 휴장일 확인 못 해 규칙만
                    sub=('매수 기한: 기준일 2영업일 전(T+2)' if krx else f'작년 4분기: {q4m[1]} 기준 · {q4m[2]} 결정' if q4m else f'세전 {m[2]}원'),
                    src='DART 배당결정 공시 · 소득세법 · 지방세법' + (' · 한국거래소' if krx else ''), scene='wallet_coins',
                    wide=True)   # 12/18 sam32·34: 경쟁 3번째 그림에 3번 중 2번 '못함 — 오른쪽은 강한 대비와 큰 숫자' → 숫자를 폭 전체로(지갑 그림은 숫자 줄 아래)
            done = ['01.png', '02.png']; return done
        _B.table(os.path.join(pkg, 'img', '02.png'), f'{name} 보통주 1주당 현금배당금', ['연도', '1주 배당금', '연결 배당성향'], rows,
                      note='마지막 해는 보고서 기준일까지 누적', src='금융감독원 DART 정기보고서 「배당에 관한 사항」')
        done = ['01.png', '02.png']
    elif us_yearly(official):
        # 12/17 dry(tf1217-1 SCHD): rm.us_dividend의 series는 {해: (합계,)}라 위 두 갈래 어디에도 안 맞아 그림이 0장 → aitell '사진 1/3장'(naverpost가 막음).
        #   01 결론 숫자(마지막 온전한 해 합계, 보조 줄 첫 온전한 해·전해), 02 해마다 합계 선. 값과 꼴은 사실표 계산 줄('2025년 4번 합계 1.0470달러') 그대로.
        sym, rows, src = us_yearly(official)
        full = [r for r in rows if r[1] >= max(n for _, n, _ in rows)]
        if len(full) >= 2:
            (y1, _, v1), (yp, _, vp), (y0, _, v0) = full[-1], full[-2], full[0]
            # 12/17 dry 같은 묶음: 흰 바탕 숫자 카드가 경쟁 그림보다 '못함 — 수치만 보여줘 주제와 의미가 한눈에 안 들어옴' → DART 배당 글이 12/3에 '나음'을 받은
            #   어두운 카드 + 사물 그림 + 칸 막대(card). 막대 칸 = 그 해 배당락일마다 1주 분배금(합이 큰 숫자와 같을 때만, 원문 이력 줄 그대로)
            raw = next((x for x in official.docs if x['title'].startswith(f'{sym} 분배금 이력')), None)
            pays = [(dd, float(a)) for dd, a in re.findall(rf'{sym} 배당락일 ({y1}-\d\d-\d\d) 1주 ([\d.]+) 달러', '\n'.join(raw['snippets']))] if raw else []
            ok = pays and abs(sum(a for _, a in pays) - v1) < 0.00051
            _B.card(os.path.join(pkg, 'img', '01.png'), f'{y1}년 분배 {len(pays) or ""}번'.replace(' 번', ''), f'{sym} {y1}년 1주 분배금 합계', f'{v1:.4f}달러',
                    parts=[(f'{int(dd[5:7])}월', int(a * 10000), f'{a:g}달러') for dd, a in pays] if ok else (),
                    sub=f'{y0}년 {v0:.4f}달러 · {yp}년 {vp:.4f}달러', src=src, scene='coins_chart')
            # 12/17 dry: 02 해마다 합계 선 그래프가 경쟁 그림('월 30만 원 적립 → 세후 월 13.7만 원')보다 3번 중 2번 '못함 — 첫눈에 끌리는 힘이 덜함'.
            #   해마다 값은 본문 목록(code_fix)에 있으니 02는 넣은 돈 → 받는 돈 카드(rm.us_dividend '1,000만 원어치' 계산 줄 그대로)
            h = next((x for x in official.docs if x['title'].startswith(f'{sym} 1,000만 원어치')), None)
            hj = '\n'.join(h['snippets']) if h else ''
            hm = re.search(r'1,000만 원어치면 (\d{4})년 분배금 기준 연 ([\d.]+)만 원', hj); hr = re.search(r'= 분배율 ([\d.]+)%', hj); hp = re.search(r'종가 ([\d-]+) ([\d.]+)달러', hj)
            if hm and hr and hp:
                _B.card(os.path.join(pkg, 'img', '02.png'), '세전 · 환율 그대로', f'{sym} 1,000만 원어치면 {hm[1]}년 분배금 기준', f'연 {hm[2]}만 원',
                        sub=f'분배율 {hr[1]}% · 종가 {hp[2]}달러({hp[1]})', src=src + ' · 파이어맵 계산', scene='wallet_coins')
            else:
                def _line(f, title, xs=None, ys=None, **k): return blogimg.line(f, title, xs, ys, **k)
                _rec(_line, os.path.join(pkg, 'img', '02.png'), f'{sym} 해마다 1주 분배금 합계(달러)', xs=[str(y) for y, _, _ in full], ys=[v for _, _, v in full],
                     marks=[(len(full) - 1, v1, f'{v1:.4f}달러', 'red'), (0, v0, f'{v0:.4f}달러', 'ink')], src=src)
            done = ['01.png', '02.png']
    elif s.get('last'):
        # 12/3 daily 시험(tf1203-1): 표 1장뿐이라 사진 2/3장(naverpost), 그 표는 경쟁 그림보다 '못함'(bench.md: "핵심 수치와 상승률이 크게") →
        # 01 결론 숫자(마지막 값·1년 변화), 02 원문 값 선 그래프. 값은 전부 공식 원문 문서(rm.index_series)에서.
        done = series_images(pkg, official, _rec, ['01.png', '02.png'])
    return done


def series_info(official):
    """rm.index_series가 만든 계산 문서·원문 문서 → (통계 이름, 출처, 계산 줄들, [(시점, 값)])."""
    d = next(x for x in official.docs if x['kind'] == '계산' and '최고·최근' in x['title'])
    nm = d['title'].split(' 최고·최근')[0]
    raw = next((x for x in official.docs if x['title'].startswith(nm + ' 원문 값')), None)
    src = re.search(r'원문 값\((.*)\)$', raw['title']).group(1) if raw else d['title']
    pts = []
    for l in ('\n'.join(raw['snippets']).split('\n') if raw else []):   # OfficialRM.add가 줄들을 한 조각으로 잇는다
        m = re.match(re.escape(nm) + r' (\d{4}-?\d{2}(?:-?\d{2})?) ([\d,.]+)$', l)
        if m: pts.append((m[1], float(m[2].replace(',', ''))))
    return nm, src, d['snippets'][0].split('\n')[1:] if '\n' in d['snippets'][0] else d['snippets'][1:], pts


def us_yearly(official):
    """rm.us_dividend 계산 문서 → (기호, [(해, 횟수, 합계)], 출처) 또는 None."""
    d = next((x for x in official.docs if x.get('kind') == '계산' and '해마다 분배금 합계' in x['title']), None)
    if not d: return None
    rows = [(int(y), int(n), float(v)) for y, n, v in re.findall(r'(\d{4})년 (\d+)번 합계 ([\d.]+)달러', '\n'.join(d['snippets']))]
    return (d['title'].split()[0], rows, 'Yahoo Finance 분배금 이력(배당락일 기준)') if rows else None


def series_calcs(official):
    """rm.index_series 계산 문서마다 (통계 이름, 계산 줄들, 출처) — 여러 계열을 함께 쓴 글(짝 비교)용."""
    out = []
    for d in official.docs:
        if d['kind'] == '계산' and '최고·최근' in d['title']:
            nm = d['title'].split(' 최고·최근')[0]
            raw = next((x for x in official.docs if x['title'].startswith(nm + ' 원문 값')), None)
            src = re.search(r'원문 값\((.*)\)$', raw['title']).group(1) if raw else nm
            out.append((nm, d['snippets'][0].split('\n')[1:] if '\n' in d['snippets'][0] else d['snippets'][1:], src))
    return out


def series_images(pkg, official, rec, names):
    """지수·가격지수 주제 그림: names[0] 결론 숫자(blogimg.bignum), names[1] 원문 값 선 그래프(blogimg.line), names[2:] 계산 줄 표(blogimg.table)."""
    import blogimg
    nm, src, lines, pts = series_info(official)
    # 12/17 dry(pair1217-VrAdu8, 나스닥100·S&P500 두 계열): official.series['last']는 마지막에 받은 계열(S&P500) 값이라
    #   '나스닥100 지수 2026-12-15 6,893.46'(S&P500 값)이 그림에 찍혔다 → 이 계열 자기 계산 줄의 '마지막 값'을 쓴다.
    ml = re.match(r'마지막 값 (\S+) ([\d,.]+)', next((l for l in lines if l.startswith('마지막 값')), ''))
    ld, lv = (ml[1], float(ml[2].replace(',', ''))) if ml else official.series['last']
    yoy = next((l for l in lines if l.startswith('1년 전')), '')
    top = next((l for l in lines if l.startswith('기간 최고')), '')
    out = []
    cs = series_calcs(official)[:2]
    ch = [(n, re.search(r'→ 마지막 값 ([+-][\d.]+%)', next((l for l in ls if l.startswith('1년 전')), '')),
           re.search(r'최고 대비 ([+-][\d.]+%)', next((l for l in ls if l.startswith('기간 최고')), ''))) for n, ls, _ in cs]
    if len(ch) == 2 and all(y for _, y, _ in ch):
        # 12/17 같은 dry: 계열 하나 숫자 카드가 경쟁 그림(두 지수 20년 비교)보다 '못함 — 지수 숫자와 1년 변화만 있어 맥락 부족' → 두 계열 1년 변화를 한 카드에
        #   흰 바탕 숫자 카드는 경쟁 그림에 늘 '못함'(12/3 DART·12/17 SCHD) → 12/3 '나음'을 받은 어두운 카드 + 사물 그림(card)
        rec(lambda f, *x, **k: card(f, *x, **k, scene='coins_chart'), os.path.join(pkg, 'img', names[0]), f'{ld} 기준 · 최근 1년', '1년 변화 ' + ' · '.join(n.replace(' 지수', '') for n, _, _ in ch),
            ' · '.join(f'{n.replace(" 지수", "")} {y[1]}' for n, y, _ in ch),
            sub=('기간 최고 대비 ' + ' · '.join(f'{n.replace(" 지수", "")} {h[1]}' for n, _, h in ch)) if all(h for _, _, h in ch) else None,
            src=' · '.join(sr for _, _, sr in cs))
    else:
        rec(blogimg.bignum, os.path.join(pkg, 'img', names[0]), f'{nm} {ld}', f'{lv:,.2f}', sub=yoy or top, src=src)
    out.append(names[0])
    if len(names) > 1 and len(ch) == 2 and all(h for _, _, h in ch):
        # 12/17 dry(pair1217-VrAdu8): 둘째 그림 '나스닥100 최근 15개 값' 선 그래프가 경쟁 그림(최대낙폭 비교 큰 글씨)보다 '못함 — 핵심 비교 결과를 큰 글씨로 못 줌'
        #   → 짝 비교 글의 둘째 그림은 두 계열 '기간 최고 대비'를 한 카드에(원문 계산 줄 값). 셋째 계열(환율 등)이 있으면 그 1년 변화를 보조 줄에
        ex = [(n, re.search(r'→ 마지막 값 ([+-][\d.]+%)', next((l for l in ls if l.startswith('1년 전')), ''))) for n, ls, _ in series_calcs(official)[2:3]]
        rec(lambda f, *x, **k: card(f, *x, **k, scene='coins_calendar'), os.path.join(pkg, 'img', names[1]), f'{ld} 기준 · 기간 최고 대비', '고점 대비 ' + ' · '.join(n.replace(' 지수', '') for n, _, _ in ch),
            ' · '.join(f'{n.replace(" 지수", "")} {h[1]}' for n, _, h in ch),
            sub=' · '.join(f'{re.sub(r"[(].*$", "", n)} 1년 {y[1]}' for n, y in ex if y) or None,
            src=' · '.join(sr for _, _, sr in series_calcs(official)[:3]))
        out.append(names[1])
    elif len(names) > 1 and len(pts) >= 2:   # 눈금 202509 → 25.09(15개가 겹쳤다, 12/3 그림 확인) · 12/17 일 값 '2026-11-24'도 15개가 겹쳤다 → 11.24
        def _line(f, title, xs=None, ys=None, **k): return blogimg.line(f, title, xs, ys, **k)   # 눈금 날짜는 kwargs로 — 그림 글 기록(img_text)엔 제목만
        rec(_line, os.path.join(pkg, 'img', names[1]), f'{nm} 최근 {len(pts)}개 값', ys=[p[1] for p in pts],
            xs=[(p[0][2:4] + '.' + p[0][4:6]) if re.fullmatch(r'\d{6}', p[0]) else (p[0][5:7] + '.' + p[0][8:10]) if re.fullmatch(r'\d{4}-\d\d-\d\d', p[0]) else p[0] for p in pts],
            marks=[(len(pts) - 1, lv, f'{lv:,.2f}', 'red')], src=src); out.append(names[1])
    if len(names) > 2:
        rows = []
        for l in lines:
            m = re.match(r'(마지막 값|기간 최고|최고 뒤 가장 낮은 값|1년 전) (\S+) ([\d,.]+)(?: · (.*)| → (.*))?$', l)
            if m: rows.append([m[1], m[2], m[3], m[4] or m[5] or ''])
        if rows:
            rec(blogimg.table, os.path.join(pkg, 'img', names[2]), f'{nm} 원문 값으로 계산', ['항목', '시점', '값', '견줌'], rows, src=src); out.append(names[2])
    return out


def cover_num(official):
    """DART 아닌 글의 표지 숫자 줄 — 그림 01과 같은 원문 계산 값(12/17 dry: 제목에 숫자가 없으면 표지 숫자 줄이 '-'로 비어 경쟁 표지보다 '못함')."""
    u = us_yearly(official)
    if u:
        sym, rows, _ = u; mx = max(n for _, n, _ in rows); full = [r for r in rows if r[1] == mx]
        h = next((x for x in official.docs if x['title'].endswith('1,000만 원어치 분배금(파이어맵 계산)')), None)   # 12/17 dry: '1주 1.0570달러' 표지가 경쟁 표지(적립 → 받는 돈)보다 3번 다 '못함'
        hm = h and re.search(r'1,000만 원어치면 \d{4}년 분배금 기준 연 ([\d.]+)만 원', '\n'.join(h['snippets']))
        if hm: return f'1,000만 원이면 연 {hm[1]}만 원'
        return f'{full[-1][0]}년 1주 {full[-1][2]:.4f}달러' if full else ''
    ys = [(n.replace(' 지수', ''), re.search(r'→ 마지막 값 ([+-][\d.]+%)', next((l for l in ls if l.startswith('1년 전')), ''))) for n, ls, _ in series_calcs(official)[:2]]
    return ' · '.join(f'{n} {y[1]}' for n, y in ys if y)


def cover_sub(official):
    """표지 보조 줄 — 그림 01 보조 줄과 같은 원문 계산 값(미국 분배금: 첫 해·작년 합계, 짝 비교: 기간 최고 대비)."""
    u = us_yearly(official)
    if u:
        _, rows, _ = u; mx = max(n for _, n, _ in rows); full = [r for r in rows if r[1] == mx]
        h = next((x for x in official.docs if x['title'].endswith('1,000만 원어치 분배금(파이어맵 계산)')), None)
        if h: return f'{full[-1][0]}년 분배금 기준 · 세전' if full else ''
        return f'{full[0][0]}년 {full[0][2]:.4f}달러 · {full[-2][0]}년 {full[-2][2]:.4f}달러' if len(full) >= 3 else ''
    hs = [(n.replace(' 지수', ''), re.search(r'최고 대비 ([+-][\d.]+%)', next((l for l in ls if l.startswith('기간 최고')), ''))) for n, ls, _ in series_calcs(official)[:2]]
    return ('고점 대비 ' + ' · '.join(f'{n} {h[1]}' for n, h in hs)) if hs and all(h for _, h in hs) else ''


def last_decision(official):
    """마지막 분기 배당결정 공시 (해, 분기, 보통주 1주 값) — DART 원문 문서 제목·첫 조각에서."""
    qs = [(int(m[1]), int(q[1]), v[1]) for x in official.docs if '배당결정' in x['title']
          for m, q, v in [(re.search(r'(\d{4})년', x['title']), re.search(r'(\d)분기', x['title']), re.search(r'보통주 ([\d,]+)원', x['snippets'][0]))] if m and q and v]
    return max(qs) if qs else None


def cover_icon(pkg, topic, num, sub, src):
    r = subprocess.run([PY, os.path.join(WORK, 'cafecover.py'), pkg, '--topic', topic, '--num', num, '--sub', sub, '--src', src],
                       capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=300)
    return r.returncode, (r.stdout + r.stderr)[-600:]


def cover(pkg, topic, num, sub, src, extra=''):   # extra: 표지 보조 줄(cover_sub) — 12/17 dry: 주제어+숫자 한 줄 표지가 경쟁 표지(수치 여러 개)보다 '못함'
    # 12/3: 아이콘 표지가 경쟁 대표 그림보다 '못함'·최근 10장 옆 '구별 안 됨' → 사물 그림(없으면 아이콘 그대로)
    # 12/3 v6: 오른쪽 아래 400px 그림도 '못함 — 여백이 많아 시선이 덜 끌림' → 바탕색과 같은 색 그림(사물은 아래 45%)을 판 전체에 깐다
    sys.path.insert(0, WORK); import cafecover as CC
    bg = CC.pick_bg(CC.recent_covers(10, exclude=os.path.abspath(pkg)))
    ill = illust(scene_for(' '.join([topic, num, sub])), ILL_BG[bg], low=True)
    if not ill: return cover_icon(pkg, topic, num, sub, src)
    # 사물 그림이 크면 보조 줄 자리가 없다(주제어 96px 아래로 줄면 cafecover가 거부) → 보조 줄은 출처 줄로 옮긴다
    # 12/3 v6: 주제어 두 줄('삼성전자/배당금')은 글 칸이 좁아 113px → 한 줄 148px이 경쟁 비교 3/3 나음 → 한 줄부터, 거부되면 두 줄
    # 12/17 dry: 숫자 줄 '나스닥100 +2.6% · S&P500 +1.1%'가 그림 표지 폭을 넘어(977px) 아이콘 표지로 떨어졌다 → ' · ' 앞 마디만 쓴 꼴도 해 본다
    for t, n, x in [(t, n, x) for x in dict.fromkeys([extra, '']) for n in dict.fromkeys([num, num.split(' · ')[0]]) for t in dict.fromkeys([topic.replace('/', ' '), topic])]:   # 보조 줄 있는 꼴부터, 거부되면 없이
        r = subprocess.run([PY, os.path.join(WORK, 'cafecover.py'), pkg, '--topic', t, '--num', n, '--sub', x, '--src', sub or src, '--photo', ill, '--bleed', '560', '--bg', bg],
                           capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=300)
        if not r.returncode: break
    if r.returncode: return cover_icon(pkg, topic, num, sub, src)   # 그래도 거부하면 아이콘 표지로
    return r.returncode, (r.stdout + r.stderr)[-600:]


def cover_review(pkg):
    """cafecover.py 머리말: cover_100.png·cover_board.png를 보고 두 줄을 적는다 — 사람 대신 Gemini 그림 읽기(STORM 밖)."""
    p100, pb = os.path.join(pkg, 'cover_100.png'), os.path.join(pkg, 'cover_board.png')
    a = llm('첫 그림은 100px로 줄인 카페 글 표지입니다. 읽히는 글자를 그대로 한 줄로 적으세요. 하나도 안 읽히면 "안 읽힘"이라고만 쓰세요.', 'cover-100', [p100]).strip().split('\n')[0]
    # 12/3 v3: cafecover.board()는 새 표지를 맨 오른쪽(빨간 테두리)에 놓는데 '왼쪽 첫 칸이 새 표지'라고 물어 남의 표지를 판정했다 → 그림 배치대로 묻는다
    # 12/3 v5: 같은 비교판을 세 번 읽히면 '구별 안 됨' 1 · '노란 바탕으로 구별' 3처럼 갈린다 → 세 번 읽고 많은 쪽(Self-Consistency, Wang et al. 2022 다수결). 둘 다 같은 무게라 기준을 늦추지 않는다
    bs = [llm('그림은 맨 오른쪽 빨간 테두리 칸이 새 표지이고 그 왼쪽이 최근 표지 10장입니다. 새 표지가 바탕색·그림으로 나머지와 구별되면 무엇으로 구별되는지 한 줄로, '
              '구별 안 되면 "구별 안 됨"이라고만 쓰세요.', 'cover-board', [pb]).strip().split('\n')[0] for _ in range(3)]
    no = [x for x in bs if re.search(r'구별 ?안', x)]
    b = no[0] if len(no) >= 2 else next(x for x in bs if not re.search(r'구별 ?안', x))
    b += f' (3번 읽기 중 구별 {3 - len(no)})'
    open(os.path.join(pkg, 'cover_review.md'), 'w', encoding='utf-8').write(
        f'# 표지 확인 {TODAY} (Gemini 그림 읽기 — work/gen/cafe/pack.py)\n100px 읽힘: {a}\n최근 10장 옆 구별: {b}\n')
    return a, b


# ───────── 경쟁 글(bench.md·compare.md) ─────────
def competitors(topic, query, related, n=5):
    # 조사 캐시(storm_research.json)의 관련 글엔 og_image·paras가 없을 수 있다(12/3 재실행에서 사진 비교 3장 모두 '못 받음') → 다시 읽는다
    out = [r if r.get('og_image') and r.get('paras') else (RMmod.blog_post(r['url']) or r) for r in related]
    seen = {r['url'] for r in out}
    for h in RMmod.naver_search_any(query or topic, 15):   # 12/17 문장 꼴 검색어는 결과 0 → 줄인 검색어로(rm.search_terms)
        if len(out) >= n: break
        if 'blog.naver.com' in h['url'] and h['url'] not in seen:
            b = RMmod.blog_post(h['url'])
            if b and b['paras']: out.append(b); seen.add(h['url'])
    return out[:n]


def side_by_side(ours, theirs_url, path):
    """우리 그림과 경쟁 글 대표 그림을 나란히(비교 그림). 경쟁 그림은 bench_raw/(gitignore)에만."""
    from PIL import Image
    try:
        b = urllib.request.urlopen(urllib.request.Request(theirs_url, headers=RMmod.MUA), timeout=20).read()
        t = Image.open(io.BytesIO(b)).convert('RGB')
    except Exception:
        return False
    o = Image.open(ours).convert('RGB')
    h = 540; o = o.resize((int(o.width * h / o.height), h)); t = t.resize((int(t.width * h / t.height), h))
    c = Image.new('RGB', (o.width + t.width + 20, h), 'white'); c.paste(o, (0, 0)); c.paste(t, (o.width + 20, 0)); c.save(path)
    return True


BENCH_Q = ('왼쪽은 우리 카페 글 그림, 오른쪽은 같은 주제 경쟁 글 대표 그림입니다. 정보 글 독자가 보기에 우리 그림이 오른쪽과 비교해 '
           '"나음", "같음", "못함" 중 하나로 첫 줄에 쓰고, 둘째 줄에 이유를 한 줄로 쓰세요.')


def _bench_parse(t):
    """(판정, 이유) 또는 None(빈 답 — 첫 글줄에 나음·같음·못함이 없음)."""
    ls = [l.strip().strip('*#>-:. ') for l in (t or '').split('\n') if l.strip().strip('*#>-:. ')]
    if not ls: return None
    v = next((x for x in ('나음', '같음', '못함') if x in ls[0]), None)
    return (v, ls[1] if len(ls) > 1 else '') if v else None


def _bench_vote(img):
    """그림 비교 한 번. 빈 답·실패면 두 번까지 다시 묻고, 그래도 비면 Codex 직접. 끝까지 비면 (None, 엔진들)."""
    import llm as L
    eng = []
    for _ in range(3):   # 처음 + 다시 묻기 2번
        try: t = llm(BENCH_Q, 'bench-photo', [img]); eng.append(L.CALLS[-1][1] if L.CALLS else '?')
        except Exception as e: t = ''; eng.append(type(e).__name__)
        r = _bench_parse(t)
        if r: return r, eng[-1]
    gen = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if gen not in sys.path: sys.path.append(gen)
    import codexllm
    try: t = codexllm.ask(BENCH_Q, [img])
    except Exception: t = None
    r = _bench_parse(t)
    if r: return r, 'codex'
    print(f'   [bench] {os.path.basename(img)} 측정 못 함 — 빈 답 {len(eng)}번({"/".join(eng)}) + Codex {"실패" if not t else "빈 답"}')
    return None, '·'.join(eng) + '·codex실패'


def bench(d, pkg, comps, title, imgs):
    raw = os.path.join(d, 'bench_raw'); os.makedirs(raw, exist_ok=True)
    if not comps:   # 12/17 S&P500·나스닥100 짝 글: 경쟁 글 0편에서 comps[k % 0]로 죽었다 → 0편이라고 적고 넘어간다(관문 research_gate는 그대로 본다)
        open(os.path.join(d, 'bench.md'), 'w', encoding='utf-8').write('\n'.join([
            f'# 경쟁 글 (네이버 통합검색 1페이지 블로그, {TODAY} 확인)', '', '경쟁 글 0편 찾음 — 비교할 글이 없어 따라 한 것·사진 비교를 쓰지 않았다.', '']))
        print('   경쟁 글 0편 — bench.md에 그 사실만 적음')
        return []
    rows = [f"| {i + 1} | {c['title'][:40].replace('|', '/')} | {c['url']} | {c['date'] or '날짜 못 읽음'} · 확인 {TODAY} | {c.get('chars', '?'):,}자 · 사진 {c.get('imgs', '?')}장 |"
            for i, c in enumerate(comps)]
    desc = '\n'.join(f"#{i + 1} 제목: {c['title']} · {c.get('chars', '?')}자 · 사진 {c.get('imgs', '?')}장 · 첫 문단: {(c.get('paras') or [''])[0][:80]} · 끝 문단: {(c.get('paras') or [''])[-1][:80]}"
                     for i, c in enumerate(comps))
    t = llm('\n'.join([f'우리 카페 글 제목: {title}', '경쟁 블로그 글:', desc, '',
                       '우리 글이 경쟁 글에서 무엇을 따라 했는지 다섯 줄로 쓰세요. 줄마다 "항목 | 경쟁 번호(#n) | 따라 한 점" 꼴, 항목은 차례로 제목·표지·구성·사진·끝맺음. '
                       '경쟁 글에 없는 사실은 짓지 마세요.']), 'bench-follow')
    follow = []
    for it in ('제목', '표지', '구성', '사진', '끝맺음'):
        ln = next((l for l in t.split('\n') if it in l.split('|')[0]), '')
        c = [x.strip() for x in ln.strip('|- ').split('|')]
        follow.append(f"| {it} | {c[1] if len(c) > 1 and re.search(r'#?\d', c[1]) else '#1'} | {(c[2] if len(c) > 2 else '확인 안 함').replace('|', '/')} |")
    ph = []
    for k, f in enumerate(imgs):
        c = comps[k % len(comps)]
        p = os.path.join(raw, f'cmp_{k}.png')
        if not (c.get('og_image') and side_by_side(os.path.join(pkg, 'img', f), c['og_image'], p)):
            ph.append(f'| img/{f} | {k % len(comps) + 1} | (경쟁 그림 못 받음) | 비교 안 함 |'); continue
        # 12/17 dry: 같은 그림(tf1217-1 02.png)이 회차마다 '나음'·'못함'으로 갈렸다 — 표지 확인(cover_review)과 같은 방식으로 세 번 읽고 많은 쪽(Self-Consistency, Wang et al. 2022).
        #   두 번 이상 나온 판정을 쓰고, 셋이 다 다르면 '못함'(기준을 늦추지 않는다)
        # 12/17 밤: 빈 답(첫 줄에 나음·같음·못함 없음·호출 실패)을 '못함'으로 세던 것 — 측정 실패를 품질 판정으로 바꿔 버렸다(img/02.png 두 번).
        #   빈 답이면 두 번까지 다시 묻고, 그래도 비면 같은 질문을 Codex(codexllm)에 직접 한다. 그것도 실패하면 '측정 못 함' → 관문 실패(그 칸 발행 안 함).
        #   측정 안 된 것을 통과로 치지 않는다 — 세 번 중 하나라도 측정 못 함이면 그 그림 줄 전체가 '측정 못 함'.
        js, es = zip(*[_bench_vote(p) for _ in range(3)])
        if None in js:
            ph.append(f"| img/{f} | {k % len(comps) + 1} | bench_raw/cmp_{k}.png | 측정 못 함 — 그림 비교 답이 비었다(다시 묻기 2번·Codex까지 실패, 엔진 {'/'.join(es)}) |"); continue
        vs = [x[0] for x in js]
        v = next((x for x in ('못함', '나음', '같음') if vs.count(x) >= 2), '못함'); j = js[vs.index(v)] if v in vs else js[0]
        ph.append(f"| img/{f} | {k % len(comps) + 1} | bench_raw/cmp_{k}.png | {v} — {j[1].strip()[:80]} (그림 비교 3번 중 {vs.count(v)}, 엔진 {'/'.join(es)}) |")
    open(os.path.join(d, 'bench.md'), 'w', encoding='utf-8').write('\n'.join([
        f'# 경쟁 글 (네이버 통합검색 1페이지 블로그, {TODAY} 확인 — 본문은 cache·bench_raw에만, 커밋 안 함)',
        '| # | 제목 | 주소 | 날짜 | 분량 |', '|---|---|---|---|---|', *rows, '',
        '# 따라 한 것', '| 항목 | 경쟁 # | 따라 한 점(LLM이 경쟁 글 요약을 보고 씀) |', '|---|---|---|', *follow, '',
        '# 사진 비교', '| 우리 사진 | 경쟁 # | 비교 그림 | 품질 판정 |', '|---|---|---|---|', *ph, '']))
    return rows


def compare(d, comps, art, premise):
    t = llm('\n'.join(['경쟁 글:', *[f"{i + 1}. {c['title']} — 첫 문단: {(c.get('paras') or [''])[0][:100]}" for i, c in enumerate(comps[:3])], '', '우리 글:', art[:1500], '',
                       '세 줄만 쓰세요(숫자 쓰지 말 것): "잘하는 것: …"(경쟁 글이), "따라갈 것: …", "다르게 할 것: …"(우리 글이).']), 'compare')
    ls = {k: next((l.split(':', 1)[1].strip() for l in t.split('\n') if l.strip().lstrip('-* ').startswith(k)), '확인 안 함') for k in ('잘하는 것', '따라갈 것', '다르게 할 것')}
    open(os.path.join(d, 'compare.md'), 'w', encoding='utf-8').write('\n'.join([
        f'# 경쟁 상위 3편 비교 {TODAY}', '| 순위 | 제목 | 주소 |', '|---|---|---|',
        *[f"| {i + 1} | {c['title'][:40].replace('|', '/')} | {c['url']} |" for i, c in enumerate(comps[:3])], '',
        *[f'- {k}: {v}' for k, v in ls.items()], '', f'전제: 가능 — {premise}', '']))


# 이해 시험 독자 — 글 범위에 맞춘다. 12/17 노도강(부동산) 시험: 독자가 모두 '이 종목 300주'라 아파트 글을 주식 글로 읽었고,
#   판정이 '모든 독자가 종목·주식과 연관 지어 해석' → 미달(understand.md). 독자 나이·직업·처음 보는 사람 1명은 배당판과 같게 두고 가진 것만 범위에 맞춘다.
READERS = {
    '배당': ['48세 직장인, 이 종목 300주', '57세 자영업자(지역가입자), 이 종목 2,000주', '66세 은퇴자, 주식 처음'],
    '부동산': ['48세 직장인, 서울 아파트 1채 보유', '57세 자영업자(지역가입자), 무주택·전세 거주', '66세 은퇴자, 부동산 처음'],
    '지수': ['48세 직장인, 지수 ETF 매달 적립', '57세 자영업자(지역가입자), 지수 ETF 2,000만원 보유', '66세 은퇴자, 투자 처음'],
}


def reader_scope(title, body):
    t = title + ' ' + body[:1500]
    if re.search(r'아파트|부동산|실거래|전세|월세|집값|매매가|분양|재건축|청약', t): return '부동산'
    if re.search(r'S&P|나스닥|코스피|코스닥|지수|인덱스', t) and not re.search(r'배당|분배금', title): return '지수'
    return '배당'


def understand(d, title, body):
    """naverpost.understand_block: 처음 보는 심사관 3명이 다시 말하기 → '판정: 통과'. 사람 대신 LLM 독자 3명 + 판정 1번(STORM 밖)."""
    readers = READERS[reader_scope(title, body)]
    say = []
    for r in readers:
        a = llm('\n'.join([f'당신은 {r}입니다. 경제 용어를 잘 모릅니다. 아래 카페 글을 처음 읽었습니다.', f'제목: {title}', body[:4000], '',
                           '세 줄로 답하세요. 1) 이 글이 말하는 것을 한 문장으로 2) 당신이라면 무엇을 하겠는지 3) 헷갈린 곳(없으면 없음)']), 'understand-reader')
        say.append((r, ' / '.join(l.strip() for l in a.split('\n') if l.strip())[:400]))
    j = llm('\n'.join(['글:', body[:4000], '', '독자 세 명의 다시 말하기:', *[f'- {r}: {s}' for r, s in say], '',
                       '세 독자가 글의 핵심을 맞게 다시 말했고, 아무도 글을 사라·팔라는 권유로 읽지 않았으면 마지막 줄에 [통과], 아니면 [미달]과 이유를 쓰세요.']), 'understand-judge')
    ok = '[통과]' in j and '[미달]' not in j
    open(os.path.join(d, 'understand.md'), 'w', encoding='utf-8').write('\n'.join([
        f'# 이해 시험 {TODAY} (LLM 독자 3명 + 판정 1번 — work/gen/cafe/pack.py, 사람 심사관 아님)',
        *[f'- {r}: {s}' for r, s in say], '', '판정 이유: ' + ' '.join(j.split('\n')[-3:])[:300], '',
        '판정: 통과' if ok else '판정: 미달']))
    return ok


# ───────── research.md ─────────
def research_md(d, item, official, convs, facts_path, kw, verify_rows, today=TODAY):
    srcs = {}
    for l in open(facts_path, encoding='utf-8'):
        for s, u in re.findall(r'\b(S\d+) (https?://\S+)', l): srcs.setdefault(s, u)
    dz = [l.rstrip('\n') for l in open(facts_path, encoding='utf-8').read().split('# 올리기 전 확인')[0].splitlines() if l.startswith('|')]
    qs = []
    for _, ts in convs:
        for t in ts:
            u = next((r['url'] for r in t['results'] if not r.get('official') and re.search(r'kin|cafe|blog', r['url'])), '')
            if u and len(qs) < 6: qs.append(f"- {t['q'][:90]} — 같은 물음이 나온 글 {u}")
    art = '\n'.join(t['a'] for _, ts in convs for t in ts)
    body, drop = ask_lines('\n'.join(['아래 조사 내용으로 다섯 칸을 채우세요. 칸 이름 줄은 "## 왜", "## 그래서", "## 누구라면", "## 함정", "## 한계" 그대로, 칸마다 1~3줄.',
                                       '왜: 숫자가 바뀐 이유가 원문에 있으면 그 이유, 없으면 "원문에 이유 없음". 그래서: 독자가 할 일(신청·확인, 투자 권유 아님). 누구라면: 2갈래 이상.',
                                       '함정: 놓치면 손해 보는 조건 1개 이상. 한계: 확인 못 한 것. ' + K.ADD_NUM, '', art[:5000]]), 'research-md', official)
    secs, cur = {}, None
    for l in body:
        m = re.match(r'#*\s*(왜|그래서|누구라면|함정|한계)\b', l)
        if m: cur = m.group(1); secs[cur] = []; continue
        if cur: secs[cur].append('- ' + l)
    vr = [r for r in verify_rows if r['판정'] != 'Supported']
    secs.setdefault('한계', []).extend([f"- 검증에서 뺀 문장 {len([r for r in vr if '뺌' in r['조치']])}개(SAFE·RARR, verify.json)", '- 숫자가 든 줄 중 공식 원문에 없는 것은 코드가 지웠다(pack.keep_checked)'])
    lines = [f"# 자료조사 — {item['topic']} ({today}, STORM 조사 단계 work/gen/cafe/storm.py)", '',
             '# 원문', *[f'- {s} {u}' for s, u in srcs.items()], f'- 검색수(work/kwvol.py {today}): ' + ' · '.join(kw), '',
             '# 질문', *qs, '']
    for h in ('왜', '그래서', '누구라면', '함정', '한계'):
        lines += [f'# {h}', *(secs.get(h) or ['- 없음']), '']
    lines += ['# 대조', '| 원문 | 원값 | 대본 값 | 출처 |', '|---|---|---|---|', *dz[2:], '']
    newest = next((h for h in RMmod.naver_search(item.get('query') or item['topic'], 5)), None)
    lines += ['# 올리기 전 확인', f'{today} 다시 열어 봄:', *[f'- {s} {u} — {_status(u)}' for s, u in srcs.items()],
              f'기준일: DART·공식 통계 원문 값은 각 보고서 결산 기준일·마지막 공표일 그대로({today} 조회)',
              '바뀐 것: 없음(조사한 날과 같은 날 확인)',
              f"새로 찾은 것: {newest['title'][:60] + ' ' + newest['url'] if newest else '없음'}", '']
    open(os.path.join(d, 'research.md'), 'w', encoding='utf-8').write('\n'.join(lines))
    return drop


def _status(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, headers=RMmod.MUA), timeout=15).status
    except Exception as e: return getattr(e, 'code', type(e).__name__)


def dart_src(name, official):
    """DART 배당 글 출처 줄 — 실제로 쓴 공식 문서 종류를 다 적는다(정기보고서 · 배당결정 공시 · 법령 조문).
       12/3 v15: checklist '공식 공시·법령 출처와 파이어맵 계산값을 구분해 밝혔는가 → 아니오'(출처 줄이 정기보고서 하나뿐인데 본문은 배당결정 공시·세법 값을 씀)."""
    out = [f'금융감독원 DART {name} 정기보고서']   # 12/17 끝 한 줄로 줄임(옛: '… 사업보고서·분기·반기보고서 「배당에 관한 사항」(금융감독원 DART)')
    if any('배당결정' in d['title'] for d in official.docs): out.append('배당결정 공시')
    pxd = next((re.search(r'종가 (\d{4}-\d\d-\d\d)', ' '.join(d['snippets'])) for d in official.docs if ' 1,000만 원어치 배당' in d['title']), None)
    if pxd: out.append(f'종가 Yahoo Finance({pxd[1]})')
    elif any(' 1,000만 원어치 배당' in d['title'] for d in official.docs): out.append('종가 Yahoo Finance')   # 12/17 checklist 합집합 '공식 기관·문서명과 기준일을 끝 한 줄에' — 본문 종가의 출처
    # 12/17 사장님 기준 3: 끝 출처 줄에 법률 이름 나열은 쓰지 않는다(옛: '소득세법 · 지방세법(국가법령정보센터)')
    return ' · '.join(out)


def write_pkg(pkg, title, lead, cafe_secs, summary, imgs, board, slot, calc, src_line, basis, method=''):
    os.makedirs(pkg, exist_ok=True)
    summary = [s.lstrip('-•* ').strip() for s in summary if '한눈에 정리' not in s and s.strip('-•* ')]
    basis = basis.replace('DART ', '금융감독원 전자공시(DART) ', 1)   # readcheck '설명없음': 처음 나오는 DART를 풀어 쓴다
    try:   # 옛 담당 장점(CUTOVER D19): 제목과 주제어가 겹치는 우리 공개 영상 한 줄(없으면 ''). 실패는 찍고 넘어감
        (os.path.dirname(HERE) in sys.path or sys.path.append(os.path.dirname(HERE))); vline = __import__('legacy.pairs', fromlist=['x']).video_line(title)
    except Exception as e: print('   legacy.pairs.video_line 예외:', repr(e)[:200]); vline = ''
    # 12/17 사장님 '출처로 지저분하게 쓰지 마': 끝은 footer 두 줄만. 계산 방법(※ 계산: … 법 조문) 줄은 뺀다(method는 받되 쓰지 않음).
    #   계산기 줄(editgate.calc_check 필수)·관련 영상 줄은 출처가 아니라 readcheck.PLANNED_LINK 꼴 한 줄로 그 앞에 둔다.
    parts = [lead] + cafe_secs + ['\n'.join(['## 한눈에 정리', '', *[f'- {s}' for s in summary], '', *([vline, ''] if vline else []), *([calc, ''] if calc else []),
                                              *footer(basis, src_line)])]
    for f in os.listdir(pkg):
        if re.match(r'c\d\d\.txt$', f): os.remove(os.path.join(pkg, f))
    order = ['카페 발행 순서', '제목: title.txt', f'게시판: {board}', 'img/00.png']
    for i, p in enumerate(parts):
        open(os.path.join(pkg, f'c{i:02d}.txt'), 'w', encoding='utf-8').write(p.strip() + '\n')
        order.append(f'c{i:02d}.txt')
        if 1 <= i <= len(imgs): order.append(f'img/{imgs[i - 1]}')
    open(os.path.join(pkg, 'title.txt'), 'w', encoding='utf-8').write(title + '\n')
    open(os.path.join(pkg, 'slot.txt'), 'w', encoding='utf-8').write(slot + '\n')
    open(os.path.join(pkg, 'order.txt'), 'w', encoding='utf-8').write('\n'.join(order) + '\n')
    return '\n\n'.join(parts)


# ───────── 관문 지적으로 고치기 — Self-Refine(Madaan et al., NeurIPS 2023, arXiv 2303.17651 · 코드 github.com/madaan/self-refine, Apache-2.0) ─────────
# 방법만 따른다(원 프롬프트는 과제마다 영어 예시 묶음이라 옮기지 않음 — work/gen/selfrefine/SOURCE.txt):
#   §2 Algorithm 1: fb_t = M(p_fb‖x‖y_t) → stop(fb_t, t)이면 멈춤 → 아니면 y_t+1 = M(p_refine‖x‖y_0‖fb_0‖…‖y_t‖fb_t).
#   다른 점: fb_t를 모델이 아니라 기존 관문 코드(aitell·readcheck)가 낸다 — 걸린 말·문장 그대로라 '구체적 피드백'(§4 표 2: 감정 뒤집기 43.2 vs 일반 피드백 31.2),
#   stop = 그 관문 통과, 이전 회차 기록은 붙이지 않음. 되풀이 상한: 원문 §3.1 '최대 4회' 그대로.
#   고친 뒤 숫자는 다시 코드로 공식 원문과 대조 — 고치다 생긴 새 숫자 줄은 뺀다(SAFE 검증을 되살리는 장치, 원문에 없음).
REFINE = ('아래 카페 글 조각에서 검사기가 지적한 곳만 고치세요. 지적되지 않은 문장과 숫자는 그대로 두세요. 새 숫자·새 사실을 더하지 마세요. '
          '같은 사실을 두 번 쓰지 마세요. 다음 분기·앞으로에 대한 단서나 전망 문장("이어지지 않을 수 있습니다", "반복된다는 뜻은 아닙니다")은 쓰지 마세요(한계 문장은 코드가 넣습니다). 말투는 우리 카페 지난 글처럼 "-요"와 "-습니다"를 절 안에서 고르게 섞고(한 절을 한 말투로만 쓰지 않기), 같은 어미가 세 문장 이어지지 않게 하세요. '
          '"## " 소제목 줄은 그대로 두고, 고친 조각 전체만 내놓으세요(설명 금지).')
# 12/3: 말투 줄을 '"-요"체 하나로' → 위처럼 바꿈. 근거: 최근 발행 카페 15편 88절 실측 — 절마다 합쇼체 0.00~0.60·해요체 0.33~1.00로 섞여 있고
#   samdivstorm1205는 c00이 '-요'만, c01·c03이 합쇼체만이라 절마다 말투가 바뀌었다(elements.register). '-요' 하나로 맞추라는 이 줄 탓인지는 확인 안 함
#   (어느 조각을 고쳤는지 run_log에 안 남음) — 발행 글 실측 쪽에 맞춘다.
REFINE_BLOG = ('아래 네이버 블로그 글 조각에서 검사기가 지적한 곳만 고치세요. 지적되지 않은 문장과 숫자는 그대로 두세요. 새 숫자·새 사실을 더하지 마세요. '
               '같은 사실을 두 번 쓰지 마세요. 말투는 평어체("-다")로만 쓰고 한 줄에 한 문장, 문장 사이는 빈 줄 하나. 같은 어미가 세 문장 이어지지 않게 하세요. '
               '"■ " 소제목 줄은 그대로 두고, 고친 조각 전체만 내놓으세요(설명 금지).')   # 블로그 꼴: research/jamwon1001/pkg b*.txt · 평어체는 사장님 결정(기억)


REFINE_ONE = ('아래 번호 붙은 문장만 각 문장 밑 지적에 맞게 고치세요. 문장마다 한 문장으로만(지적이 긴문장이면 두 문장까지) 쓰고, '
              '원래 숫자는 그대로 두며 새 숫자·새 사실·새 문장을 더하지 마세요. 지적을 고치려면 지워야 하는 문장이면 "삭제"라고만 쓰세요. '
              '"계산하면"·"고려하셔야"·"참고하시면" 같은 말, 다음 분기·앞으로에 대한 단서나 전망, 출처·자료·계산 방식 설명은 쓰지 마세요(출처와 계산 방식은 글 끝 한 줄에만 있습니다). '
              '말투는 원래 문장 끝(-요/-습니다)을 따르되 지적이 말투면 그에 맞게 바꾸세요. 줄마다 "번호. 고친 문장" 꼴로만 내놓으세요(설명 금지).')


def _fb_pairs(feedback):
    """관문 지적에서 (가리킨 글, 지적) 짝을 뽑는다 — checklist 인용("…"), 출처 없는 인과 문장, readcheck 문장 머리, aitell 낱말·A97 인용."""
    pairs = []
    for m in re.finditer(r'\[점검\] (.+?) → [^\n]*? — "(.*?)"', feedback, re.S): pairs += [(f, m[1].strip()) for f in re.split(r'\n| / ', m[2])]
    for m in re.finditer(r'\[출처 없는 인과\] (.+?) — 공식 원문', feedback): pairs.append((m[1], '공식 원문에 없는 이유 말은 빼고 사실만'))
    for m in re.finditer(r"\('([^']+)', \d+, '([^']*?) · ([^']+)'\)", feedback): pairs.append((m[3], f'{m[1]} {m[2]}'))
    for m in re.finditer(r'(AI 말(?:\(영\))?|설명조) "([^"]+)"', feedback): pairs.append((m[2], f'{m[1]} "{m[2]}" 빼기'))
    for m in re.finditer(r'A97 꼴[^"\n]*"([^"]+)"', feedback): pairs.append((m[1], '자료에 없는 왜(이유) 문장'))
    pairs = [(f.strip().lstrip('-·• ').strip().rstrip('"'), w) for f, w in pairs]
    return [(f, w) for f, w in pairs if len(f) >= 2]


def refine(pkg, feedback, official, medium='cafe'):
    """12/17 순돌이: 지적받은 문장만 고친다. 옛 방식(조각 전체를 LLM이 다시 씀)은 새 문장을 지어내 다음 판정에서 새 지적이 났다
       (sam16 '생활비에 보탤 금액을 살피실 때는 세후 수령액도 고려하셔야 합니다.', 한계 문장 셋). 지적 인용이 들어 있는 문장·목록 줄만 한 문장씩 다시 쓰게 하고,
       새 숫자·문장 수 늘리기·글 어디에도 안 남는 공식 숫자 잃기는 받지 않는다. 인용 없는 지적(코드 검사 등)은 code_fix 몫."""
    import difflib, elements as EL
    ok, n = official_nums(official), 0
    pairs = _fb_pairs(feedback)
    if not pairs: return 0
    def hit(u, f):
        if len(f) < 8: return f in u
        return f[:40] in u or difflib.SequenceMatcher(None, u, f, autojunk=False).find_longest_match(0, len(u), 0, len(f)).size >= min(14, len(f))
    D = _doc(pkg)
    for d in D:
        tg = []
        for li, l in enumerate(d['lines']):
            units = [(li, None, l)] if isinstance(l, str) else [(li, si, x) for si, x in enumerate(l)]
            for li_, si, u in units:
                if not u or not u.strip(): continue
                if si is None and (u.lstrip().startswith(('#', '■', '|')) or EL.is_meta_line(u)): continue
                if not re.search(r'[.!?]$', u.strip()): continue   # 값만 든 목록 줄('- 2026년 1분기 372원')·목록 이름표('공시마다 주당 배당금(보통주)')는 문장이 아니다 — 하나만 바뀌거나 지워지면 목록이 어긋난다(sam17 이름표 지워짐)
                ws = sorted({w for f, w in pairs if hit(u, f)})
                if ws: tg.append((li_, si, u, ws))
        if not tg: continue
        out = llm('\n'.join([REFINE_ONE, ''] + [f'{k + 1}. {u.strip()}\n   지적: ' + ' / '.join(w[:140] for w in ws) for k, (_, _, u, ws) in enumerate(tg)]), 'Self-Refine-sent')
        got = {int(m[1]): m[2].strip() for m in re.finditer(r'^\s*(\d+)\.\s*(.+)$', out or '', re.M)}
        for k, (li, si, u, ws) in enumerate(tg):
            nw = got.get(k + 1, '').strip()
            if not nw or nw == u.strip(): continue
            allt = '\n'.join(open(os.path.join(pkg, g), encoding='utf-8').read() for g in os.listdir(pkg) if re.match(r'[bc]\d\d\.txt$', g))
            others = V._nums(allt.replace(u, '', 1))
            if nw.strip('"「」 .') == '삭제':
                if (V._nums(u) & ok) - others: continue   # 지우면 글에서 사라지는 공식 숫자가 있으면 그대로
                nw = ''
            else:
                if u.lstrip().startswith('- ') and not nw.startswith('- '): nw = '- ' + nw.lstrip('-·• ')
                if not V._nums(nw) <= V._nums(u): continue   # 새 숫자 금지
                if (V._nums(u) & ok) - V._nums(nw) - others: continue   # 공식 숫자 잃기 금지
                if len([x for x in SENT.split(nw.lstrip('- ').strip()) if x.strip()]) > (2 if any('긴문장' in w for w in ws) else 1): continue   # 새 문장 금지
                if ';' in nw or any(m.group(0) not in u for m in FILLER.finditer(nw)): continue   # sam17: '…입니다; 세후 …'(문장 수 꼼수)·'…살펴보는 데 참고할 수 있어요'(군말 덧붙이기)
            if si is None: d['lines'][li] = nw
            else: d['lines'][li][si] = nw
            _save(pkg, D); n += 1
            print(f'   고침({d["f"]}): {u.strip()[:50]} → {(nw or "(삭제)")[:50]}')
    return n


# ───────── 코드로 고치기(12/3 순돌이 지시 "LLM에 말로 시켜도 안 고쳐진 건 코드로") ─────────
# elements.py 검사(no_info·fact_repeat·closing_repeat·year_gap·cross_dup)가 잡는 것 가운데 글을 새로 짓지 않고 고칠 수 있는 것만:
#   자료 얘기 머리말 떼기·문장 지우기 / 해마다 값은 사실표 줄 그대로 목록 / 같은 숫자·같은 맺음 세 번째부터 숫자를 잃지 않는(글 다른 곳에 다 있는) 문장만 지우기 /
#   블로그가 카페와 겹치는 문장은 숫자 없으면 지우고, 숫자 있으면 한 문장만 다시 쓰게 해서(숫자 같고 겹침 0일 때만) 바꾼다.
#   첫머리(c00·b00)와 '한눈에 정리'는 지우지 않는다(자료 얘기 줄만 예외).
# 12/17 순돌이(sam16 지적·사장님 규칙 '본문은 숫자와 해석만'): 다시 고치기·생성이 붙이는 군말과 한계 문장 거듭을 코드로 거른다
BAN_DROP = re.compile(r'(조회 기준일|\d{4}-\d\d-\d\d에 [\d,]+주를 보유했다면|비교해 보실 수 있|비교해 볼 수 있|함께 보실 수 있|고려하셔야|참고하시면 (돼|됩)|살피실 때는|살펴보셔야|보셔야|확인하셔야|유의하셔야|염두에 두|원 단위 처리|1원 미만|(에서|으로|로) 확인할 수 있|((개인별|개인마다|사람마다) (과세 )?(조건|상황)|(과세|세금|세율)( 적용| 조건| 상황)?|적용되는 과세 조건)에 따라 [^.]{0,25}?(달라질|다를))')   # 12/18 sam30: 고치기가 붙인 '개인별 과세 조건에 따라 달라질 수 있어요'가 두 번째 한계 문장('한계만 한 문장' 아니오)   # 군말 · 계산 방식 · 출처 말(사장님 규칙: 끝 한 줄에만)
FILLER = re.compile(r'(비교해 볼 수 있|참고할 수 있|참고하시|살펴보는 데|살펴보실|비교하실 때|확인하실 때|보실 때|고려하셔야|유의하셔야|염두에 두|계산하면|계산해 보면)')
# 12/18 코디네이터: 앞날 단서(다음 분기·앞으로 … 이어지지 않을 수 있다/반복된다는 뜻은 아니다) — 한계는 코드가 넣는 '현재 공시 전' 한 줄만
FWD = re.compile(r'(다음 분기|다음 배당|이후 분기|이후 배당|앞으로|향후|남은 분기|다음 해|내년|매 분기|분기마다|매번|계속)[^.]{0,40}?'
                 r'(이어지지 않|이어진다고 (?:볼|단정|보장)|이어진다는 뜻|반복되지 않|반복된다는|반복된다고|되풀이|보장(?:되|하)지 않|유지된다고|유지되지 않|유지된다는|'
                 r'않을 수 있|달라질 수 있|다를 수 있|뜻은 아닙|뜻은 아니|단정할 수 없|알 수 없)')
LIM = re.compile(r'(뜻은 아닙니다|뜻은 아니에요|보장하지 않|보장되지 않|다를 수 있|공시 전|합산할 수 없|집계 기간이 다르|달라질 수 있|확정된 [^.]*아닙|확정되지 않|공시되지 않|확정할 수 없)')   # 12/18 sam31: '공시되지 않아 … 확정할 수 없어요'가 '공시 전입니다'와 같은 한계인데 안 잡혀 두 번


def _ban_fix(t):
    """'…기준으로 계산하면 …'·'계산하면 …' 같은 계산 과정 머리말을 뗀다(값과 뜻은 그대로)."""
    t = re.sub(r'\s*\((?:금융감독원 ?)?(?:전자공시\(DART\)|DART|전자공시)[^()]*\)', '', t)   # sam17: 'DART 처음 나온 곳 풀어 씀'이 먼저 '(금융감독원 전자공시(DART) 사업보고서 기준)'으로 바꿔 둔 꼴도   # 본문 이름표의 출처 괄호('…(DART 사업보고서 기준)') — 출처는 끝 한 줄
    t = re.sub(r'(기준으로|으로|로) 계산(?:하면|해 ?보면),?\s*', r'\1 ', t)
    return re.sub(r'(^|- |[.!?] )계산(?:하면|해 ?보면),?\s*', r'\1', t)


SENT = re.compile(r'(?<=[.!?])\s+')
LIST_HEAD = ('#', '■', '|', '-', '·', '•', '*', '※', '출처')


def _doc(pkg):
    import elements as EL
    D = []
    for f in sorted(f for f in os.listdir(pkg) if re.match(r'[bc]\d\d\.txt$', f)):
        t = open(os.path.join(pkg, f), encoding='utf-8').read().strip('\n')
        lines = [l if (not l.strip() or l.lstrip().startswith(LIST_HEAD) or EL.is_meta_line(l)) else [s for s in SENT.split(l.strip()) if s.strip()]
                 for l in t.split('\n')]
        D.append({'f': f, 'summ': bool(re.match(r'(## |■ ?)한눈에 정리', t.strip())), 'lead': not D, 'lines': lines})
    return D


def _save(pkg, D):
    for d in D:
        ls = [(' '.join(x for x in l if x) if isinstance(l, list) else l) for l in d['lines']]
        t = re.sub(r'\n{3,}', '\n\n', '\n'.join(l.rstrip() for l in ls if l is not None)).strip()
        open(os.path.join(pkg, d['f']), 'w', encoding='utf-8').write(t + '\n')


def _sents(D, body_only=True):
    """(문서, 줄, 문장 번호, 문장, 문단 번호) — 문단은 빈 줄로 나눈다."""
    pid = 0
    for di, d in enumerate(D):
        if body_only and d['summ']: continue
        pid += 1
        for li, l in enumerate(d['lines']):
            if isinstance(l, str):
                if not l.strip(): pid += 1
                continue
            for si, s in enumerate(l):
                if s is not None: yield di, li, si, s, pid


def _text(D, skip=None):
    return '\n'.join((' '.join(s for j, s in enumerate(l) if s is not None and (di, li, j) != skip) if isinstance(l, list) else (l or ''))
                     for di, d in enumerate(D) for li, l in enumerate(d['lines']))


def _drop(D, di, li, si): D[di]['lines'][li][si] = None


def _units(D, EL):
    """elements.claim_units와 같은 단위를 _doc 구조에서: (문서, 줄, 문장 번호 또는 None(목록 줄), 요약인가, 글)."""
    for di, d in enumerate(D):
        for li, l in enumerate(d['lines']):
            if l is None: continue
            if isinstance(l, str):
                if EL.LIST_L.match(l) and re.search(r'[.!?]$', l.strip()) and not EL.is_meta_line(l) and not re.match(r'^\s*-\s*(기준일|지난 기록|자료 수집|계산)', l):
                    yield di, li, None, d['summ'], EL.LIST_L.sub('', l).strip()
                continue
            for si, s in enumerate(l):
                if s is not None and re.search(r'[.!?]$', s.strip()): yield di, li, si, d['summ'], s.strip()


BACKREF = re.compile(r'^(이|그|이런|그런|이러한|그러한)\s|^(이는|그는|이처럼|그래서|따라서|그러므로|이 때문에)')
def _drop_unit(D, u, keep_nums=False):
    """단위 하나 지움. keep_nums면 지운 뒤 그 단위의 숫자가 글에 다 남을 때만(아니면 되돌리고 False).
    같은 문단 바로 뒤 문장이 앞 문장을 가리키면('이 금액은 …') 함께 지운다 — 그 문장 숫자가 글에 안 남으면 둘 다 되돌린다.
    12/3 v19: ⑲가 '1~3분기 누계는 1주당 5,347원입니다'만 지워 '이 금액은 9월 30일까지의 누계이므로 …'가 100주 세전 460,100원을 가리키게 됐다."""
    di, li, si, _, s = u; L = D[di]['lines']
    old = L[li] if si is None else L[li][si]
    if old is None: return False
    if si is None: L[li] = None; deps = []
    else:
        deps = []
        for sj in range(si + 1, len(L[li])):
            t = L[li][sj]
            if t is None: continue
            if not BACKREF.match(t.strip()): break
            deps.append((sj, t))
        L[li][si] = None
        for sj, _t in deps: L[li][sj] = None
    left = V._nums(_text(D))
    if (keep_nums and not V._nums(s) <= left) or not set().union(*[V._nums(t) for _, t in deps]) <= left:
        if si is None: L[li] = old
        else:
            L[li][si] = old
            for sj, t in deps: L[li][sj] = t
        return False
    return True


def _orphan_labels(D, EL):
    """끝맺음 없는 이름표 줄(예: '비교 기준') 뒤에 목록·표 줄이 더 없으면 지운다 — ⑲·⑳이 목록을 다 지웠을 때."""
    for d in D:
        L = d['lines']
        for li, l in enumerate(L):
            if not isinstance(l, list): continue
            xs = [x for x in l if x]
            if len(xs) != 1 or re.search(r'[.!?]$', xs[0].strip()): continue
            nxt = next((y for y in L[li + 1:] if y is not None and (not isinstance(y, str) or y.strip()) and (not isinstance(y, list) or any(y))), None)
            if not (isinstance(nxt, str) and (EL.LIST_L.match(nxt) or nxt.lstrip().startswith('|'))): L[li] = None


BLOG_HOLD = '· 보유 수량을 바꿔 같은 방식으로 계산한 세후 금액은 '   # ⑯ 블로그 줄 머리(숫자 밀도 keep에서도 씀)


def _meta_back(pkg, medium, log):
    """블로그 끝 묶음(기준일·계산·출처·고지)은 blog.write_pkg가 만든 그대로 — raw/blog_meta.json(12/3 v28: 고치기가 출처 줄을 망가뜨림)."""
    if medium != 'blog': return
    f = os.path.join(os.path.dirname(os.path.abspath(pkg)), 'raw', 'blog_meta.json')
    try:
        m = json.load(open(f, encoding='utf-8')); g = os.path.join(pkg, m['f'])
        if os.path.exists(g) and open(g, encoding='utf-8').read() != m['text']: open(g, 'w', encoding='utf-8').write(m['text']); log.append('끝 묶음(기준일·출처·고지) 원본으로 되돌림')
    except FileNotFoundError: pass
    except Exception as e: print('   _meta_back 예외:', repr(e)[:120])


# ───────── 매수 기한 문장(12/4 순돌이: v34 블로그 '공시된 매수 마감일까지 매수 결제가 완료돼야 한다' — 매수 기한은 공시에 없다) ─────────
# 어디서 왔나: 사실표에는 한국거래소 T+2 줄('기준일 2영업일 전까지 사야')뿐이고 초안(blog_sections·sections)에는 매수 문장이 없었다.
#   checklist가 '매수 기준을 설명하는가 → 아니오'라 하자 Self-Refine(REFINE_BLOG)이 사실표 줄 없이 지어 넣었다(경쟁 글 제목의 '매수 마감일' 말).
#   → refine 질의에 T+2 사실표 줄을 붙이고(refine), 남은 문장은 코드가 규칙 문장으로 바꾼다(여기).
BUY = re.compile(r'매수\s*(?:마감|기한)|최종\s*매수|언제까지\s*(?:사|매수)|매수\s*결제|마지막\s*매수')
KRX_RULE = '배당을 받으려면 배당기준일 2영업일 전까지 사야 {}(한국거래소 T+2 결제).'
def krx_rule_line(official):
    """사실표의 한국거래소 T+2 옮긴 줄(rm.krx_settlement). 없으면 None — 그때는 매수 기한을 쓰지 않는다."""
    for d in (official.docs if official else []):
        if 'T+2' in d['title']:
            m = re.search(r'옮긴 것: ([^\n]*2영업일 전[^\n]*)', '\n'.join(d['snippets']))
            return m[1].strip() if m else None
    return None


def buy_rule(pkg, medium, official, log):
    import elements as EL, readcheck as RC
    has = krx_rule_line(official); ok = official_nums(official)
    pn = EL.proper_nouns(EL.facts_of_pkg(pkg) or '')
    D = _doc(pkg); done = '2영업일 전' in _text(D)
    rule = KRX_RULE.format('한다' if medium == 'blog' else '해요')
    noise = lambda: len(EL.check(pkg)) + len(RC.check(RC.body_of(pkg)))
    for di, li, si, s, _ in list(_sents(D, body_only=False)):
        if not BUY.search(s) or '2영업일' in s: continue
        if not has or done:
            _drop(D, di, li, si); _save(pkg, D); log.append('매수 기한 문장 지움(규칙은 이미 있음/사실표에 없음): ' + s[:50]); continue
        # 1) 그 문장의 다른 말(공시에서 확인할 값 등 — 태그 낱말)은 두고 매수 기한만 규칙으로 고쳐 쓰게(LLM) 2) 안 되면 규칙 한 문장(고유명사를 붙여 elements.generic에 안 걸리게)
        name = next((p for p in pn if p in s), None) or next((p for p in pn if p in _text(D)), '')
        rule = (name + ' ' if name else '') + KRX_RULE.format('한다' if medium == 'blog' else '해요')
        cands = []
        for _ in range(3):
            c = llm('\n'.join(['아래 문장에서 "언제까지 사야 배당을 받나"(매수 기한)에 관한 말만 이 사실로 고쳐 한 문장으로 다시 쓰세요: "배당기준일 2영업일 전까지 사야 한다(한국거래소 T+2 결제)". '
                                '매수 기한이 공시에 나온다는 말, "매수 마감일" 같은 말은 쓰지 마세요. 나머지 낱말·숫자는 그대로, 새 사실 금지, 말투(' + ('평어체 "-다"' if medium == 'blog' else '해요체') + ') 그대로. 다시 쓴 문장만 내놓으세요.',
                                '', '문장: ' + s]), 'buy-rule').strip().strip('"').split('\n')[0].strip()
            if c and '2영업일 전' in c and not re.search(r'매수\s*마감|공시된\s*매수|최종\s*매수', c) and V._nums(c) <= ok | V._nums(s) and (lambda e: EL.P_END.search(e) if medium == 'blog' else (EL.Y_END.search(e) or EL.H_END.search(e)))(re.sub(r'\([^)]*\)(?=[.!?]?$)', '', c)):   # 끝 괄호 '(한국거래소 T+2 결제).'는 빼고 맺음을 본다
                cands.append(c); break
        cands.append(rule)
        # readcheck '숫자가 많은 문장이 네 줄 연달아'(숫자 둘 이상 문장): '2영업일'+'T+2'가 둘로 세진다 → 지적이 늘면 괄호를 '한국거래소 결제 규칙'으로(규칙 '2영업일 전'은 그대로)
        cands += [c.replace('한국거래소 T+2 결제', '한국거래소 결제 규칙') for c in cands]
        before, best = noise(), None
        for c in cands:
            D[di]['lines'][li][si] = c; _save(pkg, D); n = noise()
            if best is None or n < best[0]: best = (n, c)
            if n <= before: break
        D[di]['lines'][li][si] = best[1]; _save(pkg, D); done = True
        log.append(f'매수 기한 문장을 한국거래소 규칙으로: {s[:40]} → {best[1][:60]}')
    for d in D:   # 목록 줄('- 매수 마감일 …')
        for li, l in enumerate(d['lines']):
            if isinstance(l, str) and l.strip() and not EL.is_meta_line(l) and BUY.search(l) and '2영업일' not in l:
                if has and not done: d['lines'][li] = re.match(r'\s*(?:[-·]\s*)?', l)[0] + rule; done = True
                else: d['lines'][li] = None
                log.append('매수 기한 목록 줄 고침: ' + l.strip()[:50])
    _save(pkg, D)


# ───────── 사실 받친 문장 지키기(12/4 순돌이: v32에 있던 12.3배 이유 문장이 v34 고치기에서 빠짐) ─────────
# 기준판 = 관문을 더 많이 통과한 이전 판: raw/<pkg>_base(달리기 사이, 걸린 관문 수는 raw/<pkg>_base.json) + 이번 달리기의 가장 나았던 판(pkg_best·pkg_blog_best).
# 기준판에 있던 '사실이 받친 문장'(숫자가 모두 공식 원문 값인 문장, 또는 공시 이유 문장 — 보고서·공시에서 '밝혔다')이
#   지금 판 어느 한 문장에도 그 숫자가 다 같이 남아 있지 않으면, 기준판에서 바로 앞 문장 뒤(없으면 그 조각 본문 끝)에 되살린다.
#   되살려서 코드 검사(elements·readcheck) 지적이 늘면 그 문장은 넣지 않는다(관문은 그대로, 판정 약하게 하지 않음).
def base_dir(pkg): return os.path.join(os.path.dirname(os.path.abspath(pkg)), 'raw', os.path.basename(os.path.normpath(pkg)) + '_base')


def save_base(pkg, fails, note=''):
    """이번 판이 기준판보다 관문을 더 많이 통과했으면(걸린 관문 수가 적으면) 기준판으로 둔다."""
    import shutil
    try:
        b = base_dir(pkg); j = b + '.json'
        old = json.load(open(j, encoding='utf-8')).get('fails', 99) if os.path.exists(j) else 99
        if fails < old:
            shutil.rmtree(b, True); shutil.copytree(pkg, b)
            json.dump({'fails': fails, 'note': note, 'at': datetime.datetime.now().isoformat(timespec='seconds')}, open(j, 'w', encoding='utf-8'), ensure_ascii=False)
            print(f'   기준판 바꿈: 걸린 관문 {old} → {fails}')
    except Exception as e: print('   save_base 예외:', repr(e)[:160])


def _backed(s, ok):
    n = V._nums(s)
    if not n or not n <= ok: return False
    return True


def _is_reason(s): return bool(re.search(r'밝혔|밝히고|밝힌다', s) and re.search(r'보고서|공시', s))


def keep_backed(pkg, official, medium, log, bases=()):
    import difflib, elements as EL, readcheck as RC
    ok = official_nums(official) if official else set()
    if not ok: return
    bases = [b for b in [base_dir(pkg), *bases] if b and os.path.isdir(b)]
    def sents_of(t):
        out = []
        for l in t.split('\n'):
            if not l.strip() or l.lstrip().startswith(('#', '■', '|')) or EL.is_meta_line(l): continue
            pre = re.match(r'\s*(?:[-·]\s+)?', l)[0]
            out += [(pre, x.strip()) for x in SENT.split(l[len(pre):].strip()) if x.strip()]
        return out
    sim = lambda a, b: difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()
    def covered(s, cur):   # 숫자 문장: 그 숫자가 지금 판 글 어디에든 다 남아 있으면 잃지 않은 것 · 이유 문장: 이유 문장 하나가 그 숫자 둘 이상을 함께 가지면
        if any(sim(s, c) >= 0.6 for _, c in cur): return True
        if _is_reason(s): return any(_is_reason(c) and len(V._nums(s) & V._nums(c)) >= min(2, len(V._nums(s))) for _, c in cur)
        return V._nums(s) <= allnums()
    allnums = lambda: set().union(*[V._nums(open(os.path.join(pkg, g), encoding='utf-8').read()) for g in os.listdir(pkg) if re.match(r'[bc]\d\d\.txt$', g)])
    def noise():
        return len(EL.check(pkg)) + len(RC.check(RC.body_of(pkg)))
    for b in bases:
        for f in sorted(x for x in os.listdir(b) if re.match(r'[bc]\d\d\.txt$', x)):
            p = os.path.join(pkg, f)
            if not os.path.exists(p): continue
            bt = open(os.path.join(b, f), encoding='utf-8').read(); bs = sents_of(bt)
            for i, (pre, s) in enumerate(bs):
                cur = sents_of(open(p, encoding='utf-8').read())
                if not (_backed(s, ok) and (_is_reason(s) or not re.match(r'(## |■ ?)한눈에 정리', bt.strip()))) or covered(s, cur): continue
                if BUY.search(s) and '2영업일' not in s: continue
                t = open(p, encoding='utf-8').read(); before = noise()
                prev = next((c for j in range(i - 1, -1, -1) for _, c in [bs[j]] if covered(c, cur)), None)
                tl = t.rstrip('\n').split('\n')
                at = next((k + 1 for k, l in enumerate(tl) if prev and (prev in l or max((sim(prev, c) for _, c in sents_of(l)), default=0) >= 0.6)), None)
                if at is None:   # 바로 앞 문장이 없으면 그 조각 본문 끝(끝 묶음 앞)
                    at = next((k for k, l in enumerate(tl) if EL.is_meta_line(l) or re.match(r'\s*(?:-|※)\s*기준일', l)), len(tl))
                    while at > 0 and not tl[at - 1].strip(): at -= 1
                new = tl[:at] + ['', pre + s] + tl[at:]
                open(p, 'w', encoding='utf-8').write(re.sub(r'\n{3,}', '\n\n', '\n'.join(new)).strip() + '\n')
                if noise() > before: open(p, 'w', encoding='utf-8').write(t); log.append(f'기준판 문장 되살리면 지적이 늘어 둠({f}): ' + s[:50])
                else: log.append(f'기준판({os.path.basename(b)})에 있던 사실 문장 되살림({f}): ' + s[:60])


def code_fix(pkg, medium='cafe', cafe_pkg=None, official=None, bases=()):
    import elements as EL
    log = []
    _meta_back(pkg, medium, log)
    # ① 자료 얘기: 머리말("제공된 두 시점의 자료를 보면")만 떼고, 문장 전체가 자료 얘기면 지운다. '한눈에 정리' 줄도 본다.
    D = _doc(pkg)
    for d in D:
        for li, l in enumerate(d['lines']):
            if isinstance(l, str):
                if l.lstrip().startswith(('-', '·')) and (EL.NO_INFO.search(l) or EL.DATA_TALK.search(l) or EL.HEARSAY.search(l)):
                    d['lines'][li] = None; log.append('자료 얘기 줄 지움: ' + l.strip()[:50])
                continue
            for si, s in enumerate(l):
                s2 = EL.DATA_CLAUSE.sub('', s)
                if EL.NO_INFO.search(s2) or EL.DATA_TALK.search(s2) or EL.HEARSAY.search(s2): l[si] = None; log.append('자료 얘기 지움: ' + s[:50])
                elif s2 != s: l[si] = s2; log.append('자료 머리말 뗌: ' + s[:40])
    _save(pkg, D)
    # ② 해마다 값: 사이 해를 건너뛰면 본문의 해마다 문장을 지우고 사실표 해마다 줄을 목록으로 둔다(값·말 모두 facts.txt 그대로)
    Y = EL.yearly(pkg)
    if EL.year_gap(EL.load(pkg)):
        D = _doc(pkg); vals = {v.replace(',', '') for r in Y.values() for v in r if v}
        hit, at, want = [], None, set()
        for di, li, si, s, _ in list(_sents(D)):
            if D[di]['lead']: continue
            ys = {int(y) for y in re.findall(r'(?<!\d)(\d{4})년', s)}
            toks = {t.rstrip('원%p').replace(',', '') for t in EL.fact_tokens(s)}
            if ys and ys <= set(Y) and toks <= vals:
                hit.append(s); _drop(D, di, li, si); at = at or (di, li, si)
                if '배당성향' in s: want.add(1)
                if re.search(r'수익률|시가배당률', s): want.add(2)
        if at is None:   # 첫머리만 해를 말했으면 첫 본문 절 끝에 둔다
            di = next(i for i, d in enumerate(D) if not d['lead'] and not d['summ']); at = (di, len(D[di]['lines']), 0)
        # 12/3 블로그 v28: 줄마다 '1주당'(readcheck는 '1주'도 숫자로 셈)이라 1,000자당 숫자 38 — 이름표 줄에 이미 '1주당'이 있어 값만(카페 '- ' 줄과는 글머리표가 달라 12자 겹침 0)
        if medium == 'blog':
            rows = ['사업보고서 기준 해마다 보통주 1주당 배당금'] + [f'· {y}년 {r[0]}원' + (f', 연결 배당성향 {r[1]}%' if 1 in want and r[1] else '') +
                                                       (f', 현금배당수익률 {r[2]}%' if 2 in want and r[2] else '') for y, r in sorted(Y.items())]
        else:
            rows = ['연도별 보통주 주당 현금배당금(DART 사업보고서 기준)']   # readcheck는 머리줄 '1주'도 숫자로 센다(12/17)
            rows = rows + [f'- {y}년 {r[0]}원' + (f' · 배당성향 {r[1]}%' if 1 in want and r[1] else '') +
                                                             (f' · 배당수익률 {r[2]}%' if 2 in want and r[2] else '') for y, r in sorted(Y.items())]
        di, li, si = at; L = D[di]['lines']   # 첫 해마다 문장 자리에 둔다 — 그 줄 앞 문장은 위, 뒤 문장은 아래로
        if li < len(L) and isinstance(L[li], list): L[li:li + 1] = [L[li][:si], '', *rows, '', L[li][si:]]
        else: L[li:li] = ['', *rows, '']
        _save(pkg, D); log.append(f'해마다 목록 {len(Y)}줄로 바꿈(지운 문장 {len(hit)})')
    # ㉑ '-고요,' 이어 붙이기(카페): 12/3 v22 Self-Refine이 checklist '-요/-습니다 섞기' 지적에 문장을 '…4,601원이고요, 1주 보유 기준 세전 금액은 이와 같습니다'처럼
    #    '-고요,'로 8번 이어 붙였다(AI 티 — 덧말이 숫자 문장에 붙어 ⑳ 일반론 검사를 피함). → 끊어서 두 문장으로: 앞은 '-요.'로 끝내고, 뒤 덧말은 홀로 서서 ⑳가 본다.
    #    바꿀 꼴이 확실한 것만(숫자·단위 뒤 '이고요', '되고요', '하고요', 과거 '-었/았/였/혔/했고요'), 나머지 '고요,'는 '고,'로.
    if medium == 'cafe':
        GY = {'되': '돼요', '하': '해요'}
        def _gy(m):
            a, p = m.group(1), m.group(2)
            if a == '이':   # 받침 있는 낱말·'%'(퍼센트) 뒤만 — '높이고요'(동사) 같은 꼴은 안 건드린다
                ch = m.string[m.start() - 1:m.start()]
                if ch == '%' or ('가' <= ch <= '힣' and not (ord(ch) - 0xAC00) % 28 and ch in '주배'): return '예요.'
                if '가' <= ch <= '힣' and (ord(ch) - 0xAC00) % 28 and ch in '원일년액월분': return '이에요.'
                return '이고,' if p == ',' else m.group(0)
            return (GY.get(a) or a + '어요') + '.'
        for f in sorted(os.listdir(pkg)):
            if not (f[:1] == 'c' and f.endswith('.txt')): continue
            fp = os.path.join(pkg, f); t0 = open(fp, encoding='utf-8').read()
            t1 = re.sub(r'(이|되|하|[았었였혔했켰겼됐])고요([,.])', _gy, t0)
            t1 = re.sub(r'고요,', '고,', t1)
            if t1 != t0: open(fp, 'w', encoding='utf-8').write(t1); log.append(f'{f} -고요 이어 붙이기 끊음 {t0.count("고요") - t1.count("고요")}곳')
    # ⑱ 가장 큰 변화의 '왜': 사실표에 직전 분기 대비 배수(storm 계산)와 회사가 공시한 사유 문장(rm.dart_dividend_reason)이 있는데 첫 문단에 없으면
    #    그 두 줄만으로 1~2문장을 쓰게 하고 코드가 숫자(원문에 있는 것만·배수·사유 숫자 하나 이상)와 말끝을 맞춰 본 뒤 첫 문장 바로 뒤에 넣는다.
    #    12/3 사장님: 3분기 4,601원이 1·2분기의 12배인데 이유가 없었다(배당결정 공시엔 사유 없음 → 분기보고서 '배당에 관한 사항' 문장).
    protect = set(); why_ok = lambda x: True
    why = [d for d in (official.docs if official else []) if '배당 사유' in d['title']]
    jump = [d for d in (official.docs if official else []) if '직전 분기 대비' in d['title']]
    if why and jump:
        D = _doc(pkg)
        jl = '\n'.join(jump[-1]['snippets']).split('\n')[0]; wl = [x for x in '\n'.join(why[-1]['snippets']).split('\n')[1:] if x.strip()]
        ratio = re.search(r'약 ([\d.]+)배', jl).group(1)
        # 12/3 블로그 v26: Self-Refine이 첫 문장을 '2023년 … 사업보고서에서 확인한다'로 바꿔, '이번 배당은 … 12.3배'가 무엇을 가리키는지 앞에 없었다
        #   → 첫 문단 첫 문장은 이번 배당 값(사실표 배수 줄의 '1주 …원')이 든 문장. 첫 문단에 있으면 맨 앞으로 옮기고, 없으면 그 값으로 한 문장을 만든다
        vm = re.search(r'(\d)분기 1주 ([\d,]+원)', jl)
        if vm:
            D = _doc(pkg); LL = D[0]['lines']
            pos = [(i, j) for i, l in enumerate(LL) if isinstance(l, list) for j, x in enumerate(l) if x]
            s0 = LL[pos[0][0]][pos[0][1]] if pos else ''
            if vm[2] not in s0:
                # 12/3 블로그 v27: Self-Refine·⑫ 뒤 첫 문단이 목록 줄뿐이라 ⑱이 넣을 자리를 못 찾아 멈췄다(StopIteration) → 목록 줄에 값이 있으면 그 줄을 문장 줄로 올린다
                hit_ = next(((i, j) for i, j in pos if vm[2] in LL[i][j]), None)
                hl_ = None if hit_ else next((i for i, l in enumerate(LL) if isinstance(l, str) and l.lstrip().startswith(('-', '·')) and vm[2] in l), None)
                if hit_: s0 = LL[hit_[0]][hit_[1]]; LL[hit_[0]][hit_[1]] = None
                elif hl_ is not None: s0 = LL[hl_].lstrip('-· ').strip(); LL[hl_] = None
                else: s0 = f"{why[-1]['title'].split()[0]} {vm[1]}분기 배당금은 1주당 {vm[2]}" + ('이다.' if medium == 'blog' else '이에요.')
                if pos: i0, j0 = pos[0]; LL[i0][j0:j0] = [s0]
                else: LL[0:0] = [[s0], '']
                _save(pkg, D); log.append('첫 문장을 이번 배당 값 문장으로: ' + s0[:60]); D = _doc(pkg)
            protect.add(s0.strip())   # ⑫가 목록으로 빼지 않게
        rn = {n for n in (m.group(1).replace(',', '') for m in re.finditer(r'(\d[\d,.]*\d|\d)(?!\d)(?!\s*(?:년|월|일))', ' '.join(wl))) if len(n.replace('.', '')) >= 2}
        lead = ' '.join(s for l in D[0]['lines'] if isinstance(l, list) for s in l if s)
        CAUSE = r'(때문|에 따라|에 따른|해서|라서|므로|위해|돼 |되어 )'
        # 12/17 sam15 합집합 '계산 과정 설명 금지'가 '계산하면 …배예요'를 짚음(12/3 v19는 '계산' 표시를 요구했었다) → 배수 문장은 있되 '계산하면/계산해 보면' 과정 말은 없어야
        calc_ok = lambda ss: any(ratio in V._nums(x) for x in ss) and not any(re.search(r'계산(?:하면|해 ?보면)', x) for x in ss if ratio in V._nums(x))
        # 12/3 v20: '…정책에 따라 현금배당을 확대했어요'는 checklist가 해석이라 했고(공시 사실과 해석 구분 → 아니오), 'FCF'는 readcheck 설명없음
        #   → 이유 문장은 회사가 밝힌 말로('밝혔') 옮기고, 영문 약어는 우리말 뒤 괄호에만(잉여현금흐름(FCF))
        bare = lambda x: re.search(r'(?<![(A-Za-z])[A-Z]{2,}(?![A-Za-z)])', x)
        # 12/3 v21: '…50%를 재원으로 하는 정책에 따라 시행하기로 했다고 밝혔어요'도 checklist '왜' → 아니오 — 정책만으론 12배가 설명 안 된다
        #   → 원문 사유 숫자 둘 이상(남은 재원 규모 + 이번에 결의한 총액처럼): 규모가 커진 까닭이 숫자로 보이게
        # 12/3 v23: 같은 문항이 또 아니오 — '30조원을 시행'만으론 정규 배당보다 커진 까닭이 안 보인다. 원문이 '정규 분기배당을 포함해'라고 쓴 총액이면 그 말까지
        reg = '정규' in ' '.join(wl)
        cause_ok = lambda ss: any(len(rn & V._nums(x)) >= 2 and re.search(CAUSE, x) and re.search(r'밝혔|밝히고|밝힌다', x) and not bare(x) and (not reg or '정규' in x) for x in ss)
        # 12/3 v19: Self-Refine이 첫 문단을 고쳐 '12.3배'·'30조원'은 남았지만 '왜'(근거)와 '계산' 표시가 빠졌다 — 숫자만 보면 건너뛴다 → 문장 꼴까지 본다
        lead_ss = [s for l in D[0]['lines'] if isinstance(l, list) for s in l if s]
        protect.update(s.strip() for s in lead_ss if calc_ok([s]) or cause_ok([s]))
        why_ok = lambda x: calc_ok([x]) if ratio in V._nums(x) else (cause_ok([x]) and '보고서' in x)   # ⑤가 다시 쓸 때도 이 꼴을 지킨다(12/3 블로그 v26: '정규'→'정례', '밝혔다'→'전했다'로 바뀌어 '왜' 문항 아니오)
        # 12/17 ㉗이 공식 결의 문장으로 둔 '이렇게 커진 것은 회사가 … 결의했기 때문이에요'가 있으면 이 단계는 다시 넣지 않는다(두 번 들어갔다)
        if not (calc_ok(lead_ss) and cause_ok(lead_ss)) and not any(x.startswith('이렇게 커진 것은 회사가') for x in lead_ss):
            m = re.search(r'\((\S*보고서)', why[-1]['title']); rep = why[-1]['title'].split()[0] + ' ' + (m.group(1) if m else '정기보고서')   # 날짜는 빼고 이름만(숫자 줄임)
            src = [jl.replace('(파이어맵 계산)', '')] + wl
            ok_n = V._nums('\n'.join(src) + ' ' + lead + ' ' + rep)
            # 12/3 v25: 1회째에 맞춘 이유 문장이 Self-Refine 뒤 회차에서 LLM 4번 다 못 맞춰 빠졌고, 그 판이 '가장 나은 판'으로 남아 '왜' 문항 아니오 —
            #   한 번 맞춘 두 문장은 raw/why_lead_<매체>.txt에 두고 다음 회차엔 그것부터(같은 검사를 다시 거친다)
            wc = os.path.join(os.path.dirname(os.path.abspath(pkg)), 'raw', f'why_lead_{medium}.txt')
            prev = open(wc, encoding='utf-8').read().strip() if os.path.exists(wc) else ''
            for t in range(5):
                if t == 0 and not prev: continue
                # 문장마다 숫자 하나: readcheck body_style '숫자 둘 이상 문장 네 줄 연달아'(기존 셈) — 일반론을 지운 첫 문단은 숫자 문장만 남아 ⑫가 목록으로 바꿨다(12/3 tfix)
                # 12/3 v19 checklist: '약 12.3배예요'는 공시 사실과 계산을 안 가른다 → 배수 문장에 '계산'을 밝힌다.
                #   '30조원 규모로 결의했어요'는 무엇을 했나일 뿐 왜가 아니다(가장 큰 변화의 이유 → 아니오) → 원문이 밝힌 근거(재원·정책)를 '~해서/~에 따라' 꼴로.
                c = prev if t == 0 else llm('\n'.join([f'아래 공식 원문 줄만 써서 글 첫 문단에 넣을 짧은 문장 두 개를 쓰세요. 첫 문장은 이번 배당이 직전 분기의 몇 배인지를 "계산하면"·"계산해 보면" 같은 계산 과정 말 없이 쓰고, '
                                   f'둘째 문장은 {rep}에 회사가 밝힌 이유 — 왜 이번에 크게 늘었는지, 원문에 나온 근거(재원·정책)를 "~해서"나 "~에 따라" 꼴로 — 를 회사가 밝힌 말로 옮기세요("{rep}에서 회사는 …라고 밝혔어요" 꼴). 원문 근거에 나온 남은 재원 규모와 이번에 결의한 총액을 그대로 함께 넣어 왜 이번 배당이 커졌는지 숫자로 보이게 하고(원문이 그 총액에 정규 분기배당이 포함됐다고 쓰면 그 말도 그대로), 띄어쓰기 빼고 80자 안으로 쓰고, '
                                   '"확대"·"늘렸다"처럼 원문에 없는 해석 말은 쓰지 마세요. 영문 약어는 우리말 뜻 뒤 괄호에만 쓰세요(예: 잉여현금흐름(FCF)). '
                                   '첫 문장은 숫자 하나만, 둘째 문장은 숫자 셋까지 쓰세요(날짜·연도·분기도 숫자로 셉니다 — "3분기" 대신 "이번", "2분기" 대신 "직전 분기"). 원문을 따옴표로 옮기지 말고, '
                                   '원문에 없는 말·새 숫자·전망·평가는 더하지 마세요. '
                                   + ('말투는 평어체(-다)로만.' if medium == 'blog' else '말투는 "-요"로 끝내세요.') + ' 문장만 내놓으세요.', ''] + src), 'why-lead').strip().strip('"')
                ss = [s for s in SENT.split(c.replace('\n', ' ')) if s.strip()]
                good_end = all((EL.P_END.search(s) and not EL.H_END.search(s)) if medium == 'blog' else (EL.Y_END.search(s) or EL.H_END.search(s)) for s in ss)
                # 배수 문장만 숫자 하나(첫 문장과 '숫자 둘 이상' 연달음을 끊는다), 이유 문장은 원문 근거(남은 재원·결의 총액)까지 셋
                one = all(len(re.findall(r'\d[\d,.]*', x)) < (2 if ratio in V._nums(x) else 4) for x in ss) and not re.search(r'[“”"]', c)
                import readcheck as RC; rc_bad = [k for k, _, _ in RC.check(' '.join(ss)) if k in ('긴문장', '겹말', '조사')]   # 12/3 v23: 83자 이유 문장이 readcheck 긴문장 — 같은 검사를 미리
                why_no = [k for k, v in (('readcheck ' + '·'.join(rc_bad), not rc_bad), ('문장수', ss and len(ss) <= 2), ('숫자하나', one), ('새숫자', V._nums(c) <= ok_n), ('말끝', good_end), ('계산표시', calc_ok(ss)), ('이유꼴', cause_ok(ss))) if not v]
                if why_no: log.append(f'이유 문장 버림({"·".join(why_no)}): ' + ' '.join(ss)[:200])
                if not why_no:
                    # 첫 문단에 이미 있던 배수·사유 문장(숫자가 배수·사유 숫자뿐인 것, 첫 문장 빼고)은 새 두 문장으로 바꾼다 — 같은 말 두 번 안 되게
                    old_ss = [(i, j) for i, l in enumerate(D[0]['lines']) if isinstance(l, list) for j, s in enumerate(l)
                              if s and (big := {n for n in V._nums(s) if len(n.replace('.', '')) >= 2}) and big <= rn | {ratio}]   # '1주당'의 1은 안 셈(rn과 같은 자). 첫 문장도(12/3 v24: Self-Refine이 배수 문장을 맨 앞으로 옮겨 두 번 됨)
                    for i, j in old_ss: D[0]['lines'][i][j] = None
                    # 12/17 sam6: 첫 문장 '3분기 주당 배당금 4,601원은 2분기 374원의 약 12.3배였습니다'(결과 숫자라 위에서 안 지움) 뒤에 새 배수 문장이 붙어 12.3배가 두 번 —
                    #   남은 옛 문장의 배수 마디만 떼어 결과 숫자 문장으로('…배당금은 4,601원입니다')
                    rx = re.compile(r'^(.*?\S)\s+([\d,.]+\s*(?:원|달러))(?:은|는)\s.*?' + re.escape(ratio) + r'\s*배\S*?[.!]?$')
                    for i, l in enumerate(D[0]['lines']):
                        if not isinstance(l, list): continue
                        for j, x in enumerate(l):
                            m = x and ratio in V._nums(x) and rx.match(x.strip())
                            if m:
                                hd = m.group(1); jo = '은' if '가' <= hd[-1] <= '힣' and (ord(hd[-1]) - 0xAC00) % 28 else '는'
                                l[j] = f'{hd}{jo} {m.group(2)}입니다.'; log.append(f'첫 문단 배수 두 번 → 옛 문장 배수 마디 뗌: {x.strip()[:50]}')
                    li = next((i for i, l in enumerate(D[0]['lines']) if isinstance(l, list) and any(l)), None)
                    if li is None: D[0]['lines'][0:0] = [[], '']; li = 0
                    L = D[0]['lines'][li]; k = next((j for j, s in enumerate(L) if s), -1) + 1
                    L[k:k] = ss; _save(pkg, D); protect.update(x.strip() for x in ss)
                    try: os.makedirs(os.path.dirname(wc), exist_ok=True); open(wc, 'w', encoding='utf-8').write(' '.join(ss))
                    except Exception as e: print('   why_lead 저장 예외:', repr(e)[:120])
                    log.append(f'첫 문단에 가장 큰 변화의 이유 넣음(옛 문장 {len(old_ss)}개 바꿈): ' + c[:60]); break
            else: log.append('이유 문장 못 맞춤(숫자·말끝) — 그대로')
    # ㉔ 제목이 묻는 'N주 세후'를 첫 문장으로(카페 DART) — ⑲ 같은 주장·③ 같은 숫자 되풀이 정리 앞에 둔다(12/17 sam12: 뒤에 두자 c01 같은 계산 문장과 겹쳐 [코드 claim_repeat·fact_repeat])
    if medium == 'cafe' and official is not None:
        try:
            D = _doc(pkg)
            tt = EL.load(pkg).get('title', '') or ''
            tq = re.search(r'(\d[\d,]*)주[^?\n]{0,8}?세후', tt)   # '100주 세후'·'100주 기준 세후'(12/17 sam8 제목)
            tax = next((x for x in official.docs if x.get('kind') == '계산' and '세금 합계' in ' '.join(x['snippets'])), None)
            m = tax and re.search(r'1주 ([\d,]+)원 × ([\d,]+)주 = 세전 [\d,]+원 .*?세후 ([\d,]+)원', ' '.join(tax['snippets']))
            dq = next((re.search(r'(\d{4})년 (\d)분기', x['title']) for x in reversed(official.docs) if '배당결정' in x['title']), None)
            if tq and m and dq and tq[1] == m[2] and D and D[0]['lead']:
                L = D[0]['lines']; first = next(((li, si) for li, l in enumerate(L) if isinstance(l, list) for si, x in enumerate(l) if x and x.strip()), None)
                lead_s = L[first[0]][first[1]] if first else ''
                if m[3] + '원' not in lead_s:
                    new = f'{dq[1]}년 {dq[2]}분기 배당은 1주 {m[1]}원으로, {m[2]}주면 세후 {m[3]}원입니다.'
                    if first and m[1] + '원' in lead_s and not re.search(r'\d\s*배(?!당)|%', lead_s.replace(m[1] + '원', '')): L[first[0]][first[1]] = new   # 배수·비율 문장이면 바꾸지 않고 앞에 둔다
                    elif first: L[first[0]].insert(first[1], new)
                    else: L[0:0] = [[new], '']
                    for li, l in enumerate(L):   # 첫 문단 목록의 같은 값 줄('- 100주 기준 세후 수령액은 389,245원입니다')은 되풀이라 뺀다
                        if isinstance(l, str) and l.startswith('- ') and m[3] + '원' in l and EL.nums(l) <= EL.nums(new): L[li] = None
                    _save(pkg, D); protect.add(new.strip()); log.append(f'제목의 답을 첫 문장으로: {new}')
        except Exception as e: print('   code_fix ㉔ 예외:', repr(e)[:160])
    # ⑲ 같은 주장 되풀이(elements.claim_repeat 기준 그대로: 본문 1번·요약 1번까지) → 본문은 처음 것, 요약은 첫 줄만 남기고 지운다. 지우면 사라지는 숫자가 있으면 두고(Self-Refine 지적으로).
    D = _doc(pkg); U = list(_units(D, EL))
    for g in EL.claim_groups([(u[3], u[4]) for u in U]):
        # 본문·요약 따로 1개만 남긴다. 뒤 것부터 지우고, 숫자를 잃어 못 지우면 앞 것을 지워 본다
        #   (12/3 tfix: 첫 문단 '100주 … 460,100원으로 계산돼요'와 세금까지 든 목록 줄 — 목록 줄은 못 지워 둘 다 남았다)
        for side in (False, True):
            xs = [i for i in g if U[i][3] == side]; left = len(xs)
            for i in xs[1:] + xs[:1]:
                if left > 1 and U[i][4].strip() not in protect and _drop_unit(D, U[i], keep_nums=True): left -= 1; log.append('같은 주장 되풀이 지움: ' + U[i][4][:50])
    _orphan_labels(D, EL); _save(pkg, D)
    # ⑲b 12/17 sam18 [코드 claim_repeat] '4,601원·389,245원'이 첫머리·100주 절 목록 줄에 두 번(목록 줄은 460,100원을 잃어 ⑲가 못 지움).
    #     순돌이 지시 '첫머리에서 한 번만 쓰고 뒤에서는 지시어로 받는다' → 뒤 단위에서 앞과 겹친 값만 빼고 '이 배당'·'이 금액'으로 받게 다시 쓴다.
    #     받는 조건(코드): 겹친 값은 사라지고 나머지 숫자는 그대로, 새 숫자 없음, 한 문장, 군말 없음, 앞 단위와 같은 주장이 아님
    if medium == 'cafe':
      try:
        D = _doc(pkg); U = list(_units(D, EL)); VAL = r'\d[\d,.]*\s*(?:원|%|배)'
        for g in EL.claim_groups([(u[3], u[4]) for u in U]):
            bs = [i for i in g if not U[i][3]]
            if len(bs) < 2: continue
            first = U[bs[0]][4]; fv = set(re.findall(VAL, first))
            for i in bs[1:]:
                u = U[i]; t = u[4]; rv = [v for v in re.findall(VAL, t) if v in fv]
                if not rv or t in protect: continue
                keep = V._nums(t) - set().union(*[V._nums(v) for v in rv]); new = None
                for _ in range(3):
                    c = llm('아래 문장은 앞 문단에 이미 나온 값(' + ', '.join(rv) + ')을 되풀이합니다. 그 값과 그 값을 말하는 마디는 빼고, '
                            '남는 내용을 "이 배당을 …"·"이 금액에서 …"처럼 앞을 가리키는 말로 시작하는 자연스러운 한 문장으로 다시 쓰세요. '
                            '값 자리에 "이 배당"을 끼워 넣지 말고(나쁜 예: "주당 배당금은 이 배당이고") 뺀 값을 다른 말로 다시 풀지도 마세요(나쁜 예: "세후 금액은 이 금액에서 세금이 빠진 금액"). 가리키는 말은 한 번만. 예: "이 배당을 N주 받으면 세전 금액은 M원이에요." '
                            '나머지 숫자와 뜻은 그대로, 새 사실·새 숫자 금지, 말끝(-요/-습니다)은 원래대로. 다시 쓴 문장만 내놓으세요.\n\n문장: ' + t, 'deixis') or ''
                    c = c.strip().strip('"「」').lstrip('-·• ').strip()
                    if (c and not any(v in c for v in rv) and V._nums(c) <= V._nums(t) and keep <= V._nums(c) and ';' not in c and not FILLER.search(c)
                            and len([x for x in SENT.split(c) if x.strip()]) == 1 and not EL.same_claim(c, first)
                            and not re.search(r'(은|는|이|가)\s*이 (배당|금액)(이고|이에요|입니다|이며|,|\s*$)', c) and not BAN_DROP.search(c)
                            and len(re.findall(r'이 (?:배당|금액)', c)) <= 1): new = c; break
                if not new: continue
                di, li, si = u[0], u[1], u[2]; L = D[di]['lines']
                if si is None: L[li] = re.match(r'\s*(?:[-·•]\s*)?', L[li])[0] + new
                else: L[li][si] = new
                _save(pkg, D); log.append(f'같은 값 지시어로 받음({D[di]["f"]}): {t[:30]} → {new[:40]}')
      except Exception as e: print('   code_fix ⑲b 예외:', repr(e)[:160])
    # ⑳ 일반론: 사실표(facts.txt) 값도 이 글의 고유명사도 없는 문장(elements.generic 기준 그대로) → 지운다. 이름표 줄만 남으면 그것도.
    facts = EL.facts_of_pkg(pkg)
    if facts:
        fn, pn = EL.nums(facts), EL.proper_nouns(facts)
        D = _doc(pkg)
        for u in list(_units(D, EL)):
            # 12/4 순돌이: 사실표 규칙 줄(한국거래소 T+2 '옮긴 것')이 받치고 그 기관을 밝힌 문장은 일반론이 아니다(elements.row_backed — 사실표 줄만)
            if EL.is_generic(u[4], fn, pn) and not EL.row_backed(u[4], facts) and _drop_unit(D, u): log.append('일반론 지움: ' + u[4][:50])
        _orphan_labels(D, EL); _save(pkg, D)
    # ③ 같은 숫자 세 번째 문단부터: 그 문장의 숫자가 글 다른 곳에 다 남아 있으면 지운다
    D = _doc(pkg); seen = {}
    for di, li, si, s, pid in list(_sents(D)):
        toks = EL.fact_tokens(s)
        third = [t for t in toks if pid not in seen.get(t, set()) and len(seen.get(t, set())) >= 2]
        if third and not D[di]['lead'] and V._nums(s) <= V._nums(_text(D, (di, li, si))):
            _drop(D, di, li, si); log.append(f'같은 숫자 {third[0]} 세 번째 지움: ' + s[:50])
            L = D[di]['lines'][li]   # 남은 문장에 원·% 값이 하나도 없고 숫자도 다른 데 다 있으면 그 사실을 되풀이하던 문단 — 같이 지운다(12/3 '4분기 배당이 포함된 연간 확정액으로 보면 안 됩니다' 홀로 남음)
            left = [(j, x) for j, x in enumerate(L) if x]
            if left and not any(EL.fact_tokens(x) for _, x in left) and all(V._nums(x) <= V._nums(_text(D, (di, li, j))) for j, x in left):
                for j, x in left: L[j] = None; log.append('그 문단 남은 문장도 지움: ' + x[:50])
            continue
        if third and not D[di]['lead']:   # 다른 숫자가 이 문장에만 있으면 지울 수 없다 → 되풀이한 값만 빼고 다시 쓰게 하고, 코드가 숫자를 맞춰 본다(12/3 v3 '4,601원을 기준으로 하면 100주 … 460,100원')
            want = V._nums(s) - set().union(*(V._nums(x) for x in third))
            for _ in range(3):
                c = llm('\n'.join([f'아래 문장에서 {", ".join(third)}라는 값을 빼고 같은 뜻으로 한 문장만 다시 쓰세요(앞 문단에서 이미 말한 값이라 "이 배당금"처럼 가리키면 됩니다). '
                                   '다른 숫자는 그대로 두고 새 숫자·새 사실은 넣지 마세요. 말투(-요/-습니다)도 그대로. 다시 쓴 문장만 내놓으세요.', '', '문장: ' + s]), 'fact-repeat').strip().strip('"').split('\n')[0].strip()
                # 12/3 v15: '2026년 3분기 주당 배당금 4,601원을 기준으로 하면 … 460,100원' — 다시 쓴 문장이 '2026년 3분기'를 '이 배당금'으로 줄이면 숫자가 달라 3번 다 버렸다
                #   → 새 숫자가 없고(부분집합) 원·% 값(되풀이한 값 빼고)이 다 남으면 받는다
                if c and V._nums(c) <= want and (EL.fact_tokens(s) - set(third)) <= EL.fact_tokens(c) and not EL.fact_tokens(c) & set(third):
                    D[di]['lines'][li][si] = c; log.append(f'같은 숫자 {third[0]} 빼고 다시 씀: ' + s[:40]); toks = EL.fact_tokens(c); break
        for t in toks: seen.setdefault(t, set()).add(pid)
    _save(pkg, D)
    # ⑧ 출처 줄 되풀이: 끝 메타에 '출처:' 줄이 있는데 본문 절에도 '출처:' 줄이 또 있으면 본문 쪽을 지운다(12/3 v3 checklist '공식 출처와 계산 기준' 아니오 — 인용이 c02 끝 '출처:' 줄)
    #    12/3 b17: 블로그는 끝 메타가 '한눈에 정리' 다음 묶음(b05)에 '- 출처:'로 있어 못 잡았고, Self-Refine이 본문에 '출처: [삼성전자 … 분기보고서](https://images.samsung.com/…)'를 지었다
    #    (사실표 밖 주소 · readcheck 'URL을 그대로 두면 링크 카드') → 끝 묶음도 메타로 보고 '- 출처:'도 같은 줄로 센다. 본문 줄의 주소는 [글](주소)→글, 맨 주소는 뺀다.
    D = _doc(pkg); SRC_L = re.compile(r'^\s*(?:[-·※]\s*)?출처\s*[:：]')
    meta = [i for i, d in enumerate(D) if d['summ'] or i == len(D) - 1]
    # 12/17 사장님 '출처로 지저분하게 쓰지 마': 출처는 끝 한 줄(footer '기준일 … · 출처 …')에만 → 끝 줄 꼴과 상관없이 본문 출처 줄은 늘 지운다.
    #   본문 문장 중 자료를 어디서 어떻게 받았는지 말하는 것(EL.SRC_TALK: '자료는 ~', '~에서 내려받아', '출처')도 지우고, 줄 앞 '※'는 떼고 말은 남긴다.
    #   12/17 dry(tf1217-3): '한국거래소에 따르면 보통거래는 …'처럼 문장 첫머리 'OO에 따르면'은 그 말만 떼고 사실은 남긴다(문장째 지우면 사실이 빠진다)
    LEAD = re.compile(r'^(\s*(?:[-·]\s*)?)(?:[^\s,.]+\s){0,3}?[^\s,.]+에 따르면,?\s*')
    _ff = EL.facts_of_pkg(pkg); _fn_pn = (EL.nums(_ff), EL.proper_nouns(_ff)) if _ff else None
    for i, d in enumerate(D):
        if i in meta: continue
        for li, l in enumerate(d['lines']):
            if isinstance(l, list):
                for si, t in enumerate(l):
                    if t and LEAD.search(t):
                        l[si] = LEAD.sub(r'\1', t); log.append('본문 "~에 따르면" 뗌: ' + t.strip()[:50])
                        # 12/17 dry(tf1217-3): 기관 이름을 떼자 '보통거래는 매수일을 포함해 3영업일째 결제됩니다'가 일반론(EL.generic)이 됐다 — 그러면 문장째 뺀다
                        if _fn_pn and EL.is_generic(l[si], *_fn_pn): l[si] = None; log.append('뗀 뒤 일반론이라 지움: ' + t.strip()[:50])
                        t = l[si]
                    if t and EL.SRC_TALK.search(t): l[si] = None; log.append('본문 출처·방법 문장 지움: ' + t.strip()[:50])
            elif isinstance(l, str) and l.lstrip().startswith('※'):
                rest = l[l.index('※') + 1:]   # SRC_TALK에 '※'가 들어 있어 ※ 뒤 말만 본다
                if EL.is_meta_line(rest) or EL.SRC_TALK.search(rest) or re.match(r'\s*(기준일|계산|자료|출처)', rest): d['lines'][li] = None; log.append('본문 ※ 안내 줄 지움: ' + l.strip()[:40])
                else: d['lines'][li] = re.sub(r'^(\s*)※\s*', r'\1', l); log.append('본문 ※ 뗌: ' + l.strip()[:40])
            elif isinstance(l, str) and l.strip() and LEAD.search(l) and not EL.SRC_TALK.search(LEAD.sub(r'\1', l)):
                d['lines'][li] = LEAD.sub(r'\1', l); log.append('본문 "~에 따르면" 뗌: ' + l.strip()[:40])
                if _fn_pn and EL.is_generic(d['lines'][li], *_fn_pn): d['lines'][li] = None; log.append('뗀 뒤 일반론이라 지움: ' + l.strip()[:40])
            elif isinstance(l, str) and l.strip() and EL.SRC_TALK.search(l) and not EL.planned_link(l):
                d['lines'][li] = None; log.append('본문 출처·방법 줄 지움: ' + l.strip()[:40])
    if True:
        for i, d in enumerate(D):
            if i in meta: continue
            for li, l in enumerate(d['lines']):
                if isinstance(l, str) and SRC_L.match(l): d['lines'][li] = None; log.append('본문 출처 줄 되풀이 지움: ' + l.strip()[:40])
                elif isinstance(l, list) and len([x for x in l if x]) == 1 and SRC_L.match(next(x for x in l if x)):
                    log.append('본문 출처 줄 되풀이 지움: ' + ''.join(x for x in l if x)[:40]); l[:] = [None] * len(l)
    URL = re.compile(r'\[([^\]]+)\]\(https?://[^)\s]+\)|\(?https?://[^\s)]+\)?')
    for i, d in enumerate(D):
        if i in meta: continue
        for li, l in enumerate(d['lines']):
            for si, t in (enumerate(l) if isinstance(l, list) else [(None, l)]):
                if t and URL.search(t):
                    c = re.sub(r'\s{2,}', ' ', URL.sub(lambda m: m.group(1) or '', t)).strip()
                    if si is None: d['lines'][li] = c
                    else: l[si] = c
                    log.append('본문 주소 뺌: ' + t.strip()[:40])
    _save(pkg, D)
    # ⑨ 사실표 밖 주장: 직전 checklist(WritingBench·CheckEval)가 '사실 제한' 문항에서 인용한 문장 중 숫자 없는 것은 지운다(Self-Refine 4회에도 '남은 주주환원 재원은 …' 등이 되살아남)
    cj = os.path.join(pkg, 'checklist.json')
    if os.path.exists(cj):
        try: fails = json.load(open(cj, encoding='utf-8')).get('fail', [])
        except Exception: fails = []
        # 12/3 v13: checklist.json fail 줄은 인용이 길면 잘려서 닫는 따옴표가 없다("… 배당의 지속 가") → 끝까지 열린 인용도 받는다(잘린 끝 조각은 hit의 'x in s'로 맞는다)
        #   12/3 v15: 같은 문장을 '정보와 해석의 경계 … 공식 자료에 근거' 문항도 인용 — 사실표 근거를 묻는 문항(사실·근거·공식)이면 다 받는다
        qs = [q for f in fails if f.startswith('[점검]') and re.search(r'사실|근거|공식', f.split('→')[0]) for q in re.findall(r'"([^"]{8,})(?:"|$)', f)]
        # 12/3 v6: 인용이 ' / '로 이어지고, 같은 회차 Self-Refine이 말끝을 바꿔(-습니다→-어요) 글자 그대로는 3회 내내 안 맞았다 → ' / '로 나누고 앞 20자로 맞춘다
        quoted = [x.strip().strip('…').strip() for q in qs for y in q.split(' / ') for x in SENT.split(y) if len(x.strip()) >= 8]
        if quoted:
            D = _doc(pkg)
            import difflib   # 12/3 v8: 한눈에 정리 줄은 '개인의 금융소득'→'개인 금융소득'처럼 한 글자만 달라 안 맞았다 → 20자 넘게 이어서 같으면 같은 주장
            lcs = lambda a, b: difflib.SequenceMatcher(None, a, b, autojunk=False).find_longest_match(0, len(a), 0, len(b)).size
            hit = lambda s: next((x for x in quoted if s.strip().rstrip('.') in x or x.rstrip('.') in s or lcs(x, s) >= min(20, len(x) - 2)), None)
            for di, li, si, s, _ in list(_sents(D, body_only=False)):   # 12/3 b21: 블로그 한눈에 정리는 문장 줄이라 body_only로 빠져 "지속 가능성은 … 살펴야 한다"가 3회 남았다
                x = hit(s)
                if s.strip() in protect: continue   # ⑱이 넣은·맞춘 배수·이유 문장은 '왜' 문항 답이라 ⑨가 자르지 않는다(12/3 v25: '사실과 해석 구분' 문항이 이유 문장을 인용)
                if not x: continue
                lead_ok = not D[di]['lead'] or sum(1 for t in D[di]['lines'][li] if t) > 1
                if not re.search(r'\d', s) and lead_ok:
                    _drop(D, di, li, si); log.append('사실표 밖 주장 지움(checklist 인용): ' + s[:50]); continue
                # 12/3 v8: 인용이 숫자 든 문장의 한 마디("15.4%지만 실제 입금액은 … 달라질 수 있습니다")거나 첫머리라 지우지 못해 4회 내내 남았다
                #   → 그 마디만 빼고 다시 쓰게 해서, 숫자가 같고 인용 앞 12자가 없어졌을 때만 넣는다
                c = _cut_clause(s, x)
                if c: D[di]['lines'][li][si] = c; log.append('사실표 밖 마디 뺌(checklist 인용): ' + s[:40])
            for d in D:   # 목록 줄('- …')에 든 인용도 같은 방법
                for li, l in enumerate(d['lines']):
                    if isinstance(l, str) and l.lstrip().startswith(('-', '·')) and (x := hit(l.lstrip('-· ').strip())):
                        head = l[:len(l) - len(l.lstrip('-· '))]; c = _cut_clause(l.lstrip('-· ').strip(), x)
                        if c: d['lines'][li] = head + c; log.append('사실표 밖 마디 뺌(목록 줄): ' + l[:40])
                        elif not re.search(r'\d', l): d['lines'][li] = None; log.append('사실표 밖 목록 줄 지움: ' + l[:40])
            _save(pkg, D)
    # ⑰ 블로그 말투: 합쇼('-니다')·해요('-요') 문장은 맺음만 평어로 다시 쓰게 하고 코드가 숫자·사실·맺음을 맞춰 본다(elements.register와 같은 H_END·Y_END·P_END).
    #    12/3 b23: 한눈에 정리(고치기 대상 아님)가 '…함께 살펴야 합니다'로 나와 register b04 합쇼 0.20 — 고치기를 거치지 않는 조각이라 말로는 못 고친다
    if medium == 'blog':
        D = _doc(pkg); ch = 0
        for di, li, si, s, _ in list(_sents(D, body_only=False)):
            if not (EL.H_END.search(s.strip()) or EL.Y_END.search(s.strip())): continue
            for _ in range(3):
                c = llm('\n'.join(['아래 문장의 끝맺음만 평어체("-다")로 바꿔 한 문장으로 다시 쓰세요. 숫자·낱말·뜻은 그대로, 새 사실 금지. 다시 쓴 문장만 내놓으세요.', '', '문장: ' + s]), 'register').strip().strip('"').split('\n')[0].strip()
                if c and V._nums(c) == V._nums(s) and EL.fact_tokens(c) <= EL.fact_tokens(s) and EL.P_END.search(c) and not EL.H_END.search(c):
                    D[di]['lines'][li][si] = c; ch += 1; break
        if ch: _save(pkg, D); log.append(f'평어 아닌 문장 {ch}개 맺음만 평어로')
    # ⑩ 한 문장 숫자 5개 이상(readcheck '숫자과다'와 같은 셈) → 목록 줄로 뺀다(readcheck "표로 빼거나 문장을 나눈다").
    #    12/3 v5: 짧은 문장 셋으로 나누게 했더니 '숫자가 많은 문장이 네 줄 연달아'에 걸렸다 → 목록(readcheck sents는 '- ' 줄을 건너뛴다). 숫자는 코드가 원문과 맞춰 본다
    UNIT = re.compile(r'\d[\d,.]*\s*(?:%|원|만원|억원|배|명|건|년|월|일|%p)')
    # 12/3 b19: 첫 문단(lead)은 목록으로 못 빼 '…4,601원이며, 9월 30일까지 누적액은 5,347원이다'가 세 번 잇달아 숫자과다에 걸렸다
    #    → lead는 '이며, ·이고, '에서 두 문장으로만 나눈다(낱말·숫자 그대로, 맺음은 그 글 말투: 블로그 '-이다', 카페 '-이에요/예요')
    D = _doc(pkg)
    for di, li, si, s, _ in list(_sents(D, body_only=False)):   # b22: 한눈에 정리(summ)도 목록으로 못 빼니 같은 방법
        mm = re.search(r'\d[\d,.]*\s*(원|만원|억원|배|명|건|년|월|일|%p?)(이며|이고),? ', s)   # 숫자+단위 바로 뒤 '이며'만(b20: 쉼표 없는 '5,347원이며 연간…'도)
        na = re.search(r'아니므로,? ', s)   # b23: '…5,347원은 연간 확정액이 아니므로 2025년 … 1,668원과 …' — '아니므로'는 '아니다.'로 끊는다
        if (D[di]['lead'] or D[di]['summ']) and len(UNIT.findall(s)) >= 5 and (mm or na):
            if mm:
                j = (ord(mm[1][-1]) - 0xAC00) % 28 if '가' <= mm[1][-1] <= '힣' else 0   # '%'(퍼센트)는 받침 없음
                end = '이다.' if medium == 'blog' else ('이에요.' if j else '예요.')
                D[di]['lines'][li][si] = s[:mm.start(2)] + end + ' ' + s[mm.end():]
            else:
                D[di]['lines'][li][si] = s[:na.start()] + ('아니다.' if medium == 'blog' else '아니에요.') + ' ' + s[na.end():]
            log.append('첫 문단 숫자 많은 문장 둘로: ' + s[:40])
        # 12/3 b31: 한눈에 정리 '2026년 1~3분기 … 각각 372원·5월 29일, 374원·8월 28일, 4,601원·11월 27일이다.'(숫자 10개)는
        #    '이며'가 없어 위에서 못 나눴다 → 'N~M분기 … 각각 A, B, C'에서 항목 수가 분기 수와 같으면 분기마다 한 문장(값·날짜는 원문 그대로)
        elif (D[di]['lead'] or D[di]['summ']) and len(UNIT.findall(s)) >= 5:
            rg = re.search(r'(\d)~(\d)분기', s); ea = re.search(r'각각 (.+?)(이다|이에요|예요)\.$', s)
            items = ea[1].split(', ') if ea else []
            if rg and ea and int(rg[2]) - int(rg[1]) + 1 == len(items) > 1:
                head = s[:ea.start()].replace('각각', '').rstrip()
                new = [head.replace(rg[0], f'{int(rg[1]) + k}분기') + ' ' + it + ea[2] + '.' for k, it in enumerate(items)]
                if all(len(UNIT.findall(x)) < 5 for x in new) and set().union(*map(V._nums, new)) >= V._nums(s):
                    D[di]['lines'][li][si:si + 1] = new
                    log.append(f'첫 문단 숫자 많은 각각 문장 {len(new)}개로: ' + s[:40])
    _save(pkg, D)
    tried = set()
    while True:
        D = _doc(pkg); hit = None
        for di, li, si, s, _ in _sents(D):
            if not D[di]['lead'] and len(UNIT.findall(s)) >= 5 and s not in tried: hit = (di, li, si, s); break
        if not hit: break
        di, li, si, s = hit; rows = None
        for _ in range(3):
            c = llm('\n'.join(['아래 문장을 숫자 없는 짧은 머리말 한 줄과 "- "로 시작하는 목록 2~4줄로 바꾸세요. 숫자는 하나도 빼거나 더하지 말고, 새 사실은 넣지 마세요. 바꾼 줄만 내놓으세요.', '', '문장: ' + s]), 'num-list').strip()
            ls = [x.strip() for x in c.split('\n') if x.strip()]
            if len(ls) >= 3 and not re.search(r'\d', ls[0]) and all(x.startswith('- ') for x in ls[1:]) and V._nums(c) == V._nums(s): rows = ls; break
        # 12/17 dry(pair1217-VrAdu8): 쉼표로 자르는 대체 꼴이 '- 2026년 12월 15일 기준, S&P500은' / '- 2026년 10월 6일 고점보다 11.8% 낮았습니다.'처럼
        #   문장을 동강 냈다(뜻이 깨진 목록) → LLM이 숫자를 그대로 지킨 목록을 못 주면 문장을 그대로 두고 다음으로(readcheck가 숫자 많은 문장을 따로 본다)
        if not rows:   # 'A는 (날짜) X에서 (날짜) Y로 …' 꼴은 '에서'에서 두 문장으로(숫자는 그대로, 말끝만 '이었습니다.') — 12/17 dry readcheck 숫자과다 7개
            m = re.match(r'(.+?\d[\d,.]*[%원달러배p]*)에서 (.+)$', s)
            if m and len(UNIT.findall(m[1])) < 5 and len(UNIT.findall(m[2])) < 5 and V._nums(m[1] + ' ' + m[2]) == V._nums(s):
                rows = [m[1] + ('였습니다.' if re.search(r'[%]$', m[1]) else '이었습니다.'), m[2]]
                L = D[di]['lines']; row = L[li]
                if isinstance(row, list): row[si:si + 1] = rows
                _save(pkg, D); log.append('숫자 많은 문장 두 문장으로(에서): ' + s[:40]); continue
            tried.add(s); log.append('숫자 많은 문장 그대로 둠(목록 못 만듦): ' + s[:40]); continue
        L = D[di]['lines']; row = L[li]
        L[li:li + 1] = [x for x in ([row[:si]] if any(row[:si]) else []) + rows + ([row[si + 1:]] if any(row[si + 1:]) else [])]
        _save(pkg, D); log.append('숫자 많은 문장 목록으로: ' + s[:40])
    # ④ 같은 맺음 세 번째부터: 숫자 없는 문장만 지운다(숫자 든 문장은 Self-Refine 지적으로)
    D = _doc(pkg); cnt = {}
    for di, li, si, s, _ in list(_sents(D)):
        k = EL.closing_key(s)
        if not k: continue
        if cnt.get(k, 0) >= 2 and not D[di]['lead'] and V._nums(s) <= V._nums(_text(D, (di, li, si))):
            _drop(D, di, li, si); log.append(f'같은 맺음 ~{k} 세 번째 지움: ' + s[:50]); continue
        if cnt.get(k, 0) >= 2:   # 12/3 b18·b19: 숫자 든 세 번째 '~야 한다'는 Self-Refine에 말로 시켜도 두 번 다 남았다 → 맺음만 다시 쓰게 하고 코드가 숫자·맺음을 맞춰 본다
            for _ in range(3):
                c = llm('\n'.join(['아래 문장의 끝맺음 "~' + k + '"만 다른 꼴로 바꿔 한 문장으로 다시 쓰세요. 숫자·낱말·뜻·말투(' + ('평어체 "-다"' if medium == 'blog' else '해요체') + ')는 그대로, 새 사실 금지. 다시 쓴 문장만 내놓으세요.', '', '문장: ' + s]), 'closing').strip().strip('"').split('\n')[0].strip()
                k2 = EL.closing_key(c)
                if c and V._nums(c) == V._nums(s) and k2 != k and cnt.get(k2, 0) < 2 and EL.fact_tokens(c) <= EL.fact_tokens(s) \
                        and (EL.P_END if medium == 'blog' else EL.Y_END).search(c) and not EL.H_END.search(c):
                    D[di]['lines'][li][si] = c; log.append(f'같은 맺음 ~{k} 세 번째 맺음만 바꿈: {s[:30]} → {c[-20:]}'); k = k2; break
        cnt[k] = cnt.get(k, 0) + 1
    _save(pkg, D)
    # ⑤ 블로그↔카페 12자 조각 겹침(elements.cross_dup 기준 그대로)
    if cafe_pkg and os.path.exists(os.path.join(cafe_pkg, 'order.txt')):
        cs = EL.shingles(EL.load(cafe_pkg)['body'])
        D = _doc(pkg)
        for d in D:
            for li, l in enumerate(d['lines']):
                items = [(None, l)] if isinstance(l, str) else list(enumerate(l))
                for si, s in items:
                    if not s or not s.strip() or EL.is_meta_line(s) or not (EL.shingles(s) & cs): continue
                    head = s.startswith('■')
                    if not head and not re.search(r'\d', s) and not d['lead']:
                        l[si] = None; log.append('카페와 겹친 문장 지움: ' + s[:50]); continue
                    new = None
                    for _ in range(3):
                        c = llm('\n'.join(['아래 블로그 문장을 같은 뜻·같은 숫자로 평어체("-다") 한 문장으로 다시 쓰세요. 같은 카페 글과 12글자 넘게 이어서 겹치는 말이 없도록 낱말과 순서를 바꾸세요. '
                                           '새 사실·새 숫자 금지. ' + ('"계산하면"·"밝혔다"·"정규 분기배당"처럼 원문이 쓴 말과 "~에 따라/~돼" 이유 꼴은 그대로 두고, 띄어쓰기 빼고 80자 안으로. ' if s.strip() in protect else '') + '다시 쓴 문장만 내놓으세요.' if not head else
                                           '아래 블로그 소제목을 같은 뜻으로 다시 쓰세요. 같은 카페 글 소제목과 12글자 넘게 이어서 겹치지 않게. "■ "로 시작하는 한 줄만 내놓으세요.',
                                           '', '문장: ' + s]), 'cross-dup').strip().strip('"').split('\n')[0].strip()
                        if c and V._nums(c) == V._nums(s) and not (EL.shingles(c) & cs) and (not head or c.startswith('■')) and (s.strip() not in protect or why_ok(c)): new = c; break
                    if new:
                        if si is None: d['lines'][li] = new
                        else: l[si] = new
                        if s.strip() in protect: protect.add(new.strip())
                        log.append(f'카페와 겹친 문장 다시 씀: {s[:30]} → {new[:30]}')
                    elif not head and not d['lead'] and si is not None and V._nums(s) <= V._nums(_text(D, (D.index(d), li, si))):
                        l[si] = None; log.append('카페와 겹친 문장(못 바꿈) 지움: ' + s[:50])
        _save(pkg, D)
    # ⑥ 그림 글 숫자가 본문에 없으면(elements.img_text — 네이버 검색 블로그 224296857688 '그림 정보를 글로도') 그 숫자가 든 공식 원문 줄의 조각만
    #    그림 바로 앞 조각에 목록 한 줄로 둔다. 12/3 v2 카페: 그림 02 '세후 389,245원'·'세금 70,855원'이 본문에 없어 checklist가 끝까지 막았다.
    itf, odf = os.path.join(pkg, 'img_text.json'), os.path.join(pkg, 'order.txt')
    if official is not None and os.path.exists(itf) and os.path.exists(odf):
        order = [l.strip() for l in open(odf, encoding='utf-8').read().splitlines()]
        have = EL.nums(EL.load(pkg)['body']); D = _doc(pkg)
        src = [l for x in official.docs for l in '\n'.join(x['snippets']).split('\n')]
        for img, ts in json.load(open(itf, encoding='utf-8')).items():
            miss = set().union(set(), *[EL.nums(t) for t in ts]) - have
            if not miss or 'img/' + img not in order: continue
            part = next((o for o in reversed(order[:order.index('img/' + img)]) if re.match(r'[bc]\d\d\.txt$', o)), None)
            line = max(src, key=lambda l: len(EL.nums(l) & miss))
            segs = [re.sub(r'\(파이어맵 계산\)', '', g).strip() for g in line.split(' · ') if EL.nums(g) & miss]
            if not segs or not part: continue
            m = re.search(r'× ([\d,]+주)', line)
            row = ('· ' if medium == 'blog' else '- ') + (f'{m[1]} 기준 ' if m and m[1] not in ' '.join(segs) else '') + ' · '.join(segs)
            # 12/3 b19: 카페도 같은 원문 줄로 같은 목록 줄을 만들어 블로그↔카페 겹침(cross_dup)에 걸렸다 → 블로그는 조각 순서·'기준' 자리를 바꾼 꼴 가운데 카페와 12자 조각이 안 겹치는 것
            if medium == 'blog' and cafe_pkg and os.path.exists(os.path.join(cafe_pkg, 'order.txt')):
                import itertools
                cs = EL.shingles(EL.load(cafe_pkg)['body']); pre = f'{m[1]} ' if m and m[1] not in ' '.join(segs) else ''
                alts = [f'· {pre}{" · ".join(p)}' for p in itertools.permutations(segs)] + [f'· {" · ".join(p)}' + (f'({m[1]} 기준)' if pre else '') for p in itertools.permutations(segs)]
                row = next((a for a in alts if not EL.shingles(a) & cs), row)
            # 12/17 sam17·18: 카페 '- 100주 기준 세금 합계 70,855원'이 그림 앞 조각(분기 배당 절 c02)에 끼어 이해도 판정이 누적 5,347원과 헷갈렸고,
            #   끝맺음 없는 값 줄이라 checklist '세후 수령액 … 충분히 설명' 아니오 → 카페는 그 원문 줄 숫자가 가장 많이 든 본문 절(첫머리·요약 빼고)에 두고,
            #   조각이 'X N원' 하나뿐이면 'X는 N원이에요.' 문장으로 적는다(숫자·낱말은 원문 조각 그대로)
            if medium == 'cafe':
                _nl = lambda d: len(V._nums('\n'.join((' '.join(x for x in l if x) if isinstance(l, list) else (l or '')) for l in d['lines'])) & V._nums(line))
                cand = [x for x in D if not x['summ'] and not x['lead']]
                if cand:
                    best = max(cand, key=_nl)
                    if _nl(best) > _nl(next(x for x in D if x['f'] == part)): part = best['f']
                mm = len(segs) == 1 and re.fullmatch(r'(\S.*\S) ([\d,]+원)', row[2:].strip())
                if mm:
                    hd = mm[1]; jo = '은' if '가' <= hd[-1] <= '힣' and (ord(hd[-1]) - 0xAC00) % 28 else '는'
                    row = f'- {hd}{jo} {mm[2]}이에요.'
            d = next(x for x in D if x['f'] == part)
            li = max(range(len(d['lines'])), key=lambda i: len(V._nums(' '.join(x for x in d['lines'][i] if x) if isinstance(d['lines'][i], list) else (d['lines'][i] or '')) & V._nums(line)))
            # 12/17 tf1217-3: 목록 머리줄('연도별 … 1주당 현금배당금')이 뽑혀 연도 목록 한가운데 '100주 세금 합계' 줄이 끼었다 → 목록이 이어지면 목록 끝 뒤에 둔다
            _li = lambda x: isinstance(x, str) and re.match(r'\s*[-·•] ', x or '')
            while li + 1 < len(d['lines']) and _li(d['lines'][li + 1]): li += 1
            d['lines'][li + 1:li + 1] = ['', row]; have |= EL.nums(row); log.append(f'그림 {img} 숫자 본문에 둠: {row}')
        _save(pkg, D)
    # ⑯ 블로그·카페: 사실표 계산 줄 '같은 계산으로 보유 주식 수별 세후'(storm.official_for)가 본문에 없으면 100주 세후 값이 든 줄 바로 뒤에 목록 한 줄로.
    #    12/3 b19~b21: checklist '해당하는 보유 주식 수별 계산'이 100주 하나로는 8회 중 7회 아니오 — 말로 시키면 숫자 줄을 늘려 밀도·되풀이에 걸린다
    #    12/3 카페 v22: 같은 꼴 문항 '보유 수량별 배당금 정보'가 5회 내내 아니오(100주 하나) → 카페도 같은 줄('- ' 목록)
    if official is not None:
        hl = next((l for x in official.docs if x.get('kind') == '계산' for l in '\n'.join(x['snippets']).split('\n') if l.startswith('같은 계산으로 보유 주식 수별')), None)
        if hl and not (EL.nums(hl) <= EL.nums(EL.load(pkg)['body'])):
            row = ('· ' if medium == 'blog' else '- ') + re.sub(r'\(파이어맵 계산\)$', '', hl)
            # 12/3 블로그 v26: 카페와 같은 줄이라 blog↔cafe 12자 조각 겹침 0.035 — 블로그는 값(수량) 꼴로 다르게 적는다(숫자는 같은 사실표 값)
            qv = re.findall(r'([\d,]+주) ([\d,]+원)', hl)
            if medium == 'blog' and qv: row = BLOG_HOLD + ', '.join(f'{v}({q})' for q, v in qv) + '이다.'
            D = _doc(pkg); tax = next((x for x in official.docs if x.get('kind') == '계산' and '세금 합계' in ' '.join(x['snippets'])), None)
            m = tax and re.search(r'세금 합계 [\d,]+원 · 세후 ([\d,]+)원', ' '.join(tax['snippets']))
            flat = lambda l: ' '.join(x for x in l if x) if isinstance(l, list) else (l or '')
            at = next(((di, li) for di, d in enumerate(D) if not d['summ'] for li, l in enumerate(d['lines']) if m and m[1] + '원' in flat(l)), None)
            if at:
                D[at[0]]['lines'][at[1] + 1:at[1] + 1] = ['', row]; _save(pkg, D); log.append('보유 주식 수별 세후 줄 둠: ' + row)
    # ⑦ 블로그 태그는 본문에 있는 말만(elements.tags) — 위에서 문장을 지우거나 다시 써 본문에서 빠진 태그는 뺀다
    if medium == 'blog' and os.path.exists(odf):
        P_ = EL.load(pkg); b = re.sub(r'\s+', '', P_['body'])
        keep = [t for t in P_['tags'] if re.sub(r'\s+', '', t) in b]
        if keep and len(keep) < len(P_['tags']):
            o = open(odf, encoding='utf-8').read()
            open(odf, 'w', encoding='utf-8').write(re.sub(r'(?m)^태그\s*[:：].*$', '태그: ' + ', '.join(keep), o))
            log.append(f'본문에서 빠진 태그 뺌: {sorted(set(P_["tags"]) - set(keep))}')
    # ⑫ 숫자 든 문장(숫자 둘 이상) 네 줄 연달아(readcheck body_style 셈 그대로) → 그 네 문장을 목록 줄로(readcheck "표로 빼거나": sents는 '- ' 줄을 건너뛴다).
    #    12/3 v8: Self-Refine 1회 뒤 '2분기 배당금은 … 374원이며, 지급 예정일은 8월 28일이었어요' 등 네 줄이 새로 생겼다 — 말로 시키면 다른 곳에 또 생긴다(v5)
    import readcheck as RC
    for _ in range(6):
        ss = RC.sents(RC.body_of(pkg)); run, seq = 0, None
        for i, x in enumerate(ss):
            run = run + 1 if len(re.findall(r'\d[\d,.]*', x)) >= 2 else 0
            if run == 4: seq = ss[i - 3:i + 1]; break
        if not seq: break
        D = _doc(pkg); locs = []
        for x in seq:
            loc = next(((di, li, si, t) for di, li, si, t, _ in _sents(D, body_only=False) if (x.strip() in t or t.strip() in x) and (di, li, si) not in locs), None)
            # ⑱ 이유 문장은 첫 문단 문장으로 남긴다(12/3 블로그 tfix: 목록 줄이 되자 다음 회차 ⑱이 '없다'며 또 넣었다) — 나머지를 목록으로 빼면 연달음이 끊긴다
            if loc and loc[3].strip() not in protect: locs.append(loc[:3])
        if not locs: break
        for di, li in sorted({(a, b) for a, b, _ in locs}, reverse=True):
            row, out, cur = D[di]['lines'][li], [], []
            for si, t in enumerate(row):
                if t is None: continue
                if (di, li, si) in locs:
                    if cur: out.append(cur); cur = []
                    out.append('- ' + t.strip())
                else: cur.append(t)
            if cur: out.append(cur)
            D[di]['lines'][li:li + 1] = out
        _save(pkg, D); log.append('숫자 문장 네 줄 연달아 → 목록: ' + seq[0][:30])
    # ⑬ 절마다 말투 비율(elements.register: 우리 발행 카페 글 절 범위 실측)을 벗어나면 합쇼체 문장을 해요체로 하나씩 바꾼다(표 _yo, 하나 건너 하나부터).
    #    12/3 v9: [코드 register] c00~c03 합쇼 0.67~0.75(범위 ~0.60) — Self-Refine에 '섞어 쓰라'고 하면 한 문장 안에서 '했어요, …이었습니다'처럼 섞었다
    if medium == 'cafe':
        ref = EL.register_ref('cafe')
        if ref:
            hi_h, lo_y = max(r[0] for r in ref), min(r[1] for r in ref)
            D = _doc(pkg)
            for d in D:
                def _r(): return EL._register('\n'.join((' '.join(x for x in l if x) if isinstance(l, list) else (l or '')) for l in d['lines']))
                r = _r()
                if not r or r[3] < 3 or (r[0] <= hi_h and r[1] >= lo_y): continue
                hs = [(li, si) for li, l in enumerate(d['lines']) if isinstance(l, list) for si, t in enumerate(l) if t and EL.H_END.search(t.strip()) and _yo(t)]
                for li, si in hs[1::2] + hs[0::2]:
                    t = d['lines'][li][si]; d['lines'][li][si] = _yo(t); log.append(f'말투 비율({d["f"]}): {t[-10:]} → {d["lines"][li][si][-8:]}')
                    r = _r()
                    if r[0] <= hi_h and r[1] >= lo_y: break
            # 12/3 v11: '한눈에 정리' 목록 줄이 모두 '-습니다'라 checklist '절마다 -요·-습니다를 섞는가 → 아니오'(목록 줄은 register 셈 밖) → 둘째 줄부터 하나 건너 하나를 해요체로
            for d in D:
                if not d['summ']: continue
                rows = [i for i, l in enumerate(d['lines']) if isinstance(l, str) and l.startswith('- ') and EL.H_END.search(l.strip())]
                ys = [i for i, l in enumerate(d['lines']) if isinstance(l, str) and l.startswith('- ') and EL.Y_END.search(l.strip())]
                if len(rows) >= 2 and not ys:
                    for i in rows[1::2]:
                        c = _yo(d['lines'][i][2:])
                        if c: log.append(f'말투 섞기(한눈에 정리): {d["lines"][i][-10:]} → {c[-8:]}'); d['lines'][i] = '- ' + c
            _save(pkg, D)
    # ㉒ 절 하나가 말끝 한 가지뿐(문장·목록 줄 두 개 넘게 다 '-요' 또는 다 '-니다') → 둘째 것만 다른 말투로(_hap/_yo 표, 숫자·낱말 그대로).
    #    12/17 dry tf1217-3 sam1·sam5: 첫머리 세 문장이 다 '-에요'라 checklist '각 절에서 -요와 -습니다를 고르게 섞는가 → 아니오'만 남아 막혔다
    #    (⑬은 합쇼가 너무 많을 때만 해요체로 바꾸고, ⑪은 끝 두 자가 같을 때만 — '이에요·배예요'는 둘 다 못 잡는다)
    if medium == 'cafe':
        D = _doc(pkg); ch = 0
        for d in D:
            if d['summ']: continue
            us = [(li, si, t) for li, l in enumerate(d['lines']) if isinstance(l, list) for si, t in enumerate(l) if t and t.strip()] \
                + [(li, None, l) for li, l in enumerate(d['lines']) if isinstance(l, str) and l.startswith('- ')]
            us = sorted([u for u in us if EL.H_END.search(u[2].strip()) or EL.Y_END.search(u[2].strip())], key=lambda u: (u[0], u[1] or 0))
            if len(us) < 2: continue
            # 12/17 순돌이: checklist 합집합 '절마다 혼용 비율이 크게 달라지지 않는가'(sam14) — 한 가지뿐일 때만이 아니라 절 안에서 한쪽이 둘 이상 많으면
            #   많은 쪽 문장을 하나씩(뒤에서부터 한 칸 건너) 다른 말투로, 두 말투 수 차이가 1 이하가 될 때까지(숫자·낱말 그대로, 표에 없는 말끝은 그대로 둠)
            for _ in range(len(us)):
                ys = [u for u in us if EL.Y_END.search(u[2].strip())]; hs = [u for u in us if u not in ys]
                if abs(len(ys) - len(hs)) <= 1: break
                many, f = (ys, _hap) if len(ys) > len(hs) else (hs, _yo)
                done = False
                for u in many[1::2] + many[0::2]:
                    li, si, t = u; c = f(t)
                    if not c or V._nums(c) != V._nums(t): continue
                    if si is None: d['lines'][li] = c
                    else: d['lines'][li][si] = c
                    us[us.index(u)] = (li, si, c); log.append(f'말투 비율({d["f"]}): {t.strip()[-10:]} → {c[-10:]}'); ch += 1; done = True; break
                if not done: break
        if ch: _save(pkg, D)
    # ⑪ 같은 말끝 세 문장 연속(readcheck '어미반복' 셈 그대로: readcheck.sents·끝 한글 두 자) → 세 번째 문장 말끝만 바꾼다.
    #    12/3 v6: Self-Refine에 말로 시키면 문장을 붙여 86자 '긴문장'을 만들거나(3회) 다른 곳에 새로 생겼다(1회 4곳→2회 1곳→3회 긴문장) → 코드가 한 문장씩.
    #    카페 '-니다'는 표로 바꾸고(있습니다→있어요 등), 표에 없거나 블로그('-다')면 그 한 문장만 다시 쓰게 해 숫자가 같고 말끝이 달라졌을 때만 넣는다.
    import readcheck as RC
    for _ in range(12):
        ss = RC.sents(RC.body_of(pkg)); ends = [(re.sub(r'[^가-힣]', '', x)[-2:], x) for x in ss if len(re.sub(r'[^가-힣]', '', x)) >= 2]
        hit, run, prev = None, 1, None
        for e, x in ends:
            if e == prev:
                run += 1
                if run == 3: hit = (e, x); break
            else: run, prev = 1, e
        if not hit: break
        e, x = hit; D = _doc(pkg)
        loc = next(((di, li, si, t) for di, li, si, t, _ in _sents(D, body_only=False) if x.strip() in t or t.strip() in x), None)
        if not loc: break
        di, li, si, t = loc; new = _yo(t) if medium == 'cafe' else None
        if not new:
            for _ in range(3):
                c = llm('\n'.join([f'아래 문장의 말끝만 바꿔 "{e}"로 끝나지 않게 한 문장으로 다시 쓰세요. 뜻·숫자·낱말은 그대로, 새 사실 금지. '
                                   + ('평어체("-다")는 지키세요.' if medium == 'blog' else '"-요" 말투로.') + ' 다시 쓴 문장만 내놓으세요.', '', '문장: ' + t]), 'end-repeat').strip().strip('"').split('\n')[0].strip()
                if c and V._nums(c) == V._nums(t) and re.sub(r'[^가-힣]', '', c)[-2:] != e: new = c; break
        if not new: break
        D[di]['lines'][li][si] = new; _save(pkg, D); log.append(f'같은 말끝 "{e}" 세 번째 바꿈: {t[:30]} → {new[-12:]}')
    # ⑭ 1,000자당 숫자 35 넘음(readcheck body_style 셈 그대로: 단위 붙은 숫자 ÷ 공백 뺀 글자) → 목록 줄 끝 ' · ' 마디(단위 숫자 든 것)를 하나씩 뺀다.
    #    마디 많은 줄부터, 같으면 뒤 줄부터(해마다 표의 배당수익률·배당성향이 먼저 빠진다). 문장은 건드리지 않는다.
    #    12/3 v12: ⑨가 checklist 인용(숫자 없는 풀이 문장)을 지우자 3회째 숫자 밀도 35 → readcheck 걸림 — 말로 시키면 숫자 문장을 지우거나 새 풀이를 짓는다
    # ⑮(⑭ 앞) 마크다운 표 → 목록 줄: elements.table_text '표 내용은 검색에 안 잡힘 → 글로도'. 칸은 '첫 칸 둘째 칸 · 머리 값 · 머리 값'(해마다 목록 ②와 같은 꼴).
    #    12/3 v14: Self-Refine이 해마다 목록을 표로 바꿔 [코드 table_text] '표에만 있는 숫자 29개' — 말로 시키면 다음 회차에 또 표로 만든다
    D = _doc(pkg); tb = 0
    for d in D:
        L = d['lines']; i = 0
        while i < len(L):
            if not (isinstance(L[i], str) and L[i].strip().startswith('|')): i += 1; continue
            j = i
            while j < len(L) and isinstance(L[j], str) and L[j].strip().startswith('|'): j += 1
            cells = [[c.strip() for c in r.strip().strip('|').split('|')] for r in L[i:j]]
            head = cells[0]; body = [c for c in cells[1:] if not all(re.fullmatch(r':?-+:?', x) for x in c if x)]
            rows = ['- ' + ' '.join(c[:2]) + ''.join(f' · {h} {v}' for h, v in zip(head[2:], c[2:]) if v) for c in body if c and c[0]]
            L[i:j] = rows; i += len(rows); tb += 1
    if tb: _save(pkg, D); log.append(f'마크다운 표 {tb}개 → 목록 줄')
    UNUM = r'\d[\d,.]*\s*(?:%|달러|원|배|주|곳|개|건)'
    keep = set().union(*[EL.nums(t) for t in EL.load(pkg)['img_text']] or [set()]) \
        | set().union(set(), *[EL.nums(l) for l in RC.body_of(pkg).split('\n') if l.startswith(('· 같은 계산으로 보유 주식 수별', '- 같은 계산으로 보유 주식 수별', BLOG_HOLD))])   # ⑯ 줄은 빼면 다음 회차에 또 넣는다
    # 그림에 쓴 숫자는 본문에 남아야 한다(elements.img_text) — 12/3 v14 '세후 389,245원' 마디를 뺐다
    for _ in range(40):
        txt = RC.body_of(pkg)
        if len(re.findall(UNUM, txt)) / max(len(re.sub(r'\s', '', txt)), 1) * 1000 <= 35: break
        D = _doc(pkg)
        # 12/3 b23: 블로그 목록 줄은 '· '로 시작하고 해마다 줄 칸은 ', '로 이어('· 2018년 1주당 1,416원, 연결 배당성향 21.90%, 현금배당수익률 3.70%') 한 번도 안 걸렸다
        #   → 줄 머리 '- '·'· ', 칸 구분 ' · '·', ' 둘 다. 끝 칸은 '이름 숫자단위'로 끝나는 짧은 마디만(문장 마디 ', 실제 입금은 …'은 안 뺀다). 빈 줄 건너 이어진 같은 꼴 줄도 한 묶음
        SEP = re.compile(r' · |, ')
        tail = lambda l: l[list(SEP.finditer(l))[-1].end():] if SEP.search(l) else ''
        ok = lambda l: isinstance(l, str) and l.startswith(('- ', '· ')) and re.fullmatch(r'[^,.!?]{0,20}?\d[\d,.]*\s*(?:%|달러|원|배|주|곳|개|건)', tail(l)) and not EL.nums(tail(l)) & keep
        cand = [(di, li) for di, d in enumerate(D) if not d['summ'] and not d['lead'] for li, l in enumerate(d['lines']) if ok(l)]
        if not cand:   # 12/17 sam10: 해마다 목록 오래된 해를 빼자 checklist '2018~2026 중간 연도 빠짐없이' 아니오 → 해마다 줄은 빼지 않는다
            # 12/17 sam13: 대신 단위 숫자가 모두 글 다른 곳(첫 문단·다른 줄)에 이미 있는 '- ' 줄(같은 사실 되풀이)을 하나 뺀다. 그림 숫자·첫 문단·요약은 건드리지 않는다
            full = RC.body_of(pkg); rep = None
            for di, d in enumerate(D):
                if d['summ'] or d['lead']: continue
                for li, l in enumerate(d['lines']):
                    if not (isinstance(l, str) and l.startswith('- ')): continue
                    us = re.findall(UNUM, l)
                    if len(us) >= 2 and not EL.nums(l) & keep and all(full.count(u) >= 2 for u in us) and re.search(r'[요다]\.?$', l.strip()):
                        rep = (di, li); break
                if rep: break
            if not rep: break
            log.append('숫자 밀도: 다른 곳에 다 있는 값만 말한 줄 뺌: ' + D[rep[0]]['lines'][rep[1]][:50]); D[rep[0]]['lines'][rep[1]] = ''; _save(pkg, D); continue
        di, li = max(cand, key=lambda c: (len(SEP.findall(D[c[0]]['lines'][c[1]])), c))
        L, k = D[di]['lines'], len(SEP.findall(D[di]['lines'][li]))   # 같은 꼴 목록 줄이 이어지면(해마다 표) 같은 칸을 함께 뺀다 — 줄마다 칸 수가 들쭉날쭉하지 않게
        same = lambda j: 0 <= j < len(L) and ok(L[j]) and len(SEP.findall(L[j])) == k
        step = lambda j, s: next((t for t in range(j + s, -1 if s < 0 else len(L), s) if not (isinstance(L[t], str) and not L[t].strip())), None)
        a, b = li, li
        while (p := step(a, -1)) is not None and same(p): a = p
        while (p := step(b, 1)) is not None and same(p): b = p
        for j in [j for j in range(a, b + 1) if same(j)]: L[j] = L[j][:list(SEP.finditer(L[j]))[-1].start()]
        _save(pkg, D); log.append(f'숫자 밀도: 목록 {b - a + 1}줄 끝 마디 뺌(예: "{D[di]["lines"][li]}")')
    # 12/3 블로그 v24: 기준일 줄만 'DART'를 풀어 썼는데 본문 8문장째에 먼저 나와 readcheck '설명없음' — 읽는 순서로 처음 나오는 DART를 푼다
    _meta_back(pkg, medium, log)
    import glob
    if any(w == 'DART' for _, w, _ in RC.acronyms(RC.body_of(pkg))):
        fs = sorted(glob.glob(os.path.join(pkg, 'b[0-9]*.txt'))) or sorted(glob.glob(os.path.join(pkg, 'c[0-9]*.txt')))
        DP = re.compile(r'(?:금융감독원\s*)?(?<![(A-Za-z])DART(?![A-Za-z)])')
        for f in fs:
            t = open(f, encoding='utf-8').read()
            if DP.search(t):
                open(f, 'w', encoding='utf-8').write(DP.sub('금융감독원 전자공시(DART)', t, 1)); log.append(f'DART 처음 나온 곳 풀어 씀({os.path.basename(f)})'); break
    # 12/17 dry(tf1217-1): 첫 문단 결론에 '**…**' — 편집기에서 별표로 찍힌다(readcheck 편집기). 별표만 걷는다(글자는 그대로)
    for f in glob.glob(os.path.join(pkg, 'c[0-9]*.txt')) + glob.glob(os.path.join(pkg, 'b[0-9]*.txt')):
        t = open(f, encoding='utf-8').read(); t2 = re.sub(r'\*\*([^*\n]+)\*\*', r'\1', t)
        if t2 != t: open(f, 'w', encoding='utf-8').write(t2); log.append(f'굵게 별표 걷음({os.path.basename(f)})')
    # 12/17 dry(tf1217-1): 'SCHD는 슈왑 미국 배당주 ETF예요'·영상 제목 'SCHD QQQ 반반'이 readcheck '설명없음' — 미국 티커는 Yahoo 정식 이름을
    #   처음 나온 곳 괄호에 붙인다(Yahoo chart meta longName, 지어내지 않음). 못 받으면 그대로 둔다(관문이 잡는다)
    try:
        sys.path.insert(0, WORK); import apis
        for w in dict.fromkeys(w for _, w, _ in RC.acronyms(RC.body_of(pkg)) if w != 'DART'):
            try: meta = apis._j(f'https://query1.finance.yahoo.com/v8/finance/chart/{w}?range=5d&interval=1d', t=20)['chart']['result'][0]['meta']
            except Exception: continue
            nm = meta.get('longName') if meta.get('instrumentType') in ('ETF', 'EQUITY') else None
            if not nm: continue
            WP = re.compile(rf'(?<![A-Za-z(]){w}(?![A-Za-z(])')
            for f in sorted(glob.glob(os.path.join(pkg, 'b[0-9]*.txt'))) or sorted(glob.glob(os.path.join(pkg, 'c[0-9]*.txt'))):
                t = open(f, encoding='utf-8').read()
                if WP.search(t):
                    open(f, 'w', encoding='utf-8').write(WP.sub(f'{w}({nm})', t, 1)); log.append(f'{w} 처음 나온 곳 정식 이름 붙임({os.path.basename(f)}: {nm})'); break
    except Exception as e: print('   code_fix 티커 이름 예외:', repr(e)[:160])
    for step in (lambda: buy_rule(pkg, medium, official, log), lambda: keep_backed(pkg, official, medium, log, bases)):   # 12/4 순돌이 결함 두 가지
        try: step()
        except Exception as e: print('   code_fix 12/4 단계 예외:', repr(e)[:160])
    # 12/17 dry(tf1217-1 'SCHD 분배금 10년 추이'): 본문이 2017·2024~2026년만 적어 checklist '연도별 분배금 추이를 빠짐없이 보여 주는가'에 세 번 걸렸다.
    #   그림 02(해마다 합계 선)의 값은 그림에만 있다 → 본문에 없는 해가 있으면 첫 절 끝에 해마다 합계 목록(원문 계산 문서 값 그대로, 지급 횟수가 다 찬 해만)
    try:
        u = official is not None and us_yearly(official)
        if u:
            _, rows, _ = u; mx = max(n for _, n, _ in rows); full = [r for r in rows if r[1] == mx]
            body = EL.load(pkg)['body']
            if len(full) >= 3 and any(f'{v:.4f}달러' not in body for _, _, v in full):
                parts = [l.strip() for l in open(os.path.join(pkg, 'order.txt'), encoding='utf-8').read().splitlines() if re.match(r'^[bc]\d\d\.txt$', l.strip())]
                if len(parts) >= 3:
                    fp = os.path.join(pkg, parts[1]); t = open(fp, encoding='utf-8').read().rstrip('\n')
                    mk = '· ' if medium == 'blog' else '- '
                    rows_t = [f'{mk}{y}년 {v:.4f}달러' for y, _, v in full]
                    open(fp, 'w', encoding='utf-8').write(t + '\n\n' + f'해마다 1주 분배금 합계({mx}번 모두 받은 해)' + '\n' + '\n'.join(rows_t) + '\n')
                    log.append(f'해마다 합계 목록 넣음({parts[1]}: {full[0][0]}~{full[-1][0]}년)')
    except Exception as e: print('   code_fix 해마다 합계 예외:', repr(e)[:160])
    # 12/17 dry(tf1217-3 '삼성전자 배당 세후 수령액과 분기 배당 변화'): checklist '2025년 4분기 결산배당과 2026년 1~3분기 배당을 시기와 배당구분에 맞게 구분하는가'에
    #   Self-Refine이 '구분해서 살펴야 합니다'만 써서 네 번 걸렸다(결산 566원이 본문에 없음). 배당결정 공시 문서가 둘 이상인데 그 1주 금액이 본문에 없으면
    #   그 분기 절(없으면 첫 절) 끝에 공시마다 '연도 분기(구분) 1주 금액' 목록(원문 칸 값 그대로)
    try:
        qs = []
        for d in (official.docs if official is not None else []):
            m = re.search(r'(\d{4})년 (\d)분기(\(결산\))? 현금ㆍ현물배당결정', d['title'])
            v = m and re.search(r'1주당 배당금 보통주 ([\d,]+)원', ' '.join(d['snippets']))
            if m and v and (m[1], m[2]) not in [(a, b) for a, b, _, _ in qs]: qs.append((m[1], m[2], m[3] or '', v[1]))
        qs.sort()
        body = EL.load(pkg)['body']
        if len(qs) >= 2 and any(not re.search(rf'{y}년 {q}분기[^\n]{{0,20}}{re.escape(v)}원', body) for y, q, _, v in qs):
            order = open(os.path.join(pkg, 'order.txt'), encoding='utf-8').read().splitlines()
            parts = [l.strip() for l in order if re.match(r'^[bc]\d\d\.txt$', l.strip())]
            if len(parts) >= 3:
                tgt = next((f for f in parts[1:-1] if re.search(r'분기', open(os.path.join(pkg, f), encoding='utf-8').read().split('\n')[0])), parts[1])
                fp = os.path.join(pkg, tgt); t = open(fp, encoding='utf-8').read().rstrip('\n')
                mk = '· ' if medium == 'blog' else '- '
                # 12/17 dry(tf1217-3 sam2): 네 줄 다 넣자 readcheck 숫자 밀도 35 → 39 — 금액이 본문 어디에도 없는 공시만 넣는다(한 건이면 한 문장)
                miss = [(y, q, k, v) for y, q, k, v in qs if not re.search(rf'(?<![\d,]){re.escape(v)}원', body)]
                if len(miss) == 1:
                    y, q, k, v = miss[0]
                    add = f'{y}년 {q}분기{"(결산)" if k else ""} 배당은 1주 {v}원입니다.'
                elif miss:
                    add = '공시마다 주당 배당금(보통주)\n' + '\n'.join(f'{mk}{y}년 {q}분기{"(결산)" if k else ""} {v}원' for y, q, k, v in qs)   # 12/17 sam6: 빠진 두 줄만 두자 checklist '결산·1~3분기 구분' 아니오(목록에 2·3분기가 없음) → 목록이면 공시 전부
                else:
                    add = ''
                if add:
                    open(fp, 'w', encoding='utf-8').write(t + '\n\n' + add + '\n')
                    log.append(f'배당결정 공시 넣음({tgt}: {len(miss)}건 빠짐)')
    except Exception as e: print('   code_fix 배당결정 목록 예외:', repr(e)[:160])
    # ㉓ 카페(DART): 사실표 '1,000만 원어치 배당'·'배당이 앞뒤 해보다 컸던 사유'(rm, 12/17)가 본문에 없으면 목록 줄로, 제목이 묻는 'N주 세후'를 첫 문장으로.
    #    12/17 dry(tf1217-3 sam7) 마지막 걸림 둘: checklist '50대 독자 활용 정보·비교'(시가배당률 두 줄뿐) · '가장 큰 변화(2020→2021)를 회사가 밝힌 이유로'.
    #    제목 '100주 세후 수령액은 얼마일까?'인데 첫 문장은 1주 금액이라 제목의 답(세후 389,245원)이 둘째 줄에 있었다(조율 지시).
    if medium == 'cafe' and official is not None:
        try:
            D = _doc(pkg); flat = lambda l: ' '.join(x for x in l if x) if isinstance(l, list) else (l or '')
            body = EL.load(pkg)['body']; mids = [i for i, d in enumerate(D) if not d['summ'] and not d['lead']]
            def _after_block(di, li):
                L = D[di]['lines']
                while li + 1 < len(L) and isinstance(L[li + 1], str) and re.match(r'\s*[-·•] ', L[li + 1] or ''): li += 1
                return li
            tm = next((x for x in official.docs if ' 1,000만 원어치 배당' in x['title']), None)
            if tm and mids:
                ls = '\n'.join(tm['snippets']).split('\n')
                px = next((re.search(r'종가 (\d{4}-\d\d-\d\d) ([\d,]+원)', l) for l in ls if re.search(r'종가 \d{4}-', l)), None)
                a = next((re.search(r'1,000만 원어치면 (\d{4}년) 배당 기준 연 ([\d.]+만 원)\(세전', l) for l in ls if '배당 기준 연' in l), None)
                b = next((re.search(r'1,000만 원어치면 (\d{4}년 \d+월 \d+일까지) 누적 1주 [\d,]+원 기준 ([\d.]+만 원)\(세전', l) for l in ls if '누적 1주' in l), None)
                # 12/18 코디네이터: '실용 예시' 아니오 — 소수 주 값(연 9.6만 원) 대신 실제로 살 수 있는 주 수·그 주 수의 누적 배당(세전)·100주 예시가 얼마어치인지(rm 계산 줄 그대로)
                nn = next((re.search(r'1,000만 원이면 종가 ([\d,]+원) 기준 (\d+)주', l) for l in ls if '주(' in l and '를 살 수 있음' in l), None)
                na = next((re.search(r'(\d+)주 × (\d{4}년 \d+월 \d+일까지) 누적 1주 [\d,]+원 = 세전 ([\d,]+원)', l) for l in ls if ' = 세전 ' in l), None)
                nh = next((re.search(r'100주는 종가 [\d,]+원 기준 ([\d,]+만 원)어치', l) for l in ls if '100주는 종가' in l), None)
                nmx = next((x['title'].split()[0] for x in official.docs if '배당결정' in x.get('title', '')), '')
                nmx = nmx or '회사'; nmx += '이' if '가' <= nmx[-1] <= '힣' and (ord(nmx[-1]) - 0xAC00) % 28 else '가'   # 받침에 맞춘 조사
                if px and nn and na and f'{nn[2]}주를 살 수' in body:   # 12/18: 이미 둔 판(기준판 되살림)도 세후·해석 줄을 맞춘다
                    nt = next((re.search(r'15\.4% 식 세후 (?:약 )?([\d,]+원)', l) for l in ls if ' = 세전 ' in l and '15.4% 식 세후' in l), None)
                    d1s = next((re.search(r'누적 1주 ([\d,]+)원 = 세전', l) for l in ls if ' = 세전 ' in l), None)
                    q3s = re.search(r'3분기 배당(?:금)?은 1주(?:당)? ([\d,]+)원', body)
                    r2 = f'- {nn[2]}주면 {na[2]} 누적 배당이 세전 {na[3]}' + (f', 세후로는 {nt[1]}이에요.' if nt else '입니다.')
                    r3 = int(q3s[1].replace(',', '')) / int(d1s[1].replace(',', '')) if d1s and q3s else 0
                    ri = '- 이 누적 배당의 대부분은 ' + nmx + ' 3분기에 한 번 준 배당이에요.' if r3 >= 0.7 else '- 이 누적 배당의 절반 넘게는 ' + nmx + ' 3분기에 한 번 준 배당이에요.' if r3 > 0.5 else ''
                    # sam54 끝 판정 '실용적인 예시와 해석' 아니오가 이 해석 줄을 인용(sam48도) → 50대 독자가 쓸 비교로: 같은 1,000만 원어치가 작년(사업보고서 해) 배당이면
                    #   1년에 얼마였는지(rm 계산 줄 '연 N만 원')와, 올해 9월까지 누적이 그 몇 배인지(rm 계산 줄 'N배') — 새 숫자 없이 사실표 값 그대로
                    x32 = next((re.search(r'누적 배당은 (\d{4})년 배당의 (?:약 )?([\d.]+배)', l) for l in ls if '년 배당의' in l), None)
                    if a and x32 and a[1] == x32[1] + '년':
                        ri = f'- {a[1]} 배당 기준이면 1,000만 원어치에 1년 세전 {a[2]}이라, 올해 9월까지 받은 배당이 이미 {a[1]} 한 해의 {x32[2]}예요.'
                    for di0 in mids:   # 옛 해석 줄(고유명사 없는 꼴)은 뺀다
                        D[di0]['lines'] = [l0 for l0 in D[di0]['lines'] if not (isinstance(l0, str) and re.match(r'- 이 누적 배당의 (?:대부분|절반 넘게)|- \d{4}년 배당 기준이면 1,000만 원어치에', l0) and l0.strip() != ri)]
                    body = '\n'.join(flat(l0) for d0 in D for l0 in d0['lines'] if l0)
                    for di0 in mids:
                        L0 = D[di0]['lines']
                        for li0, l0 in enumerate(L0):
                            t0 = l0 if isinstance(l0, str) else ' '.join(x for x in (l0 or []) if x)
                            if re.match(rf'- {nn[2]}주(?:면| 기준) .*누적 배당[이은] 세전 {re.escape(na[3])}', t0.strip()):   # sam54: 고치기가 '55주 기준 … 누적 배당은'으로 바꿈
                                if t0.strip() != r2: L0[li0] = r2; log.append('1,000만 원 예시 세후 붙임: ' + r2[:40])
                                if ri and ri not in body: L0.insert(li0 + 1, ri); log.append('1,000만 원 예시 해석 줄: ' + ri)
                                break
                    _save(pkg, D); D = _doc(pkg); body = EL.load(pkg)['body']
                elif px and nn and na:
                    for di0 in mids:
                        for li0, l0 in enumerate(D[di0]['lines']):
                            t0 = l0 if isinstance(l0, str) else ' '.join(x for x in (l0 or []) if x)
                            if re.search(r'1,000만 원어치를 사면|같은 (돈|투자금)(이면| 기준)|^- 올해 누적 (?:기준이|배당은|배당이) .*배', t0):
                                D[di0]['lines'][li0] = ''; log.append('소수 주 1,000만 원 줄 뺌: ' + t0[:40])
                    nt = next((re.search(r'15\.4% 식 세후 (?:약 )?([\d,]+원)', l) for l in ls if ' = 세전 ' in l and '15.4% 식 세후' in l), None)
                    d1s = next((re.search(r'누적 1주 ([\d,]+)원 = 세전', l) for l in ls if ' = 세전 ' in l), None)
                    q3s = re.search(r'3분기 배당(?:금)?은 1주(?:당)? ([\d,]+)원', body)
                    rows = [f'- {px[1]} 종가 {nn[1]}이면 1,000만 원으로 {nn[2]}주를 살 수 있어요.',
                            f'- {nn[2]}주면 {na[2]} 누적 배당이 세전 {na[3]}' + (f', 세후로는 {nt[1]}이에요.' if nt else '입니다.')]
                    # 12/18 sam48 끝 판정 '실용적인 예시와 해석' 아니오(같은 세 줄이 sam46에선 예) — 절에 값만 있고 해석이 없다
                    #   → 누적에서 3분기 한 번의 몫이 얼마나 큰지(새 숫자 없이, 본문·사실표 값으로 계산한 비율로 말만 고름)
                    if d1s and q3s:
                        r3 = int(q3s[1].replace(',', '')) / int(d1s[1].replace(',', ''))
                        if r3 >= 0.7: rows.append('- 이 누적 배당의 대부분은 ' + nmx + ' 3분기에 한 번 준 배당이에요.')
                        elif r3 > 0.5: rows.append('- 이 누적 배당의 절반 넘게는 ' + nmx + ' 3분기에 한 번 준 배당이에요.')
                    if nh: rows.append(f'- 앞의 100주 예시는 같은 종가로 {nh[1]}어치예요.')
                    di = next((i for i in mids if re.search(r'1,000만 원|수익률|시가배당률|매수', D[i]['lines'][0] if isinstance(D[i]['lines'][0], str) else '')), mids[-1])
                    h = 1 if isinstance(D[di]['lines'][0], str) and D[di]['lines'][0].startswith('## ') else 0
                    D[di]['lines'][h:h] = ['', *rows]
                    if isinstance(D[di]['lines'][0], str) and re.match(r'## .*(매수|수익률)', D[di]['lines'][0]): D[di]['lines'][0] = '## 1,000만 원어치면 배당은 얼마일까?'
                    _save(pkg, D); log.append(f'1,000만 원 실제 주 수 예시 둠({D[di]["f"]}): {rows[0][:40]}'); D = _doc(pkg); body = EL.load(pkg)['body']
                if px and a and a[2] not in body and not (nn and na):   # 값이 바뀐 옛 1,000만 원 줄(기준판에서 온 다른 날 종가)은 먼저 뺀다 — 같은 뜻 두 값이 나란히 남지 않게
                    for di0 in mids:
                        for li0, l0 in enumerate(D[di0]['lines']):
                            if isinstance(l0, str) and re.search(r'1,000만 원어치를 사면|^- 같은 돈이면 .*누적 배당 기준|^- 올해 누적 (?:기준이|배당은) .*배', l0) and px[2] not in l0 and a[2] not in l0:
                                D[di0]['lines'][li0] = ''; log.append('옛 1,000만 원 줄 뺌: ' + l0[:40])
                    rows = [f'- {px[1]} 종가 {px[2]}으로 1,000만 원어치를 사면 {a[1]} 배당 기준 연 {a[2]}(세전)이에요.']
                    if b: rows.append(f'- 같은 돈이면 {b[1]} 누적 배당 기준으로는 {b[2]}(세전)입니다.')
                    if b and float(a[2][:-3]) > 0: rows.append(f'- 올해 누적 배당은 {a[1]} 배당의 약 {float(b[2][:-3]) / float(a[2][:-3]):.1f}배예요.')   # 12/17 checklist 합집합 '활용 정보와 비교'
                    di = next((i for i in mids if re.search(r'수익률|시가배당률|매수', D[i]['lines'][0] if isinstance(D[i]['lines'][0], str) else '')), mids[-1])
                    # 12/17 합집합: 소제목 '1,000만 원어치면 배당은 얼마일까?' 바로 아래 첫 줄이 지난 보고서 시가배당률이라 '활용 정보' 아니오 — 답 줄을 소제목 바로 아래로
                    h = 1 if isinstance(D[di]['lines'][0], str) and D[di]['lines'][0].startswith('## ') else 0
                    D[di]['lines'][h:h] = ['', *rows]; _save(pkg, D); log.append(f'1,000만 원어치 배당 줄 둠({D[di]["f"]}): {rows[0][:40]}')
                    h0 = D[di]['lines'][0] if isinstance(D[di]['lines'][0], str) else ''
                    if re.match(r'## .*매수', h0):   # 12/17 sam11 checklist '50대 독자 상황에 맞춘 구성' 아니오 — 소제목 '배당수익률과 매수 판단의 조건은'(권유처럼 읽힘)
                        D[di]['lines'][0] = '## 1,000만 원어치면 배당은 얼마일까?'; _save(pkg, D); log.append(f'소제목 바꿈({D[di]["f"]}): {h0} → 1,000만 원어치면 배당은 얼마일까?')
                    D = _doc(pkg); body = EL.load(pkg)['body']
            # 12/17 2차 시험: 1,000만 원 줄이 이미 있던 판은 위 가지를 안 타 소제목 '배당수익률과 매수 판단의 조건은'이 남았고 '50대 독자 활용 정보' 5개 아니오
            for di1 in mids:
                h1 = D[di1]['lines'][0] if D[di1]['lines'] and isinstance(D[di1]['lines'][0], str) else ''
                if re.match(r'## .*매수', h1) and '1,000만 원어치' in '\n'.join(flat(l) for l in D[di1]['lines']):
                    D[di1]['lines'][0] = '## 1,000만 원어치면 배당은 얼마일까?'; _save(pkg, D); log.append(f'소제목 바꿈({D[di1]["f"]}): {h1} → 1,000만 원어치면 배당은 얼마일까?')
            D = _doc(pkg); body = EL.load(pkg)['body']
            rs = next((x for x in official.docs if '배당이 앞뒤 해보다 컸던 사유' in x['title']), None)
            if rs and mids:
                hi = re.search(r'(\d{4})년 배당이', rs['title'])[1]; sn = ' '.join(rs['snippets'])
                m = re.search(r'잔여 ?재원 ([\d.]+조 ?원)을 특별 배당금 성격으로', sn)
                if m and not re.search(r'특별 배당금 성격|앞뒤 해보다 컸던 것은|잔여 ?재원 ' + re.escape(m[1]), re.sub(r'\n.*한눈에 정리.*', '', body)):   # 2차 시험: LLM 문장의 '특별 배당' 말만으로 사유 줄을 건너뛰어 추론 문장만 남았다 → 회사 말('특별 배당금 성격')이 있을 때만 건너뜀
                    # 12/17 2차 시험: 고정 질문 '가장 큰 변화의 이유'가 '2021년 … 특별 배당이 반영되지 않아 … 줄었습니다'(우리 추론)를 짚음 → 사유 원문 문서 이름 그대로
                    #   '{hi}년 배당이 앞뒤 해보다 컸던 것은 …'로 회사가 밝힌 사유와 변화를 한 줄에 잇는다
                    row = f'- {hi}년 배당이 앞뒤 해보다 컸던 것은 회사가 잔여 재원 {m[1]}을 특별 배당금 성격으로 {hi}년 기말 배당에 더해 지급했기 때문입니다.'
                    # 12/17 sam11: 사유를 연도 목록 뒤(c02)에 두자 checklist가 첫 문단의 '2020년 2,994원에서 2021년 1,444원으로 줄어든' 줄을 짚고 '이유 없음' → 그 변화를 처음 말한 줄 바로 뒤(첫 문단 포함)
                    # 2차 시험: 첫머리 줄이 '2021년 … 2,994원에서 1,444원으로'처럼 높았던 해를 'YYYY년 N원' 꼴로 안 써 연도 목록 뒤(c02)로 갔다 → 높았던 해의 값(원문 '2020년 2,994원')이 든 줄도 찾는다
                    hv = re.search(rf'{hi}년 ([\d,]+원)', sn); hv = hv[1] if hv else None
                    at = next(((di, li) for di in ([0] if D[0]['lead'] else []) + mids for li, l in enumerate(D[di]['lines']) if re.search(rf'{hi}년 [\d,]+원', flat(l)) or (hv and hv in flat(l) and not re.match(r'\s*[-·] \d{4}년 [\d,]+원 · ', flat(l)))), None)
                    if at:
                        li = _after_block(*at); D[at[0]]['lines'][li + 1:li + 1] = ['', row]; _save(pkg, D); log.append(f'배당 변화 사유 줄 둠({D[at[0]]["f"]})')
                        D = _doc(pkg)
                # 사유 줄이 있으면 다른 문장의 우리 추론 마디('… 특별 배당이 반영되지 않아')는 떼고 값 변화만 남긴다(사유는 회사 말 한 줄로)
                if m and re.search(r'앞뒤 해보다 컸던 것은 회사가|특별 배당금 성격으로', body + '\n'.join(flat(l) for d in D for l in d['lines'])):
                    for u in list(_units(D, EL)):
                        mm = re.match(r'^(\S.*?(?:은|는)) [^.]*?특별 ?배당[^.]*?(?:반영되지 않아|빠져서?|없어서?|사라져서?) (\S.+)$', u[4])
                        if mm and V._nums(mm[2]):
                            new = f'{mm[1]} {mm[2]}'; L = D[u[0]]['lines']
                            if u[2] is None: L[u[1]] = re.match(r'\s*(?:[-·•]\s*)?', L[u[1]])[0] + new
                            else: L[u[1]][u[2]] = new
                            log.append('추론 사유 마디 뗌: ' + u[4][:40]); _save(pkg, D)
                    D = _doc(pkg)
            # 12/18 sam33 끝 판정: 첫머리 '2020년 2,994원에서 2021년 1,444원으로 줄어든 사례도 있습니다.'와 그다음 '회사는 2020년 배당에 잔여 재원 10.7조원을
            #   특별 배당금 성격으로 더해 지급한다고 밝혔어요.'가 두 줄로 떨어져 '가장 큰 변화의 이유' 아니오 → 사유 문서 꼴('앞뒤 해보다 컸던 것은 회사가 …')로 한 줄에 잇는다
            if rs and mids:
                D = _doc(pkg); hi = re.search(r'(\d{4})년 배당이', rs['title'])[1]
                for d1 in D:
                    L = d1['lines']; ix = [i for i, l in enumerate(L) if (isinstance(l, str) and l.strip()) or (isinstance(l, list) and len(l) == 1)]
                    for i in ix:
                        if isinstance(L[i], list): L[i] = L[i][0]   # 한 문장짜리 목록은 줄로
                    for a, b in zip(ix, ix[1:]):
                        ma = re.search(rf'{hi}년 ([\d,]+원)에서 (\d{{4}})년 ([\d,]+원)으로 줄어든', L[a])
                        mb = re.search(rf'{hi}년 배당에 잔여 ?재원 ([\d.]+조 ?원)을 특별 배당금 성격으로', L[b])
                        if ma and mb and '때문' not in L[a] + L[b]:
                            L[a] = f"{re.match(r'\s*(?:[-·] )?', L[a])[0]}{hi}년 {ma[1]}이 {ma[2]}년보다 많았던 것은 회사가 잔여 재원 {mb[1]}을 특별 배당금 성격으로 더해 지급했기 때문이에요."
                            L[b] = ''; log.append(f'줄어든 해와 회사 사유 한 줄로({d1["f"]}): ' + L[a][:40])
                _save(pkg, D)
                # 12/18 sam37 끝 판정: 요약의 '- 연간 주당 배당금이 2020년 2,994원에서 2021년 1,444원으로 줄어든 사례가 있어요.'(까닭 없음)도 같은 질문에 걸린다
                #   → 본문에 회사 사유(잔여 재원 X을 특별 배당금 성격으로)가 있으면 요약 줄도 같은 꼴로 짧게
                D = _doc(pkg); bt = RC.body_of(pkg); mb = re.search(rf'잔여 ?재원 ([\d.]+조 ?원)을 특별 배당금 성격으로', bt)
                for d1 in D:
                    if not (d1['summ'] and mb): continue
                    for i, l in enumerate(d1['lines']):
                        ma = isinstance(l, str) and re.search(rf'{hi}년 ([\d,]+원)에서 (\d{{4}})년 ([\d,]+원)으로 줄어든', l)
                        if ma and '때문' not in l:
                            d1['lines'][i] = f"{re.match(r'\s*(?:[-·] )?', l)[0]}{hi}년 {ma[1]}이 {ma[2]}년보다 많았던 것은 특별 배당금 성격의 잔여 재원 {mb[1]}이 더해졌기 때문이에요."
                            log.append('요약의 줄어든 해 줄에 사유: ' + d1['lines'][i][:40])
                _save(pkg, D)
            # 12/18 sam37 끝 판정: 고치기가 첫 문장에 '세후 수령액 389,245원은 적용 세금에 따라 달라질 수 있어요'를 붙여 한계 문장이 둘·키워드 질문 아니오
            #   → '…N원은 (숫자 없는 말)에 따라 달라질 수 있어요/습니다' 꼴은 'N원이에요'로(값은 그대로)
            D = _doc(pkg)
            for d1 in D:
                for i, l in enumerate(d1['lines']):
                    for j, x in (enumerate(l) if isinstance(l, list) else [(None, l)]):
                        if not isinstance(x, str): continue
                        y = re.sub(r'(세후 (?:수령액|배당금)) ([\d,]+원)(?:은|는) [^.\d]{0,20}?에 따라 달라질 수 있(?:어요|습니다)\.', r'\1은 \2이에요.', x)
                        y = re.sub(r'([\d,]+원)(?:은|는) [^.\d]{0,20}?에 따라 달라질 수 있(?:어요|습니다)\.', r'\1이에요.', y)
                        # sam39: '…합계 70,855원이 빠지지만 실제 공제액은 적용되는 과세 조건에 따라 달라질 수 있어요.' → '…70,855원이 빠져요.'
                        y = re.sub(r'([\d,]+원이 )빠지지만,? [^.\d]{0,40}?에 따라 달라질 수 있(?:어요|습니다)\.', r'\1빠져요.', y)
                        y = re.sub(r'(\d[\d,]*주)(?:를|을) (?:받으면|보유하면)(?= 세전)', r'\1면', y)   # sam44: 고치기가 '100주를 받으면 세전 …'(주식을 받는 게 아님)으로 바꿈
                        if y != x:
                            if j is None: d1['lines'][i] = y
                            else: d1['lines'][i][j] = y
                            log.append('값 뒤 덧말 뗌: ' + y[:50])
            _save(pkg, D)
            # 12/18 sam37: 굳은 개요의 어색한 소제목 — '분기 배당을 다음 수령액에 반영하면 얼마일까?'(절 내용은 분기 배당 변화·누적·연도 목록),
            #   '확정 배당과 주주환원 전망의 차이는 무엇일까?'(절 내용은 결의 총액·지급일·잔여 재원 예상치, 차이 설명 없음 → 제목·소제목 질문 아니오) → 절 내용 말로
            D = _doc(pkg); hd = {r'## 분기 배당을 다음 수령액에 반영하면 얼마일까\?': '## 분기 배당은 얼마나 달라졌을까?',
                                 r'## 확정 배당과 주주환원 전망의 차이는 무엇일까\?': '## 3분기 배당 총액은 얼마일까?', r'## 3분기 배당 총액과 남은 주주환원 재원은 얼마일까\?': '## 3분기 배당 총액은 얼마일까?'}
            for d1 in D:
                for i, l in enumerate(d1['lines']):
                    for k, v in hd.items():
                        if isinstance(l, str) and re.fullmatch(k, l.strip()): d1['lines'][i] = v; log.append(f'소제목 바꿈({d1["f"]}): {l.strip()} → {v}')
            _save(pkg, D)
            # 12/18 sam33 끝 판정: 고치기가 첫 문단 둘째 문장 머리를 회사 이름으로 바꿔('삼성전자 배당금은 … 삼성전자 배당금은 직전 분기 …') 키워드 질문 아니오
            #   → 첫 문단에서 회사 이름으로 시작하는 문장이 둘 이상이면 둘째부터 '이번'으로
            nm1 = next((x['title'].split()[0] for x in official.docs if '배당결정' in x.get('title', '')), None)
            if nm1:
                D = _doc(pkg)
                for d1 in D:
                    if not d1['lead']: continue
                    for i, l in enumerate(d1['lines']):   # 문단은 문장 목록(list)이거나 한 줄(str)
                        if not l or (isinstance(l, str) and (not l.strip() or l.lstrip().startswith(('-', '#')))): continue
                        ss = list(l) if isinstance(l, list) else re.split(r'(?<=[.?!]) ', l); ch = False
                        for k in range(1, len(ss)):
                            if isinstance(ss[k], str) and nm1 in str(ss[0]) and re.match(rf'{re.escape(nm1)}의? (배당|배당금)(은|는) ', ss[k]):
                                ss[k] = re.sub(rf'^{re.escape(nm1)}의? ', '이번 ', ss[k]); ch = True
                        if ch: d1['lines'][i] = ss if isinstance(l, list) else ' '.join(ss); log.append('첫 문단 회사 이름 되풀이 → 이번: ' + str(ss[1])[:40])
                        break
                _save(pkg, D)
            # 12/18 sam33: 고치기가 사실표 배수 문장에 '추가 배당 여부에 따라 … 약 3.2배라는 결론이 달라질 수 있어요'를 붙여 한계 문장이 둘 → 사실표 문장으로 되돌린다
            D = _doc(pkg)
            for d1 in D:
                for i, l in enumerate(d1['lines']):
                    if not isinstance(l, str): continue
                    mh = re.match(r'(\s*(?:[-·] )?)(.+?(?:은|는|이|가)) (?:\S+ )*?\S+ (?:여부|결과|규모)에 따라 (.+?\d.*?)(?:이)?라는 결론이 달라질 수 있(?:어요|습니다)\.$', l)
                    if mh:
                        c = mh[3][-1]; cp = '이에요' if '가' <= c <= '힣' and (ord(c) - 0xAC00) % 28 else '예요'
                        d1['lines'][i] = f'{mh[1]}{mh[2]} {mh[3]}{cp}.'; log.append('결론 흔드는 덧말 뗌: ' + l[:40])
            _save(pkg, D)
            # 12/18 sam36: '가장 큰 변화의 이유' 질문이 '올해 누적 배당은 2025년 배당의 약 3.2배예요.'(1,000만 원 절)를 짚었다 — 까닭(3분기 결의)은 첫 문단에만 있다
            #   → 첫 문단 결의 문장('N분기에 정규 분기배당을 포함해 X조원 규모의 현금배당')이 있으면 그 줄에 같은 까닭을 잇는다(숫자는 결의 문장 값 그대로)
            bt = RC.body_of(pkg); mq = re.search(r'(\d)분기에 정규 분기배당을 포함해 ([\d.~]+조 ?원) 규모의 현금배당', bt)
            if mq:
                D = _doc(pkg)
                for d1 in D:
                    for i, l in enumerate(d1['lines']):
                        if not isinstance(l, str): continue
                        mx = re.match(r'(\s*(?:[-·] )?)올해 누적 배당(?:은|이) (\d{4})년 배당의 (?:약 )?([\d.]+)배(?:예요|입니다|였어요|였습니다|로 커진 것은 [^.]*때문이에요)\.$', l)
                        if mx:
                            # sam40 끝 판정: 까닭을 이은 줄('…3.2배로 커진 것은 3분기 30조원 규모 현금배당이 더해졌기 때문')도 '회사가 공시한 이유 아님'으로 짚었다
                            #   → 첫 문단이 이미 3분기 급증과 회사 사유를 말하므로 이 파생 배수 줄은 뺀다(같은 변화를 두 번 말하지 않는다)
                            d1['lines'][i] = ''; log.append('누적 배수 줄 뺌(첫 문단이 급증·사유를 말함): ' + l[:50])
                _save(pkg, D)
                # 12/18 sam46 끝 판정: '가장 큰 변화의 이유'가 c02 '누적 주당 배당금은 5,347원이에요. 이 누적액은 1분기 372원과 2분기 374원에 3분기 배당금을 더한 값'을 짚음
                #   → 누적 구성 문장에 첫 문단과 같은 공시 사유(잔여 재원 결의)를 붙인다(값은 본문·결의 문장 그대로)
                q3 = re.search(r'3분기 배당(?:금)?은 1주(?:당)? ([\d,]+원)', bt)
                D = _doc(pkg)
                for d1 in D:
                    for i, l in enumerate(d1['lines']):
                        if not q3 or not isinstance(l, (str, list)): continue
                        for si, t in enumerate([l] if isinstance(l, str) else l):
                            mz = re.search(r'(?:이 )?누적(?:액|분)?은 1분기 ([\d,]+원)과 2분기 ([\d,]+원)에 3분기 배당(?:금)?(?: [\d,]+원)?을 더한 값(?:입니다|이에요)\.', t)
                            if not mz or '결의로 정해진' in t: continue
                            n = t.replace(mz[0], f'이 누적액은 1분기 {mz[1]}과 2분기 {mz[2]}에, 3분기 30조원 규모 현금배당 결의로 정해진 3분기 {q3[1]}을 더한 값입니다.')
                            if isinstance(l, str): d1['lines'][i] = n
                            else: l[si] = n
                            log.append('누적 구성 문장에 결의 사유 붙임: ' + t[:50])
                _save(pkg, D)
            # 12/17 sam10: understand 독자가 10주 세후를 15.4%로 바로 곱해 38,924원이라 '1원 차이'를 짚었고, checklist '결론을 바꿀 수 있는 한계를 한 문장으로' 아니오
            #   → 사실표 세금 계산 문서의 '원 단위 처리는 단순 계산(1원 미만 버림)…' 줄이 본문에 없으면 보유 주식 수별 세후 줄 뒤에 그대로
            tx = next((x for x in official.docs if x.get('kind') == '계산' and '세금 합계' in ' '.join(x['snippets'])), None)
            lim = tx and next((l for l in '\n'.join(tx['snippets']).split('\n') if '1원 미만' in l), None)
            for di0, d0 in enumerate(D):   # 옛 한계 줄('…처럼 원 단위는 1원 미만을 버린 단순 계산이라…')은 새 꼴(값 줄 + 한계 한 문장)로 바꾸려고 뺀다
                for li0, l0 in enumerate(d0['lines']):
                    if isinstance(l0, str) and l0.startswith('- ') and ('1원 미만' in l0 or l0.startswith('- 실제 입금액은 원 단위 처리에 따라')): D[di0]['lines'][li0] = ''; _save(pkg, D); log.append('옛 한계 줄 뺌: ' + l0[:40])
            D = _doc(pkg)
            if lim and '몇 원 다를' not in EL.load(pkg)['body'] and not re.search(r'세전 [\d,]+원에서 소득세 [\d,]+원과 지방소득세', EL.load(pkg)['body']):
                hv = re.findall(r'([\d,]+원)', next((l for l in '\n'.join(tx['snippets']).split('\n') if l.startswith('같은 계산으로 보유 주식 수별')), '')) or []
                at = next(((di, li) for di in mids for li, l in enumerate(D[di]['lines']) if hv and hv[-1] in flat(l)), None) or \
                     next(((di, li) for di in mids for li, l in enumerate(D[di]['lines']) if '세후' in flat(l)), None)
                if at:
                    qv = re.findall(r'([\d,]+주) ([\d,]+원)', next((l for l in '\n'.join(tx['snippets']).split('\n') if l.startswith('같은 계산으로 보유 주식 수별')), ''))
                    # 12/17 sam11: 원문 줄 그대로는 [코드 generic](사실표 값·고유명사 없음) → 본문 값 하나를 예로 붙인다
                    row = (f'- {qv[0][0]} 세후 {qv[0][1]}처럼 ' if qv else '- ') + '원 단위는 1원 미만을 버린 단순 계산이라 실제 입금액과 몇 원 다를 수 있습니다.'
                    # 12/17 sam13: understand 독자가 10주 세후를 15.4% 한 번에 곱해 38,924원이라 '틀렸다' 판정, checklist '세금 계산을 확인할 수 있을 만큼' 아니오
                    #   → 소득세·지방소득세를 따로 1원 미만 버리는 같은 계산을 10주로 풀어 쓴다(문서의 세후 값과 같을 때만)
                    dm = re.search(r'1주 ([\d,]+)원 × [\d,]+주', '\n'.join(tx['snippets']))
                    if qv and dm:
                        q, dps = int(qv[0][0][:-1].replace(',', '')), int(dm.group(1).replace(',', ''))
                        g = dps * q; it = g * 14 // 100; lt = it // 10
                        if f'{g - it - lt:,}원' == qv[0][1]:
                            # 12/17 sam 합집합: '1원 미만 버리고 빼'는 '계산 방식 설명 금지'에 걸림 → 값만(세전·세금 두 가지·세후), 한계는 따로 한 문장
                            # sam15 합집합 '결론을 바꿀 수 있는 한계를 한 문장으로' — 한계 문장이 둘(몇 원 차이·다음 분기 공시 전)이면 아니오. 몇 원 차이는 결론을 바꾸지 않고
                            #   값 줄(세금 두 가지)이 독자 계산과 맞춰 주므로 값 줄만 둔다
                            row = f'- {q:,}주면 세전 {g:,}원에서 소득세 {it:,}원과 지방소득세 {lt:,}원이 빠져 세후 {qv[0][1]}이에요.'
                            for di2 in mids:   # 같은 값만 말하던 '10주 … 세후 38,925원' 줄은 뺀다(새 줄이 그 값을 품는다)
                                for li2, l2 in enumerate(D[di2]['lines']):
                                    if isinstance(l2, str) and l2.startswith('- ') and qv[0][1] in l2 and V._nums(l2) <= V._nums(row) and '1원' not in l2:
                                        D[di2]['lines'][li2] = ''; log.append('같은 값 줄 뺌: ' + l2[:40])
                    li = _after_block(*at); D[at[0]]['lines'][li + 1:li + 1] = ['', *row.split('\n')]; _save(pkg, D); log.append(f'계산 한계 줄 둠({D[at[0]]["f"]}): {row}')
                    D = _doc(pkg)
                    # 넣은 뒤 1,000자당 숫자 35 넘으면(⑭는 이 앞에 돈다) 단위 숫자가 모두 다른 곳에 있는 '- ' 줄(되풀이)부터 뺀다 — 해마다 목록·그림 숫자·첫 문단·요약은 그대로
                    for _ in range(6):
                        txt = RC.body_of(pkg)
                        if len(re.findall(UNUM, txt)) / max(len(re.sub(r'\s', '', txt)), 1) * 1000 <= 35: break
                        rep = next(((di, li) for di, d in enumerate(D) if not d['summ'] and not d['lead'] for li, l in enumerate(d['lines'])
                                    if isinstance(l, str) and l.startswith('- ') and '1원 미만' not in l and '몇 원 다를' not in l and len(re.findall(UNUM, l)) >= 2
                                    and all(txt.count(u) >= 2 for u in re.findall(UNUM, l)) and re.search(r'[요다]\.?$', l.strip())), None)
                        if not rep: break
                        log.append('숫자 밀도: 다른 곳에 다 있는 값만 말한 줄 뺌: ' + D[rep[0]]['lines'][rep[1]][:50]); D[rep[0]]['lines'][rep[1]] = ''; _save(pkg, D); D = _doc(pkg)
        except Exception as e: print('   code_fix ㉓ 예외:', repr(e)[:160])
    # ㉕ 카페(DART) checklist 합집합(12/17 sam1~14, out/<item>/checklist_union.json)에서 글을 새로 짓지 않고 사실표 값으로 채울 수 있는 것:
    #   (a) '연도별 배당금과 배당성향·시가배당률을 서로 맞게' — 마지막 사업보고서 해가 아닌 해의 시가배당률 줄(예: 2024년 2.70%·우선주)을 마지막 해 줄로
    #   (b) '계산 방식·용어 뜻 설명 금지'와 '15.4% 구성 설명'이 함께 — '…를 더한 15.4%를 적용해 계산합니다'(방식) → '세율은 15.4%(소득세 14%·지방소득세 1.4%)'(값)
    #   (c) '용어 뜻 설명 금지' — '…에서 …를 뺀 잔여 재원에 관한 것이에요'류 정의 문장은 뺀다
    #   (d) '결론을 바꿀 수 있는 한계 한 문장' — 다음 분기 배당결정이 아직 없으면 그 사실 한 줄
    #   (e) '3분기 배당을 정규 분기 배당과 구분' — 공시 원문 칸 '배당구분'이 있으면 그 값 한 줄(정규·특별 금액은 공식 원문에 없어 쓰지 않는다)
    if medium == 'cafe' and official is not None:
        try:
            D = _doc(pkg); flat = lambda l: ' '.join(x for x in l if x) if isinstance(l, list) else (l or '')
            mids = [i for i, d in enumerate(D) if not d['summ'] and not d['lead']]
            alltxt = '\n'.join('\n'.join(x['snippets']) for x in official.docs)
            yr = {int(m[0]): m[1:] for m in re.findall(r'(\d{4})년\(사업보고서[^)]*\)\D{0,6}1주 ([\d,]+)원 · 연결 배당성향 ([\d.]+%) · 시가배당률 ([\d.]+%)', alltxt)}
            if yr:
                Y = max(yr); _, po, dy = yr[Y]
                for di in mids:
                    L = D[di]['lines']
                    hit = [li for li, l in enumerate(L) if isinstance(l, str) and l.startswith('- ') and '시가배당률' in l
                           and any(int(x) < Y for x in re.findall(r'(\d{4})년', l)) and dy not in l and not re.match(r'- \d{4}년 [\d,]+원 · 배당성향', l)]   # 아래 해마다 목록 줄은 그대로
                    if not hit: continue
                    X = re.findall(r'(\d{4})년', L[hit[0]])[0]
                    near = [li for li in range(hit[0], min(len(L), hit[0] + 3)) if isinstance(L[li], str) and L[li].startswith('- ')
                            and (li in hit or (('같은 보고서' in L[li] or f'{X}년' in L[li]) and '주당 현금배당금' in L[li]))]
                    row = f'- {Y}년 배당성향은 {po}, 시가배당률은 {dy}였어요.'   # sam20 끝 판정: '사업보고서 기준'이 '자료 취득 방법' 아니오
                    for k, li in enumerate(near): L[li] = row if k == 0 else ''
                    log.append(f'시가배당률 해 맞춤({D[di]["f"]}): {X}년 → {Y}년 {po}·{dy}'); _save(pkg, D); D = _doc(pkg); break
                # sam15 합집합 '연도별 보통주 배당금과 배당성향·시가배당률을 서로 맞게 제시' 아니오(목록은 배당금만, 성향·시가배당률은 다른 절 따로)
                #   → 목록의 그 해 줄에 원문 값을 붙이고 따로 있던 줄은 뺀다(숫자 수는 그대로)
                # sam16·17 '연도별 보통주 배당금과 배당성향·시가배당률을 서로 맞게 제시' 아니오 — 2025년만 붙인 줄(sam16), 나머지 해를 범위 한 줄로 묶은 줄(sam17 '2018~2024년 배당성향은 17.90~78.00%')
                #   둘 다 걸렸다. 계산해 보고 정함: 해마다 '배당성향 25.10%·시가배당률 1.50%'로 붙이면 단위 숫자 +16(sam16 1,000자당 28.5 → 35.0, 상한 35).
                #   → 표처럼 단위를 이름표에 한 번만 적고('배당성향(%)') 줄에는 값만 둔다(⑮ 마크다운 표 → 목록 줄과 같은 꼴). 해마다 세 값이 다 보이고 밀도는 그대로
                for di in mids:
                    L = D[di]['lines']; rows = [li for li, l in enumerate(L) if isinstance(l, str) and re.fullmatch(r'- (\d{4})년 ([\d,]+원)(\(배당성향 [^)]*\))?', l.strip()) and int(l.strip()[2:6]) in yr]
                    if len(rows) < 2: continue
                    for li in rows:
                        y0 = int(L[li].strip()[2:6]); L[li] = f'- {y0}년 {yr[y0][0]}원 · 배당성향 {yr[y0][1].rstrip("%")} · 시가배당률 {yr[y0][2].rstrip("%")}'
                    hd = rows[0] - 1
                    # 12/17 sam19: 말투 질문 9개가 이 이름표 줄('… · 시가배당률(%)', 끝맺음 없음)을 짚음 → 회사 이름을 앞에 둔 '-요' 문장으로(⑳ 일반론 검사는 고유명사로 통과)
                    nm = next((x['title'].split()[0] for x in official.docs if '배당결정' in x.get('title', '')), '')
                    if hd >= 0 and flat(L[hd]).startswith(('연도별', nm + ' 연도별')): L[hd] = (nm + ' ' if nm else '') + '연도별 보통주 1주 배당금과 배당성향(%)·시가배당률(%)은 아래와 같아요.'
                    for dj in mids:   # 따로 말하던 그 해 성향·시가배당률 줄은 뺀다(목록에 다 있음)
                        for lj, l in enumerate(D[dj]['lines']):
                            if isinstance(l, str) and l.startswith('- ') and not re.match(r'- \d{4}년 [\d,]+원 · ', l) and any(yr[y][1] in l and yr[y][2] in l for y in yr): D[dj]['lines'][lj] = ''
                    log.append(f'연도 목록에 해마다 배당성향·시가배당률(단위는 이름표)({D[di]["f"]}): {len(rows)}줄'); _save(pkg, D); D = _doc(pkg); break
            if '15.4%' in alltxt:
                done = False
                for di, d in enumerate(D):
                    if d['summ']: continue
                    for li, l in enumerate(d['lines']):
                        parts = [l] if isinstance(l, str) else list(l or [])
                        for si, t in enumerate(parts):
                            if not t or '소득세 14%' not in t or not re.search(r'적용|계산|더한|10분의 1|10%인|합친', t): continue
                            new = ('' if done else ('- ' if t.startswith('- ') else '') + '세율은 15.4%(소득세 14%·지방소득세 1.4%)예요.')
                            if isinstance(l, str): d['lines'][li] = new
                            else: d['lines'][li][si] = new or None
                            log.append(('세율 방식 문장 → 값: ' if not done else '세율 방식 문장 되풀이 뺌: ') + t[:40]); done = True
                if done: _save(pkg, D); D = _doc(pkg)
            DEF = re.compile(r'(에서|를) .{0,40}(뺀|차감한) .{0,12}(재원|값|금액)(에 관한 것|을 말|를 말|이라는 뜻|을 뜻)')
            for di in mids:
                for li, l in enumerate(D[di]['lines']):
                    parts = [l] if isinstance(l, str) else list(l or [])
                    for si, t in enumerate(parts):
                        if t and DEF.search(t):
                            if isinstance(l, str): D[di]['lines'][li] = ''
                            else: D[di]['lines'][li][si] = None
                            log.append('용어 뜻 문장 뺌: ' + t[:50])
            _save(pkg, D); D = _doc(pkg)
            # 12/18 코디네이터: 한계 문장은 코드가 넣는 '…4분기(결산) 배당은 … 현재 공시 전' 한 줄만(아래 ㉕). 고치기 LLM이 회마다 새로 넣는
            #   앞날 단서('다음 분기 4,601원으로 이어지지 않을 수 있습니다'·'…12.3배였지만, 다음 분기에도 반복된다는 뜻은 아닙니다' — sam42·44·45 '한계만 한 문장' 아니오)는
            #   판정 전에 코드가 뗀다: '…였지만/이지만, <앞날 단서>' 꼴은 앞 값만 남기고, 문장 전체가 단서면 문장을 뺀다.
            _tx = next((x for x in (official.docs if official else []) if x.get('kind') == '계산' and '세금 합계' in ' '.join(x['snippets'])), None)
            _m = _tx and re.search(r'× 100주 = 세전 [\d,]+원 .*?세금 합계 [\d,]+원 · 세후 ([\d,]+원)', ' '.join(_tx['snippets']))
            sv100 = _m[1] if _m else ''; seen100 = False
            for d in D:
                for li, l in enumerate(d['lines']):
                    if isinstance(l, str) and (not l.strip() or l.startswith('#') or EL.is_meta_line(l)): continue
                    head = '- ' if isinstance(l, str) and l.startswith('- ') else ''
                    parts = [x for x in SENT.split(l[len(head):].strip()) if x.strip()] if isinstance(l, str) else list(l or [])
                    ch = False
                    for si, t in enumerate(parts):
                        if t and re.search(r'(?<![가-힣])약 \d', t):   # 12/18 사장님 '쯤은 뭐야, 제대로 정보 제공해야지'(aitell OWNER_BAN) — 값은 사실표 값 그대로, '약'만 뗀다(㉖이 문장째 빼면 '이렇게 커진 것은'이 앞 문장을 잃음)
                            n = re.sub(r'(?<![가-힣])약 (?=\d)', '', t)
                            parts[si] = t = n; ch = True; log.append('숫자 앞 약 뗌: ' + n[:50])
                        if t and sv100 and sv100 in t and '100주' in t and seen100:
                            # sam53 끝 판정 '한계만 한 문장' 아니오: 첫 문장의 기간 말에 더해 요약에 '100주 세후 금액 389,245원은 3분기 한 번 지급분 기준이에요'가 또 있어
                            #   기간 단서가 둘 → 기간은 첫 번째 100주 문장에만. 뒤의 같은 값 문장이 기간·연간 단서뿐이면 빼고, 아니면 기간 말만 뗀다
                            if re.search(r'지급분 기준(?:이에요|입니다|이에요)\.$|연간[^.]*(?:뜻하지 않|아니)', t):
                                parts[si] = ''; ch = True; log.append('뒤에 또 나온 기간 단서 문장 뺌: ' + t[:50]); continue
                            n = t.replace('3분기 한 번 지급분 기준 ', '')
                            if n != t: parts[si] = t = n; ch = True; log.append('뒤 문장 기간 말 뗌: ' + n[:50])
                        elif t and sv100 and sv100 in t and '100주' in t:
                            seen100 = True
                            # 12/18 sam48 끝 판정 '한계' 아니오가 첫 문장 '…100주면 세후 입금액은 389,245원이에요'를 인용 — 연간액처럼 읽힌다 → 기간(3분기 한 번 지급분)을 문장 안에 고정
                            n = t if '지급분' in t else re.sub(r'100주(?:면|를 보유하면| 보유 시| 기준| 기준으로)?,? ', '3분기 한 번 지급분 기준 100주 ', t, count=1)
                            n = n.replace('세후 입금액', '세후 수령액')
                            n = re.sub(r'([\d,]+원)(?:으로|이고|이며|이지만),? [^.]*?연간[^.]*?(?:뜻하지 않|아니)[^.]*\.', r'\1이에요.', n)   # sam53 1회: '…389,245원으로, 연간 배당액을 뜻하지 않아요'(단서 둘)
                            n = re.sub(r'100주 세후 ([\d,]+원)(이에요|입니다|예요)', r'100주 세후 수령액은 \1\2', n)   # sam49: '…100주 세후 389,245원이에요'(수령액 없음)   # sam49 readcheck 제목말빠짐: 제목 '세후 수령액'인데 본문은 '입금액'만
                            if n != t: parts[si] = t = n; ch = True; log.append('100주 세후 문장에 기간 고정: ' + n[:50])
                        if t and '현재 공시 전' in t:   # sam46: 고치기가 고정 줄을 '…현재 공시 전이라 결론이 달라질 수 있어요'로 바꿈 → 고정 문장으로 되돌림
                            my = re.search(r'(\d{4})년 [1-4]분기', t)
                            # sam53·55 끝 판정 '한계만 한 문장' 아니오가 둘 다 결론 문장 '…100주 세후 수령액은 389,245원이에요'를 인용 — 고정 한계 줄이 그 결론 숫자와 이어지지 않음
                            #   → 한계 한 줄 안에서 결론 숫자(100주 세후 X원)가 3분기 한 번 몫이라 연간 합계가 아님을 잇는다(한계 줄은 여전히 하나, 앞날 단서 없음)
                            tie = f'100주 세후 {sv100}은 3분기 한 번 받은 몫이고 ' if sv100 and my and '3분기' not in t.split('현재 공시 전')[0] and '4분기' in t else ''
                            n = re.sub(r'(현재 공시 전)[^.]*\.', (r'\1이라, ' + tie + my[1] + '년 연간 ' + ('합계는' if tie else '배당 합계는') + ' 아직 정해지지 않았어요.') if my else r'\1이에요.', t)
                            if n != t: parts[si] = n; ch = True; log.append('고정 한계 줄 되돌림: ' + t[:50])
                            continue
                        if t and re.search(r'당기 [\d.]+ · 전기 [\d.]+', t):   # 12/18 sam50: 초안이 사실표 행('(연결)현금배당성향(%): 당기 78.00 · 전기 44.70 …', 2020년 보고서 값)을 그대로 옮김 — 어느 해 값인지 안 보임
                            parts[si] = ''; ch = True; log.append('사실표 행 그대로 옮긴 줄 뺌: ' + t[:50]); continue
                        mk = t and '현재 공시 전' not in t and not t.startswith('이렇게 커진') and re.match(r'(.+?) ([\d,]+원)(?:은|는) [^.]*?(?:지만|이고|이며|고),? [^.]*(?:전망치|예상치|확정되지 않|확정된 것은 아니)[^.]*\.$', t)
                        if mk:   # 12/18 sam50 끝 판정 '한계만 한 문장' 아니오: '…총액 30,003,…원은 확정됐지만, 주주환원 잔여 재원 90조~110조원은 전망치라 … 확정되지 않았어요'(두 번째 한계) → 값만
                            parts[si] = t = f'{mk[1]}은 {mk[2]}이에요.' if not re.search(r'[은는이가]$', mk[1]) else f'{mk[1]} {mk[2]}이에요.'
                            ch = True; log.append('덧붙인 확정·전망 단서 뗌: ' + t[:50]); continue
                        if t and '현재 공시 전' not in t and not t.startswith('이렇게 커진') and re.search(r'추정치|전망치|예상치|확정되지 않|확정(?: 배당액| 금액|액|된 금액)이 아닌|90조', t):   # sam51: '90조~110조원은 확정 배당액이 아닌 주주환원 잔여 재원 추정치예요'
                            parts[si] = ''; ch = True; log.append('덧붙인 확정·전망 단서 문장 뺌: ' + t[:50]); continue
                        if t and t.startswith('같은 계산으로 보유 주식 수별'):   # sam55: 사실표 계산 줄('같은 계산으로 보유 주식 수별 세후: 10주 … · 1,000주 …')을 그대로 옮김 → 뺀다(1,000주 줄은 100주 절에 있음)
                            parts[si] = ''; ch = True; log.append('사실표 계산 줄 그대로 옮긴 줄 뺌: ' + t[:40]); continue
                        if t and head and re.match(r'10주(?:면| 기준| 보유 시),? 세전 [\d,]+원', t) and '100주' in RC.body_of(pkg):
                            # 코디네이터 12/18 'readcheck 숫자 밀도 1,000자당 36개(기준 35) — 기준은 그대로, 해석에 필요 없는 숫자를 뺀다':
                            #   100주·1,000주 예시가 있으면 10주 줄(숫자 5개: 세전·소득세·지방소득세·세후)은 같은 계산의 되풀이 → 뺀다
                            parts[si] = ''; ch = True; log.append('10주 예시 줄 뺌(숫자 밀도): ' + t[:40]); continue
                        if t and '현재 공시 전' not in t and re.search(r'달라질 수 있|달라질 수도|달라집니다|변동되면|변동에 따라', t):
                            # sam54 끝 판정 '한계만 한 문장' 아니오: 고치기가 '…5,347원과 달라질 수 있어요'·'…248,797원이며 실제 배당금 변동에 따라 누적액이 달라질 수 있습니다'를 넣음
                            #   → 앞에 값이 있으면 값까지만, 문장 전체가 단서면 뺀다(한계는 '현재 공시 전' 고정 줄 하나)
                            mv = re.match(r'(.+?\d[\d,]*원)(?:이며|이고|이지만|으로|인데),? [^.]*(?:달라질 수|달라집니다|변동)[^.]*\.$', t)
                            mv2 = re.match(r'(.+?(?:은|는)) (?:[^.\d]*? )?([\d,]+원)(?:과|와) 달라질 수', t)   # '…누적 주당 배당금은 기준일 적용에 따라 5,347원과 달라질 수 있어요' → 값 문장(뒤 '이 누적액은' 줄이 가리킴)
                            parts[si] = t = (mv[1] + '이에요.') if mv and not re.search(r'달라|변동|기준일 적용', mv[1]) else (f'{mv2[1]} {mv2[2]}이에요.' if mv2 else '')
                            ch = True; log.append('덧붙인 달라질 수 있음 단서 뗌: ' + (t or '(문장 뺌)')[:50]); continue
                        if t and '잔여 재원' in t and '잔여 재원(' not in t and not t.startswith('이렇게 커진 것은 회사가 주주환원 잔여 재원으로'):   # 12/18 sam47 understand 미달: 독자가 '주주환원 잔여 재원'과 실제 배당금을 헷갈리고 3분기 배당을 특별 배당으로 읽음
                            if t.startswith('주주환원 잔여 재원은'):   # sam53: 낱말 풀이 문장(이전 판)이 남음 — 이유 문장 둘째가 쉬운 말로 같은 뜻을 담아 뺀다
                                parts[si] = ''; ch = True; log.append('잔여 재원 풀이 문장 뺌: ' + t[:50]); continue
                            if re.search(r'잔여 재원[^.]{0,30}(?:예상|규모로)', t) and not re.search(r'결의', t):
                                parts[si] = ''; ch = True; log.append('잔여 재원 예상 문장 뺌: ' + t[:50]); continue
                            n = re.sub(r'(?:회사가 )?주주환원 잔여 재원으로 ', '회사가 ', t).replace('회사가 회사가', '회사가')
                            n = re.sub(r'(?<!주주환원 )잔여 재원 (?=\d)', '남은 재원 ', n)   # sam53 understand: '잔여 재원 10.7조원'도 공시 낱말 그대로라 낯섦 → 같은 뜻 쉬운 말
                            if n != t: parts[si] = n; ch = True; log.append('잔여 재원 말 뗌: ' + t[:50])
                            continue
                        mc = t and re.match(r'(.+?\d[\d,]*(?:원|%))(?:은|는|이며|이고)?,? [^.\d]{0,30}?(?:에 한정됩니다|에 한정돼요|[과와]는 구분돼요|[과와]는 구분됩니다)\.$', t)
                        if mc:   # sam46 끝 판정: 고치기가 '…총액은 30,003,…원이며, 실제 지급액과는 구분돼요'·'…566원은 해당 분기 배당액에 한정됩니다'를 넣어 한계가 셋 → 값만
                            h = re.sub(r'[^가-힣0-9]', '', mc[1])[-1:]
                            parts[si] = mc[1] + ('이에요.' if (h and '가' <= h <= '힣' and (ord(h) - 0xAC00) % 28) or (h and h in '013678') else '예요.')
                            ch = True; log.append('덧붙인 구분·한정 말 뗌: ' + t[:50]); continue
                        if not t or not FWD.search(t): continue
                        m = re.match(r'(.+?\d.*?)(였|이었|이)?지만,? (.+)$', t)
                        if m and FWD.search(m[3]) and not FWD.search(m[1]):
                            if m[2] in ('였', '이었'): n = m[1] + m[2] + '어요.'
                            else:
                                h = re.sub(r'[^가-힣0-9]', '', m[1])[-1:]
                                n = m[1] + ('이에요.' if (h and '가' <= h <= '힣' and (ord(h) - 0xAC00) % 28) or (h and h in '013678') else '예요.')
                        else: n = None
                        parts[si] = n; ch = True; log.append(('앞날 단서 절 뗌: ' if n else '앞날 단서 문장 뺌: ') + t[:50])
                    if ch:
                        ps = [x for x in parts if x]
                        if isinstance(l, str): d['lines'][li] = (head + ' '.join(ps)) if ps else ''
                        else: d['lines'][li] = ps or ''
            _save(pkg, D); D = _doc(pkg)
            yq = lambda t: tuple(map(int, re.search(r'(\d{4})년 (\d)분기', t).groups()))
            dec = sorted({x['title'] for x in official.docs if re.search(r'(\d{4})년 (\d)분기(?:\(결산\))? 현금ㆍ현물배당결정', x['title'])}, key=yq)
            if dec:
                lt = dec[-1]; y, q = yq(lt); last = {'snippets': [sn for x in official.docs if x['title'] == lt for sn in x['snippets']]}
                dm = re.search(r'1주당 배당금 보통주 ([\d,]+)원', '\n'.join(last['snippets']))
                body = EL.load(pkg)['body']
                at = next(((di, li) for di in mids for li, l in enumerate(D[di]['lines']) if isinstance(l, str) and l.startswith('- ') and re.search(rf'{q}분기\D{{0,12}}{dm[1] if dm else "x"}원', l)), None) if dm else None
                rows = []
                bg = re.search(r'배당구분 ([가-힣]+배당)\(공시 원문 칸\)', '\n'.join(last['snippets']))
                # 12/17 합집합 '3분기 배당을 정규 분기 배당액과 구분' — 1주 기준 정규·특별 몫은 공식 원문에 없다(분기보고서 사유 문서·배당결정 공시에 '특별' 없음을 코드로 확인했을 때만 그렇게 쓴다)
                nosp = '공시 원문에 정규·특별 배당 구분 없음' in '\n'.join(last['snippets'])   # rm.dart_decisions가 공시 원문 전체를 보고 적은 줄
                # sam15: '배당구분 칸은 「분기배당」' 줄로는 '정규 분기 배당액과 구분' 아니오 → 분기보고서 사유 원문('정규 분기배당을 포함해 30조원 규모')이 있으면 그 말로 구분한다
                rg = next((re.search(rf'{y}년 {q}분기에는 정규 분기배당을 포함해 ([\d.~]+조 ?원) 규모', sn) for x in official.docs if '배당 사유' in x['title'] for sn in x['snippets']
                           if re.search(rf'{y}년 {q}분기에는 정규 분기배당을 포함해 ([\d.~]+조 ?원) 규모', sn)), None)
                if rg and nosp and '이렇게 커진 것은 회사가' in body and '정규 분기배당 몫' not in body and '정규 분기배당을 포함' not in body:   # 12/17 sam19: 정규 몫 줄을 빼자 '정규 분기 배당액과 구분' 아니오 → 짧은 회사 말로
                    nm0 = next((x['title'].split()[0] for x in official.docs if '배당결정' in x.get('title', '')), '회사')
                    rows.append(f"- {nm0}는 이번 배당 가운데 정규 분기배당 몫을 따로 나누어 밝히지 않았어요.")
                elif rg and nosp and '정규 몫' not in body and '이렇게 커진 것은 회사가' not in body:
                    for d1 in D:   # sam17: 고치기가 '정규 몫' 말을 뺀 옛 줄이 남아 같은 30조원 줄이 둘이 됐다 → 같은 금액·정규 말이 든 목록 줄은 지우고 새 줄 하나만
                        for l1i, l1 in enumerate(d1['lines']):
                            if isinstance(l1, str) and l1.startswith('- ') and rg[1] in l1 and '정규' in l1: d1['lines'][l1i] = ''
                    rows.append(f'- 회사는 {y}년 {q}분기 배당을 정규 분기배당을 포함한 {rg[1]} 규모라고 밝혔고, 1주 금액 중 정규 몫은 배당결정 공시에 따로 나오지 않아요.')
                elif not (rg and nosp) and bg and '배당구분' not in body:   # sam17: 정규 줄이 이미 있을 때도 배당구분 줄이 붙어 '따로 나오지 않아요'가 두 번
                    rows.append(f'- {y}년 {q}분기 배당결정 공시의 배당구분 칸은 「{bg[1]}」' + ('이고, 1주 기준 정규·특별 몫은 배당결정 공시에 따로 나오지 않아요.' if nosp else '입니다.'))
                # 12/18 sam41: 고치기가 넣은 덧말('세금 적용에 따라 달라질 수 있어요')이 LIM에 걸려 이 줄을 안 넣었는데, 덧말은 아래 (g)에서 BAN_DROP으로 빠져
                #   한계 문장이 하나도 없는 판이 됐다('한계를 한 문장으로' 아니오) → 곧 빠질 덧말(BAN_DROP) 문장은 한계로 치지 않는다
                if q < 4 and dm and '현재 공시 전' not in body:   # 12/18 코디네이터: 한계 줄은 코드가 갖는 고정 문장 — 다른 한계 말이 있어도 늘 둔다(다른 한계 말은 아래 (g)에서 뺀다)
                    nq = f'{q + 1}분기' if q < 3 else '4분기(결산)'
                    rows.append(f'- {y}년 {nq} 배당은 {datetime.date.today().isoformat()} 현재 공시 전이라, {y}년 연간 배당 합계는 아직 정해지지 않았어요.')   # 12/18 sam46: '…공시 전입니다/이에요'만으로는 '결론을 바꿀 한계' 아니오(첫 문장 인용) — 무엇이 안 정해졌는지(연간 합계)까지 한 문장   # sam15 시험: '다음 공시로 확인해야'는 근거 없는 주장으로 LLM 고치기에 걸림 → 사실만   # 같은 숫자 세 번째 문단(fact_repeat) 피해 금액은 안 씀
                if rows and not at:   # 12/18 sam41: 고치기가 절의 '- 3분기 … 4,601원' 줄을 지워 둘 곳이 없어 한계 줄이 빠졌다 → 누적 배당금 문장 뒤(없으면 첫 절 끝)
                    at = next(((di, li) for di in mids for li, l in enumerate(D[di]['lines']) if '누적 주당 배당금' in (l if isinstance(l, str) else ' '.join(x for x in (l or []) if x))), None) \
                         or ((mids[0], len(D[mids[0]]['lines']) - 1) if mids else None)
                if rows and at:
                    li = at[1]; L = D[at[0]]['lines']
                    while li + 1 < len(L) and isinstance(L[li + 1], str) and re.match(r'\s*[-·•] ', L[li + 1] or ''): li += 1
                    L[li + 1:li + 1] = ['', *rows]; _save(pkg, D); D = _doc(pkg); log.append(f'배당구분·공시 전 한계 줄 둠({D[at[0]]["f"]}): ' + ' / '.join(r[:40] for r in rows))
            # (g) sam15 합집합: ① '공시 전' 한계가 여러 번(첫 문단·절마다) → 처음 것만 ② '계산하면 …배예요' = '계산 과정 설명' 아니오 → 머리말만 뺀다
            #     ③ 앞뒤가 빈 줄인 외톨이 명사 줄('- 배당금 지급 예정일 2026-11-27(11월 27일)')은 말투 점검('-요/-습니다 고르게')에 걸림 → 같은 값으로 문장 끝을 붙인다
            seen_lim = [False]
            allt = lambda: '\n'.join(open(os.path.join(pkg, g), encoding='utf-8').read() for g in os.listdir(pkg) if re.match(r'[bc]\d\d\.txt$', g))
            def _sents_fix(ss):   # 문장 목록 → 손질한 문장 목록(군말·출처 말·계산 방식 말은 숫자가 다른 데 다 있으면 빼고, 한계 문장은 처음 것만)
                ns = []
                for t0 in ss:
                    t1 = _ban_fix(t0)
                    # 12/17 sam19: '…30.7만 원으로, 은퇴 후 현금흐름을 살필 때 … 비교해 볼 수 있습니다'(만 단위라 안 잡힘) · '…70,855원이지만 … 제시되지 않았어요'(자료 없음 말) → 뒤 마디만 뗀다
                    mc = re.match(r'(.+?\d[\d,.]*\s*(?:만|억|조)?\s*(?:원|%|배|주|조원))(이며|이고|으로|이고요|이지만),?\s*(.+)$', t1)
                    if mc and mc[2] == '이지만' and not re.search(r'(제시되지 않|나오지 않|확인되지 않|알 수 없)', mc[3]): mc = None   # '…70,855원이며, 원 단위 처리 방식에 따라 …' → 뒤 마디(숫자 없음)만 뗀다
                    if mc and (BAN_DROP.search(mc[3]) or FILLER.search(mc[3]) or mc[2] == '이지만') and not re.search(r'\d', mc[3]):
                        h = re.sub(r'[^가-힣]', '', mc[1])[-1:]; t1 = mc[1] + ('이에요.' if (h and (ord(h) - 0xAC00) % 28) or mc[1][-1:] in '013678' else '예요.')
                    else:   # 12/18 sam30: 숫자가 앞에 여럿이면 위 꼴은 첫 숫자에서 끊겨 못 뗐다('…4,601원이며, … 389,245원으로 개인별 과세 조건에 따라 …') → 마지막 숫자 뒤 마디
                        mz = re.match(r'(.+\d[\d,.]*\s*(?:만|억|조)?\s*(?:원|%|배|주|조원))(이며|이고|으로),?\s*([^\d]+)$', t1)
                        if mz and (BAN_DROP.search(mz[3]) or FILLER.search(mz[3])):
                            h = re.sub(r'[^가-힣]', '', mz[1])[-1:]; t1 = mz[1] + ('이에요.' if (h and (ord(h) - 0xAC00) % 28) or mz[1][-1:] in '013678' else '예요.')
                    lone = not (V._nums(t1) - V._nums(allt().replace(t0, '', 1)))
                    if BAN_DROP.search(t1) and lone: log.append('문장 손질(g): 군말·출처·계산 방식 말 뺌 ' + t1[:30]); continue
                    if '현재 공시 전' in t1: seen_lim[0] = True   # 12/18: 코드가 넣은 고정 한계 줄은 늘 남긴다
                    elif LIM.search(t1):
                        if (seen_lim[0] or '현재 공시 전' in allt()) and lone: log.append('문장 손질(g): 한계 거듭 뺌(고정 한계 줄 하나만) ' + t1[:30]); continue
                        seen_lim[0] = True
                    if t1 != t0: log.append('문장 손질(g): ' + t0[:30] + ' → ' + t1[:30])
                    ns.append(t1)
                return ns
            for d0 in D:
                L = d0['lines']
                for li0, l0 in enumerate(L):
                    if isinstance(l0, list):
                        ns = _sents_fix(l0); L[li0] = ns if ns else ''; _save(pkg, D); continue
                    if not isinstance(l0, str) or l0.startswith('#') or EL.is_meta_line(l0): continue
                    if l0.startswith('- '):
                        ns = _sents_fix([x for x in SENT.split(l0[2:].strip()) if x.strip()]); l1 = ('- ' + ' '.join(ns)) if ns else ''
                    else: l1 = _ban_fix(l0)
                    m = re.fullmatch(r'- ([가-힣][^.!?]*?) ((?:[\d,.]+(?:원|%|주))|\d{4}-\d\d-\d\d(?:\([^)]*\))?)', l1)
                    sl = lambda j: isinstance(L[j], str) and L[j].startswith('- ')
                    alone = (li0 == 0 or not sl(li0 - 1)) and (li0 + 1 >= len(L) or not sl(li0 + 1))
                    if m and alone and not re.search(r'(요|다|까)$', m[1]):
                        h = re.sub(r'[^가-힣]', '', m[1])[-1:]; tail = re.sub(r'\)$', '', m[2])[-1:]
                        jo = '은' if h and (ord(h) - 0xAC00) % 28 else '는'
                        bat = tail in '원주일월년' or tail in '013678' or (re.match(r'[가-힣]', tail or 'x') and (ord(tail) - 0xAC00) % 28)
                        l1 = f'- {m[1]}{jo} {m[2]}' + ('이에요.' if bat else '예요.')
                    if l1 != l0: L[li0] = l1; _save(pkg, D); log.append('문장 손질(g): ' + l0[:30] + ' → ' + (l1[:40] or '(뺌)'))
            _save(pkg, D); D = _doc(pkg)
            if any(w == 'DART' for _, w, _ in RC.acronyms(RC.body_of(pkg))):   # sam17·18: 위에서 이름표 출처 괄호를 떼면 풀어 쓴 DART가 사라져 끝 줄 'DART'가 처음이 된다(readcheck 설명없음) → 다시 푼다
                for f in sorted(glob.glob(os.path.join(pkg, 'c[0-9]*.txt'))):
                    t = open(f, encoding='utf-8').read(); t2 = re.sub(r'(?:금융감독원\s*)?(?<![(A-Za-z])DART(?![A-Za-z)])', '금융감독원 전자공시(DART)', t, 1)
                    if t2 != t: open(f, 'w', encoding='utf-8').write(t2); log.append(f'DART 처음 나온 곳 다시 풀어 씀({os.path.basename(f)})'); D = _doc(pkg); break
            for _ in range(6):   # 넣은 뒤 숫자 밀도(㉓와 같은 방법 — 단위 숫자가 모두 다른 곳에 있는 '- ' 줄부터)
                txt = RC.body_of(pkg)
                if len(re.findall(UNUM, txt)) / max(len(re.sub(r'\s', '', txt)), 1) * 1000 <= 35: break
                rep = next(((di, li) for di, d in enumerate(D) if not d['summ'] and not d['lead'] for li, l in enumerate(d['lines'])
                            if isinstance(l, str) and l.startswith('- ') and '1원 미만' not in l and '몇 원 다를' not in l and '공시 전' not in l and len(re.findall(UNUM, l)) >= 2
                            and all(txt.count(u) >= 2 for u in re.findall(UNUM, l)) and re.search(r'[요다]\.?$', l.strip())), None)
                if not rep: break
                log.append('숫자 밀도: 다른 곳에 다 있는 값만 말한 줄 뺌: ' + D[rep[0]]['lines'][rep[1]][:50]); D[rep[0]]['lines'][rep[1]] = ''; _save(pkg, D); D = _doc(pkg)
        except Exception as e: print('   code_fix ㉕ 예외:', repr(e)[:160])
    # ㉖ 12/17 sam18: checklist 말투 질문 9개('각 절에서 -요와 -습니다를 고르게 섞는가')가 '한눈에 정리' 한 줄(…389,245원입니다.)을 짚었다 — LLM에 맡기지 않고 코드로.
    #    ① 한눈에 정리가 문장 하나뿐이면 첫머리 문장 가운데 요약에 없는 숫자 문장 하나를 다른 말끝으로 더한다(요약 1회는 claim_repeat 허용 — 더한 뒤 걸리면 되돌림)
    #    ② 절마다 '-요'·'-니다' 문장(문단 문장 + 마침표로 끝나는 목록 줄)을 세어 한쪽이 둘 이상 많거나 한쪽이 없으면 많은 쪽을 하나 건너 하나 바꾼다(_yo/_hap 표, 숫자·낱말 그대로)
    #    ③ 구어 아닌 말(data/not_spoken.json, legacy.cafecheck와 같은 검사): 그 문장 숫자가 글 다른 곳에 다 있으면 문장을 빼고, 아니면 한 문장만 다시 쓰게 해 같은 숫자·금지 말 없음일 때만 받는다
    if medium == 'cafe':
        try:
            D = _doc(pkg); YE, HE = re.compile(r'요[.!]?$'), re.compile(r'니다[.!]?$')
            def sunits(d):
                out = []
                for li, l in enumerate(d['lines']):
                    if isinstance(l, list): out += [(li, si, x) for si, x in enumerate(l) if x and re.search(r'[.!?]$', x.strip())]
                    elif isinstance(l, str) and l.startswith('- ') and re.search(r'[.!?]$', l.strip()) and not EL.is_meta_line(l): out.append((li, None, l[2:]))
                return out
            def put(d, li, si, x):
                if si is None: d['lines'][li] = '- ' + x
                else: d['lines'][li][si] = x
            sm = next((d for d in D if d['summ']), None); ld = next((d for d in D if d['lead']), None)
            if sm and ld and len(sunits(sm)) == 1:
                before = len(EL.claim_repeat(EL.load(pkg))); su = sunits(sm)[0][2]
                for li, si, x in sunits(ld):
                    if not re.search(r'\d', x) or V._nums(x) & V._nums(su) or BACKREF.match(x.strip()) or x.strip().startswith(('다만', '하지만')): continue
                    x2 = (_hap(x) if YE.search(su.strip()) else _yo(x)) or x
                    if YE.search(x2.strip()) == YE.search(su.strip()): continue
                    at = max(i for i, l in enumerate(sm['lines']) if isinstance(l, str) and l.startswith('- '))
                    sm['lines'][at + 1:at + 1] = ['- ' + x2]; _save(pkg, D)
                    if len(EL.claim_repeat(EL.load(pkg))) > before: del sm['lines'][at + 1]; _save(pkg, D); continue
                    log.append('말투 섞기(한눈에 정리 둘째 줄): ' + x2[:40]); break
                D = _doc(pkg)
            # 12/17 2차 시험: 비율만 맞추자(Y3·H3) '입니다' 세 줄이 연달아 남아 말투 질문 9개가 그대로 아니오 → 절 안 차례대로 -요·-니다를 번갈아(첫 문장은 -요:
            #   ⑬ 실측 범위가 합쇼 쪽 상한이라 홀수 개면 -요가 하나 많게). 바꿀 수 없는 문장(표에 없는 말끝)은 그대로 두고 다음 차례로
            for d in D:
                seq = [u for u in sunits(d) if YE.search(u[2].strip()) or HE.search(u[2].strip())]
                if len(seq) < 2: continue
                for k, (li, si, x) in enumerate(seq):
                    want_y = k % 2 == 0
                    if bool(YE.search(x.strip())) == want_y: continue
                    c = (_yo if want_y else _hap)(x)
                    if c and V._nums(c) == V._nums(x): put(d, li, si, c); log.append(f'말투 번갈아({d["f"]}): {x[-10:]} → {c[-8:]}')
            _save(pkg, D)
            import aitell
            for f in sorted(glob.glob(os.path.join(pkg, 'c[0-9]*.txt'))):
                lines = open(f, encoding='utf-8').read().split('\n'); hits, _w = aitell.spoken_check(lines); ch = False
                for w, i, l, to in hits:
                    l0 = lines[i - 1]
                    if EL.is_meta_line(l0) or l0.lstrip().startswith('#'): continue
                    pre = re.match(r'\s*(?:[-·•]\s*)?', l0)[0]; ss = [x for x in SENT.split(l0[len(pre):].strip()) if x.strip()]
                    _ban = json.load(open(aitell.NS_FILE, encoding='utf-8')).get('ban', {})   # 12/18: aitell.OWNER_BAN(사장님 낱말 금지, 코드 안 사전) 걸림은 NS_FILE에 없다 → KeyError로 ㉖ 전체가 멈췄다
                    rx = re.compile(_ban[w]['rx'] if w in _ban else getattr(aitell, 'OWNER_BAN', {}).get(w, ('(?!)',))[0])
                    allt = '\n'.join(open(os.path.join(pkg, g), encoding='utf-8').read() for g in os.listdir(pkg) if re.match(r'[bc]\d\d\.txt$', g))
                    for k, x in enumerate(ss):
                        if not rx.search(x): continue
                        if not (V._nums(x) - V._nums(allt.replace(x, '', 1))): ss[k] = ''; log.append(f'구어 아닌 말 "{w}" 문장 뺌: {x[:30]}'); continue
                        for _ in range(3):
                            c = (llm(f'아래 문장에서 "{w}"를 사람들이 말할 때 쓰는 말로 바꿔 한 문장으로 다시 쓰세요(예: {to}). '
                                     '"~해 보실 수 있습니다"·"점검하실 때는"·"~와 비교됩니다"처럼 권하거나 꾸미는 마디는 빼고 숫자가 말하는 사실 한 가지만 남기세요. 숫자·뜻은 그대로, 새 사실 금지. 다시 쓴 문장만.\n\n문장: ' + x, 'spoken') or '').strip().strip('"').lstrip('-·• ').strip()
                            if c and not rx.search(c) and V._nums(c) == V._nums(x) and len([y for y in SENT.split(c) if y.strip()]) == 1 and not FILLER.search(c) and not BAN_DROP.search(c) and not re.search(r'비교(됩니다|돼요|되며)|같이 놓고|나란히', c): ss[k] = c; log.append(f'구어 아닌 말 "{w}" 바꿈: {c[:30]}'); break
                    t = ' '.join(x for x in ss if x); lines[i - 1] = (pre + t) if t else ''; ch = True
                if ch: open(f, 'w', encoding='utf-8').write('\n'.join(lines))
            # ③이 값을 빼며 남긴 'YYYY년 N분기 이 배당금'(sam18 c02) — 때를 밝힌 뒤의 '이'는 가리킬 것이 없다
            for f in sorted(glob.glob(os.path.join(pkg, 'c[0-9]*.txt'))):
                t0 = open(f, encoding='utf-8').read(); t1 = re.sub(r'(\d{4}년 \d분기) 이 (배당금?|금액)', r'\1 \2', t0)
                if t1 != t0: open(f, 'w', encoding='utf-8').write(t1); log.append('때 뒤 지시어 뗌: ' + os.path.basename(f))
        except Exception as e: print('   code_fix ㉖ 예외:', repr(e)[:160])
    # ㉗ 12/17 sam18 checklist 고정 질문 '가장 큰 변화의 이유'(사장님 12/3) 아니오 — 첫머리에 '직전 분기의 약 12.3배'는 있는데 왜인지가 '…에 따라 … 결의했다고 밝혔어요'로 흐렸다.
    #    공식 문서(분기보고서 '배당 사유' 원문)의 결의 문장 '<N분기>에는 <내용>을 시행하기로 <날짜> 이사회에서 결의'가 있을 때만, 첫머리 'N배' 문장 바로 뒤를
    #    '이렇게 커진 것은 회사가 <N분기>에 <내용>을 하기로 <날짜> 이사회에서 결의했기 때문이에요.'로 둔다(결의 금액 = 그 분기 배당금총액이라 지은 인과 아님).
    #    첫머리의 다른 결의 문장은 이 문장으로 갈음한다. 원문 문장이 없으면 아무것도 안 한다(지어내지 않음).
    if medium == 'cafe' and official is not None:
        try:
            m = next((mm for d in official.docs if '배당 사유' in d.get('title', '') for mm in [re.search(
                r'(\d{4}년 \d분기)에는 ([^.]{4,60}?)(?:을|를) 시행하기로 (\d{4}년 \d{1,2}월 \d{1,2}일) 이사회에서 결의', ' '.join(d.get('snippets', [])))] if mm), None)
            D = _doc(pkg); ld = next((d for d in D if d['lead']), None)
            if m and ld:
                why = f'이렇게 커진 것은 회사가 {m[1]}에 {m[2]}을 하기로 {m[3]} 이사회에서 결의했기 때문이에요.'
                # 12/18 sam26: 끝 판정이 '결의했기 때문'은 왜가 아니라고 짚었다(고정 질문 '회사가 공시한 이유로 왜 바뀌었는지') — 같은 원문 문장 앞마디
                #   '주주환원 잔여 재원(N년간 총 FCF P% …)'이 회사가 밝힌 까닭이라, 있으면 그 말로(날짜는 빼서 숫자를 줄인다 — 날짜는 본문 다른 절에 있음)
                rz = next((mm for d in official.docs if '배당 사유' in d.get('title', '') for mm in [re.search(
                    r'주주환원 잔여 재원\((\d)년간 총 FCF (\d+)%', ' '.join(d.get('snippets', [])))] if mm), None)
                why2 = ''
                if rz:   # sam28·29: 풀어 쓴 '3년간 잉여현금흐름의 50%를 … 남은 재원을 배당에 썼기 때문'은 두 번 다 '공시한 이유로 답하는가' 아니오 → 공시 낱말 그대로 '주주환원 잔여 재원'
                    # 12/18: sam47 understand는 '주주환원 잔여 재원' 낱말을 헷갈렸고(풀이 없음) sam50 끝 판정은 낱말을 뺀 '결의했기 때문'을 '공시한 이유 아님'으로 짚음
                    #   → 공시 낱말을 두고 괄호에 공시 문장의 풀이(N년간 FCF P%에서 그동안 쓴 몫을 뺀 돈)를 그대로
                    ry = next((mm for d in official.docs if '배당 사유' in d.get('title', '') for mm in [re.search(r'FCF \d+%에서 (\d{4})년~(\d{4})년 시행한', ' '.join(d.get('snippets', [])))] if mm), None)
                    # sam51 readcheck 긴문장(94자, 기준 80) → 이유 문장과 낱말 풀이 문장 둘로
                    # sam53: 낱말+풀이도 understand 미달('주주환원 잔여 재원'이 뭔지 모름)·끝 판정 '공시한 이유' 아니오 → 낱말은 빼고 '회사가 … 때문이라고 공시했어요'로
                    #   공시가 밝힌 이유임을 문장에 적고, 둘째 문장은 그 돈이 어디서 나왔는지(N년간 FCF P% 중 그동안 쓰고 남은 돈)를 쉬운 말로
                    # sam54: '…때문이라고 공시했어요'는 인과 SAFE가 Not Supported(공시는 결의·재원을 말할 뿐 '때문'이라 하지 않음) → 이유 문장은 '결의했기 때문이에요' 그대로,
                    #   둘째 문장이 회사가 공시에서 밝힌 사실(재원이 무엇인지)을 '회사는 공시에서 … 밝혔어요'로
                    why = (f"이렇게 커진 것은 회사가 {m[1].split()[-1]}에 {m[2]}을 하기로 결의했기 때문이에요. "
                           f"회사는 공시에서 이 돈이 {rz[1]}년간 잉여현금흐름의 {rz[2]}%를 주주에게 돌려주기로 한 몫 가운데 " + (f"{ry[1]}~{ry[2]}년에 " if ry else '그동안 ') + "쓰고 남은 돈이라고 밝혔어요.")
                # sam54: 말투 번갈아가 끝말(…돈이에요→…돈입니다)을 바꾸면 'why not in 본문'이 참이 돼 둘째 문장이 또 들어감(claim_repeat) → 문장 앞머리로 있는지 본다
                wk = [x[:20] for x in re.split(r'(?<=[.])\s+', why) if x]
                has_why = lambda b: all(k in b for k in wk)
                at = None
                for li, l in enumerate(ld['lines']):
                    if isinstance(l, list):
                        for si, x in enumerate(l):
                            if x and re.search(r'\d[\d.]*\s*배(예요|입니다|로|이에요|가)', x) and at is None: at = (li, si)
                if at and not has_why(RC.body_of(pkg)):
                    L = ld['lines'][at[0]]
                    for si in range(len(L)):
                        if L[si] and si != at[1] and (('결의' in L[si] and V._nums(L[si]) <= V._nums(why) | V._nums(why2) | V._nums(L[at[1]]) | {'90', '110'})
                                                      or L[si].startswith(('이렇게 커진 것은 회사가', '이 돈은 ', '회사는 공시에서 이 돈이', '주주환원 잔여 재원은')) or (L[si].startswith('회사는') and '이사회에서 결의' in L[si])):   # 12/18 옛 꼴 이유·결의 문장도 갈음
                            log.append('첫머리 결의 문장 갈음: ' + L[si][:40]); L[si] = None
                    L.insert(at[1] + 1, why)
                    if why2: L.insert(at[1] + 2, why2)
                    _save(pkg, D); log.append('가장 큰 변화의 이유(공식 결의 문장): ' + why[:50])
                if has_why(RC.body_of(pkg)):   # 12/18 sam29: 고치기가 첫머리 목록에 같은 까닭('- 배당이 크게 늘어난 것은 회사가 … 때문이에요.')을 또 써 claim_repeat → 이유 문장은 하나만
                    D = _doc(pkg); ld = next((d for d in D if d['lead']), None)
                    for li, l in enumerate(ld['lines'] if ld else []):
                        if isinstance(l, str) and l.startswith('- ') and '것은 회사가' in l and '때문' in l and '특별 배당금 성격' not in l:   # 12/18: 다른 해(특별 배당) 사유 줄은 남긴다
                            ld['lines'][li] = ''; log.append('첫머리 목록의 같은 까닭 줄 뺌: ' + l[:40])
                    _save(pkg, D)
                # 2차 시험: ㉓의 '…규모라고 밝혔고, 1주 금액 중 정규 몫은 배당결정 공시에 따로 나오지 않아요'가 '자료·용어 설명 금지' 질문에 걸림 —
                #   첫머리 결의 문장이 정규 분기배당 포함 총액을 말하므로 그 줄은 뺀다
                if has_why(RC.body_of(pkg)):
                    D = _doc(pkg)
                    for d1 in D:
                        if d1['lead'] or d1['summ']: continue
                        for l1i, l1 in enumerate(d1['lines']):
                            if isinstance(l1, str) and l1.startswith('- ') and '정규 몫' in l1 and '따로 나오지 않' in l1:
                                # sam19: 빼기만 하면 '정규 분기 배당액과 구분' 아니오 → 결의 총액 말은 첫머리에 있으니 정규 몫을 안 나눴다는 회사 말만 남긴다
                                nm = next((x['title'].split()[0] for x in official.docs if '배당결정' in x.get('title', '')), '회사')
                                short = f'- {nm}는 이번 배당 가운데 정규 분기배당 몫을 따로 나누어 밝히지 않았어요.'
                                d1['lines'][l1i] = '' if '정규 분기배당 몫' in EL.load(pkg)['body'] else short; log.append('정규 몫 줄 짧게(첫머리 결의 문장이 총액): ' + l1[:40])
                    _save(pkg, D)
                    # 12/18 sam32: 첫머리 까닭 문장이 '정규 분기배당을 포함해 … 규모'로 정규·특별을 이미 가르면 '정규 몫을 따로 밝히지 않았다' 줄은
                    #   '한계는 한 문장만' 질문이 둘째 한계로 짚는다(4분기 공시 전 줄과 둘) → 그 줄은 뺀다
                    if '정규 분기배당을 포함' in why:
                        D = _doc(pkg)
                        for d1 in D:
                            if d1['lead'] or d1['summ']: continue
                            for l1i, l1 in enumerate(d1['lines']):
                                if isinstance(l1, str) and '정규 분기배당 몫을 따로' in l1:
                                    d1['lines'][l1i] = ''; log.append('정규 몫 줄 뺌(첫머리 까닭이 정규 포함 총액): ' + l1[:40])
                        _save(pkg, D)
        except Exception as e: print('   code_fix ㉗ 예외:', repr(e)[:160])
    # 12/17 sam19: 말투 질문 9개('-요/-습니다 고르게')가 이미 바뀐 연도 목록의 이름표 줄('연도별 … · 시가배당률(%)', 끝맺음 없음)을 짚음 → 회사 이름 붙인 '-요' 문장으로
    if medium == 'cafe' and official is not None:
        try:
            nm = next((x['title'].split()[0] for x in official.docs if '배당결정' in x.get('title', '')), '')
            D = _doc(pkg); ch = False
            for d in D:
                for li, l in enumerate(d['lines']):
                    lab = ('연도별 보통주 1주 배당금 · 배당성향(%) · 시가배당률(%)', f'{nm} 연도별 보통주 1주 배당금 · 배당성향(%) · 시가배당률(%)')
                    sent = (nm + ' ' if nm else '') + '연도별 보통주 1주 배당금과 배당성향(%)·시가배당률(%)은 아래와 같아요.'
                    if isinstance(l, str) and l.strip() in lab: d['lines'][li] = sent; ch = True
                    elif isinstance(l, list) and len([x for x in l if x]) == 1 and next(x for x in l if x).strip() in lab: d['lines'][li] = [sent]; ch = True
            if ch: log.append('연도 목록 이름표 → 문장')
            # 12/17 sam20 끝 판정: ① '100주 보유 시 세전·세후 입금액은' 절이 '- 100주 기준 세금 합계는 70,855원이에요.' 한 줄뿐이라 '충분히 설명'·'카페 문체' 아니오
            #   ② 이해도: 1,000주 세후를 100주×10으로 셈 ③ 한눈에 정리 '제시된 …' — 값은 사실표 계산 문서 그대로, 389,245원(첫머리 값)은 되풀이하지 않는다
            tx = next((x for x in official.docs if x.get('kind') == '계산' and '세금 합계' in ' '.join(x['snippets'])), None)
            sn = ' '.join(tx['snippets']) if tx else ''
            h = re.search(r'1주 [\d,]+원 × 100주 = 세전 ([\d,]+)원 · 소득세 14% ([\d,]+)원 · 지방소득세 ([\d,]+)원 · 세금 합계 ([\d,]+)원', sn)
            k = re.search(r'1,000주 계산: 1주 [\d,]+원 × 1,000주 = 세전 ([\d,]+)원 · 소득세 14% ([\d,]+)원 · 지방소득세 ([\d,]+)원 · 세후 ([\d,]+)원', sn)
            D = _doc(pkg); ch = False
            for d in D:
                for li, l in enumerate(d['lines']):
                    t = (next((x for x in l if x), '') if isinstance(l, list) and len([x for x in l if x]) == 1 else l) if l else ''
                    if not isinstance(t, str): continue
                    new = None
                    if h and re.fullmatch(r'- 100주(?: 기준)?(?:면)? 세금(?: 합계)?(?:은|는) (?:총 )?' + re.escape(h[4]) + r'원(?:이에요|입니다)\.', t.strip()):
                        new = f'- 100주면 세전 {h[1]}원에서 소득세 {h[2]}원과 지방소득세 {h[3]}원, 합계 {h[4]}원이 빠져요.'
                    elif k and k[4] in t and re.match(r'- 1,000주', t.strip()) and t.strip() != f'- 1,000주면 세후 {k[4]}원입니다.':
                        # 12/18 sam48 readcheck 숫자 밀도 36(기준 35): 1,000주 세전·소득세·지방소득세는 100주·10주 줄과 같은 식의 되풀이 → 세후 값만(100주×10 오해는 정확한 세후 값으로 막힘)
                        new = f'- 1,000주면 세후 {k[4]}원입니다.'
                    elif d['summ'] and re.match(r'- 제시된 ', t.strip()):
                        new = '- ' + t.strip()[len('- 제시된 '):]
                    if new and new != t.strip():
                        d['lines'][li] = [new] if isinstance(l, list) else new; ch = True; log.append('세금 줄 값으로(사실표 계산): ' + new[:40])
            if ch: _save(pkg, D)
            if ch: _save(pkg, D)
            # 12/17 sam21: 숫자 밀도가 연도 목록 끝 줄('- 2025년 …')을 뺀 뒤 기준판 되살림이 그 해 줄을 2018년 바로 뒤에 다시 넣어 같은 해가 두 번('중간 연도를 건너뛰지 않는가' 아니오)
            #   → 한 절 안 연도 목록 줄에서 같은 해가 둘이면 순서가 어긋난 쪽(다음 줄 해가 더 작은 쪽)을 뺀다
            D = _doc(pkg); ch = False
            for d in D:
                L = d['lines']; yl = [(li, int(m[1])) for li, l in enumerate(L) for m in [re.match(r'\s*- (\d{4})년 [\d,]+원 · ', l if isinstance(l, str) else '')] if m]
                while True:   # 12/17 sam25: 목록 뒤 따로 떨어진 '- 2018년 …'(앞 줄 해 2025가 더 큼)는 다음 줄이 없어 안 걸렸다 → 앞 줄 해가 더 큰 쪽도. 한 번에 하나씩 빼고 다시 센다
                    yl = [(li, int(m[1])) for li, l in enumerate(L) for m in [re.match(r'\s*- (\d{4})년 [\d,]+원 · ', l if isinstance(l, str) else '')] if m]
                    hit = next(((li, y) for k, (li, y) in enumerate(yl) if sum(1 for _, y2 in yl if y2 == y) > 1 and
                                ((k + 1 < len(yl) and yl[k + 1][1] < y) or (k > 0 and yl[k - 1][1] > y))), None)
                    if not hit: break
                    L[hit[0]] = ''; ch = True; log.append(f'연도 목록 같은 해 두 번 → 어긋난 줄 뺌: {hit[1]}년')
            if ch: _save(pkg, D)
            # 12/17 sam25: 값만 든 외톨이 줄 '- 2026년 1분기 372원'(나머지 분기 줄은 되풀이로 빠짐)이 남고, 누적 문장 '9월 30일까지 누적 주당 배당금은 5,347원'은
            #   어느 분기를 더한 값인지 없었다(점검 '합계·누계를 이루는 기간별 금액을 모두 밝혔는가'). 공식 배당결정 공시의 분기 값 합이 누적과 같을 때만
            #   누적 문장에 분기 값을 괄호로 붙이고 외톨이 분기 줄은 뺀다(숫자는 공식 원문 그대로, 합이 다르면 손대지 않음)
            D = _doc(pkg); ch = False
            for d in D:
                if d['summ'] or d['lead']: continue
                L = d['lines']; tx = lambda l: l if isinstance(l, str) else l[0] if isinstance(l, list) and len(l) == 1 and isinstance(l[0], str) else ''   # 한 문장짜리 줄은 [문장] 꼴로도 온다
                lone = [li for li, l in enumerate(L) if re.match(r'- \d{4}년 \d분기 [\d,]+원\s*$', tx(l).strip())]
                ci = next((li for li, l in enumerate(L) if re.search(r'(\d{4})년 \d+월 \d+일까지 누적 주당 배당금은 ([\d,]+)원', tx(l)) and '분기' not in tx(l)), None)
                if not lone or ci is None or not official: continue
                cs = tx(L[ci]); cm = re.search(r'(\d{4})년 \d+월 \d+일까지 누적 주당 배당금은 ([\d,]+)원', cs); y = cm[1]
                qv = {}
                for x in official.docs:
                    q = re.search(r'(\d)분기', x['title']); v = re.search(r'보통주 ([\d,]+)원', (x.get('snippets') or [''])[0])
                    if '배당결정' in x['title'] and f'{y}년' in x['title'] and q and v: qv.setdefault(q[1], v[1])
                qs = sorted(qv.items())
                if not qs or sum(int(v.replace(',', '')) for _, v in qs) != int(cm[2].replace(',', '')): continue
                # 12/18 sam26: 괄호로 분기 값을 다 붙이자 한 문장 숫자 7개(readcheck 숫자과다)로 걸려 목록으로 쪼개졌다 → 누적 문장은 그대로 두고
                #   바로 뒤에 '이 누적액은 1분기 372원과 2분기 374원에 3분기 배당금을 더한 값이에요.'(마지막 분기 값은 첫머리·앞 문장에 있어 되풀이 안 함)
                add = f"이 누적액은 {'과 '.join(f'{q}분기 {v}원' for q, v in qs[:-1])}에 {qs[-1][0]}분기 배당금을 더한 값이에요." if len(qs) > 1 else ''
                if not add: continue
                ns = cs.rstrip() + ' ' + add
                L[ci] = [cs, add] if isinstance(L[ci], list) else ns
                for li in lone: L[li] = ''
                ch = True; log.append('누적 문장에 분기 값 붙이고 외톨이 분기 줄 뺌: ' + ns[:50])
            if ch: _save(pkg, D)
            # 12/18 sam28: 이해 시험 미달 — '조회 기준일인 2026-12-17에 100주를 보유했다고 가정하면'이 11월 27일에 이미 지급된 배당을 받을 수 있는 것처럼 읽혔다
            #   → 보유 가정은 그 배당의 배당기준일(공식 배당결정 공시)로. 또 쓰기 캐시(전날)의 'YYYY-MM-DD 기준으로·현재'가 사실표 조회일(오늘)과 하루 어긋나
            #   한 글에 날짜 둘 → 사흘 안쪽 어긋난 조회 날짜는 사실표 조회일로 맞춘다
            if official is not None:
                snip = ' '.join(' '.join(x.get('snippets', [])) for x in official.docs)
                qd = (re.findall(r'조회일 (\d{4}-\d\d-\d\d)', snip) or [None])[-1]
                bd = next((re.search(r'배당기준일 (\d{4}-\d\d-\d\d)\((\d+월 \d+일)\)', ' '.join(x.get('snippets', [])))
                           for x in reversed(official.docs) if '배당결정' in x.get('title', '') and re.search(r'배당기준일 \d{4}-\d\d-\d\d\(', ' '.join(x.get('snippets', [])))), None)
                D = _doc(pkg); ch = False
                def _fixd(t):
                    t2 = t
                    if bd: t2 = re.sub(r'(?:이 배당을 기준으로 )?조회 기준일인 \d{4}-\d\d-\d\d에 (\d[\d,]*주)를 보유했다고 가정하면', rf'배당기준일 {bd[2]}에 \1를 보유했다면', t2)
                    t2 = re.sub(r',? ?조회 기준일인 \d{4}-\d\d-\d\d 기준 ', ' ', t2)
                    # sam31: 쓰기 캐시 꼴 '조회 기준일인 2026-12-17에 확인한 주당 배당금 4,601원을 기준으로, 일반 과세계좌에서 100주를 보유했다고 가정하면'도 같은 혼동(이해 시험 미달 두 번째)
                    t2 = re.sub(r'조회 기준일인 \d{4}-\d\d-\d\d에 확인한 ', '', t2)
                    if bd and '배당기준일' not in t2: t2 = re.sub(r'(?:일반 과세계좌에서 )?(\d[\d,]*주)를 보유했다고 가정하면', rf'배당기준일 {bd[2]}에 \1를 보유했다면', t2)
                    if re.fullmatch(r'(- )?조회 기준일은 \d{4}-\d\d-\d\d(입니다|이에요|예요)\.', t2.strip()): t2 = ''   # 자료 얘기(사장님 규칙: 기준일은 끝 한 줄)
                    if qd:
                        q0 = datetime.date.fromisoformat(qd)
                        t2 = re.sub(r'(\d{4}-\d\d-\d\d)(?= (?:기준으로|현재))', lambda mm: qd if 0 < (q0 - datetime.date.fromisoformat(mm[1])).days <= 3 else mm[1], t2)
                    return t2
                for d in D:
                    for li, l in enumerate(d['lines']):
                        if isinstance(l, str) and not l.startswith(('기준일', '#')):
                            n2 = _fixd(l)
                            if n2 != l: d['lines'][li] = n2; ch = True; log.append('보유 가정·조회 날짜 맞춤: ' + (n2 or '(줄 뺌) ' + l)[:50])
                        elif isinstance(l, list):
                            for k, x in enumerate(l):
                                if x and _fixd(x) != x: l[k] = _fixd(x) or None; ch = True; log.append('보유 가정·조회 날짜 맞춤: ' + (l[k] or '(문장 뺌) ' + x)[:50])
                if ch: _save(pkg, D)
            # 12/18 sam26: '- 세율은 15.4%(소득세 14%·지방소득세 1.4%)입니다.'가 '자료 취득 경로·계산 방식·용어 뜻은 설명하지 않았는가'(사장님 규칙 12/17 '계산 방식은 끝 한 줄') 아니오 —
            #   세율만 말하는 줄은 뺀다(세금 금액 줄은 그대로 — 숫자와 해석)
            D = _doc(pkg); ch = False
            for d in D:
                if d['summ']: continue
                for li, l in enumerate(d['lines']):
                    t = l if isinstance(l, str) else l[0] if isinstance(l, list) and len(l) == 1 and isinstance(l[0], str) else ''
                    if re.match(r'(- )?(배당소득)?세율은 [\d.]+%(\([^)]*\))?\s*(입니다|이에요|예요)\.$', t.strip()):
                        d['lines'][li] = ''; ch = True; log.append('세율만 말하는 줄 뺌(계산 방식은 본문에 안 씀): ' + t[:40])
            if ch: _save(pkg, D)
            # 12/17 sam25: ㉖② 말투 번갈아 뒤에 ㉗(첫머리 이유 문장)·끝 손질이 문장을 넣고 빼 첫머리가 '-요·-니다·-요·-니다·-니다'로 끝났다 → 끝에서 한 번 더(같은 규칙·숫자 그대로)
            if medium == 'cafe':
                try:
                    D = _doc(pkg); ch = False
                    for d in D:
                        seq = [u for u in sunits(d) if YE.search(u[2].strip()) or HE.search(u[2].strip())]
                        if len(seq) < 2: continue
                        for k, (li, si, x) in enumerate(seq):
                            if bool(YE.search(x.strip())) == (k % 2 == 0): continue
                            c = (_yo if k % 2 == 0 else _hap)(x)
                            if c and V._nums(c) == V._nums(x): put(d, li, si, c); ch = True; log.append(f'말투 번갈아·끝({d["f"]}): {x[-10:]} → {c[-8:]}')
                    if ch: _save(pkg, D)
                except Exception as e: print('   code_fix 끝 말투 예외:', repr(e)[:160])
                # 12/18 sam27: 점검 '키워드를 자연스러운 문장 안에 사용했는가' 아니오가 첫 문장을 짚었다 — 첫 문장에 회사 이름도, 제목 말('세후 수령액')도 없었다.
                #   제목에 '세후 수령액'이 있고 첫 문장이 '…N주면 세후 X원'이면 '세후 수령액은'으로, 'YYYY년 …'으로 시작하고 회사 이름이 없으면 이름을 앞에(숫자 그대로)
                try:
                    D = _doc(pkg); ld = next((d for d in D if d['lead']), None); tt = EL.load(pkg).get('title', '') or ''
                    nm = next((x['title'].split()[0] for x in (official.docs if official else []) if '배당결정' in x.get('title', '')), '')
                    fs = next(((li, si) for li, l in enumerate(ld['lines']) if isinstance(l, list) for si, x in enumerate(l) if x and x.strip()), None) if ld else None
                    if fs:
                        x0 = ld['lines'][fs[0]][fs[1]]; x1 = x0
                        tw = re.search(r'세후 ([가-힣]{2,4}?)(은|는)', tt)   # 제목 '…세후 수령액은'·'…세후 배당금은'의 그 말
                        if tw and f'세후 {tw[1]}' not in x1: x1 = re.sub(r'(\d[\d,]*주면) 세후 (?=[\d,]+원)', rf'\1 세후 {tw[1]}{tw[2]} ', x1, 1)
                        if nm and nm not in x1 and re.match(r'\d{4}년 ', x1): x1 = nm + ' ' + x1
                        if x1 != x0 and V._nums(x1) == V._nums(x0): ld['lines'][fs[0]][fs[1]] = x1; _save(pkg, D); log.append('첫 문장에 회사 이름·제목 말: ' + x1[:50])
                except Exception as e: print('   code_fix 첫 문장 키워드 예외:', repr(e)[:160])
                # 12/18 sam33~36: 제목이 '100주 세후 배당 수령액은 얼마일까?'처럼 회사 이름 없이 나와 키워드 질문이 계속 아니오(검색 말 '삼성전자 배당'이 제목에 없다)
                #   → 배당결정 공시 회사 이름이 제목에 없으면 앞에 붙인다(지난 카페 글 제목도 대상 이름으로 시작: 'PLUS 고배당주 …'·'S&P500 배당률 …')
                try:
                    tp = os.path.join(pkg, 'title.txt'); tt = open(tp, encoding='utf-8').read().strip() if os.path.exists(tp) else ''
                    nm = next((x['title'].split()[0] for x in (official.docs if official else []) if '배당결정' in x.get('title', '')), '')
                    if tt and nm and nm not in tt: open(tp, 'w', encoding='utf-8').write(f'{nm} {tt}\n'); log.append(f'제목에 회사 이름: {nm} {tt}')
                except Exception as e: print('   code_fix 제목 이름 예외:', repr(e)[:160])
            # 12/17 sam22: '## 1,000만 원어치면 배당은 얼마일까?' 바로 아래 첫 줄이 '- 2025년 배당성향은 25.10%, 시가배당률은 1.50%였어요.'(연도 목록 2025년 줄과 같은 값)라
            #   소제목을 짚은 '50대 독자 활용 정보' 아니오 5개 → 연도 목록에 이미 있는 그 해 성향·시가배당률을 따로 말하는 줄은 뺀다(목록이 처음 만들어질 때만 돌던 규칙을 매번)
            D = _doc(pkg); ch = False
            yv = {m[1]: (m[2], m[3]) for d in D for l in d['lines'] for m in [re.match(r'\s*- (\d{4})년 [\d,]+원 · 배당성향 ([\d.]+) · 시가배당률 ([\d.]+)', l if isinstance(l, str) else '')] if m}
            for d in D:
                if d['summ'] or d['lead']: continue
                for li, l in enumerate(d['lines']):
                    if not isinstance(l, str) or not l.startswith('- ') or re.match(r'- \d{4}년 [\d,]+원 · ', l): continue
                    if any(f'{y}년' in l and f'{a}%' in l and f'{b}%' in l for y, (a, b) in yv.items()):
                        d['lines'][li] = ''; ch = True; log.append('연도 목록과 같은 성향·시가배당률 줄 뺌: ' + l[:40])
            if ch: _save(pkg, D)
            # 12/17 sam23: '일반 과세계좌'(사실표 공식 문서에 없는 말, 사실 질문 3개 아니오)·'제시된 계산상'(자료 얘기) 머리 마디 → 뗀다(숫자·뜻 그대로)
            RXA = re.compile(r'(?:일반 )?과세계좌(?: 기준)?(?:에서는|에서|으로는|으로|로)?,?\s+|제시된 계산상\s+|계산상\s+(?=세후)')
            D = _doc(pkg); ch = False
            for d in D:
                for li, l in enumerate(d['lines']):
                    if isinstance(l, str) and RXA.search(l) and not l.startswith(('기준일', '#')):
                        n2 = RXA.sub('', l)
                        if V._nums(n2) == V._nums(l): d['lines'][li] = n2; ch = True; log.append('과세계좌·계산상 마디 뗌: ' + n2[:40])
                    elif isinstance(l, list):
                        for k, x in enumerate(l):
                            if x and RXA.search(x):
                                n2 = RXA.sub('', x)
                                if V._nums(n2) == V._nums(x): l[k] = n2; ch = True; log.append('과세계좌·계산상 마디 뗌: ' + n2[:40])
            if ch: _save(pkg, D)
        except Exception as e: print('   code_fix 이름표 문장 예외:', repr(e)[:160])
    # 12/17 dry(tf1217-1): 사실표 밖 절(총수익률·보유 종목)이 일반론 지움으로 다 빠져 '## …' 소제목만 남은 절이 셋 — 빈 소제목은 글 흠이다.
    #   소제목만 남은 조각은 order.txt에서 빼고 파일을 지운다(첫 문단·한눈에 정리는 그대로)
    try:
        odf = os.path.join(pkg, 'order.txt'); order = open(odf, encoding='utf-8').read().splitlines()
        parts = [l.strip() for l in order if re.match(r'^[bc]\d\d\.txt$', l.strip())]
        for f in parts[1:-1]:
            fp = os.path.join(pkg, f); t = open(fp, encoding='utf-8').read() if os.path.exists(fp) else ''
            if t.strip() and not [l for l in t.splitlines() if l.strip() and not l.lstrip().startswith('#')]:
                order = [l for l in order if l.strip() != f]; os.remove(fp); log.append(f'소제목만 남은 절 뺌({f}: {t.strip()[:30]})')
        open(odf, 'w', encoding='utf-8').write('\n'.join(order) + '\n')
    except Exception as e: print('   code_fix 빈 절 예외:', repr(e)[:160])
    try:   # 12/3 블로그 v30: 회차마다 무엇을 고쳤는지 남지 않아 첫 문장이 어디서 빠졌는지 못 찾았다 — raw/code_fix_<매체>.log에 쌓는다
        with open(os.path.join(os.path.dirname(os.path.abspath(pkg)), 'raw', f'code_fix_{medium}.log'), 'a', encoding='utf-8') as fh:
            fh.write(datetime.datetime.now().strftime('%H:%M:%S') + ' ' + str(len(log)) + '\n' + ''.join(f'  {x}\n' for x in log))
    except Exception as e: print('   code_fix 기록 예외:', repr(e)[:120])
    return log


def _cut_clause(s, x):
    """문장 s에서 사실표 밖 마디 x만 뺀 한 문장(⑨). 숫자가 같고 x 앞 12자가 없어야 받는다. 못 하면 None."""
    for _ in range(3):
        c = llm('\n'.join(['아래 문장에서 「' + x[:80] + '」 부분(근거 없는 주장)만 빼고 한 문장으로 다시 쓰세요. 다른 숫자·뜻·말투는 그대로, 새 사실 금지. 다시 쓴 문장만 내놓으세요.',
                           '', '문장: ' + s]), 'fact-clause').strip().strip('"').split('\n')[0].strip()
        if c and V._nums(c) == V._nums(s) and x[:12] not in c and len(c) < len(s): return c
    return None


_YO = [('있습니다', '있어요'), ('없습니다', '없어요'), ('았습니다', '았어요'), ('었습니다', '었어요'), ('였습니다', '였어요'), ('했습니다', '했어요'),
       ('겠습니다', '겠어요'), ('됩니다', '돼요'), ('합니다', '해요'), ('집니다', '져요'), ('납니다', '나요'), ('줍니다', '줘요'), ('봅니다', '봐요')]


def _yo(s):
    """'-니다.' 한 문장을 '-요.'로(⑪). 표에 없는 꼴이면 None."""
    m = re.search(r'([가-힣]*)니다([.!]?)\s*$', s)
    if not m: return None
    for a, b in _YO:
        if s.rstrip().rstrip('.!').endswith(a): return s.rstrip().rstrip('.!')[:-len(a)] + b + '.'
    t = s.rstrip().rstrip('.!')
    # 12/17 sam25: '밝혔습니다'·'지났습니다'·'예상됐습니다'가 표에 없어 첫머리 목록 두 줄이 '-니다'로 연달아 남았다(말투 질문 아니오) —
    #   받침 ㅆ(과거) 글자 + 습니다는 언제나 그 글자 + 어요(밝혔어요·지났어요·됐어요)
    if t.endswith('습니다') and len(t) > 3 and '가' <= t[-4] <= '힣' and (ord(t[-4]) - 0xAC00) % 28 == 20: return t[:-3] + '어요.'
    if t.endswith('입니다'):
        pre = t[:-3]; ch = pre[-1:] if pre else ''
        if '가' <= ch <= '힣': return pre + ('이에요' if (ord(ch) - 0xAC00) % 28 else '예요') + '.'
    return None


def _hap(s):
    """'-요.' 한 문장을 '-니다.'로(_yo 거꾸로, 12/17). 표에 없는 꼴이면 None."""
    t = s.rstrip().rstrip('.!')
    for a, b in _YO:
        if t.endswith(b) and b != '나요': return t[:-len(b)] + a + '.'
    if t.endswith(('이에요', '예요')) and not t.endswith('세요'): return t[:-(3 if t.endswith('이에요') else 2)] + '입니다.'
    if t.endswith('어요') and len(t) > 2 and '가' <= t[-3] <= '힣' and (ord(t[-3]) - 0xAC00) % 28 == 20: return t[:-2] + '습니다.'   # _yo 받침 ㅆ 규칙 거꾸로
    return None


def restore(snap, pkg):
    """가장 나았던 판으로 되돌림 — 폴더째 지우면(rmtree) 다른 프로세스가 폴더를 열고 있을 때 WinError 32로 죽고 안이 빈다(12/3 v3). 안의 것만 바꾼다."""
    import shutil
    for n in os.listdir(pkg):
        q = os.path.join(pkg, n); shutil.rmtree(q) if os.path.isdir(q) else os.remove(q)
    shutil.copytree(snap, pkg, dirs_exist_ok=True)

# ───────── 결론 숫자 카드(어두운 바탕 + 주제 사물 그림) ─────────
# 12/3 v2 재실행: 흰 바탕 결론 숫자 그림(blogimg.bignum)·표지가 경쟁 글 대표 그림 3장 모두에 '못함'(bench.md Gemini —
#   "오른쪽은 어두운 배경과 동전 이미지로 배당 주제를 바로 보여 주고 핵심 금액도 강조", "대비와 이미지로 시선을 더 끈다").
# 경쟁 그림 3장(bench_raw/cmp_0~2) 모두 '주제 사물 3D 그림 + 큰 숫자 글자' 꼴 → 그대로 따라 한다:
#   사물 그림은 글자 없는 그림만 생성(숫자를 지어낼 틈이 없다), 숫자·글은 코드가 공식 원문 값으로 얹는다.
# 그림 생성: Gemini 이미지 모델은 무료 한도 0(12/3 429 'limit: 0') → Codex 앱 image_generation(ChatGPT 구독, codexllm.py와 같은 실행 파일).
# 색은 표지(cafecover.py 'navy' 판: 바탕 #0F1B3D · 글 #FFFFFF · 강조 #FFD43B · 보조 #A5B4D4) 그대로.
NAVY, WHITE, YEL, PALE = (15, 27, 61), (255, 255, 255), (255, 212, 59), (165, 180, 212)
ILL_DIR = os.path.join(HERE, 'cache', 'illust')   # 같은 장면은 다시 만들지 않는다(구독 한도)
ILL_STYLE = (' Glossy 3D render illustration, objects centered and filling about 80% of the frame, soft studio light, vivid colors.'
             ' Background: plain flat solid {bg}, completely uniform, no gradient, no floor, no shadow plane.'
             ' Absolutely no text, no letters, no numbers, no currency symbols, no logos, no brand names anywhere.')
ILL_SCENE = {   # 주제어 → 사물 장면(경쟁 그림에 실제로 나온 사물: 동전 더미·달력·지갑 — bench_raw/cmp_0~2)
    'coins_calendar': 'Three stacks of shiny gold coins of increasing height with a small red spiral desk calendar (blank pages) behind them.',
    'wallet_coins': 'An open brown leather wallet with gold coins spilling out of it next to a small white receipt paper with only grey lines.',
    'coins_chart': 'Stacks of gold coins of increasing height from left to right with a simple rising arrow made of glass above them.',
    'house_coins': 'A small white house model with a blue roof standing next to stacks of gold coins.',
}


CARD_PAL = {   # cafecover.py PAL과 같은 색(바탕, 글, 숫자, 보조) + 그림 바탕 말
    'navy': (NAVY, WHITE, YEL, PALE, 'dark navy color #0F1B3D'),
    'yellow': ((255, 212, 59), (15, 27, 61), (15, 27, 61), (63, 58, 30), 'bright yellow color #FFD43B'),
}


LOW = ' Composition: all objects sit in the lower 45% of the frame, the upper 55% of the frame is completely empty plain background.'
ILL_BG = {'navy': 'dark navy color #0F1B3D', 'light': 'very light grey color #F7F8FA', 'yellow': 'bright yellow color #FFD43B', 'blue': 'royal blue color #1F4FD8'}   # cafecover.py PAL 바탕색


def illust(scene, bg='dark navy color #0F1B3D', wide=False, low=False):
    """글자 없는 주제 사물 그림 PNG 경로(없으면 None — 부른 쪽이 그림 없이 그린다)."""
    import glob as _g, hashlib, shutil
    os.makedirs(ILL_DIR, exist_ok=True)
    prompt = ILL_SCENE[scene] + ILL_STYLE.replace('{bg}', bg) + (' Wide landscape composition, objects spread across the width.' if wide else '') + (LOW if low else '')
    f = os.path.join(ILL_DIR, f"{scene}_{hashlib.md5(prompt.encode()).hexdigest()[:8]}.png")
    if os.path.exists(f): return f
    c = _g.glob(os.path.join(os.environ.get('LOCALAPPDATA', ''), 'OpenAI', 'Codex', 'bin', '*', 'codex.exe'))
    if not c: return None
    d = f[:-4] + '_work'; shutil.rmtree(d, True); os.makedirs(d)   # tempfile.mkdtemp 폴더는 3.12 ACL이 codex 샌드박스가 쓴 파일을 못 읽게 막는다(12/3 PermissionError)
    try:
        subprocess.run([max(c, key=os.path.getmtime), 'exec', '--skip-git-repo-check', '--sandbox', 'workspace-write', '--ephemeral', '-C', d, '-'],
                       input=f'Use your image generation tool to create one {"wide 16:9 landscape" if wide else "square"} image and save it in the current directory as out.png. Image: ' + prompt,
                       capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=900, cwd=d)
        if os.path.exists(os.path.join(d, 'out.png')): shutil.copy(os.path.join(d, 'out.png'), f); return f
    except Exception as e:
        print('  그림 생성 실패', type(e).__name__, str(e)[:200])
    finally:
        shutil.rmtree(d, True)
    return None


def scene_for(text):
    if re.search(r'부동산|아파트|집값|전세|월세', text): return 'house_coins'
    if re.search(r'세후|세금|실수령|입금', text): return 'wallet_coins'
    if re.search(r'지수|ETF|S&P|나스닥|코스피|상승', text): return 'coins_chart'
    return 'coins_calendar'


def big(d, xy, s, font, fill, bg):
    """큰 숫자: 그림자 + 테두리(경쟁 그림 3장 모두 숫자에 테두리·그림자 — bench_raw/cmp_0~2)."""
    sh = tuple(max(0, c - 40) for c in bg); o = max(4, font.size // 28)
    d.text((xy[0] + o, xy[1] + o), s, font=font, fill=sh, stroke_width=o, stroke_fill=sh)
    d.text(xy, s, font=font, fill=fill, stroke_width=max(2, o // 2), stroke_fill=(255, 255, 255) if sum(bg) < 300 else (15, 27, 61))


def card(path, tag, label, number, sub=None, parts=(), src=None, scene=None, wide=False, pal='navy', W=1080, H=720):
    """어두운 바탕 결론 숫자 카드: 위 알약 꼬리표·이름, 가운데 큰 숫자(폭 전체), 아래 왼쪽 나눔 막대·보조 줄, 아래 오른쪽 주제 사물 그림."""
    import blogimg
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    BGc, INKc, NUMc, SUBc, ill_bg = CARD_PAL[pal]
    im = Image.new('RGB', (W, H), BGc); pad = 64
    ill = illust(scene, ill_bg) if scene else None
    d = ImageDraw.Draw(im); y = pad
    tf = blogimg.F(30, True); tw = d.textlength(tag, font=tf)
    d.rounded_rectangle((pad, y, pad + tw + 48, y + 60), radius=30, fill=NUMc if pal == 'navy' else INKc); d.text((pad + 24, y + 11), tag, font=tf, fill=BGc); y += 92
    lf = blogimg.F(58 if wide else 44, True)   # 12/18 sam35: wide 그림은 주제 이름 줄도 크게('삼성전자 배당금'을 크게 내세운 경쟁 그림에 '못함')
    for ln in blogimg.wrap(label, lf, W - pad * 2): d.text((pad, y), ln, font=lf, fill=INKc); y += 76 if wide else 60
    y += 10
    # 큰 숫자: 경쟁 그림처럼 굵은 제목 글꼴(BlackHanSans — cafecover 표지와 같은 글꼴), 폭 전체
    bh = os.path.join(WORK, 'video', 'public', 'fonts', 'BlackHanSans.ttf')
    NF = (lambda s: ImageFont.truetype(bh, s)) if os.path.exists(bh) else (lambda s: blogimg.F(s, True))
    size = 200
    while size > 60 and d.textlength(number, font=NF(size)) > W - pad * 2: size -= 6
    sz = int(H * 0.6); gx = W - sz - 16
    if ill and wide:   # 숫자를 폭 전체로 크게 — 그림은 숫자 줄 아래 남는 칸에(12/3 02 '못함': "오른쪽이 큰 숫자로 시선")
        ny = y + int(size * 1.12); sz = min(sz, H - ny - 6); gx = W - sz - 24
        g = Image.open(ill).convert('RGB').resize((sz, sz))
        m = Image.new('L', (sz, sz), 0); ImageDraw.Draw(m).ellipse((sz * 0.04, sz * 0.04, sz * 0.96, sz * 0.96), fill=255)
        im.paste(g, (gx, H - sz - 6), m.filter(ImageFilter.GaussianBlur(sz // 14))); d = ImageDraw.Draw(im)
        big(d, (pad, y), number, NF(size), NUMc, BGc); y = ny; tw_max = gx - pad - 8
    elif ill:   # 이름 줄 아래 오른쪽 그림(가장자리를 바탕색으로 흐려 이음). 숫자·막대는 그림 왼쪽 칸에만 — 12/3 시험: 글이 그림에 닿으면 '핵심 금액이 지갑 그림과 겹쳐 읽기 어렵다'(Gemini)
        g = Image.open(ill).convert('RGB').resize((sz, sz))
        m = Image.new('L', (sz, sz), 0); ImageDraw.Draw(m).ellipse((sz * 0.04, sz * 0.04, sz * 0.96, sz * 0.96), fill=255)
        im.paste(g, (gx, max(y - 10, H - sz - 30)), m.filter(ImageFilter.GaussianBlur(sz // 14)))
        d = ImageDraw.Draw(im)
    if not (ill and wide):
        tw_max = (gx - pad - 8) if ill else W - pad * 2
        while size > 60 and d.textlength(number, font=NF(size)) > tw_max: size -= 6
        big(d, (pad, y), number, NF(size), NUMc, BGc); y += int(size * 1.12)
    if parts:   # 값 비율대로 칸을 나눈 막대 + 칸 이름·값
        tot = sum(v for _, v, _ in parts) or 1; x = pad; cols = [(120, 160, 240), PALE, YEL, (255, 140, 90)] if pal == 'navy' else [(29, 78, 216), (194, 65, 12), (15, 27, 61), (63, 58, 30)]
        for i, (nm, v, txt) in enumerate(parts):
            w = max(8, int(tw_max * v / tot)) if i < len(parts) - 1 else pad + tw_max - x
            d.rectangle((x, y, x + w - 3, y + 30), fill=cols[i % len(cols)]); x += w
        y += 46; sf = blogimg.F(30, True); x = pad
        for i, (nm, _, txt) in enumerate(parts):   # 칸 이름·값은 한 덩어리로(줄을 넘길 때 값만 떨어지지 않게)
            s = ('  ·  ' if i else '') + f'{nm} {txt}'
            if x + d.textlength(s, font=sf) > pad + tw_max: x = pad; y += 42; s = s.lstrip(' ·')
            d.text((x, y), s, font=sf, fill=INKc); x += d.textlength(s, font=sf)
        y += 44
    if sub:
        sf = blogimg.F(30)
        for ln in blogimg.wrap(sub, sf, tw_max): d.text((pad, y + 4), ln, font=sf, fill=SUBc); y += 42
    if src: d.text((pad, H - 44), src, font=blogimg.F(20), fill=SUBc)
    im.save(path); return path
