# AI 티 자동 검사 — 글이 기계로 찍은 것처럼 읽히는 신호를 점수로 낸다(2026-10-01).
#   py -3.12 work/aitell.py <묶음 폴더|텍스트 파일>          → 점수와 걸린 곳
#   py -3.12 work/aitell.py text "<문장>"                    → 짧은 글(제목·설명·댓글)
#   py -3.12 work/aitell.py gate <묶음>                      → 기준 넘고 편집 통과 표시 없으면 종료코드 4
#   py -3.12 work/aitell.py pass <묶음> <편집자>             → 편집 통과 표시(editor_ok.txt)를 남긴다
#   py -3.12 work/aitell.py scan <묶음 폴더 여러 개>         → 기준 조정용 분포
#   py -3.12 work/aitell.py sameday 2026-10-05               → 그 날 카페 칸끼리 숫자 핵심값 겹침(≥3, 같은 예시)·제목 끝말 같은 칸 ≥3 검사. 걸리면 종료코드 5. gate는 숫자 겹침만 막고 끝말은 경고(10/5부터)
#   py -3.12 work/aitell.py frame <묶음>                     → 카페 틀 점검(기준 리뉴얼 10/19 D갈래: 소제목 0~6 경고·'한눈에 정리' 필수·쉼표 제목 하루 절반 이하·제목 30자 경고, 물음·'왜' 제목 규칙은 뺌). 어기면 종료코드 5
#   py -3.12 work/aitell.py cafe3 <묶음 …>                   → 카페 원고 세 가지(10/22): D-17 본문 1,500자 넘음(경고)·상대 날짜 날짜 없이·A53 근거 없는 남들 반응(막음, gate는 10/23 칸부터). 걸리면 종료코드 5
#   py -3.12 work/aitell.py aibrief <묶음>                   → AI 브리핑 인용 구조 3줄(10/5 ai-lab): 첫 문단 2~3문장 안 숫자 답·질문형 소제목 ≥2·표 1개. 어기면 종료코드 5. gate에는 안 넣음(모든 글 같은 틀 금지 — 칸 1편씩 고른 글만)
#   py -3.12 work/aitell.py commaday 2026-10-04               → 그 날 카페 쉼표 제목 수(D-22 10/19: 하루 칸의 절반 이하, 넘으면 frame이 쉼표 제목을 막는다)
#   py -3.12 work/aitell.py script <편 폴더|voice.json|자막 .json3|대본 텍스트>  → 롱폼 대본 실측 기준 2개(10/4 speechcompare 경쟁 자막 12편 vs 우리 4편): 숫자 1,000단어당 ≤92(경쟁 최대 91.4) · 숫자 2개 이상 문장 ≤20%. 넘으면 종료코드 6
#        + 말 습관 4개(10/13 벤치마크 루프): 정밀 숫자 낭독('39만 7천'·6자리↑)·순번 3종↑·말 목차('볼게요') 3연속·꼬리표 낭독({F}·이미지 1·S3) — 걸린 줄 번호 출력, 걸리면 종료코드 6
#        + 구어 아닌 말(10/19 사장님 '사람이 구어체로 쓰지 않는 단어'): work/data/not_spoken.json ban 말이 있으면 줄·바꿀 말을 보이고 종료코드 6, over 말은 경고만
#   py -3.12 work/aitell.py spoken <묶음|글 파일 …>          → 구어 아닌 말만(카페 원고 점검용, gate에는 없음). ban 말이 있으면 종료코드 5
#   py -3.12 work/aitell.py thumb "<썸네일 큰 글>" ["<둘째 줄>" …]  → 썸네일·쇼츠 표지 AI 티 A30·A31·A33·A52(10/15·10/21 editor, 근거 longform/thumb-gap-1015.md ③ — 남 29장 실측). 걸리면 종료코드 5. A32(그리다 만 0초 화면)는 그림이라 눈으로 본다
#   --skip-list (아무 자리)  → 번호·글머리 목록 줄과 법 문구·면책 줄을 끝맺음 반복(연속·'~요'·머리·꼬리)에서 뺀다.
#                              사전(AI 말·설명조) 검사는 그대로. 기본은 꺼짐 — 기존 통과 점수가 안 바뀐다(10/1 대역 X-KR-1 요청).
# 사장님 10/1 "사소한 것까지 모든 글을 다 검토해서 사람이 쓴 글로 바꿔야 하는데" — 순돌이 지시 [지시·긴급].
# 재는 것: ① 사전(work/aitell_dict.json — 한·영 AI 티 말, 과한 설명조, 맺음 틀) ② 같은 끝맺음 연속
#          ③ 같은 틀 반복(문장 머리 두 어절·문장 꼬리 두 어절이 세 번 넘게) ④ 문단 맺음 틀 반복.
# 발행기(naverpost.py·cafeapi.py·ytupload.py·f2_coupang.py)가 올리기 전에 gate를 부른다.
# 편집 통과 표시는 표시 뒤에 원고가 바뀌면 무효다 — 고친 뒤 편집자가 다시 봐야 한다.
import sys, os, re, json, glob, collections
HERE = os.path.dirname(os.path.abspath(__file__))
DICT = json.load(open(os.path.join(HERE, 'aitell_dict.json'), encoding='utf-8'))
KO_TELLS, KO_EXPLAIN, KO_CLOSING, EN_TELLS = DICT['ko'], DICT['ko_explain'], DICT['ko_closing'], DICT['en']
LIMIT = 12.0          # 1,000자당 점수. 10/1 scan: 최근 묶음 59개 중앙 0·상위 25% 5.2 → 12를 넘는 건 5개('~요' 70%대·7문장 넘게 연속)
LIMIT_SHORT = 6.0     # 300자 미만(제목·설명·댓글)은 원점수로 본다.
OK_FILE = 'editor_ok.txt'


def sentences(text):
    text = re.sub(r'^\s*[|#>*-]+\s*', '', text, flags=re.M)
    parts = re.split(r'(?<=[.?!])\s+|\n+', text)
    return [p.strip() for p in parts if len(re.sub(r'[^가-힣A-Za-z]', '', p)) >= 4]


def end_kind(s):
    """문장 끝 두 음절(예: 어요·예요·있다·였다). 평어체 글은 거의 다 '다'로 끝나서 한 글자로는 틀 반복을 못 본다."""
    tail = re.sub(r'[^가-힣]', '', s)[-2:]
    return tail if len(tail) == 2 and re.search(r'(요|다|죠|까)$', tail) else '기타'



LIST_LINE = re.compile(r'^\s*(\d{1,2}[.)]\s|\(\d{1,2}\)\s|[①-⑳]|[-*•·▪]\s|[가-하][.)]\s)')
LEGAL_LINE = re.compile(r'제\s?\d+\s?조|면책|투자\s?권유|책임지지|책임을 지지|법적 효력|참고용')
SKIP = False
SKIP_MARK = 'BLOCKSKIP'   # 한글 없음 → 끝맺음 '기타'로 잡혀 연속을 끊고, 어절이 하나라 머리·꼬리에도 안 들어간다


def skip_blocks(text):
    """번호 목록·법 문구 줄을 표시 줄로 바꾼다(끝맺음 반복 계산용). 바뀐 줄 수도 돌려준다."""
    out, k = [], 0
    for ln in text.splitlines():
        if ln.strip() and (LIST_LINE.search(ln) or LEGAL_LINE.search(ln)): out.append(SKIP_MARK); k += 1
        else: out.append(ln)
    return '\n'.join(out), k


A97_SHAPE = re.compile(r'(?<![가-힣])(왜|이유|사정)[^\n.!]{0,40}?(자료|원문|기록|칸|공시)[에엔은는이가도]?\s?(?:[가-힣]{1,4}\s)?(없|나오지\s?않|나와\s?있지\s?않|적혀\s?있지\s?않)')

# A118(12/1 editor, benchmark-loop [지시], 근거 cardshorts/shorts-gap-1201.md N3·style-guide A118): 끝 줄을 해석 부정·면책·유보로 닫기.
#   iq5Y '끝났다는 뜻은 아니었던 거죠'·2hQv '말씀드리려는 게 아니라'·h6s_before '말하기는 어렵습니다' — 사전 0.0점이었다. 끝 줄은 숫자로 닫는다. 마지막 문장만 본다.
A118_END = re.compile(r'뜻은\s?아니|말씀드리려는\s?(?:게|건|것은)\s?아니|말하기는\s?어렵')


def score(text, skip_list=False):
    """점수와 걸린 곳 목록. 점수는 1,000자당(짧은 글은 원점수). skip_list면 목록·법 문구 줄은 끝맺음 반복에서 뺀다."""
    if skip_list:
        rtext, k = skip_blocks(text)
        sents = sentences(rtext)
    else:
        sents, k = sentences(text), 0
    hits, pts = [], 0.0
    low = text.lower()
    for w in KO_TELLS:
        c = text.count(w)
        if c: pts += 3 * c; hits.append(f'AI 말 "{w}" ×{c}')
    for w in EN_TELLS:
        c = len(re.findall(r'(?<![a-z])' + re.escape(w) + r'(?![a-z])', low))
        if c: pts += 3 * c; hits.append(f'AI 말(영) "{w}" ×{c}')
    for w in KO_EXPLAIN:
        c = text.count(w)
        if c: pts += 2 * c; hits.append(f'설명조 "{w}" ×{c}')
    # A97·A108 꼴(11/25 editor, 근거 cardshorts/shorts-gap-1125.md): '왜·이유·사정'을 꺼내고 '자료·원문·칸에 없다'로 닫기.
    # 문구 사전('이유가 적혀 있지 않')만으로는 h2s_jamsil·h2s_banpo·h5s_half 세 줄이 0.0이었다. 사전 말과 겹치는 곳은 세지 않는다.
    a97 = [m.group(0) for m in A97_SHAPE.finditer(text) if '적혀 있지 않' not in m.group(0)]
    if a97: pts += 3 * len(a97); hits.append(f'A97 꼴(왜→자료에 없음) ×{len(a97)} — "{a97[0][-40:]}"')
    last = [x for x in sentences(text) if re.search(r'[가-힣]', x)]
    if last and A118_END.search(last[-1]): pts += 3; hits.append(f'A118 끝 줄 유보·면책 — "{last[-1][-40:]}" (끝 줄은 숫자로)')
    # 문단 맺음 틀: 문단 마지막 문장이 같은 맺음 말로 끝나는 게 두 번 넘으면
    paras = [p for p in re.split(r'\n\s*\n', text) if p.strip()]
    closes = collections.Counter()
    for p in paras:
        ss = sentences(p)
        if not ss: continue
        for w in KO_CLOSING:
            if w in ss[-1]: closes[w] += 1; break
    for w, c in closes.items():
        if c >= 2: pts += 3 * (c - 1); hits.append(f'문단 맺음 틀 "{w}" ×{c}')
    # 같은 끝맺음 연속
    run, best, prev, at = 1, 1, None, ''
    for s in sents:
        e = end_kind(s)
        run = run + 1 if e == prev and e != '기타' else 1
        if run > best: best, at = run, s
        prev = e
    if best >= 3: pts += 3 * (best - 2); hits.append(f'같은 끝 두 음절 {best}연속 — "…{at[-30:]}"')
    # 해요체 쏠림: '~요'만 다섯 문장 넘게 잇따르거나, 문장 열에 여섯 넘게 '~요'(카페 실측 9/27 '요' 16%, 우리 글 75%)
    # 평어체 '~다'는 블로그 기본 말투라 쏠림으로 치지 않는다(editor style-guide 블로그 기준).
    yo = [s for s in sents if re.search(r'요[.?!]?$', s)]
    # FAQ 'Q.' 질문 줄은 연속에서 건너뛴다(세지도 끊지도 않음) — 10/7 parking1007: Q줄 '~요?'가 답의 '~요'와 이어져 연속을 부풀림
    qs = [m.group(1).strip() for m in re.finditer(r'(?m)^\s*Q\s*[.:)]\s*(.+)$', text)]
    run, yrun = 0, 0
    for s in sents:
        if qs and s.strip().endswith('?') and any(s.strip() in q for q in qs): continue
        run = run + 1 if re.search(r'요[.?!]?$', s) else 0; yrun = max(yrun, run)
    if yrun >= 5: pts += 2 * (yrun - 4); hits.append(f"'~요' {yrun}문장 연속")
    if len(sents) >= 10 and len(yo) / len(sents) > 0.6:
        pts += 10 * (len(yo) / len(sents) - 0.6) * 10 / 2; hits.append(f"'~요' 비율 {round(len(yo) / len(sents) * 100)}% (카페 실측 16%)")
    # '~죠' 쏠림(10/11 editor cardded1011: 95문장 중 13번) — 사람 채널 받아쓰기 기준 8.2%, 12% 넘는 몫만 센다
    zo = [s for s in sents if re.search(r'죠[.?!]?$', s)]
    zlim = int(len(sents) * 0.12)
    if len(sents) >= 20 and len(zo) > zlim: pts += len(zo) - zlim; hits.append(f"'~죠' {len(zo)}문장/{len(sents)} (기준 8%)")
    # 같은 틀 반복: 문장 머리 두 어절 / 꼬리 두 어절
    heads = collections.Counter(' '.join(s.split()[:2]) for s in sents if len(s.split()) >= 4)
    tails = collections.Counter(' '.join(s.split()[-2:]) for s in sents if len(s.split()) >= 4)
    for label, cnt in (('머리', heads), ('꼬리', tails)):
        for w, c in cnt.items():
            if c >= 3 and re.search(r'[가-힣A-Za-z]', w):
                pts += 2 * (c - 2); hits.append(f'같은 문장 {label} "{w}" ×{c}')
    if k: hits.append(f'목록·법 문구 {k}줄은 끝맺음 반복에서 뺌(--skip-list)')
    n = len(re.sub(r'[\s\W_]', '', text))
    val = pts if n < 300 else pts / (n / 1000)
    return round(val, 1), hits, n


def pkg_text(pkg):
    """묶음의 본문(order.txt 순서의 텍스트 조각) + 제목."""
    parts = []
    tp = os.path.join(pkg, 'title.txt')
    if os.path.exists(tp): parts.append(open(tp, encoding='utf-8').read().strip())
    op = os.path.join(pkg, 'order.txt')
    files = []
    if os.path.exists(op):
        for ln in open(op, encoding='utf-8').read().splitlines():
            tok = (ln.strip().split() or [''])[0]
            if tok.endswith('.txt') and os.path.exists(os.path.join(pkg, tok)): files.append(os.path.join(pkg, tok))
    if not files:
        files = sorted(glob.glob(os.path.join(pkg, 'c[0-9]*.txt')) + glob.glob(os.path.join(pkg, 'b[0-9]*.txt')))
    for f in files: parts.append(open(f, encoding='utf-8').read())
    return '\n\n'.join(parts), files


def editor_ok(pkg, files=None):
    """편집 통과 표시가 있고, 표시 뒤에 원고가 안 바뀌었으면 (True, 누가)."""
    p = os.path.join(pkg, OK_FILE)
    if not os.path.exists(p): return False, ''
    files = files if files is not None else pkg_text(pkg)[1]
    t = os.path.getmtime(p)
    newer = [os.path.basename(f) for f in files if os.path.getmtime(f) > t + 1]
    if newer: return False, '편집 통과 뒤 바뀐 조각: ' + ', '.join(newer)
    return True, open(p, encoding='utf-8').read().strip()[:80]


FRAME_FROM = '2026-10-03'   # 카페 틀 v2는 '다음 카페 발행분부터'(10/02 지시) — slot 날짜가 이 날 이후면 gate가 막고, 그 전은 경고만 낸다.
FRAME_END = re.compile(r'FAQ|자주\s*묻|정리|요약|한눈에|체크')


def is_cafe_pkg(pkg):
    op = os.path.join(pkg, 'order.txt')
    return os.path.exists(op) and open(op, encoding='utf-8').read().lstrip().startswith('카페 발행 순서')


# 10/16 editor(근거 growth/cafe-gap-1016.md ③ A34·A36): 첫머리 두 가지는 기계로 본다. A35(백과사전 소개)·A37(직전 3일 같은 예시)은 눈으로.
#   A34 첫 400자에 괄호 낱말 풀이 2개 이상('ETF(주식처럼 사고파는 펀드) SPY(…)') — 풀이는 처음 한 곳만, 괄호 대신 다음 문장.
#   A36 첫 문장이 면책·영상 안내('사라거나 팔라는 글이 아니에요'·'쇼츠가 던진 질문이에요'·주소) — 면책은 끝 출처 옆, 주소는 끝.
# 10/17 슬롯부터 frame이 막고(write 지시 기한 '10/17 첫 회차부터'), 그 전 슬롯은 gate가 경고만 낸다.
OPEN_FROM = '2026-10-17'
GLOSS = re.compile(r'[A-Za-z가-힣0-9]\((?!\d)(?=[^)]*[가-힣])(?![^)]*(?:기준|시간|시각|발표|보도|출처|자료|공시|현지|뉴스|잠정|입주|년생|줄여서|만원|억원))[^)]{6,40}\)')
A36_FIRST = re.compile(r'(사|팔|권유|추천|투자)[^.?!\n]{0,15}(글|영상)[은이]?\s*아니|(쇼츠|영상)[가-힣\s]{0,10}질문이|https?://')


def opening_check(pkg):
    """카페 첫머리 A34·A36. 어긴 곳 목록."""
    _, files = pkg_text(pkg)
    body = '\n\n'.join(open(f, encoding='utf-8').read() for f in files)
    body = re.sub(r'^\s*(##|■).*$', '', body, flags=re.M).strip()
    bad = []
    g = GLOSS.findall(body[:400])
    if len(g) >= 2: bad.append(f'A34 첫 400자 괄호 풀이 {len(g)}개 — 처음 한 곳만, 나머지는 다음 문장으로(아는 말은 풀지 않음)')
    ss = sentences(body)
    if ss and A36_FIRST.search(ss[0]): bad.append(f'A36 첫 문장이 면책·영상 안내 "{ss[0][:30]}" — 독자 질문·고민으로 시작, 면책은 끝 출처 옆')
    return bad


D_FROM = '2026-10-20'   # 기준 리뉴얼 D갈래(10/19) 중 조이는 것('한눈에 정리' 필수)은 이 날 칸부터. 푸는 것(D-07·D-18·D-20·D-21·D-22)은 바로.
SUMMARY_END = re.compile(r'한눈에|정리|요약')
TITLE_WARN_LEN = 30     # D-23: 상위 카페 제목 3,908개 길이 중앙 20자(growth/cafe-copy-1019) — 30자 넘으면 경고만


def frame_check(pkg, strict=False):
    """카페 틀(기준 리뉴얼 10/19, registry D-18~D-23). 어긴 곳 목록.
    D-18 소제목 수는 막지 않는다(0~6 허용, 7개 넘으면 경고) — 800자 넘는 상위 글 52편 중 33편이 소제목 없이 문단으로만.
    D-19 끝 '한눈에 정리'(정리·요약) 필수, FAQ는 선택 — 사장님 10/19 "한 편만 봐도 … 전부 이해".
    D-20·D-21 물음 제목 B틀만·'왜/는데' 금지는 뺐다(상위 3,908개: 물음 1.04배, 이유·왜 1.09배).
    D-22 쉼표 제목은 하루 카페 칸의 절반 이하(상위 카페 쉼표 제목 10%, 조회 1.05배 — 템플릿 신호만 막음)."""
    text, files = pkg_text(pkg)
    bad = []
    sc, why = scope_check(pkg)
    if sc == '밖': bad.append(why)
    heads = [ln.strip() for ln in text.splitlines() if re.match(r'\s*(##\s|■)', ln)]
    sp1 = os.path.join(pkg, 'slot.txt')
    day1 = open(sp1, encoding='utf-8').read().strip()[:10] if os.path.exists(sp1) else '9999'
    if len(heads) > 6: print(f'[경고] 소제목 {len(heads)}개 — 0~6개 권장(D-18, 쓰면 인용구 블록 꼴)')
    if day1 >= D_FROM and not os.path.exists(os.path.join(pkg, 'notice.txt')):   # 공지 묶음(공지사항 게시판)은 정보글이 아니라 빼고, 옛 규칙도 안 본다
        tail = heads[-2:] if heads else [ln for ln in text.splitlines()[len(text.splitlines()) // 2:]]
        if not any(SUMMARY_END.search(h) for h in tail): bad.append("끝 '한눈에 정리'가 없다 — 마지막 두 소제목(소제목 없으면 글 뒤쪽)에 한눈에/정리/요약(D-19, FAQ는 선택)")
    elif day1 < D_FROM and not any(FRAME_END.search(h) for h in heads[-2:]): bad.append('끝 FAQ·정리 소제목이 없다 — 마지막 두 소제목 안에 FAQ/자주 묻는/정리/요약')
    # 10/03 12:2x write: 10/3 카페 칸 6개 중 5개가 사진 1~2장·표지 '평균:' 줄 없이 gates_ok를 받았다.
    # naverpost는 발행 순간에야 막아(사진 3장·cover_review 평균 7) 12:10 칸이 그 자리에서 걸렸다 — 도장 찍을 때 미리 잡는다.
    op = os.path.join(pkg, 'order.txt')
    if os.path.exists(op):
        n_img = sum(1 for ln in open(op, encoding='utf-8') if ln.strip().startswith('img/'))
        if n_img < 3: bad.append(f'사진 {n_img}/3장 — naverpost가 발행을 막는다')
    # D-07(뺌): 표지 심사 '평균: N' 7점 문턱은 근거 없는 자체 점수 — D-05(100px 읽힘)·D-06(최근 10장 옆 구별)·D-04(경쟁 표지 종류)로 대신(editgate.cover_check).
    tp = os.path.join(pkg, 'title.txt')
    if os.path.exists(tp):
        t = open(tp, encoding='utf-8').read().strip()
        core = re.sub(r"[\s\)\]\.!·~…\"']+$", '', t)
        # D-20·D-21(뺌, 10/19): 물음 B틀만·'왜/~는데' 금지 규칙은 우리 글 표본(10/02)에서 나왔고, 상위 카페 3,908개는 물음 1.04배·이유·왜 1.09배.
        #   낚시(본문에 답 없는 제목)만 공식 기준으로 본다(사람 눈).
        if len(core) > TITLE_WARN_LEN: print(f'[경고] 카페 제목 {len(core)}자 — 30자 넘음(D-23, 상위 제목 중앙 20자)')
        # D-22(10/19): 쉼표 제목은 하루 카페 칸의 절반 이하(12칸이면 6편). 옛 규칙 '쉼표 없는 제목 하루 2편 이상'(10/03 audit)을 바꿈.
        sp = os.path.join(pkg, 'slot.txt')
        day = open(sp, encoding='utf-8').read().strip()[:10] if os.path.exists(sp) else ''
        if day >= COMMA_FROM and ',' in t:
            n, tot = comma_day(day, pkg, t)
            cap = cafe_slots_per_day() // 2
            if tot - n > cap: bad.append(f'{day} 카페 쉼표 제목 {tot - n}편 > 하루 칸 절반 {cap}편 — 이 제목을 쉼표 없이(D-22)')
    sp2 = os.path.join(pkg, 'slot.txt')
    if (open(sp2, encoding='utf-8').read().strip()[:10] if os.path.exists(sp2) else '9999') >= OPEN_FROM: bad += opening_check(pkg)
    vb = video_check(pkg)   # 11/9 editor ㉢㉣: YT_FROM 칸부터 막음, 그 전 칸은 경고(frame 명령=strict는 다 보임)
    if strict or day1 >= YT_FROM: bad += vb
    else: [print('[경고·11/10 칸부터 막음]', e) for e in vb]
    return bad


# 10/05 brand-director 12:09 [지시]: 카페 주제 범위(brand/guide.md ①-카페 주제 범위). 밖 9편은 20회 넘은 글 0편.
# '밖'은 제목 낱말로 막고(관문), '경계'는 세후·노후 현금흐름 숫자로 끝나는지 사람이 보도록 경고만 낸다.
SCOPE_OUT = re.compile(r'한능검|한국사\s*능력|토익|TOEIC|토플|오픽|시험\s*일정|대형\s*폐기물|폐기물\s*스티커|장례\s*절차|장례식\s*절차|청년\s*(전용|도약|내일|희망|미래|주택|월세)')
SCOPE_EDGE = re.compile(r'실거래|아파트|분양|대출\s*금리|주담대|전세|(?<![가-힣])금\s*(시세|\d)|금값|주가|종목')
SCOPE_TIE = re.compile(r'세후|노후|은퇴|퇴직|연금|월\s*\d|매달|건보|건강보험|생활비|현금|배당|분배금|이자')
# D-29(10/19): 예금·금리·세금·건보료·연금계좌는 '안쪽'으로 명시 — 예금·파킹 금리는 전 연령 카페(정가거부·짠돌이)에서도 상위(growth/cafe-copy-1019)
SCOPE_IN = re.compile(r'예금|적금|파킹|금리|세금|양도세|종합소득세|건보료|건강보험료|연금계좌|ISA|IRP|연금저축|DC형|DB형')


def scope_check(pkg):
    """카페 주제 범위 한 줄: '50대 전후 퇴직·노후 돈 숫자로 이어지나?' → ('안쪽'|'경계'|'밖', 이유)."""
    tp = os.path.join(pkg, 'title.txt')
    t = open(tp, encoding='utf-8').read().strip() if os.path.exists(tp) else ''
    m = SCOPE_OUT.search(t)
    if m: return '밖', f'카페 주제 밖("{m.group(0)}") — X-CN-1·R31 새 사이트 쪽으로(brand/guide.md ①-카페 주제 범위)'
    if SCOPE_IN.search(t): return '안쪽', ''
    m = SCOPE_EDGE.search(t)
    if m and not SCOPE_TIE.search(text_head(pkg)):
        return '경계', f'경계 주제("{m.group(0)}")인데 제목·첫 문단에 세후·노후 현금흐름 말이 안 보인다 — 끝이 노후 돈 숫자로 이어지는지 확인'
    return ('경계' if m else '안쪽'), ''


def text_head(pkg):
    text, _ = pkg_text(pkg)
    return text[:400]


AIB_NUM = re.compile(r'\d|[천만억]\s*원|[일이삼사오육칠팔구십]\s*(?:만|억|천|%)')
AIB_Q = re.compile(r'(\?|？|까|나요|가요|얼마|몇|무엇|뭘|뭐)\s*$')


def aibrief_check(pkg):
    """AI 브리핑 인용 구조(10/5 ai-lab study-2026-10-05.md 2번). ① 첫 문단 2~3문장 안에 숫자 답 ② 질문형 소제목 2개 이상 ③ 표 1개. 빠진 것 목록."""
    text, files = pkg_text(pkg)
    body = '\n\n'.join(open(f, encoding='utf-8').read() for f in files)
    bad = []
    paras = [b.strip() for b in re.split(r'\n\s*\n', body) if b.strip() and not re.match(r'\s*(##|■)', b.strip())]
    first = ' '.join(sentences(paras[0])[:3]) if paras else ''
    if not AIB_NUM.search(first): bad.append('첫 문단 2~3문장 안에 숫자 답이 없다 — 질문의 답(금액·%)을 맨 앞에')
    heads = [re.sub(r'^\s*(##+|■)\s*', '', ln).strip() for ln in body.splitlines() if re.match(r'\s*(##\s|■)', ln)]
    nq = sum(1 for h in heads if AIB_Q.search(h))
    if nq < 2: bad.append(f'질문형 소제목 {nq}개 — 2개 이상(소제목 하나에 질문 하나)')
    tj = os.path.join(pkg, 'tables.json')
    has_t = os.path.exists(tj) and os.path.getsize(tj) > 4
    has_t = has_t or any(ln.count('|') >= 2 for ln in body.splitlines())
    if not has_t: bad.append('표가 없다 — tables.json 또는 | 표 1개')
    return bad


COMMA_FROM = '2026-10-04'


def cafe_slots_per_day():
    """slots.json cadence.cafe 칸 수(지금 12). 못 읽으면 12."""
    try:
        sl = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'research', 'slots.json'), encoding='utf-8'))
        return len(sl['cadence']['cafe']) or 12
    except Exception:
        return 12


def comma_day(day, pkg=None, title=None):
    """slots.json에서 그 날 카페 칸 제목을 모아 (쉼표 없는 편수, 전체 편수). pkg가 칸에 없으면 그 제목도 센다."""
    root = os.path.dirname(os.path.abspath(__file__))
    sl = json.load(open(os.path.join(root, 'research', 'slots.json'), encoding='utf-8'))
    titles, seen = [], set()
    for s in sl.get('slots', []):
        if s.get('kind') != 'cafe' or not str(s.get('at', '')).startswith(day) or not s.get('item'): continue
        tp = os.path.join(root, 'research', s['item'], 'pkg', 'title.txt')
        if os.path.exists(tp):
            titles.append(open(tp, encoding='utf-8').read().strip()); seen.add(os.path.normcase(os.path.abspath(os.path.dirname(tp))))
    if pkg and os.path.normcase(os.path.abspath(pkg)) not in seen and title: titles.append(title)
    return sum(',' not in x for x in titles), len(titles)


SAMEDAY_FROM = '2026-10-05'   # 같은 날 칸끼리 숫자·끝말 겹침 검사(10/5 audit 07:57: nhisprop1005와 nhisrent1005가 586점 예시를 같이 씀, 7칸 중 5칸이 '월 얼마'로 끝남)
OVERLAP_MIN = 3               # 같은 날 다른 칸과 겹치는 '둥글지 않은' 숫자(586·211.5·7.19처럼 끝이 0이 아닌 3자리 이상)가 이 수 이상이면 같은 예시
END_BLOCK_FROM = '2026-10-18'  # 이날 칸부터 끝말 반복을 막는다(그 전 칸은 이미 관문 통과·발행분)
END_SAME_MIN = 3              # 같은 날 같은 끝말 칸 수(그 칸 포함)가 이 수 이상이면 걸림


def _day_pkgs(day):
    """slots.json 그 날 카페 칸 중 묶음 폴더가 있는 것 → [(item, pkg 경로)]."""
    root = os.path.dirname(os.path.abspath(__file__))
    sl = json.load(open(os.path.join(root, 'research', 'slots.json'), encoding='utf-8'))
    out = []
    for s in sl.get('slots', []):
        if s.get('kind') != 'cafe' or s.get('skip') or not str(s.get('at', '')).startswith(day) or not s.get('item'): continue
        s = dict(s, item=str(s['item']).split()[0])   # 11/15: item에 '(메모)'가 붙은 칸(sbdep1112 (…))도 묶음을 찾는다
        d = os.path.join(root, 'research', s['item'], 'pkg')
        # 못 나간 칸을 같은 날 뒤 칸으로 옮기면 한 묶음이 두 칸에 남는다(10/8 sanghan1008 08:10·14:10) — 한 번만 센다
        if os.path.exists(os.path.join(d, 'title.txt')) and s['item'] not in [i for i, _ in out]: out.append((s['item'], d))
    return out


def _key_nums(pkg):
    """본문에서 숫자 핵심값: 3자리 이상이고 끝이 0이 아닌 것(연도·URL 제외). 586·211.5·7.19 같은 값이 겹치면 같은 예시다."""
    t = re.sub(r'https?://\S+', '', pkg_text(pkg)[0])
    # 통계표 코드(ECOS 731Y001)·종목코드 섞인 말은 예시가 아니다 — 10/13 g1cafe1013·m1stot1013이 출처 줄 731Y001과 세율 15.4로 막힘
    t = re.sub(r'\b\w*\d+[A-Za-z]+\w*\b', '', t)
    out = set()
    for x in re.findall(r'\d[\d,]*\.?\d*', t):
        x = x.replace(',', '').rstrip('.')
        # 10/17 editor: 입주 연도(2016·2018·2024)만 같은 고덕동 글과 상도동 글이 '같은 예시'로 막혔다 — 연도는 예시 값이 아니다(docstring대로 1950~2030 전부 뺌)
        if re.fullmatch(r'(19[5-9]\d|20[0-2]\d|2030)', x): continue
        # 11/23 write: '0.2'처럼 소수점까지 세어 3자리로 친 값이 kosdaq1123(코스피 10년 손해 0.2%)·santa1123(2008 -0.2)을 같은 예시로 막았다 — docstring대로 숫자만 센다
        if len(x.replace('.', '')) >= 3 and not x.endswith('0') and x not in ('15.4', '16.5', '22.0'): out.add(x)
    return out


def end_key(title):
    """제목 끝말 묶음: 쉼표 뒤(없으면 끝 12자)에 '얼마'·'몇'이 있으면 그 말, 아니면 끝 두 글자(까·요·다 뺀 것)."""
    t = re.sub(r"[\s?!.…'\"]+$", '', title.strip())
    # 10/17 audit: marrygift '…얼마까지 증여세 0원일까'는 '얼마'가 끝 12자 밖이라 '원일'로 셌다 — 쉼표 뒤 물음 덩어리 전체를 본다
    tail = t.rsplit(',', 1)[-1] if ',' in t else t[-12:]
    for k in ('얼마', '몇'):
        if k in tail or k in t[-12:]: return k
    return t.rstrip('까요다죠')[-2:]


def sameday_check(day, pkg=None):
    """같은 날 카페 칸끼리 ① 숫자 핵심값 겹침 ② 같은 끝말 3칸 이상. pkg가 있으면 그 묶음이 낀 것만 돌려준다. → (숫자 겹침 목록, 끝말 목록)."""
    items = _day_pkgs(day)
    me = os.path.normcase(os.path.abspath(pkg)) if pkg else None
    if me and me not in [os.path.normcase(os.path.abspath(d)) for _, d in items]:
        items.append((os.path.basename(os.path.dirname(os.path.abspath(pkg))), pkg))
    nums = {i: _key_nums(d) for i, d in items}
    dirs = dict(items)
    over = []
    names = [i for i, _ in items]
    for a in range(len(names)):
        for b in range(a + 1, len(names)):
            x, y = names[a], names[b]
            if me and me not in (os.path.normcase(os.path.abspath(dirs[x])), os.path.normcase(os.path.abspath(dirs[y]))): continue
            sh = nums[x] & nums[y]
            if len(sh) >= OVERLAP_MIN: over.append(f'{x}·{y} 숫자 {len(sh)}개 겹침({", ".join(sorted(sh)[:5])}) — 같은 예시면 다른 날로 옮기거나 예시를 바꾼다')
    ends = collections.defaultdict(list)
    for i, d in items: ends[end_key(open(os.path.join(d, 'title.txt'), encoding='utf-8').read())].append(i)
    endbad = []
    for k, v in ends.items():
        if len(v) >= END_SAME_MIN and (not me or os.path.basename(os.path.dirname(os.path.abspath(pkg))) in v):
            endbad.append(f"제목 끝말 '{k}' {len(v)}칸({', '.join(v)}) — 같은 날 {END_SAME_MIN}칸 이상이면 다른 끝말로")
    # 10/9 editor: 그날 4칸 c00이 모두 '…표로 정리했습니다.'로 끝났다(216묶음 중 그 4편뿐) — 첫 덩어리 맺음 문장 끝 두 어절도 같은 기준으로 본다
    leads = collections.defaultdict(list)
    for i, d in items:
        c0 = os.path.join(d, 'c00.txt')
        ss = sentences(open(c0, encoding='utf-8').read()) if os.path.exists(c0) else []
        if ss: leads[' '.join(ss[-1].split()[-2:])].append(i)
    for k, v in leads.items():
        if len(v) >= END_SAME_MIN and (not me or os.path.basename(os.path.dirname(os.path.abspath(pkg))) in v):
            endbad.append(f"첫 덩어리 맺음 '{k}' {len(v)}칸({', '.join(v)}) — 같은 날 {END_SAME_MIN}칸 이상이면 다른 문장으로")
    # 10/21 R3(registry D-34): 링크 횟수 상한은 근거 없음. 운영원칙 8항 '특정 단어/문구 반복 삽입'에 맞춰 firemap.kr 안내 문장(주소 뺀 글자)이 같은 날 통째로 반복되는 것만 본다
    links = collections.defaultdict(set)
    for i, d in items:
        for f in sorted([g for g in glob.glob(os.path.join(d, 'c[0-9]*.txt')) if re.fullmatch(r'c\d+\.txt', os.path.basename(g))]):
            for ln in open(f, encoding='utf-8').read().splitlines():
                if 'firemap.kr' not in ln: continue
                k = ' '.join(re.sub(r'(https?://)?firemap\.kr\S*', '', ln).split())
                if len(k) >= 6: links[k].add(i)
    for k, v in links.items():
        if len(v) >= END_SAME_MIN and (not me or os.path.basename(os.path.dirname(os.path.abspath(pkg))) in v):
            endbad.append(f"계산기 안내 문장 '{k[:30]}' {len(v)}칸({', '.join(sorted(v))}) — 같은 날 {END_SAME_MIN}칸 이상 통째 반복(운영원칙 8항), 문장을 바꾼다")
    return over, endbad


# 11/9 editor(지시 1103 ④, 근거 growth/cafe-gap-1109.md · 11/4 387·388·389가 모두 '궁금한 점은 질문·고민 게시판에 남겨 주세요.'로 끝남) — 경고만.
#   ㉠ 독자가 마지막으로 읽는 문장(※·출처·주소·'관련 영상' 줄은 건너뜀)이 같은 날 3칸 이상 같으면
#   ㉡ 소제목 글자가 같은 날 3칸 이상 같으면('한눈에 정리'·FAQ처럼 D-19가 시키는 끝 소제목은 뺌)
TAIL_SKIP = re.compile(r'\s*(※|출처\s*[:：]|##|■|\||관련\s*영상|쇼츠\s*[:：]|영상\s*[:：])|.*https?://')
HEAD_SKIP = re.compile(r'한눈에|정리|요약|FAQ|자주\s*묻는')


def last_sentence(pkg):
    """독자가 마지막으로 읽는 본문 문장(※·출처·주소 줄 건너뜀). 없으면 ''."""
    _, files = pkg_text(pkg)
    lines = [ln for f in files for ln in open(f, encoding='utf-8').read().splitlines() if ln.strip() and not TAIL_SKIP.match(ln)]
    ss = sentences(lines[-1]) if lines else []
    return ' '.join(ss[-1].split()) if ss else ''


def head_keys(pkg):
    """소제목 글자(앞 기호 뺌) 집합 — 끝 정리 소제목은 뺀다."""
    text, _ = pkg_text(pkg)
    hs = {' '.join(re.sub(r'^\s*(##+|■)\s*', '', ln).split()) for ln in text.splitlines() if re.match(r'\s*(##\s|■)', ln)}
    return {h for h in hs if h and not HEAD_SKIP.search(h)}


def sameday_warn(day, pkg=None):
    """같은 날 카페 칸끼리 ㉠ 끝 문장 ㉡ 소제목 글자가 END_SAME_MIN칸 이상 같은지. 경고 줄 목록(막지 않음)."""
    items = _day_pkgs(day)
    me = os.path.basename(os.path.dirname(os.path.abspath(pkg))) if pkg else None
    if pkg and me not in [i for i, _ in items]: items.append((me, pkg))
    out = []
    tails = collections.defaultdict(list)
    for i, d in items:
        s = last_sentence(d)
        if len(s) >= 6: tails[s].append(i)
    for k, v in tails.items():
        if len(v) >= END_SAME_MIN and (not me or me in v):
            out.append(f"끝 문장 '{k[:30]}' {len(v)}칸({', '.join(v)}) — 같은 날 {END_SAME_MIN}칸 이상, 글마다 다른 마지막 문장으로(A75)")
    heads = collections.defaultdict(list)
    for i, d in items:
        for h in head_keys(d): heads[h].append(i)
    for k, v in heads.items():
        if len(v) >= END_SAME_MIN and (not me or me in v):
            out.append(f"소제목 '{k[:30]}' {len(v)}칸({', '.join(v)}) — 같은 날 {END_SAME_MIN}칸 이상 같은 소제목(템플릿 신호)")
    # 11/21 editor(registry D-19 재판정, 근거 criteria/D19-endname-1121.md): ㉧ 끝 정리 소제목 글자가 같은 날 END_SAME_MIN칸 이상 같으면 — '한눈에 정리' 33/33편
    ends = collections.defaultdict(list)
    for i, d in items:
        text = pkg_text(d)[0]
        for h in {' '.join(re.sub(r'^\s*(##+|■|◆)\s*', '', ln).split()) for ln in text.splitlines() if re.match(r'\s*(##\s|■|◆)', ln)}:
            if h and HEAD_SKIP.search(h): ends[h].append(i)
    for k, v in ends.items():
        if len(v) >= END_SAME_MIN and (not me or me in v):
            out.append(f"㉧ 끝 정리 소제목 '{k[:20]}' {len(v)}칸({', '.join(v)}) — 정리 문단은 두고 이름은 그 글 주제로(D-19 11/21 재판정)")
    # 11/15 editor(benchmark-loop 지시 1115 ㉤㉥㉦, 근거 growth/cafe-gap-1115.md)
    for e in sameday_1115(items, me): out.append(e)
    return out


BOARD_PHRASE = re.compile(r'질문\s*[·ㆍ]\s*고민\s*게시판')
BOARD_MAX = 3      # ㉤ 하루 3칸 이상이면 걸림(끝 문장이 아니어도) — 11/16 칸부터 gate가 막음
Q_TITLE_MAX = 5    # ㉥ 제목 물음꼴 하루 5칸 이상이면 경고
HEAD6_MIN = 3      # ㉦ 소제목 앞 6자 일치 3칸 이상이면 경고
BOARD_BLOCK_FROM = '2026-11-16'
# 11/21 editor(benchmark-loop 지시 1121, 근거 growth/cafe-gap-1121.md): 경고뿐인 ㉥·㉦은 다시 넘었다(물음꼴 11/19 6/6·11/20 5/6, '놓치기 쉬운' 11/19·20 각 2편)
#   → ㉥ 제목 물음꼴 하루 Q_TITLE_MAX칸·㉦ '놓치기 쉬…' 소제목 하루 2칸을 이날 칸부터 막는다(앞 6자 일치 ㉦은 경고 그대로)
QN_BLOCK_FROM = '2026-11-22'


def sameday_board(items, me=None):
    """㉤ '질문·고민 게시판' 문장이 든 칸. → 경고 줄 목록(칸이 BOARD_MAX 이상일 때)."""
    hit = [i for i, d in items if BOARD_PHRASE.search(pkg_text(d)[0])]
    if len(hit) >= BOARD_MAX and (not me or me in hit):
        return [f"㉤ '질문·고민 게시판' 문장 {len(hit)}칸({', '.join(hit)}) — 하루 {BOARD_MAX - 1}칸까지, 끝 문장이 아니어도 센다(11/16 칸부터 gate가 막음)"]
    return []


def sameday_qn(items, me=None):
    """㉥ 제목 물음꼴 Q_TITLE_MAX칸 이상 · ㉦ '놓치기 쉬…' 소제목 2칸 이상. → 걸림 줄 목록(QN_BLOCK_FROM 칸부터 gate·서명이 막음)."""
    out = []
    qs = [i for i, d in items if re.search(r'(까|가|나|니|죠|요)\s*\?\s*$|\?\s*$', open(os.path.join(d, 'title.txt'), encoding='utf-8').read().strip())]
    if len(qs) >= Q_TITLE_MAX and (not me or me in qs):
        out.append(f"㉥ 제목 물음꼴 {len(qs)}칸({', '.join(qs)}) — 하루 {Q_TITLE_MAX - 1}칸까지, 시점 글은 날짜 제목({QN_BLOCK_FROM} 칸부터 막음)")
    # 1115 지시 ③: '놓치기 쉬운 …' 소제목은 하루 1편까지(17/30편) — 소제목 어디에 있어도 2칸부터
    ns = [i for i, d in items if any(re.search(r'놓치기\s*쉬', h) for h in head_keys(d))]
    if len(ns) >= 2 and (not me or me in ns):
        out.append(f"㉦ 소제목 '놓치기 쉬…' {len(ns)}칸({', '.join(ns)}) — 하루 1편까지, 칸 이름은 그 칸 실제 내용으로(A102, {QN_BLOCK_FROM} 칸부터 막음)")
    return out


def sameday_1115(items, me=None):
    out = sameday_board(items, me)
    qn = sameday_qn(items, me)
    out += [x for x in qn if x.startswith('㉥')]
    h6 = collections.defaultdict(list)
    for i, d in items:
        for k in {h[:6] for h in head_keys(d) if len(h) >= 6}: h6[k].append(i)
    for k, v in h6.items():
        if len(v) >= HEAD6_MIN and (not me or me in v):
            out.append(f"㉦ 소제목 앞 6자 '{k}' {len(v)}칸({', '.join(v)}) — 같은 날 {HEAD6_MIN}칸 이상 앞머리가 같다(템플릿 신호)")
    out += [x for x in qn if x.startswith('㉦')]
    return out


# 11/9 editor(지시 1103 ④): 영상 주소 — ㉢ 같은 유튜브 주소가 한 글에 2번(A83, 386 NNcjTE0L7yg) ㉣ 첫 덩어리(c00)에 영상 주소 줄(A36 확장,
#   383·389·394 '쇼츠: https://youtu.be/…'가 첫 덩어리 6~7행 — 지시문의 '첫 세 줄'로는 하나도 안 걸려 첫 덩어리 전체를 본다). 영상 안내는 끝 '관련 영상' 1줄.
YT_FROM = '2026-11-10'   # 이날 칸부터 frame에서 막는다(그 전 칸은 gate에서 경고만, frame 명령은 날짜 없이 다 보임). 공개 글은 고치지 않음
YT_ID = re.compile(r'(?:youtu\.be/|youtube\.com/(?:watch\?v=|shorts/))([\w-]{11})')


def video_check(pkg):
    """㉢·㉣ 어긴 곳 목록."""
    _, files = pkg_text(pkg)
    bad = []
    ids = collections.Counter(m for f in files for m in YT_ID.findall(open(f, encoding='utf-8').read()))
    for v, n in ids.items():
        if n >= 2: bad.append(f'A83 같은 영상 주소 {v} {n}번 — 끝 관련 영상 1줄만')
    if files:
        for k, ln in enumerate(open(files[0], encoding='utf-8').read().splitlines(), 1):
            if YT_ID.search(ln): bad.append(f'A36 첫 덩어리 {os.path.basename(files[0])} {k}행 영상 주소 줄 "{ln.strip()[:30]}" — 빼고 끝 관련 영상 1줄로')
    return bad


RECENT_END_N = 2   # RULES 238: 최근 공개 카페 2편과 끝말이 같으면 3연속 — 막는다(날을 넘어도)


def recent_cafe_titles(n=RECENT_END_N, exclude=None):
    """published.txt가 카페 주소인 묶음 중 최근 n편의 (item, 제목), 최신 먼저."""
    import glob
    root = os.path.dirname(os.path.abspath(__file__))
    ex = os.path.normcase(os.path.abspath(exclude)) if exclude else None
    rows = []
    for f in glob.glob(os.path.join(root, 'research', '*', 'pkg', 'published.txt')):
        d = os.path.dirname(f)
        if ex and os.path.normcase(d) == ex: continue
        try:
            if 'cafe.naver.com' not in open(f, encoding='utf-8').read(): continue
            rows.append((os.path.getmtime(f), os.path.basename(os.path.dirname(d)), open(os.path.join(d, 'title.txt'), encoding='utf-8').read().strip()))
        except OSError:
            continue
    rows.sort(reverse=True)
    return [(i, t) for _, i, t in rows[:n]]


def recent_end_check(pkg):
    """날을 넘는 끝말 연속 검사. 걸리면 사유 한 줄, 아니면 ''."""
    me = end_key(open(os.path.join(pkg, 'title.txt'), encoding='utf-8').read())
    prev = recent_cafe_titles(exclude=pkg)
    if len(prev) == RECENT_END_N and all(end_key(t) == me for _, t in prev):
        return f"제목 끝말 '{me}'이 최근 공개 {RECENT_END_N}편({', '.join(i for i, _ in prev)})과 같아 3연속 — 다른 끝말로"
    return ''


# 기준 리뉴얼 A-26(10/19, registry): 단정·보장 표현 — 자본시장법 시행령 제102조의2제2호·금소법 시행령 제20조①4호('불확실한 사항에 대해 단정적 판단'),
#   자본시장법 제101조의2②2호·금소법 제22조④2호가목(손실보전·이익보장 오인), 유튜브 사기 정책 answer/2801973(get rich quick). ytlong.BANNED·shortsdaily C7과 같은 9개.
#   우리는 유사투자자문업자가 아니라 법 조항을 빌려 쓴 기준. 예금자보호(5천만원 한도) 설명 문장은 확정된 제도라 뺀다.
ASSERT_BANNED = ['확정 수익', '손실 없', '100% 수익', '반드시 오', '절대 안 떨어', '확실한 수익', '급등 예정', '단기간에 부자', '누구나 월']
ASSERT_EXCEPT = re.compile(r'예금자\s*보호')


def assert_check(text):
    """단정·보장 표현이 든 문장 [(말, 문장)]."""
    out = []
    for snt in sentences(text):
        if ASSERT_EXCEPT.search(snt): continue
        out += [(w, snt.strip()[:60]) for w in ASSERT_BANNED if w in snt]
    return out


# 11/26 editor(회의 11/25 21:36 지시, RULES 309행 · #454 11/20·#485 dgro1125 11/25·decdiv1126 11/26 세 번째): 배당 기준일 안내에
#   '○일까지 사 두어야·사 둬야·사 놓아야' 꼴은 매수 시점으로 읽힌다 → '○일까지 갖고 있던 사람이 받는다'처럼 받는 조건으로. 예외: '사라는 뜻이 아니라' 면책 문장.
BUYBY_RE = re.compile(r'(?:사|매수해|사서)\s*(?:두어야|둬야|두셔야|놓아야|놔야)'
                      r'|(?:까지|전에|전날|전\s*거래일)[^.?!\n]{0,25}?(?:사\s*(?:두면|둬|두시|놓으|놔)|사야\s*(?:받|하|해|합))')   # 11/26 editor: #488 '전 거래일 … 사 두면 돼요'·'전에 사야 한다'도 같은 꼴(기한+사기)
BUYBY_EXCEPT = re.compile(r'사라는\s*(?:뜻|말|얘기|이야기)[이은는가]?\s*아니')
BUYBY_FROM = '2026-11-27'   # 이 날 칸부터 막음. 그 전(이미 나간 글 포함)은 경고만 — 공개 글 소급 금지


# 12/17 editor 표본(work/gen/cafe/out/tf1217-4): 카페 기계 글에 LLM이 받은 입력을 가리키는 말이 그대로 —
#   '제시된 수치에서는'·'제공된 요약은'·'제시되지 않았습니다'·'시작 값이 없어 … 확인할 수 없습니다만'. 독자에겐 뜻 없는 말.
LEAK_FROM = '2026-12-18'
LEAK_RE = re.compile(r'제시된\s*(수치|자료|날짜|값|기간|기록|요약|데이터|범위)|제시되지\s*않|제공된\s*(요약|자료|데이터|수치|정보)|주어진\s*(자료|데이터|수치|요약)|요약에\s*따르면|자료에는\s*없|값이\s*없어[^.]{0,30}확인할\s*수\s*없')


def leak_check(text):
    """생성기 입력이 새어 나온 문장 [(말, 문장)]."""
    out = []
    for snt in sentences(text):
        m = LEAK_RE.search(snt)
        if m: out.append((m.group(0), snt.strip()[:60]))
    return out


def buyby_check(text):
    """'사 두어야' 꼴 문장 [(말, 문장)]."""
    out = []
    for snt in sentences(text):
        if BUYBY_EXCEPT.search(snt): continue
        m = BUYBY_RE.search(snt)
        if m: out.append((m.group(0), snt.strip()[:60]))
    return out


# 11/27 editor(benchmark-loop 11/27 [지시], 근거 growth/cafe-gap-1127.md · style-guide A114·A115) — 카페 세 가지.
#   ① 끝 독자 질문: 본문 마지막 6줄 안(끝 ※·자료·계산·면책 줄 빼고 센다)에 '…세요?/…쪽이세요?/…계세요?' 줄 — 지시만으로 4편 다시 나옴(473·478·483·485). 11/28 칸부터 막음
#   ② A114 남의 말로 여는 첫 문장 '…다는 말, (요즘) 자주 듣죠/보이죠·말을 많이 하죠·기사, 자주 보이죠?' — 33편 중 6(465·467·478·481·489·491). 경고(남의 글 주소 있으면 뺌)
#   ③ 2주 안 공개 카페 제목과 끝 6어절이 같음 — 467↔491 '들고 있으면 손해 본 적 있을까?'. 경고
ENDQ_FROM = '2026-11-28'
ENDQ_TAIL = 6
ENDQ_RE = re.compile(r'세요[^.!?\n]*[?？]\s*$')
ENDQ_SKIP = re.compile(r'^\s*(?:※|\*|자료|계산|출처|#|Q[.:]|Q\d|[·\-|>]|https?:)')
ENDQ_TAILNOTE = re.compile(r'^\s*(?:※|자료|계산|출처)|(?:권유|뜻|얘기|말)[이은는가]?\s*아니|정보예요|정보입니다')
A114_RE = re.compile(r'(?:(?:말|기사|얘기|이야기|소리)\s*(?:[,을이도은]\s*)*(?:요즘\s*|이제\s*|또\s*)?(?:자주|많이|꼭|종종|부쩍|흔히)\s*[가-힣]*?(?:죠|지요)\s*[?？]?)'
# 12/3 editor: mapo1204 c00 '마래푸도 내렸냐는 질문이 많아요' — 근거 없는 '질문·문의가 많다' 열기도 A114(남의 말로 열기)
                    + r"|(?:냐는|는지|느냐는|을까\s*하는)\s*(?:질문|문의|물음|궁금증)[이가도]?\s*(?:(?:요즘|부쩍|더)\s*)*(?:많|늘었|쏟아)[가-힣]*")
TAIL_DAYS = 14


def endq_check(pkg):
    """끝 독자 질문 줄 [줄]."""
    _, files = pkg_text(pkg)
    lines = []
    for f in files:
        lines += [l.strip() for l in open(f, encoding='utf-8').read().splitlines() if l.strip()]
    while lines and ENDQ_TAILNOTE.search(lines[-1]): lines.pop()   # 끝 ※·자료·면책 줄은 세지 않는다
    return [l[:70] for l in lines[-ENDQ_TAIL:] if ENDQ_RE.search(l) and not ENDQ_SKIP.match(l)]


def a114_check(pkg):
    """첫 문장이 남의 말로 여는 꼴이면 [(말, 문장)]. 글에 남의 카페·지식iN·뉴스·댓글 주소가 있으면 뺀다(A53과 같음)."""
    text, files = pkg_text(pkg)
    if not files or A53_SRC.search(text): return []
    body = open(files[0], encoding='utf-8').read()
    ss = [x for x in sentences(body) if x.strip() and not x.strip().startswith(('#', '■', '**'))]
    if not ss: return []
    m = A114_RE.search(ss[0])
    return [(m.group(0), ss[0].strip()[:60])] if m else []


def _tail_words(title, n=ENDQ_TAIL):
    w = re.sub(r'[?？!.,·…"\'“”]', ' ', title).split()
    return tuple(w[-n:]) if len(w) >= n else ()


def title_tail_check(pkg, days=TAIL_DAYS):
    """2주 안 공개 카페 제목과 끝 6어절이 같은 것 [(item, 제목)]."""
    import glob, time
    tp = os.path.join(pkg, 'title.txt')
    if not os.path.exists(tp): return []
    me = _tail_words(open(tp, encoding='utf-8').read().strip())
    if not me: return []
    root = os.path.dirname(os.path.abspath(__file__)); ex = os.path.normcase(os.path.abspath(pkg)); cut = time.time() - days * 86400
    out = []
    for f in glob.glob(os.path.join(root, 'research', '*', 'pkg', 'published.txt')):
        d = os.path.dirname(f)
        if os.path.normcase(d) == ex or os.path.getmtime(f) < cut: continue
        try:
            if 'cafe.naver.com' not in open(f, encoding='utf-8').read(): continue
            t = open(os.path.join(d, 'title.txt'), encoding='utf-8').read().strip()
        except OSError:
            continue
        if _tail_words(t) == me: out.append((os.path.basename(os.path.dirname(d)), t))
    return out


def repeat_check(pkg):
    """카페 묶음 본문에서 거의 같은 문장이 두 번 나온 곳(끝 '한눈에 정리' 조각은 뺌). 경고만 — 기준 근거 조사 전이라 막지 않는다.
    10/20~21 editor 표본 6건 중 5건이 이 되풀이였다(h1helio1021 '8건을 한꺼번에…16%쯤 낮았' c00·c03, divdrop1020·h2cafe1019 등)."""
    import difflib, glob
    sents = []
    for f in sorted([g for g in glob.glob(os.path.join(pkg, 'c[0-9]*.txt')) if re.fullmatch(r'c\d+\.txt', os.path.basename(g))]):
        t = open(f, encoding='utf-8').read()
        if re.search(r'^##\s*(한눈에|정리|요약)', t, re.M): continue
        for s in re.split(r'(?<=[.?!])\s+|\n+', t):
            k = re.sub(r'[\s,.·\-]|(어요|에요|예요|습니다|니다|요|다)$', '', s.strip().lstrip('- '))
            if len(k) >= 14 and not s.startswith(('http', '##', '|')): sents.append((os.path.basename(f), s.strip(), k))
    out = []
    for i, (fa, sa, ka) in enumerate(sents):
        for fb_, sb, kb in sents[i + 1:]:
            if re.findall(r'\d[\d.]*', sa) != re.findall(r'\d[\d.]*', sb): continue   # 숫자가 다르면 나란한 목록(3.5%·3.6%)이지 되풀이가 아니다
            if difflib.SequenceMatcher(None, ka, kb).ratio() >= 0.8:
                out.append(f'{fa} "{sa[:40]}" ↔ {fb_} "{sb[:40]}" — 한 번만')
    return out


# 10/22 editor(지시, 근거 growth/cafe-gap-1022.md ②1~3위 · registry D-17 · style-guide A53·10/20 상대 날짜 줄) — 카페 원고 세 가지.
#   D-17 본문 1,500자 넘으면 경고(naverpost verify와 같은 셈: 공백·소제목 표시 뺀 글자). 제목에 총정리·백테스트면 뺀다(registry D-17 '총정리·백테스트형은 길어도 됨').
#   상대 날짜: '오늘·어제·내일·이번 주…'를 같은 문장에 날짜(10월 21일·10/21·2026.10.21) 없이 쓰면 막음 — 발행 다음 날부터 틀린 말이 된다(351·355·356).
#   A53: '댓글이 자주 보입니다·카페마다 올라와요·가장 많이 묻는' 꼴은 실제 질문 주소(남의 카페·지식iN·유튜브 댓글 lc=·뉴스)가 글에 없으면 막음(349·339·354·356, 우리 카페 댓글 0/69).
# 막는 것은 slot 날짜 CAFE3_FROM 칸부터(이미 관문 지난 10/22 칸은 경고만). 공개 글은 고치지 않는다(소급 금지).
CAFE3_FROM = '2026-10-23'
LEN_WARN = 1500
# 10/27 editor: '이달 20일'(crdt1027 c00, 비축 글이라 나가는 달이 바뀜) → 이달·이번 달 더함(지난달은 물가 글 "지난달보다"=전월 대비 뜻이라 뺌)
REL_DATE = re.compile(r'(?<![가-힣])(오늘|어제|내일|그제|그저께|모레|이번\s*주|지난\s*주|다음\s*주|이달|이번\s*달)')
ABS_DATE = re.compile(r'\d{1,2}\s*월\s*\d{1,2}\s*일|(?<![\d.])\d{1,2}/\d{1,2}(?![\d/])|\d{4}[.\-]\s*\d{1,2}[.\-]\s*\d{1,2}')
# 11/3 editor: 비축 글 '작년 11월부터 올해 10월까지'(renewpair1102 c04)·J-1 '지난달' — 나가는 해·달이 바뀌면 틀림. 연도·날짜 없으면 경고만(물가 글 '지난달보다'는 전월 대비라 막지 않음)
REL_YEAR = re.compile(r'(?<![가-힣])(작년|올해|지난해|내년|재작년|지난달|다음 달)')
YEAR_ABS = re.compile(r'\d{4}\s*년')
A53_RE = re.compile(r'(댓글|글|질문|뉴스|기사|얘기|이야기|말)[이가은도]?\s*(?:요즘\s*|올해\s*|부쩍\s*|자주\s*|많이\s*|종종\s*)+(보|올라|나오|들리|눈에)'
                    r'|(?:다는|단|라는|란)\s*말[이도]\s*(?:많|적지|자주|종종|들려|나와|돌)'  # 11/21 editor: guri1121 '보증금만 올랐다는 말이 많죠'(근거 주소 없음)
                    r'|카페마다|(?:가장|제일|자주|많이)\s*묻는|(?:묻는|궁금해하는|아는|헷갈리는|모르는|걱정하는|(?:갖고|들고|가지고)\s*계신)\s*분[들이]*\s*(?:이\s*)?(?:많|적지)')  # 10/27 editor: '갖고 계신 분들 많으시죠'(공개 #58 첫 문장)
A53_SRC = re.compile(r'https?://(?:m\.)?(?:cafe\.naver\.com/(?!firemap)|kin\.naver\.com|(?:n\.)?news\.naver\.com|[^\s)]*youtube\.com/[^\s)]*lc=)')


def cafe3_check(pkg):
    """카페 원고 세 가지 → (막을 것, 경고). 10/22 editor."""
    text, files = pkg_text(pkg)
    body = '\n'.join(open(f, encoding='utf-8').read() for f in files)
    block, warn = [], []
    tp = os.path.join(pkg, 'title.txt')
    title = open(tp, encoding='utf-8').read() if os.path.exists(tp) else ''
    n = len(re.sub(r'\s+', '', re.sub(r'(?m)^\s*(#{1,6}\s+|■)', '', body)))
    if n > LEN_WARN and not re.search(r'총정리|백테스트', title):
        warn.append(f'D-17 본문 {n}자 > {LEN_WARN}자 — 상위 정보글 중앙 982자·조회 3천+ 1,019자(registry D-17). 되풀이·풀이 문장부터 덜기')
    for ln in (title + '\n' + body).splitlines():
        if ln.lstrip().startswith(('http', '|', '출처')): continue
        for s in re.split(r'(?<=[.?!])\s+', ln):
            m = REL_DATE.search(s)
            if m and not ABS_DATE.search(s):
                block.append(f"상대 날짜 '{m.group(0)}' 날짜 없이: \"{s.strip()[:50]}\" — 10월 N일로(발행 다음 날 틀림)")
            y = REL_YEAR.search(s)
            if y and not YEAR_ABS.search(s) and not ABS_DATE.search(s):
                warn.append(f"상대 시점 '{y.group(0)}' 연도 없이: \"{s.strip()[:50]}\" — 2026년처럼(비축·늦은 발행이면 틀림)")
    if not A53_SRC.search(body):
        for s in sentences(body):
            m = A53_RE.search(s)
            if m: block.append(f"A53 근거 없는 남들 반응 '{m.group(0)}': \"{s.strip()[:50]}\" — 실제 질문 주소가 없으면 지우고 사실 한 줄로")
    return block, warn


def gate_pkg(pkg):
    """발행기용. (올려도 되나, 한 줄 사유, 걸린 곳)."""
    text, files = pkg_text(pkg)
    # A-31(법): 글에 쿠팡 링크가 있으면 대가 표시를 제목이나 첫 부분에(공정위 추천·보증 심사지침 Ⅴ.6 — 글은 본문과 다른 크기·색으로, 굵게)
    if re.search(r'coupang\.com|쿠팡\s*파트너스', text) and not re.search(r'쿠팡\s*파트너스.{0,40}수수료|수수료.{0,40}쿠팡\s*파트너스', text[:300]):
        return False, "쿠팡 링크 글 — 첫 부분(300자 안)에 '쿠팡 파트너스 … 수수료' 대가 표시를 굵게(공정위 추천·보증 심사지침 Ⅴ.6)", []
    ab = assert_check(text)
    if ab: return False, '단정·보장 표현(자본시장법 시행령 102조의2·금소법 시행령 20조) — ' + '; '.join(f'"{w}" {x}' for w, x in ab[:3]), ab
    if is_cafe_pkg(pkg):
        sp0 = os.path.join(pkg, 'slot.txt')
        day0 = open(sp0, encoding='utf-8').read().strip()[:10] if os.path.exists(sp0) else ''
        if day0 >= SAMEDAY_FROM:
            over, endbad = sameday_check(day0, pkg)
            if over: return False, '같은 날 칸과 같은 예시 — ' + '; '.join(over), over
            # 10/17 audit: endbad를 [경고]만 찍어 '얼마' 끝말이 하루 5칸 나갔다 — 막는다(10/18 칸부터)
            if endbad and day0 >= END_BLOCK_FROM: return False, '같은 날 끝말 반복 — ' + '; '.join(endbad), endbad
            for e in endbad: print('[경고]', e)
            if day0 >= BOARD_BLOCK_FROM:
                it = _day_pkgs(day0); me0 = os.path.basename(os.path.dirname(os.path.abspath(pkg)))
                if me0 not in [i for i, _ in it]: it.append((me0, pkg))
                bb = sameday_board(it, me0)
                if bb: return False, '같은 날 게시판 안내 반복 — ' + '; '.join(bb), bb
            if day0 >= QN_BLOCK_FROM:
                it = _day_pkgs(day0); me0 = os.path.basename(os.path.dirname(os.path.abspath(pkg)))
                if me0 not in [i for i, _ in it]: it.append((me0, pkg))
                qb = sameday_qn(it, me0)
                if qb: return False, '같은 날 제목 물음꼴·소제목 틀 반복 — ' + '; '.join(qb), qb
            for e in sameday_warn(day0, pkg): print('[경고]', e)
            if day0 >= END_BLOCK_FROM:
                rb = recent_end_check(pkg)
                if rb: return False, rb, [rb]
        if day0 < OPEN_FROM:
            for e in opening_check(pkg): print('[경고]', e)
        for e in repeat_check(pkg): print('[경고·되풀이]', e)
        bb2 = buyby_check(text)
        msg2 = ["'%s' — %s → '○일까지 갖고 있던 사람이 받아요'처럼 받는 조건으로(RULES 309)" % (w, x) for w, x in bb2]
        if bb2 and day0 >= BUYBY_FROM: return False, '매수 시점으로 읽히는 말 — ' + '; '.join(msg2[:3]), msg2
        for e in msg2: print('[경고·11/27 칸부터 막음]', e)
        lk = leak_check(text)
        if lk and day0 >= LEAK_FROM: return False, '생성기 입력이 새어 나온 말 — ' + '; '.join(f'"{w}" {x}' for w, x in lk[:3]) + ' → 독자는 \'제시된 자료\'를 모른다. 원문 이름(DART·FRED)으로 쓰거나 문장을 뺀다', lk
        for w, x in lk: print(f'[경고·12/18 칸부터 막음] 생성기 입력 말 "{w}": {x}')
        eq = endq_check(pkg)
        if eq and day0 >= ENDQ_FROM: return False, '끝 독자 질문 줄(11/27 지시, 473·478·483·485) — ' + '; '.join(f'"{x}"' for x in eq[:2]) + ' → 지우고 사실·자료 줄로 끝낸다', eq
        for e in eq: print('[경고·11/28 칸부터 막음] 끝 독자 질문 줄:', e)
        for w, x in a114_check(pkg): print(f"[경고·A114] 첫 문장이 남의 말로 연다 '{w}': {x} — 첫 문장은 그 글 답 숫자로(남의 말은 주소와 함께)")
        for i, t in title_tail_check(pkg): print(f'[경고·제목 뼈대] 2주 안 공개 {i} "{t}"와 끝 6어절이 같다 — 다른 뼈대로')
        c3b, c3w = cafe3_check(pkg)
        for e in c3w: print('[경고]', e)
        if c3b and day0 >= CAFE3_FROM: return False, '카페 원고 — ' + '; '.join(c3b[:3]), c3b
        for e in c3b: print('[경고·10/23 칸부터 막음]', e)
        fb = frame_check(pkg)
        if fb:
            sp = os.path.join(pkg, 'slot.txt')
            slot = open(sp, encoding='utf-8').read().strip()[:10] if os.path.exists(sp) else '9999'
            if slot >= FRAME_FROM: return False, '카페 틀 v2 어김 — ' + '; '.join(fb), fb
            print('[경고] 카페 틀 v2 어김(이 슬롯은 경고만):', '; '.join(fb))
    val, hits, n = score(text)
    lim = LIMIT if n >= 300 else LIMIT_SHORT
    if val <= lim: return True, f'AI 티 {val}(기준 {lim})', hits
    ok, who = editor_ok(pkg, files)
    if ok: return True, f'AI 티 {val}(기준 {lim}) — 편집 통과 {who}', hits
    return False, f'AI 티 {val}이 기준 {lim}을 넘는다' + (f' ({who})' if who else ''), hits


SCRIPT_NUM_PER_1000 = 92   # 지시는 ≤90이나 경쟁 자막 mOBsKBLWrN4가 91.4라 표본이 걸림 → 경쟁 최대(91.4)를 올림해 92. 경쟁 12편 중앙값 52 / 우리 중앙값 187 (longform/loop/speechcompare.py, 2026-10-04)
SCRIPT_MULTI_NUM_PCT = 20  # 숫자 2개 이상 문장 비율: 경쟁 중앙값 11%·최대 20% / 우리 40%


def signed_say(ep):
    """10/29 PD(today.md 요청, H-4 옛 판 say_v1 수정이 서명까지 간 일): 녹음 원고 = script.md.edit.json say_sha와 바이트가 같은 say_v<N>.txt.
    (경로, 문제) — 서명에 say_sha가 있는데 같은 파일이 없으면 (None, 이유). 서명·say_sha가 없는 옛 편만 번호가 가장 큰 say_v<N>.txt
    ('say_v2.signed_1015.txt' 같은 보관본은 원고가 아님 — 옛 숫자만 뽑는 정렬은 이것을 21015번으로 골랐다)."""
    import hashlib
    says = [f for f in glob.glob(os.path.join(ep, 'say_v*.txt')) if re.fullmatch(r'say_v\d+\.txt', os.path.basename(f))]
    try: want = (json.load(open(os.path.join(ep, 'script.md.edit.json'), encoding='utf-8')).get('say_sha') or '').lower()
    except Exception: want = ''
    if want:
        for f in says:
            if hashlib.sha256(open(f, 'rb').read()).hexdigest() == want: return f, ''
        return None, f"script.md.edit.json say_sha {want[:8]}…와 같은 say_v*.txt 없음 — 서명 뒤 원고가 바뀜(편집 재서명 필요)"
    says.sort(key=lambda x: int(re.sub(r'\D', '', os.path.basename(x))))
    return (says[-1], '') if says else (None, 'say_v*.txt 없음')


def script_src(p):
    """편 폴더면 voice.json, 녹음 전 편(H-2 10/14)은 voice.json이 없으니 서명된 say_v*.txt(signed_say, 말 줄만)."""
    if not os.path.isdir(p): return p
    f, _ = signed_say(p)
    vj = os.path.join(p, 'voice.json')
    if os.path.exists(vj):
        # 11/17 editor(backlog ①): H-5 재계산으로 say_v2 20줄이 바뀌었는데 voice.json(옛 녹음)을 재서 옛 숫자로 판정했다 — 서명된 원고가 녹음보다 새것이면 원고를 잰다.
        if f and os.path.getmtime(f) > os.path.getmtime(vj):
            sys.stderr.write(f'[원고가 녹음보다 새것] {os.path.basename(f)}를 잰다(voice.json은 재녹음 전 옛 판)\n'); return f
        return vj
    # 11/17 editor: 녹음·say_v 둘 다 없는 첫 서명 전 편(KOSPI-1)은 없는 voice.json을 열다 죽었다 → script.md 말 줄
    sm = os.path.join(p, 'script.md')
    return f or (sm if os.path.exists(sm) else vj)


def script_text(p):
    """편 폴더(voice.json)·voice.json·자막 json3·일반 텍스트에서 말하는 글만 뽑는다."""
    p = script_src(p)
    if p.endswith('.json3'):
        d = json.load(open(p, encoding='utf-8'))
        return ' '.join(''.join(s.get('utf8', '') for s in e.get('segs', [])) for e in d.get('events', []) if e.get('segs')).replace(chr(10), ' ')
    if p.endswith('.json'):
        v = json.load(open(p, encoding='utf-8'))
        # 'say'는 숫자를 한글로 풀어 읽은 줄('이백오십팔만 원')이라 숫자가 0개로 세졌다(10/13 R-1·G-1 0.0/1,000) → 숫자 그대로인 'text'
        return ' '.join(l.get('text') or l['say'] for s in v['sections'] for l in s['lines'])
    if p.endswith('.md'):   # script.md는 말하는 줄('- ')만 — (화면:)·[자막:] 줄은 읽지 않는다(10/19)
        return '\n'.join(re.sub(r'\s*\(재사용[^)]*\)', '', l[2:]) for l in open(p, encoding='utf-8').read().splitlines() if l.startswith('- '))
    return open(p, encoding='utf-8').read()


def script_lines(p, field='text'):
    """말 줄 목록(줄 번호를 붙여 보고하려고). voice.json은 text(숫자 그대로) 또는 say(실제 읽는 글), 텍스트는 빈 줄 뺀 줄."""
    p = script_src(p)
    if p.endswith('.json'):
        v = json.load(open(p, encoding='utf-8'))
        return [l.get(field) or l.get('text') or l['say'] for s in v['sections'] for l in s['lines']]
    return [x.strip() for x in script_text(p).splitlines() if x.strip()]


# 벤치마크 루프 10/13(quality-gap-1013)·U6: 1위급 대본에 없는 말 습관 4개. 걸린 줄을 돌려준다.
_UNIT = {'조': 10**12, '억': 10**8, '천만': 10**7, '백만': 10**6, '만': 10**4, '천': 10**3}
_COMPOUND = re.compile(r'(\d[\d,]*(?:\.\d+)?)\s*(조|억|만)\s*(\d[\d,]*)\s*(천만|백만|억|만|천)?')
_ORD = re.compile(r'(첫|두|세|네|다섯|여섯|일곱)\s?번째|(첫|둘|셋|넷|다섯)째')
_TOC = re.compile(r'(볼게요|보겠습니다|볼까요|알아볼게요|알아보겠습니다|살펴볼게요|살펴보겠습니다)')
_DISC = re.compile(r'법이\s?바뀐\s?(?:건|게)\s?아니|자문이\s?아닙|투자\s?권유|권하는\s?(?:건|게)\s?아니|사라거나\s?팔라는|추천이\s?아니|책임지지\s?않|참고용')  # A40 면책 문장
_TAG = re.compile(r'\{[^}]*\}|\[[^\]]*\]|(이미지|그림|장면|슬라이드)\s?\d|(?<![A-Za-z&])(?!A4|A3|B5|G7|G20)[A-Z]\d{1,2}(?![\d.])')  # 종이·회의 이름은 꼬리표 아님


_TTSMARK = re.compile(r'\[pause(?:\s+(?:short|long))?\]')   # Chirp 3 HD 쉼 표시 — 읽히지 않는다
_BUNIRAMYEON = re.compile(r'분이라면')
_LIMITW = re.compile(r'기록상|이\s?기록에서는|자료에\s?없|자료에\s?나오지\s?않|확인되지\s?않')
# A80(11/8 editor, SDLddQ49ZR4 2:17·8:27): 숫자 없는 상상 유도 장면 · A81(18:07): 공유 부탁 — 끝은 구독 1줄만 · A45 재발 '무대부터 정하겠습니다'·'숫자가 많았으니까요'
_IMAGINE = re.compile(r'상상해\s?(?:보시죠|보세요|보겠습니다|볼게요|봅시다)')  # '떠올려 보세요'는 회상 안내라 뺌(S-1 98행 오탐)
_SHARE = re.compile(r'(?:먼저|꼭|주변에|가족에게|부모님께)?\s?(?:보내\s?(?:주세요|드리세요)|공유해\s?(?:주세요|보세요|드리세요))')
_A45 = re.compile(r'부터\s?정하겠습니다|부터\s?정할게요|숫자가\s?많았으니까요|짧게\s?짚을게요|하나\s?더\s?짚을게요|다음\s?장에서\s?볼게요')
# A86(11/12 benchmark-loop, quality-gap-1112 ②1·registry A-52): 첫 40초(약 280자)에 단서·방법·시리즈 소개·예고 2줄 이상(J-1 4줄 → 34초 0.33).
_A86 = re.compile(r'뒤에서|이따가|끝까지\s?보시면|이렇게\s?봅니다|(?:두|세|네)\s?가지(?:도|를)?\s?(?:볼|짚|살펴|알아)|짚어\s?볼게요|시리즈|차례로|하나씩|찾아봅니다|셉니다')
_PREVIEW = re.compile(r'(차례로|하나씩|순서대로)\s?(답해|살펴|알아|짚어)\s?(볼게요|보겠습니다|드릴게요)|조금\s?(뒤에|이따|있다가)\s?(볼게요|보겠습니다|말씀드릴게요)')


def screen_titles(p):
    """편 폴더 screen_text.txt의 판 제목([scenes.N.data.title]) 목록. 없으면 []."""
    f = os.path.join(p, 'screen_text.txt') if os.path.isdir(p) else ''
    if not f or not os.path.exists(f): return []
    return [l.split('] ', 1)[1].strip() for l in open(f, encoding='utf-8') if re.match(r'\[scenes\.\d+\.data\.title\] ', l)]


# A48(10/21 editor): 화면 자막에 우리 작업 메모가 샌 것(H-3 '(calc2 §2) — 말에 쓰지 않음'·'(T-1 사실표 L12)' 7곳) — 자막은 script.md [자막: …]에서 그대로 붙는다.
_MEMO = re.compile(r'calc\d?(_out)?\s?§|사실표\s?[A-Z]?\d|말에\s?쓰지\s?않|facts\.txt|\[[A-Z]\d{1,2}\]|DRAFT|TODO')


def screen_memos(p):
    """편 폴더 screen_text.txt에서 작업 메모가 든 화면 글자 줄. 코드에서 뽑은 줄([*.tsx])은 뺀다."""
    f = os.path.join(p, 'screen_text.txt') if os.path.isdir(p) else ''
    if not f or not os.path.exists(f): return []
    return [l.strip() for l in open(f, encoding='utf-8') if l.startswith('[scenes.') and _MEMO.search(l)]


def _tail_unit(head, tail):
    """'12억 6천'의 천은 천만, '2조 3천'의 천은 천억, '12억 5,580'은 만 — 말에서 생략된 단위(12/18 전엔 6천원으로 셈)."""
    if head in ('억', '조'):
        if tail == '천': return _UNIT[head] // 10
        if not tail: return _UNIT[head] // 10**4
    return _UNIT[tail] if tail else 1


def _sig(n):
    return len(str(int(round(n))).rstrip('0'))


def script_habits(lines, said=None, screen_titles=None):
    """[(검사, 줄 번호(1부터), 줄)] — 정밀 숫자 낭독·순번 3개 이상·말 목차 3연속·꼬리표 낭독.
    said: 실제 읽는 줄(voice.json say). text의 {F} 같은 표시는 say에서 빠지면 낭독이 아니라 꼬리표 검사는 said로 한다."""
    hits = []
    said = said if said and len(said) == len(lines) else lines
    for i, (l, sl) in enumerate(zip(lines, said), 1):
        prec = False
        for m in _COMPOUND.finditer(l):   # '39만 7천원'·'1억 1,087만'·'2,107만 8,535명'. '3억 5천만'처럼 유효숫자 2개는 둔다
            a = float(m.group(1).replace(',', '')) * _UNIT[m.group(2)]
            b = float(m.group(3).replace(',', '')) * _tail_unit(m.group(2), m.group(4))
            if m.group(2) in ('억', '조') and m.group(4) in ('천', '천만') and len(m.group(3)) == 1: continue   # 12/18 사장님 "필요한 숫자는 써야지!" — '12억 6천'(실거래 기사 'N억 N천만원')은 값 그대로 말한다. '1억 1,087만'·'39만 7천'은 그대로 막음
            if b < _UNIT[m.group(2)] and _sig(a + b) >= 3: prec = True
        if prec or any(len(x.replace(',', '')) >= 6 for x in re.findall(r'\d[\d,]{4,}', l)): hits.append(('정밀 숫자', i, l))
        if _TAG.search(_TTSMARK.sub('', sl)): hits.append(('꼬리표 낭독', i, sl))   # [pause short] 같은 Chirp 쉼 표시는 소리 안 남(10/20 editor, T-1 22건 오탐)
    ords = [(i, l, re.sub(r'\s', '', m.group(0))) for i, l in enumerate(lines, 1) for m in _ORD.finditer(l)]
    if len({o[2] for o in ords}) >= 3: hits += [('순번 나열', i, l) for i, l, _ in ords]
    run = []
    for i, l in enumerate(lines, 1):
        run = run + [(i, l)] if _TOC.search(l) else []
        if len(run) == 3: hits += [('말 목차', j, x) for j, x in run]
        elif len(run) > 3: hits.append(('말 목차', i, l))
    # A40(10/17 순돌이): 같은 면책 한 편 2번 이상(P-1 '법이 바뀐 건 아니에요' 2번·H-1 3줄·W-1 2줄), 끝 3줄 면책(A21·A23 재발 G-1·R-1·W-1) → 편당 1줄·끝 3줄 밖.
    seen = {}
    for i, l in enumerate(lines, 1):
        for m in _DISC.finditer(l): seen.setdefault(re.sub(r'\s', '', m.group(0)), []).append((i, l))
    for v in seen.values():
        if len(v) >= 2: hits += [('면책 반복', i, l) for i, l in v]
    n = len(lines)
    hits += [('끝 3줄 면책', i, l) for i, l in enumerate(lines, 1) if i > n - 3 and _DISC.search(l)]
    # 벤치마크 루프 10/19(quality-gap-1019 ③): A41 '…분이라면' 장 틀 반복(C-2 9줄·H-3 5줄) → 편당 4줄까지.
    sb = [(i, l) for i, l in enumerate(lines, 1) if _BUNIRAMYEON.search(l)]
    if len(sb) > 4: hits += [('A41 분이라면 반복', i, l) for i, l in sb]
    # A46 한계 낱말 되풀이('기록상' 3번 + '이 기록에서는') → 한계는 한 번 말하고 나머지는 화면 작은 줄로.
    lim = {}
    for i, l in enumerate(lines, 1):
        for m in _LIMITW.finditer(l): lim.setdefault(re.sub(r'\s', '', m.group(0))[:3], []).append((i, l))
    for v in lim.values():
        if len(v) >= 3: hits += [('A46 한계 낱말 반복', i, l) for i, l in v]
    # A43 예고 줄('질문 다섯 개에 차례로 답해 볼게요'·'조금 뒤에 볼게요'), A44 끝 '정리하면' 되풀이.
    hits += [('A43 예고 줄', i, l) for i, l in enumerate(lines, 1) if _PREVIEW.search(l)]
    hits += [('A80 상상 유도', i, l) for i, l in enumerate(lines, 1) if _IMAGINE.search(l) and not re.search(r'\d', l)]
    hits += [('A81 공유 부탁', i, l) for i, l in enumerate(lines, 1) if _SHARE.search(l) and re.search(r'영상|이\s?글', l)]
    acc, early = 0, []
    for i, l in enumerate(lines, 1):
        if acc > 280: break
        acc += len(re.sub(r'\s', '', l))
        if _A86.search(l): early.append((i, l))
    if len(early) >= 2: hits += [('A86 앞머리 예고 쌓기', i, l) for i, l in early]
    qt = [t for t in (screen_titles or []) if '?' in t or '？' in t]
    if len(qt) >= 5: hits.append(('A87 물음표 판', 0, f'판 제목에 ? {len(qt)}장 (5장 이상 — J-1 9장)'))
    sp = [(i, l) for i, l in enumerate(lines, 1) if re.search(r'[가-힣]', l)]
    if sp and A118_END.search(sp[-1][1]): hits.append(('A118 끝 줄 유보·면책', sp[-1][0], sp[-1][1]))
    hits += [('A45 빈 이음말', i, l) for i, l in enumerate(lines, 1) if _A45.search(l)]
    hits += [('A44 끝 정리하면', i, l) for i, l in enumerate(lines, 1) if i > n - 8 and re.match(r'\s*-?\s*(정리하면|정리해 보면|요약하면)', l)]
    # A47 같은 판 제목 3번 이상(C-2 '누구라면' 4장) — 판 제목은 그 판의 내용으로.
    from collections import Counter
    for t, c in Counter(screen_titles or []).items():
        if c >= 3: hits.append(('A47 같은 판 제목', 0, f"'{t}' ×{c} (screen_text 판 제목)"))
    return sorted(hits, key=lambda h: h[1])


# 기준 리뉴얼 A-23(10/19): 말 한 줄 숫자 — NPR Training(Socolovsky) '오디오 대본은 문장에 숫자 하나면 보통 충분'·CDC 명확한 소통 지표 9번(꼭 필요한 숫자만).
#   1개 기본, 2개는 비교 말이 있을 때만, 3개 이상은 실패. '3억 5천만'처럼 한 값은 하나로 센다. ytlong gate가 10/23 공개분부터 쓴다.
_CMP = re.compile(r'보다|대신|에서\s?.*으로|vs|VS|차이')


def script_numbers(lines):
    """[(줄 번호, 줄)] — 숫자 3개+ 줄, 또는 비교 말 없이 숫자 2개인 줄."""
    out = []
    one = re.compile(r'(?:\d{4}\s*년\s*)?\d{1,2}\s*월\s*\d{1,2}\s*일|\d{4}\s*년\s*\d{1,2}\s*월'   # 날짜 하나 = 값 하나
                     r'|\d[\d,.]*\s*(?:조|억|천만|백만|만|천|백)(?:\s*\d[\d,.]*\s*(?:천만|백만|만|천|백|억)?)+')   # '6천8백'·'3억 5천만' = 값 하나
    for i, l in enumerate(lines, 1):
        x = one.sub(' N ', _COMPOUND.sub(' N ', re.sub(r'\d+(?:\s*[·,]\s*\d+)*\s*단지', 'DJ', NAME_ORD.sub('ORD', re.sub(r'S&P\s?500|NASDAQ\s?100|나스닥\s?100', 'IDX', l)))))   # 12/18 '선도지구 1차'의 차수도 이름(NAME_ORD)   # 10/21 지수 이름 속 숫자는 값이 아님(S&P500 = 이름) · 12/2 youtube-loop: '6단지'·'1·2·3단지'도 이름(목동 MD-1)
        n = len(re.findall(r'\d[\d,.]*', x)) + x.count(' N ')
        if n >= 3 or (n == 2 and not _CMP.search(l)): out.append((i, l))
    return out


# 12/18 사장님 "대본이 사람이 이해할 수 없는 숫자 나열" — BD-1 3장에 '먼저 뽑힌 단지 10%, 안 뽑힌 단지 6%' 꼴 퍼센트 짝이
# 6개 연달아(20줄 안) 나왔다. 줄마다 숫자 수(script_numbers)는 다 통과했는데, 듣는 사람은 짝을 몇 개 넘게 붙잡지 못한다.
# 잰 값(research/longform/loop/subs 경쟁 자막 14편, 문장=마침표·물음표로 자름, 퍼센트 값 2개 이상 문장, 연속 20문장 창의 최대):
#   0·0·1·1·1·2·2·3·4·4·5·5·5·6 → 중앙 2.5, 우리 BD-1 v1.7 = 6(경쟁 최대와 같음). 한도 = 중앙을 올림한 3.
#   (숫자 있는 문장 10문장 창 최대: 경쟁 중앙 6.5·최대 9, BD-1 6 — 이건 문제가 아니었다. 짝이 문제다.)
PAIR_PCT = re.compile(r'\d[\d,.]*\s*(?:%|퍼센트|프로)')
PAIR_WIN, PAIR_MAX = 20, 3


def pair_runs(lines):
    """[(시작 줄 번호, 창 안 퍼센트 짝 줄 수, 그 줄들)] — 연속 PAIR_WIN줄 안에 퍼센트 값 2개 이상 줄이 PAIR_MAX를 넘는 창(겹치는 창은 첫 창만)."""
    f = [len(PAIR_PCT.findall(l)) >= 2 for l in lines]
    out, i = [], 0
    while i < len(lines):
        w = [j for j in range(i, min(i + PAIR_WIN, len(lines))) if f[j]]
        if len(w) > PAIR_MAX:
            out.append((i + 1, len(w), [lines[j] for j in w])); i += PAIR_WIN
        else: i += 1
    return out


NS_FILE = os.path.join(HERE, 'data', 'not_spoken.json')

# 12/18 사장님(BD-1 v2.3 듣고): "순서가 뒤집힌단 말 이상하고, 먼저 뽑힌단지? 뽑히긴 뭘 뽑혀 아파트를 뭘 붙여봐 12억반쯤이 무슨말이야"
#   — 숫자 세기를 피하려고 사람이 안 쓰는 말로 돌려 쓴 것. 대본에 나오면 spoken_check(= aitell script·ytlong gate)에서 걸린다. 출처: 사장님 12/18.
OWNER_BAN = {
    '순서가 뒤집혀요(사장님 12/18)': (r'순서가\s*(?:뒤집|바뀌)|뒤집혀|뒤집힌|뒤집혔|뒤집히', "사실 그대로 — '그다음 해에는 선도지구가 안 된 단지가 더 올랐어요'"),
    '먼저·나중에·안 뽑힌 단지(사장님 12/18)': (r'(?:먼저|나중에|처음|안|못)\s*뽑힌', "'선도지구 단지'·'추가 선정 단지'·'선정되지 않은 단지'(대본 v2.7 — '1차·2차'도 헷갈린다, 사장님 12/18)"),
    # 12/18 코디네이터(BD-1 제목 '뽑힌 단지가 더 올랐을까?'·썸네일 '선도지구 뽑힌 곳·안 뽑힌 곳'·대본 '지정 대상으로 뽑혀야'): 지구·구역·대상 문맥과 뽑혀·뽑혔도 같은 말
    '아파트·단지·지구에 뽑히다(사장님 12/18)': (r'(?:단지|아파트|집|데|쪽|지구|구역|대상|곳)[이가은는도에]?(?:으로|로|에서|에)?\s*(?:[가-힣0-9]{1,6}\s){0,3}뽑[히혀혔힌힐]|뽑[힌힐]\s*(?:단지|아파트|집|데|쪽|곳|구역|지구)|(?<![가-힣])뽑히면|(?<![가-힣])뽑혔', "'선도지구 단지'·'선정되지 않은 단지'·'선도지구가 되면'·'선정된 구역'"),
    '다시 붙여 봤더니(사장님 12/18)': (r'붙여\s*(?:봤|보|본|놓|놨)', "'비교해 보니'"),
    '12억 반쯤(사장님 12/18)': (r'\d+\s*억\s*반', "실제 거래 금액 그대로 '14억 9천만 원'"),
    # 12/18 사장님 "어줍잖게 흉내내지 말고 정보만 잘 전달하면 되잖아, 말 더듬지도 말고" — 사람처럼 들리려 넣은 버릇
    '문장 첫 감탄사(사장님 12/18)': (r'(?:^|[.?!]\s+)(?:아|자|음|뭐|어|와)\s*,', '빼고 바로 사실'),
    '이렇게 보이잖아요(사장님 12/18)': (r'보이잖아요|이렇게\s*보이', '빼고 바로 사실'),
    '자문자답 ~냐 하면/~냐,(사장님 12/18)': (r'[가-힣]냐\s*(?:,|하면|면)', "질문 없이 답만 — '146곳 모두 올랐어요'"),
    '~가 아니라 ~에 가깝다(사장님 12/18)': (r'가\s*아니라[^.]{0,30}가깝|그러니까\s*이건', '사실 하나로'),
    # 12/18 사장님 "뭘 합치긴 합쳐" — 계산 과정을 말하지 말고 결과를 기간·장소·집으로
    #   12/18 코디네이터(카페 jdrate1218 '나눠 보면'·'모두 더하면'): 같은 종류라 셌다·나눠 보면·모두 더하면 추가. 카페는 readcheck가 이 목록을 그대로 쓴다
    '계산 과정 동사(사장님 12/18)': (r'합치면|합쳐서|통째로|세어\s*보|세어\s*봤|세니까|셌다|셌더니|끊어서|넣고\s*다시|나눠\s*보|모두\s*더하|다\s*더하면', "결과를 기간으로 — '발표하고 2년 동안 보면'"),
    # 12/18 사장님 "숫자로 셌다라는 말도 사람이 안 쓰는 말" — 세는 과정을 말하는 표현(쇼츠 ndg1s_oct '세어 봤어요·한 번만 셌고·따로 셉니다', md1s_count '센 값·센 거래', sn1s_peak '따로 골랐어요')
    #   카페 쪽 '계산 과정 동사'(셌다·셌더니·나눠 보면)와 겹치는 것: '셌'은 여기서 셌어요·셌고·셌습니다까지 넓게, '나눠 보'는 저쪽에만 둔다
    '세는 과정 말(사장님 12/18)': (r'셌|세었|센\s*(?:값|거래|건|곳|숫자|수|거|쪽|날)|셉니다|셀\s*때|따로\s*모아|거슬러\s*올라가\s*봤|줄\s*세우|(?:으로|로|별로|끼리)\s*나누면|따로\s*(?:세|셉|센|골랐|골라)|골라\s*봤|전부\s*세', "세는 과정 빼고 결과 숫자만 — '올해 신고가가 나온 곳은 369곳입니다'"),
    # 12/18 코디네이터(sn1s_half '세 배 조금 넘게'·ndg1s_oct '4월의 절반쯤'): 숫자+쯤 규칙이 '배 조금 넘게'와 '절반쯤·3분의 1쯤'을 못 잡았다 — 같은 규칙의 빈틈
    '어림 말 — 배 조금 넘게·절반쯤(사장님 12/18)': (r'(?:\d[\d,.]*|한|두|세|네|다섯|여섯|일곱|여덟|아홉|열)\s*배\s*(?:조금|좀|약간|살짝)\s*(?:넘|못|안\s*되|덜)|(?:절반|반|분의\s*[일이삼사오육칠팔구십한두세네]+)\s*(?:쯤|정도|가까이|남짓)', "사실표 값 그대로 — '3.07배'·'846건'"),
    # 12/18 사장님 "쯤은 뭐야, 제대로 정보 제공해야지" — 숫자는 사실표 값 그대로
    # 12/18 사장님(BD-1 끝 줄 '화요일 오전 11시 반에는 지수 투자 이야기입니다. 그때 뵙겠습니다'): "이런 건 지키지도 못할 거 약속 좀 하지 마" — 다음 영상 예고·일정 약속
    '다음 영상 예고·일정 약속(사장님 12/18)': (r'(?:[월화수목금토일]요일|오전\s*\d|오후\s*\d|다음\s*주)[^.?!\n]{0,25}(?:이야기|얘기|영상|편)|다음\s*(?:시간|영상|편|회)에|그때\s*(?:뵙|만나)|다음에\s*(?:또\s*)?(?:뵙|만나)|또\s*뵙겠', "빼기 — 끝은 사실 한 줄('기준과 출처는 설명란에 적어 뒀어요')"),
    '숫자+쯤·정도·가까이·약(사장님 12/18)': (r'\d[\d,.]*\s*(?:%|퍼센트|억|천만|천|만|원|건|곳|배|년|달|개월|㎡|명|호)?\s*(?:쯤|정도|가까이|남짓)|(?<![가-힣])약\s*\d|(?:한|두|세|네|다섯|여섯|일곱|여덟|아홉|열)\s*배\s*(?:쯤|정도|가까이|남짓|넘게)', "사실표 값 그대로 — '24.7%'·'2.9배'"),
    # 12/19 사장님(LEV-1 판 23 '20년을 들면 닷컴 붕괴나 금융위기를 지나간다'): "20년을 왜 들어?" — 보유를 '들다'로 쓴 말(대본·화면·제목 전부). 교육을 '들어야'는 안 걸림
    '보유를 들다로(사장님 12/19)': (r'(?:\d+\s*년|오래|계속|지금까지|그대로|길게|끝까지|언제부터)\s*(?:을|를|동안|간|씩)?\s*들(?:면|고|어도|었다면|었을|었던|던|수록|어야|었어|었는데|었나|면서)', "말은 '갖고 있으면·갖고 있었다면', 화면은 '보유하면·보유해도'"),
}


def owner_ban(lines):
    """[(말, 줄 번호, 줄, 바꿀 말)] — OWNER_BAN(사장님 12/18) 걸린 줄 + 바로 앞 문장 말을 짧게 되풀이한 문장('스무 건이에요. 스무 건이요', '한 곳도 없었어요. 한 곳도요')."""
    out = [(w, i, l, to) for w, (rx, to) in OWNER_BAN.items() for i, l in enumerate(lines, 1) if re.search(rx, l)]
    prev = ''
    for i, l in enumerate(lines, 1):
        for s in [x.strip() for x in re.split(r'(?<=[.?!])\s+', l) if x.strip()]:
            core = re.sub(r'(?:이요|요)?[.?!,]*$', '', s.split(',')[0]).strip()
            if prev and len(s) <= 20 and len(core) >= 2 and core in prev:
                out.append(('같은 말 바로 되풀이(사장님 12/18)', i, l, '되풀이 빼기'))
            prev = s
    return out


# 12/18 코디네이터 '관문 구멍 막기': OWNER_BAN(쯤·정도·가까이·세는 과정·예고 등)은 대본(script)·롱폼(ytlong)에만 걸려 있었고,
#   쇼츠 올리기 길목(ytupload.upload·c1clips_up·m1clips_up·w1g1clips_up·b45swap)은 gate_text(AI 티 점수)만 봐서 제목·설명·말·자막이 그대로 나갔다(ndg1s_oct 12/17).
#   → 길목에서 제목·설명 줄 + props의 모든 글(말 text·say, 칸, 질문, 답)에 owner_ban을 돌린다. 편집 통과(FIREMAP_EDITOR_OK)로도 못 넘긴다(사장님 금지 말).
#   끝맺음 분포(script_endings)는 말 줄에만 잰다 — 근거가 사람 영상 자막이라 설명란 글에는 대지 않는다. 40문장 안 되는 쇼츠는 그 규칙대로 기록만.
_PATHLIKE = re.compile(r'^(?:https?://\S+|[\w./\\:-]+\.(?:wav|mp3|mp4|png|jpe?g|webp|json|ts|tsx|svg))$', re.I)


def props_texts(props):
    """props(JSON) 안의 사람이 보거나 듣는 글 전부 → [(어디, 글)]. 파일 경로·주소는 뺀다."""
    out = []
    def walk(x, at):
        if isinstance(x, str):
            s = x.strip()
            if s and not _PATHLIKE.match(s) and re.search(r'[가-힣0-9]', s): out.append((at, s))
        elif isinstance(x, dict):
            for k, v in x.items(): walk(v, f'{at}.{k}' if at else str(k))
        elif isinstance(x, list):
            for i, v in enumerate(x): walk(v, f'{at}[{i}]')
    walk(props, '')
    return out


def props_spoken(props):
    """props scenes[].lines[].text — 말 줄(끝맺음 분포용)."""
    return [l.get('text', '') for s in (props or {}).get('scenes', []) for l in s.get('lines', []) if isinstance(l, dict) and l.get('text')]


def cover_check(cover, mp4=None, props=None):
    """→ (ok, [메시지], [(이름, 글)]). 12/18 구멍: 표지 PNG 글자를 금지 말 관문이 안 봤다(md1s_count v1 표지 '4%쯤·센 값',
    sn1s_half v1 표지 '3억 남짓·세 배 조금 넘게'가 v2 업로드 직전까지 upload.json에 걸려 있었음).
    ① 표지가 이번 mp4보다 먼저 만든 파일이면 막는다(옛 판 프레임 표지 — OCR이 못 읽는 글자도 여기서 걸림).
    ② 윈도우 OCR(ko)로 표지 글자를 읽어 OWNER_BAN에 넘길 글로 돌려준다. 못 읽으면 막는다(못 본 표지를 통과시키지 않음)."""
    if not cover: return True, [], []
    if not os.path.exists(cover): return False, [f'표지 파일 없음: {cover}'], []
    msgs = []
    if mp4 and os.path.exists(mp4) and os.path.getmtime(cover) + 1 < os.path.getmtime(mp4):
        import datetime as _dt
        f = lambda x: _dt.datetime.fromtimestamp(os.path.getmtime(x)).strftime('%m-%d %H:%M')
        msgs.append(f'표지가 이번 영상보다 먼저 만든 파일: {os.path.basename(cover)} {f(cover)} < {os.path.basename(mp4)} {f(mp4)} — 새 mp4 프레임으로 표지를 다시 뽑는다')
    msgs += still_cover_problems(cover, mp4, props)
    if HERE not in sys.path: sys.path.insert(0, HERE)
    import coverocr
    t, t_ns = coverocr.read_text(cover)
    if t is None: return False, msgs + [f'표지 글자를 읽지 못함(윈도우 OCR ko): {os.path.basename(cover)} — 읽을 수 있을 때 다시'], []
    if props:   # 잘린 자막 OCR 신호(말 줄 중간부터 시작하는 줄)
        sp = props_spoken(props); fixed = [x for _, x in props_texts(props) if x not in sp]
        part = coverocr.partial_lines(coverocr.read_lines(cover) or [], sp, fixed)
        if part: msgs.append(f'표지에 반쯤 잘린 자막(말 줄 중간부터): {part[:2]} — covergrab.py --still로 다시 뽑는다')
    return (not msgs), msgs, [('표지 글자', t), ('표지 글자(빈칸 뺌)', t_ns)]


def still_cover_problems(cover, mp4=None, props=None):
    """12/18 진행 담당 지시 '쇼츠 표지 기본은 --still': 세로(높이>너비) 표지는 covergrab.py --still이 만든 것만 받는다.
    근거 파일 <표지>.json의 mode가 still이고, mp4가 이번 mp4와 같은 파일·같은 시각(±2초)이어야 한다.
    (12/18 ndg1s_oct '달은 42곳이었어요'·md1s_count '…건으로 줄었어요' — 영상 프레임 표지는 자막이 쉬지 않고 떠 있어 늘 잘린 조각이 걸릴 수 있다.)
    가로 표지(롱폼 썸네일)는 보지 않는다."""
    try:
        from PIL import Image
        w, h = Image.open(cover).size
    except Exception as e:
        return [f'표지 크기를 못 읽음: {e}']
    if h <= w: return []
    side = cover + '.json'
    if not os.path.exists(side): return [f'쇼츠 표지가 still 표지가 아님(근거 {os.path.basename(side)} 없음) — py -3.12 work/covergrab.py <편> --still --at 초']
    try: m = json.load(open(side, encoding='utf-8'))
    except Exception as e: return [f'표지 근거 파일을 못 읽음: {e}']
    out = []
    if not str(m.get('mode', '')).startswith('still'): out.append(f"쇼츠 표지가 still 표지가 아님(mode={m.get('mode')}) — covergrab.py --still로 다시")
    if mp4 and os.path.exists(mp4):
        if os.path.basename(str(m.get('mp4', ''))) != os.path.basename(mp4): out.append(f"표지가 다른 mp4에서 나옴: {m.get('mp4')} ≠ {os.path.basename(mp4)}")
        elif abs(float(m.get('mp4_mtime') or 0) - os.path.getmtime(mp4)) > 2: out.append('표지를 뽑은 뒤 mp4가 다시 만들어짐 — 표지를 다시 뽑는다')
    return out


# 12/18 진행 담당: sn1s_peak 설명 '0.94억였습니다'(편집 검수에서 잡힘) — 받침 있는 숫자·단위 뒤 '였'·'예요'는 틀린 조사(→ 이었·이에요).
#   숫자 바로 뒤(단위 한두 글자까지)만 본다 — '먹였다'·'속였다'처럼 받침 뒤 '였'이 맞는 낱말은 숫자 뒤에 오지 않는다.
DIGIT_BATCHIM = {'0': True, '1': True, '2': False, '3': True, '4': False, '5': False, '6': True, '7': True, '8': True, '9': False}   # 영·일·이·삼·사·오·육·칠·팔·구
NUM_JOSA_RX = re.compile(r'(\d[\d,.]*)\s?((?:[가-힣]\s?){0,3}?)(였|예요|예여|여서)')   # '1억 원였어요'처럼 단위 사이 빈칸도


def _batchim(ch):
    return 0xAC00 <= ord(ch) <= 0xD7A3 and (ord(ch) - 0xAC00) % 28 != 0


def num_josa(text):
    """→ [(틀린 조각, 고칠 말)]. 받침 있는 숫자·단위 뒤에 '였'·'예요'가 붙은 곳."""
    out = []
    for m in NUM_JOSA_RX.finditer(text or ''):
        num, unit, j = m.groups(); unit = unit.replace(' ', '')
        last = unit[-1] if unit else num.rstrip('.,')[-1]
        bat = _batchim(last) if unit else DIGIT_BATCHIM.get(last, False)
        if bat: out.append((m.group(0), num + unit + {'였': '이었', '예요': '이에요', '예여': '이에요', '여서': '이어서'}[j]))
    return out


def upload_owner_gate(title, desc, props=None, cover=None, mp4=None):
    """→ (ok, [메시지]). 쇼츠 올리기 길목용: 제목·설명·props 글·표지 글자(OCR) 전부에 OWNER_BAN, 말 줄에 끝맺음 분포.
    cover를 주면 표지가 mp4보다 먼저 만든 파일인지도 본다(cover_check)."""
    items = [('제목', title)] + [(f'설명 {i}줄', l) for i, l in enumerate((desc or '').splitlines(), 1) if l.strip()]
    if props: items += [(f'props {a}', s) for a, s in props_texts(props)]
    josa = [(a, bad, fix) for a, s in items for bad, fix in num_josa(re.sub(r'https?://\S+', ' ', s))]   # 표지 OCR은 글자가 흔들려 빼고 제목·설명·말·자막만
    cov_ok, cov_msgs, cov_items = cover_check(cover, mp4, props)
    items += cov_items
    items = [(a, re.sub(r'https?://\S+', ' ', s)) for a, s in items]
    hits = [(w, i, s, to) for w, (rx, to) in OWNER_BAN.items() for i, (_, s) in enumerate(items, 1) if re.search(rx, s)]
    msgs = [f'사장님 금지 말 [{w}] {items[i - 1][0]}: {l[:90]} → {to}' for w, i, l, to in hits]
    if props:   # 같은 말 되풀이는 이어지는 말 줄에서만 잰다(칸·질문·장면 이름은 순서가 없다)
        sp = props_spoken(props)
        rep = [h for h in owner_ban(sp) if h[0].startswith('같은 말 바로 되풀이')]
        msgs += [f'사장님 금지 말 [{w}] 말 {i}줄: {l[:90]} → {to}' for w, i, l, to in rep]
        hits = hits + rep
        eb, info = script_endings(sp)
        msgs += [f'끝맺음 분포 걸림: {x}' for x in eb] + [f'[기록] {x}' for x in info]
        hits = hits or eb
    if josa:
        msgs += [f'숫자 뒤 조사 틀림 {a}: {bad} → {fix}' for a, bad, fix in josa]
        hits = hits or josa
    msgs = cov_msgs + msgs
    ok = (not hits) and cov_ok
    return ok, (msgs if not ok or msgs else ['사장님 금지 말(제목·설명' + ('·말·자막' if props else '') + ('·표지' if cover else '') + ') — 통과'])


# 12/18 사장님 "요 자가 어색한 부분들도 있는데, 유튜브 비슷한 주제들 보고 한국말 좀 연구해봐" — v2.5는 말 줄 93%가 '~어요'로 끝났다.
#   근거: data/endings_1218.json(research/longform/loop/endings_1218.py) — 사람 목소리 부동산 분석 영상 10편(최근 1년, 자막 2,914문장)의 문장 끝 분포.
#   막는 것: 갈래마다 경쟁 최대 넘음 · 습니다·죠·그 밖 해요·…요 합계가 경쟁 최소 아래 · 같은 끝 최대 연속과 …요 최대 연속이 경쟁 최대 넘음.
#   물음 최소(2.4%)는 막지 않음(사장님 12/18 자문자답 금지가 먼저). 명사 끝·고요 최소는 자동 자막 끊김에 흔들려 기록만. 40문장 안 되는 대본(쇼츠)은 기록만.
ENDINGS_FILE = os.path.join(HERE, 'data', 'endings_1218.json')
END_CATS = ['습니다', '거든요', '는데요', '고요', '죠', '잖아요', '요(그 밖 해요)', '다(반말·글말)', '물음', '명사·그 밖']
END_YO = {'거든요', '는데요', '고요', '죠', '잖아요', '요(그 밖 해요)'}
END_MIN = ('습니다', '죠', '요(그 밖 해요)', 'yo_share')
END_NMIN = 40


def end_cat(s):
    """문장 끝 갈래 — endings_1218.py cat()과 같은 셈."""
    s = s.strip()
    if s.endswith('?'): return '물음'
    w = re.sub(r'[.!,…\s"\'」』)]+$', '', s)
    if re.search(r'(니다|니까)$', w): return '습니다'
    if w.endswith('거든요'): return '거든요'
    if w.endswith('데요'): return '는데요'
    if w.endswith('고요'): return '고요'
    if re.search(r'(죠|지요)$', w): return '죠'
    if w.endswith('잖아요'): return '잖아요'
    if w.endswith('요'): return '요(그 밖 해요)'
    if w.endswith('다'): return '다(반말·글말)'
    return '명사·그 밖'


def script_endings(lines):
    """→ (막을 것 [메시지], 기록 [메시지]). 말 줄을 문장으로 끊어 끝 갈래 비율·같은 끝 연속을 경쟁 10편 범위와 맞댄다."""
    if not os.path.exists(ENDINGS_FILE): return [], ['endings_1218.json 없음 — 끝맺음 분포 못 잼']
    d = json.load(open(ENDINGS_FILE, encoding='utf-8'))
    S = [x.strip() for l in lines for x in re.split(r'(?<=[.?!])\s+', _TTSMARK.sub('', l)) if len(x.strip()) > 1]
    c = [end_cat(x) for x in S]
    n = len(c)
    if not n: return [], []
    sh = {k: 100 * c.count(k) / n for k in END_CATS}
    sh['yo_share'] = sum(sh[k] for k in END_YO)
    run = best = 1; yr = yb = 0; bk = c[0]
    for i, k in enumerate(c):
        if i and k == c[i - 1]:
            run += 1
            if run > best: best, bk = run, k
        elif i: run = 1
        yr = yr + 1 if k in END_YO else 0; yb = max(yb, yr)
    rng = d['share_range']
    info = [f"끝맺음 {n}문장: " + ' · '.join(f"{k} {sh[k]:.0f}%" for k in END_CATS if sh[k] >= 0.5) + f" · …요 합계 {sh['yo_share']:.0f}% · 같은 끝 최대 연속 {best}({bk}) · …요 연속 {yb}"]
    bad = []
    for k in END_CATS + ['yo_share']:
        nm = '…요 합계' if k == 'yo_share' else k
        if sh[k] > rng[k]['max'] + 1e-9: bad.append(f"{nm} {sh[k]:.1f}% > 경쟁 최대 {rng[k]['max']}%")
        if k in END_MIN and sh[k] < rng[k]['min'] - 1e-9: bad.append(f"{nm} {sh[k]:.1f}% < 경쟁 최소 {rng[k]['min']}%")
    if best > d['max_run_same']['max']: bad.append(f"같은 끝 {best}문장 연속({bk}) > 경쟁 최대 {d['max_run_same']['max']}")
    if yb > d['yo_max_run']['max']: bad.append(f"…요 {yb}문장 연속 > 경쟁 최대 {d['yo_max_run']['max']}")
    if n < END_NMIN:
        info += [f'{n}문장 — {END_NMIN}문장 안 돼 기록만: ' + x for x in bad]; bad = []
    return bad, info


def spoken_check(lines):
    """10/19 사장님 '대본에 쓰는 단어도 AI 티를 벗어야 해. 사람이 구어체로 쓰지 않는 단어를 막 쓰잖아.'
    work/data/not_spoken.json(근거 longform/spoken-words-1019.md: 사람 자막 134편 vs 우리 68편 + 58세 심사관 2명).
    → (금지 걸림 [(말, 줄 번호, 줄, 바꿀 말)], 과다 경고 [메시지]). 따옴표·「」 인용과 terms(법·제도 이름, 상품명) 안은 안 센다."""
    if not os.path.exists(NS_FILE): return [], []
    d = json.load(open(NS_FILE, encoding='utf-8'))
    ex = [re.compile(x) for x in d.get('except_rx', [])] + [re.compile(re.escape(t)) for t in d.get('terms', []) if t]
    def mask(l):
        for rx in ex: l = rx.sub(lambda m: ' ' * len(m.group(0)), l)
        return l
    ml = [mask(l) for l in lines]
    hits = []
    for w, v in d.get('ban', {}).items():
        rx = re.compile(v['rx'])
        hits += [(w, i, lines[i - 1], v['to']) for i, l in enumerate(ml, 1) if rx.search(l)]
    hits += owner_ban(lines)
    warn, E = [], sum(len(l.split()) for l in lines)
    for w, v in d.get('over', {}).items():
        n = sum(len(re.findall(v['rx'], l)) for l in ml)
        cap = max(1, -(-v['human'] * v.get('cap_x', 3) * E // 1000))
        if n > cap: warn.append(f"'{w}' {n}번 — 이 길이면 사람 자막 기준 {int(cap)}번까지 → {v['to']}")
    return sorted(hits, key=lambda h: h[1]), warn


# 12/18 사장님 BD-1 v2.3 "먼저 뽑힌 단지? 뽑히긴 뭘 뽑혀 아파트를" — 원인: 숫자 밀도 관문이 '선도지구 1차'의 1을 값으로 세서
#   대본이 '1차'를 '먼저 뽑힌 단지'로 돌려 썼다(script.md 8줄). 이름에 붙은 차수('1차·2차'·'1기 신도시')는 값이 아니라 이름이라 세지 않는다.
#   가격 '12억 6천'은 값 하나다(script_numbers는 10/19부터 그렇게 셌고, 밀도는 숫자 둘로 셌다 — 같은 기준 하나로).
#   기준(92/1,000·20%)은 그대로. 세는 대상만 바로잡는다.
NAME_ORD = re.compile(r'(?<![\d.,])\d{1,2}(?:\s*[·,]\s*\d{1,2})*\s*차(?![이례])|(?<![\d.,])\d\s*기\s*신도시')
PRICE_ONE = re.compile(r'\d[\d,.]*\s*(?:조|억|만)\s*\d[\d,.]*\s*(?:천만|백만|천|만|억)?')


def num_mask(text):
    """값이 아닌 숫자(지수 이름·이름 속 차수)는 지우고, 가격 한 값('12억 6천')은 'N' 하나로 — 밀도·줄 숫자 세기 공통."""
    text = re.sub(r'S&P\s?500|NASDAQ\s?100|나스닥\s?100', 'IDX', text)
    text = NAME_ORD.sub('ORD', text)
    return PRICE_ONE.sub('N', text)


def _count_nums(s):
    return len(re.findall(r'\d[\d,.]*', s)) + len(re.findall(r'(?<![A-Za-z])N(?![A-Za-z])', s))


def script_check(text):
    """(통과 여부, 숫자/1000단어, 숫자 2개 이상 문장 %, 문장 수, 메시지 목록). speechcompare.py와 같은 식."""
    # 12/3 youtube-loop: 지수 이름 속 숫자(S&P500·나스닥100)는 값이 아님 — script_numbers(10/21)와 같은 기준 하나. 두 지수를 견주는 편(SN-1)이 이름만으로 104/1,000 걸림
    W = max(1, len(text.split()))           # 낱말 수는 원문으로
    text = num_mask(text)                   # 12/18: 이름 속 차수는 빼고, 가격 한 값은 하나로(num_mask)
    sents = [x.strip() for x in re.split(r'(?<=[.?!])\s+', text) if len(x.strip()) > 3]
    per = _count_nums(text) * 1000 / W
    multi = 100 * sum(_count_nums(s) >= 2 for s in sents) / max(1, len(sents))
    bad = []
    # 12/18 사장님 "필요한 숫자는 써야지!" — 숫자 개수(밀도·숫자 2개 문장 %)는 기록만 하고 막지 않는다.
    #   이 상한을 피하려고 '1차'를 '먼저 뽑힌 단지'로 돌려 쓰는 이상한 말이 생겼다(BD-1 v2.3). 막는 결함은 짝 숫자 몰림(pair_runs) 하나.
    #   per·multi는 그대로 돌려줘서 main이 기록으로 찍는다.
    # 10/16 사장님 "이상한 단위 할 푼 리 이런 건 쓰지 말아야 할 거고" — 할·푼·리 비율 말과 억·조 뒤 소수 둘째 자리(20.00억)는 금지.
    for m in re.finditer(r'(\d|[일이삼사오육칠팔구십한두세네])\s*할(?![인부머])|\d\s*푼|\d+\.\d{2}\s*[억조]', text):
        bad.append(f'이상한 단위 "{m.group(0)}" — 할·푼·리 대신 %·"10명 중 1명", 억은 "20억"·"23억 8천만원"처럼')
    # A-26: 단정·보장 표현(법 조항 빌려 씀) — 대본도 막는다
    for w, x in assert_check(text): bad.append(f'단정·보장 표현 "{w}" — {x}')
    for w, x in buyby_check(text): bad.append(f'매수 시점으로 읽히는 말 "{w}" — {x} → 「갖고 있던 사람이 받는다」처럼(RULES 309)')
    # A-20 보탬(경고): 비율을 말로 할 때는 "10명 중 1명" 꼴(CDC 위험 소통·Galesic·Gigerenzer 2009) — 막지 않음
    pc = len(re.findall(r'\d+(?:\.\d+)?\s*%|퍼센트', text))
    if pc >= 5: print(f'[경고] 말에 % {pc}번 — 비율은 "10명 중 1명"처럼 자연 빈도로, 비교할 땐 분모를 같게(A-20)')
    # S-소리(10/21 editor, PD 10/20 찬성 — 경고만): '그 안이면·안이었·안이에요'는 받아쓰기에서 '아니면·아니었'으로 들림(H-2 3:7·5:14, J-1 198)
    for m in re.finditer(r'[^.!?\n]{0,20}\s안이(?:면|었|에요|예요|라면)[^.!?\n]{0,10}', text):
        print(f'[경고·소리] "{m.group(0).strip()}" — "아니…"로 들려 뜻이 뒤집힘, "그렇다면"·"그 값 안에 들었"처럼')
    return not bad, per, multi, len(sents), bad


def gate_text(text, ok_flag=False):
    """유튜브 제목·설명, 쿠팡 문구 같은 짧은 글용."""
    val, hits, n = score(text)
    lim = LIMIT if n >= 300 else LIMIT_SHORT
    if val <= lim or ok_flag: return True, f'AI 티 {val}(기준 {lim})' + (' — 편집 통과' if val > lim else ''), hits
    return False, f'AI 티 {val}이 기준 {lim}을 넘는다', hits


def refuse(msg, hits):
    print('올리지 않는다:', msg)
    for h in hits[:10]: print('   ', h)
    print('  고친 뒤 다시 올리거나, 편집자가 보고 py -3.12 work/aitell.py pass <묶음> <편집자> 를 남긴다.')


def thumb_check(lines):
    """썸네일 글자 A30(자릿수 물음표)·A31(큰 글 소수점, 이율 % 빼고)·A33(문서 단서 꼬리) — 남 29장 중 0·1·1장."""
    bad = []
    for l in lines:
        if re.search(r'\?[,.]?\?{2,}|\d\?{2,}|\?{2,}[,.]\d|[?]{1,},[?]{3}', l): bad.append(f'A30 자릿수까지 물음표로 가림: {l} — 말로(이만큼·이것)')
        for m in re.finditer(r'[-−+]?\d+\.\d+\s*(세|%|배|년|억|만)', l):
            if not re.search(r'(연|금리|이율)\s*$', l[:m.start()]): bad.append(f'A31 계산기 소수점 "{m.group(0)}": {l} — "77세쯤"·"3분의 1"로, 정확한 값은 설명란')
        if re.search(r'\((잠정|추정|확정|세전|세후|기준)\)|중앙값?|평당\s*중앙|\d{4}[.\-/]\d{1,2}[.\-/]\d{1,2}\s*[~–-]|출처', l):
            bad.append(f'A33 문서 단서 꼬리: {l} — 설명란으로')
        if re.search(r'(\d{4}\s*[년.]\s*)?\d{1,2}\s*월(\s*\d{1,2}\s*일)?\s*기준|\d{1,2}[./]\d{1,2}\s*기준', l):
            bad.append(f'A52 날짜 기준 꼬리(알약 속 "(10월 6일 기준)"): {l} — 기준일은 설명란으로')
    return bad


def thumb_warn(lines):
    """A65(10/27 thumb-gap-1027): 윗줄 가운뎃점 나열 — 우리 롱폼 6/7, 경쟁 상위 0/16. 경고만(막지 않음)."""
    out = []
    if lines and len(re.findall(r'\s[·ㆍ・]\s|[·ㆍ・]', lines[0])) >= 2:
        out.append(f'A65 윗줄 가운뎃점 나열: {lines[0]} — 문장 한 줄이나 꼬리표 하나로(남 상위 0/16)')
    # A120(12/2 thumb-gap-1202 ③): 주황 줄 어미 '-았나?/었나?/됐나?/왔나?' — NDG-1·NDX-1·CC-1·MD-1 4편 연속. 바로 앞 편과 같은 어미 피하기
    for l in lines:
        if re.search(r'(?:았|었|였|됐|왔|났|갔|겼|렸)나\s*\?\s*$', l):
            out.append(f'A120 어미 "-았나?" 틀: {l} — 4편 연속 같은 틀(NDG-1~MD-1), 바로 앞 편 주황 줄 어미와 다르게')
    # A121: 위 작은 줄 표본 크기 자랑('실거래 3만 8천 건') — 큰 글 숫자와 다툼, 표본 크기는 설명란·영상 안
    if len(lines) >= 2 and re.search(r'\d[\d,]*\s*(?:만|천)?\s*(?:\d+\s*천\s*)?(?:건|곳|명|개\s*단지)', lines[0]):
        out.append(f'A121 위 줄 표본 크기: {lines[0]} — 건수는 설명란·영상 안으로(A111 변형)')
    return out


def thumb_relative(lines):
    """A88(11/14 thumb-gap-1114 ③)·A101(11/20 thumb-gap-1120): 상대 시점 — 썸네일은 몇 년 노출되니 박힌 해로.
    11/20 경고→막힘(editor, benchmark-loop 지시): 경고로 두 번 나감(K-1 '작년 9월 vs 올해 9월'·KOSPI-1 k1_d '올해만 23번 나왔다').
    A101 'N년 전'(SQ-1 '15년 전 달러로 1억' — 내년엔 16년 전). 같은 줄에 네 자리 연도가 있으면 통과."""
    out = []
    for l in lines:
        m = re.search(r'올해|작년|이번\s*달|지난\s*달|최근|요즘|\d+\s*년\s*전', l)
        if m and not re.search(r'\d{4}', l):
            out.append(f'{"A101" if "전" in m.group(0) else "A88"} 상대 시점 "{m.group(0)}": {l} — "2025년 9월 vs 2026년 9월"·"2011년 달러로"처럼 박힌 해로')
    return out


def script_warn(text):
    """A93·A94(11/16 genre-gap-1116 ③, editor): 대본 경고만(막지 않음)."""
    out = []
    # A93 비유 갈아타기: 한 편에 비유 2개 이상. 숫자 환산('100주로 치면')은 비유가 아니라 뺀다
    sim = [m.group(0).strip() for m in re.finditer(r'\S*로\s*치면|떠올려\s*보|[와과]\s*같습니다', text)
           if not re.match(r'[\d,.]+|예로', m.group(0).strip())]   # '앞에서 든 예로 치면'은 계산 되부르기(S-1 11/16)
    if len(sim) >= 2: out.append(f'A93 비유 {len(sim)}번({", ".join(sim[:4])}) — 비유는 한 편에 하나, 끝에선 그 하나만 다시')
    # A94 권유 꼬리: 설명 끝이 투자 권유
    for m in re.finditer(r'[^.?!\n]{0,25}(?:게\s*맞습니다|편이\s*낫습니다|사\s*모으세요|사세요)', text):
        out.append(f'A94 권유 꼬리 "{m.group(0).strip()}" — "…였어요/…예요" 사실로 끝내기')
    # A104(11/22 genre-gap-1122 ③): 형용사로 객관을 주장 — 출처 자막으로 대신
    for m in re.finditer(r'[^.?!\n]{0,15}객관적[^.?!\n]{0,10}', text):
        out.append(f'A104 "객관적" 자기 평가 "{m.group(0).strip()}" — 형용사 대신 출처 자막')
    # A105: 앞 숫자를 감탄으로 되받기('와 정말 크네요'·'…늘어난 거네요'·'…큰 돈이죠') — 새 정보 0
    for m in re.finditer(r'(?:^|[.?!\n]\s*)((?:와[,\s]+)?[^.?!\n]{0,20}(?:크네요|차이가\s*나네요|큰\s*돈이죠|거네요))', text):
        out.append(f'A105 맞장구 되받기 "{m.group(1).strip()}" — 지우거나 다음 정보로')
    return out


def main(a):
    global SKIP
    SKIP = '--skip-list' in a
    a = [x for x in a if x != '--skip-list']
    if not a: print(__doc__ or open(__file__, encoding='utf-8').read().split('import')[0]); return 0
    if a[0] == 'text':
        val, hits, n = score(' '.join(a[1:]), SKIP); print(f'AI 티 {val} ({n}자)'); [print('  ', h) for h in hits]; return 0
    if a[0] == 'thumb':
        bad = thumb_check(a[1:]) + thumb_relative(a[1:])
        for w in thumb_warn(a[1:]): print('  [경고]', w)
        if not bad: print('썸네일 글자 A30·A31·A33·A52·A88·A101 통과 (A32 그리다 만 화면은 눈으로)'); return 0
        print('썸네일 글자 AI 티'); [print('  ', b) for b in bad]; return 5
    if a[0] == 'script':
        ok, per, multi, n, bad = script_check(script_text(a[1]))
        print(f'[기록] 대본 숫자 {per:.1f}/1,000단어(경쟁 최대 91·중앙 52) · 숫자 2개 이상 문장 {multi:.0f}%(경쟁 최대 20%) · 문장 {n} — 12/18부터 막지 않음(사장님 "필요한 숫자는 써야지!")')
        print('대본 금지(할·푼·리·단정 표현 등) — ' + ('통과' if ok else '실패'))
        pr = pair_runs(script_lines(a[1]))
        print(f'짝 숫자 몰림(pair_runs, 20줄 안 퍼센트 짝 줄 {PAIR_MAX}개까지) — ' + ('통과' if not pr else f'{len(pr)}곳 걸림'))
        for s, k, ls in pr: print(f'   {s}줄~ {k}개: ' + ' / '.join(x[:30] for x in ls))
        ok = ok and not pr
        for b in bad: print('  ', b)
        if not ok: print('  숫자·사실 문장은 바꾸지 않는다: 말에는 숫자 하나·반올림, 정확한 값은 화면 자막으로 옮긴다.')
        habits = script_habits(script_lines(a[1]), script_lines(a[1], 'say'), screen_titles(a[1]))
        habits += [('A48 화면에 작업 메모', 0, m) for m in screen_memos(a[1])]
        print('말 습관(정밀 숫자·순번 3개↑·말 목차 3연속·꼬리표 낭독·A40 면책 반복/끝 3줄·A41 분이라면 5줄↑·A43 예고·A44 끝 정리·A46 한계 낱말 3번↑·A47 같은 판 제목 3장↑·A48 화면 작업 메모) — ' + ('통과' if not habits else f'{len(habits)}건 걸림'))
        for k, i, l in habits: print(f'   [{k}] {i}줄: {l[:70]}')
        if habits: print('  정밀 숫자는 말로 반올림(정확값은 화면), 순번·목차는 질문 한 줄로, 꼬리표는 말에서 지운다, 면책은 편당 1줄·끝 3줄 밖, 한계 말은 한 번만, 판 제목은 그 판 내용으로.')
        eb, ei = script_endings(script_lines(a[1]))
        print('끝맺음 분포(data/endings_1218.json, 사람 부동산 영상 10편 범위, 사장님 12/18) — ' + ('통과' if not eb else f'{len(eb)}건 걸림'))
        for x in ei: print('   [기록]', x)
        for x in eb: print('   [걸림]', x)
        if eb: print('  ~어요만 잇지 말고 습니다·죠·거든요·고요를 섞는다. 사실·숫자는 그대로, 끝맺음과 이음말만.')
        ok = ok and not eb
        sp, over = spoken_check(script_lines(a[1]))
        print('구어 아닌 말(data/not_spoken.json, 10/19) — ' + ('통과' if not sp else f'{len(sp)}줄 걸림'))
        for w, i, l, to in sp: print(f'   [{w} → {to}] {i}줄: {l[:70]}')
        for x in over: print('   [경고·많이 씀]', x)
        if sp: print('  사람 자막에 거의 안 나오는 말이다. 바꿀 말로 고치되 숫자·사실은 그대로. 법·제도 이름·상품명이면 not_spoken.json terms에 그 이름을 더한다.')
        for w in script_warn(script_text(a[1])): print('   [경고]', w)
        return 0 if ok and not habits and not sp else 6
    if a[0] == 'spoken':   # 카페 묶음·아무 글: 구어 아닌 말만(10/19). 발행 관문(gate)에는 안 넣음 — 글로 쓰는 말과 말로 하는 말은 다르다
        tot = 0
        for p in a[1:]:
            t = pkg_text(p)[0] if os.path.isdir(p) else script_text(p)
            sp, over = spoken_check([x for x in t.splitlines() if x.strip()])
            tot += len(sp)
            print(f'{p} — 구어 아닌 말 ' + ('통과' if not sp else f'{len(sp)}줄'))
            for w, i, l, to in sp: print(f'   [{w} → {to}] {l.strip()[:70]}')
            for x in over: print('   [경고·많이 씀]', x)
        return 5 if tot else 0
    if a[0] == 'gate':
        ok, msg, hits = gate_pkg(a[1])
        if ok: print(msg); return 0
        refuse(msg, hits); return 4
    if a[0] == 'commaday':
        n, tot = comma_day(a[1])
        cap = cafe_slots_per_day() // 2   # D-22(10/19): 쉼표 제목은 하루 칸 절반 이하
        print(f'{a[1]} 카페 쉼표 제목 {tot - n}/{tot}편 — ' + ('통과' if tot - n <= cap else f'걸림(하루 {cap}편까지)')); return 0 if tot - n <= cap else 5
    if a[0] == 'sameday':
        over, endbad = sameday_check(a[1])
        for x in over + endbad: print('걸림:', x)
        for x in sameday_warn(a[1]): print('경고:', x)
        print(f'{a[1]} 같은 날 칸 검사 — ' + ('통과' if not (over or endbad) else f'숫자 겹침 {len(over)}건·끝말 {len(endbad)}건'))
        return 5 if (over or endbad) else 0
    if a[0] == 'frame':
        bad = frame_check(a[1], strict=True)
        if not bad: print('카페 틀 v2 통과', a[1]); return 0
        print('카페 틀 v2 어김', a[1]); [print('  ', b) for b in bad]; return 5
    if a[0] == 'cafe3':   # 10/22: D-17 글자 수(경고)·상대 날짜·A53(막음) — 날짜 상관없이 다 보인다
        tot = 0
        for p in a[1:]:
            b, w = cafe3_check(p); tot += len(b)
            print(f'{p} — 막을 것 {len(b)} · 경고 {len(w)}')
            for x in b: print('   [막음]', x)
            for x in w: print('   [경고]', x)
        return 5 if tot else 0
    if a[0] == 'cafe1127':   # 11/27: 끝 독자 질문(11/28 칸부터 막음)·A114 첫 문장·2주 안 제목 끝 6어절(경고) — 날짜 상관없이 다 보인다
        tot = 0
        for p in a[1:]:
            eq, ab, tt = endq_check(p), a114_check(p), title_tail_check(p); tot += len(eq)
            print(f'{p} — 끝 질문 {len(eq)} · A114 {len(ab)} · 제목 뼈대 {len(tt)}')
            for x in eq: print('   [막음] 끝 독자 질문:', x)
            for w, x in ab: print(f"   [경고] A114 '{w}': {x}")
            for i, t in tt: print(f'   [경고] 제목 끝 6어절 = {i} "{t}"')
        return 5 if tot else 0
    if a[0] == 'scope':
        sc, why = scope_check(a[1])
        print(f'카페 주제 범위: {sc}', a[1]); why and print('  ', why)
        return 5 if sc == '밖' else 0
    if a[0] == 'aibrief':
        bad = aibrief_check(a[1])
        if not bad: print('AI 브리핑 구조 통과', a[1]); return 0
        print('AI 브리핑 구조 빠짐', a[1]); [print('  ', b) for b in bad]; return 5
    if a[0] == 'pass':
        who = a[2] if len(a) > 2 else 'editor'
        import datetime
        val, _, _ = score(pkg_text(a[1])[0])
        open(os.path.join(a[1], OK_FILE), 'w', encoding='utf-8').write(
            f'{who} {datetime.datetime.now():%Y-%m-%d %H:%M} · 그때 점수 {val}\n')
        print('편집 통과 표시', a[1]); return 0
    if a[0] == 'scan':
        rows = []
        for p in a[1:]:
            if os.path.isdir(p) and os.path.exists(os.path.join(p, 'order.txt')):
                val, hits, n = score(pkg_text(p)[0], SKIP); rows.append((val, n, p, hits))
        rows.sort(reverse=True)
        for val, n, p, hits in rows: print(f'{val:6} {n:5}자 {os.path.basename(os.path.dirname(p))}  {"; ".join(hits[:3])[:110]}')
        if rows:
            vs = sorted(r[0] for r in rows)
            print(f'묶음 {len(vs)} · 중앙 {vs[len(vs)//2]} · 상위 25% {vs[int(len(vs)*0.75)]} · 기준 {LIMIT} 넘는 것 {sum(v > LIMIT for v in vs)}')
        return 0
    p = a[0]
    if os.path.isdir(p):
        text, files = pkg_text(p)
    else:
        text = open(p, encoding='utf-8').read()
    val, hits, n = score(text, SKIP)
    lim = LIMIT if n >= 300 else LIMIT_SHORT
    print(f'AI 티 {val} (기준 {lim}, {n}자) — {"넘음" if val > lim else "통과"}')
    for h in hits: print('  ', h)
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(main(sys.argv[1:]))
