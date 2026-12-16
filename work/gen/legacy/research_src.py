# 공식 숫자 원천 2개를 STORM 공식 원문(OfficialRM)에 더한다 — CUTOVER D2 (2026-12-03 이식)
# 옛 firemap-write SKILL 126행: "코픽스/주담대(apis.finlife('mortgage'))" · 부동산 시리즈 "국토부 실거래(rtmolit.py)".
# gen/cafe/storm.py official_for는 FRED·ECOS·DART·법령만 붙인다 → 대출 금리(금감원 금융상품통합비교공시)·국토부 아파트 실거래가 없다.
# 값은 원천 그대로 옮기고, 계산(중앙값·건수)은 '파이어맵 계산'으로 표시한다(storm.py 100주 세금 계산 줄과 같은 꼴).
# 쓰는 곳(cafe 담당 파일 gen/cafe/storm.py, 한 줄): official_for의 return o 바로 위
#     __import__('legacy.research_src', fromlist=['x']).add_sources(o, text, item.get('scope'))
import datetime, json, os, re, statistics, sys
GEN = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); WORK = os.path.dirname(GEN)
for p in (GEN, WORK):
    if p not in sys.path: sys.path.insert(0, p)
KST = datetime.timezone(datetime.timedelta(hours=9))
LOAN = [(r'주담대|주택담보|담보대출|대출\s?금리|코픽스', 'mortgage', '주택담보대출'), (r'전세\s?대출|전세자금', 'rent', '전세자금대출')]
# 서울 구 묶음 줄임말 → 구 이름(줄임말이 구 이름 첫 글자를 이은 것: 노원·도봉·강북 = 노도강, 금천·관악·구로 = 금관구, 마포·용산·성동 = 마용성).
GU_ALIAS = {'노도강': '노원구 도봉구 강북구', '금관구': '금천구 관악구 구로구', '마용성': '마포구 용산구 성동구', '강남3구': '강남구 서초구 송파구'}
FINLIFE_URL = 'https://finlife.fss.or.kr'          # 금융감독원 금융상품통합비교공시
MOLIT_URL = 'https://rt.molit.go.kr'               # 국토교통부 실거래가 공개시스템(공공데이터포털 RTMSDataSvcAptTradeDev)


def _med(xs): return statistics.median(xs) if xs else None


def loan_lines(kind, name):
    import apis
    rows = [r for r in apis.finlife_all(kind) if r.get('대출평균') not in (None, '')]
    if not rows: return []
    by = {}
    for r in rows: by.setdefault(r['은행'], []).append(float(r['대출평균']))
    avg = sorted((min(v), b) for b, v in by.items())
    month = next((r['공시월'] for r in rows if r.get('공시월')), '')
    return [f'{name} 전월 취급 평균금리(금감원 금융상품통합비교공시 {month} 공시, 은행별 상품 중 가장 낮은 평균):'] + \
           [f'{b} 연 {v:.2f}%' for v, b in avg[:10]] + \
           [f'은행 {len(avg)}곳 중앙값 연 {_med([v for v, _ in avg]):.2f}%(파이어맵 계산)']


def trade_lines(sgg, gu, ym):
    import rtmolit
    rows = rtmolit.fetch('trade', sgg, ym)
    amt = [rtmolit.num(r.get('dealAmount')) for r in rows if (r.get('cdealType') or '').strip() == '']   # 해제 거래 뺌
    if not amt: return []
    return [f'{gu} 아파트 매매 신고 {ym[:4]}년 {int(ym[4:])}월 계약분: {len(amt)}건(해제 거래 뺌), '
            f'거래금액 중앙값 {_med(amt):,.0f}만원 · 최저 {min(amt):,}만원 · 최고 {max(amt):,}만원(국토부 실거래 원자료로 파이어맵 계산)',
            '실거래 신고 기한은 계약 후 30일이라 최근 달은 건수가 더 늘 수 있음(부동산 거래신고법 제3조)']


def add_sources(o, text, scope=None):
    """o = gen/cafe/rm.OfficialRM. 주제 글자에 대출·서울 구 이름이 있으면 그 원천 문서를 더한다. 실패는 건너뛴다(글을 막지 않음)."""
    for pat, kind, name in LOAN:
        if re.search(pat, text):
            try:
                ls = loan_lines(kind, name)
                if ls: o.add(FINLIFE_URL, f'{name} 금리(금감원 금융상품통합비교공시)', ls, kind='원문')
            except Exception as e: print('  legacy 대출 금리 실패', type(e).__name__, str(e)[:80])
    if scope == '부동산' or re.search(r'아파트|실거래|매매가|집값', text):
        sgg = json.load(open(os.path.join(WORK, 'research', 'seoul_sgg.json'), encoding='utf-8'))
        now = datetime.datetime.now(KST)
        ym = f'{now.year - (now.month == 1)}{(now.month - 2) % 12 + 1:02d}'   # 지난달(아직 신고가 더 들어올 수 있음 — 둘째 줄에 적는다)
        al = ' '.join(v for k, v in GU_ALIAS.items() if k in text)   # 12/17 짝 글 '노도강 아파트값…': 구 이름이 없어 국토부 원천이 안 붙고 전국 지수만 붙었다
        for code, gu in sgg.items():
            if gu in text or gu in al or gu[:-1] in re.findall(r'[가-힣]{1,3}(?=구)', text):
                try:
                    ls = trade_lines(code, gu, ym)
                    if ls: o.add(MOLIT_URL, f'{gu} 아파트 매매 실거래({ym})', ls, kind='계산')
                except Exception as e: print('  legacy 실거래 실패', gu, type(e).__name__, str(e)[:80])
    return o


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    class _O:
        docs = []
        def add(self, url, title, lines, kind='원문'): self.docs.append((url, title, lines, kind))
    o = add_sources(_O(), ' '.join(sys.argv[1:]) or '마포구 아파트 실거래 주담대 금리')
    for d in o.docs: print(d[1], '\n  ' + '\n  '.join(d[2][:6]))
