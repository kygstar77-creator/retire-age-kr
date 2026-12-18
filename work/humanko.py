# 사람이 실제로 쓰는 말인지 대조한다 — 서술 짝(목적어·주어 + 서술어, 꾸미는 말 + 명사)마다 사람 글에서 쓰이는지 잰다(2026-12-19).
# 사장님 12/19: "제발 한국어 알아서 제대로 사람이 쓰는 말로 해 주면 안 될까, 왜 항상 AI처럼 써?"
#   지적된 말('20년을 들면 닷컴 붕괴를 지나간다'·'숫자로 셌다'·'먼저 뽑힌 단지'·'두 해를 통째로 합치면'·'순서가 뒤집힌다')을
#   하나씩 금지어(aitell.OWNER_BAN)로 더해 왔지만, 문장을 쓰는 쪽이 사람 글과 대조하지 않으니 다음 어색한 말은 못 막는다.
#   py -3.12 work/humanko.py <편 폴더|카페 묶음|글 파일>        → 걸린 문장 표(원문·짝·근거 수·대안), 걸리면 종료코드 1
#   py -3.12 work/humanko.py text "<문장>"                       → 한 문장
#   py -3.12 work/humanko.py index                               → 로컬 말뭉치 색인 다시 만들기(renderlock을 거친다)
#   py -3.12 work/humanko.py calibrate                           → 기준값 다시 잡기(사장님 지적 문장 vs 경쟁 자막 표본) → research/criteria/humanko_calib.json
# 재는 곳 두 군데(합이 근거 수):
#   (가) 로컬 말뭉치 — 경쟁 채널 받아쓰기(longform/breakdown·ep/*/raw/tx_*·yt/*) + 네이버 상위 블로그 표본(research/*/bench_raw). 우리 글은 뺀다.
#   (나) 네이버 통합검색(모바일) 1페이지 — 짝이 든 구절을 따옴표로 찾고, 문서마다 같은 짝(어간)이 나오는지 센다. 우리 카페·블로그·사이트 문서는 뺀다.
#        요청 사이 4~6초, 결과는 work/.humanko/naver.json에 둔다(git 무시). 막히면(짧은 응답) 그 회차는 더 묻지 않는다.
# 판정: 근거 수 ≤ T 인 짝이 하나라도 있는 문장을 막는다. T는 calibrate가 정한다(손으로 짓지 않음 — registry.md A-humanko).
#   못 잰 짝(검색 막힘)은 '확인 안 함'으로 따로 적고, 강제 편이면 막는다(못 본 것을 통과시키지 않는다).
# 고치지는 않는다 — 걸린 짝과 같은 목적어·주어에 사람들이 실제로 붙이는 서술어를 대안으로 보여 준다. 고치는 일은 편 담당.
import os, re, sys, json, time, glob, html, random, pickle, hashlib, datetime, subprocess, urllib.parse
from collections import Counter, defaultdict
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, 'research')
CACHE = os.path.join(HERE, '.humanko')                       # git 무시(.gitignore) — 남의 글 조각이 들어 있다
NAVER_CACHE = os.path.join(CACHE, 'naver.json')
INDEX = os.path.join(CACHE, 'local_index.pkl')
CALIB = os.path.join(R, 'criteria', 'humanko_calib.json')    # 기준값과 표본 집계(숫자만, 남의 문장은 안 넣음)
LAST_REQ = os.path.join(CACHE, 'last_req.txt')
GAP = (4.0, 6.0)                                             # 요청 간격(초). 블로그탭은 연달아 40번이면 막힌다(naver-scrape-limits 9/24), 3초 간격 28편은 됐다
UA = 'Mozilla/5.0 (Linux; Android 14; SM-S918N) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Mobile Safari/537.36'
OWN = ('kygstar7777', 'cafe.naver.com/firemap', '31789001', 'firemap.kr', 'kygstar77-creator')   # 우리 글(AI가 쓴 글)은 근거에서 뺀다
OWN_TEXT = ('파이어맵',)

# ── 빼는 말 ──
# 서술어: 무엇에든 붙는 말이라 짝으로 재면 뜻이 없다(이다·있다·하다…). 보조 용언(VX: -고 있다·-어 보다)은 품사로 뺀다.
LIGHT = {'이다', '아니다', '있다', '없다', '하다', '되다', '같다', '그렇다', '이렇다', '저렇다', '어떻다', '않다', '못하다', '싶다', '말다',
         # 12/19 기준 잡기 1회차에서 경쟁 자막 오탐으로 나온 것: 문법처럼 붙는 말(에 대한·를 위한·를 통해·에 따라·에 걸쳐)과 무엇에든 붙는 보다·가다·오다
         '대하다', '관하다', '위하다', '통하다', '따르다', '의하다', '비하다', '걸치다', '보다', '가다', '오다'}
# 의존 명사: 혼자 뜻이 없는 말(것·수·때…). 숫자가 붙은 단위(20년·12곳)는 '#년'처럼 남긴다.
FUNC_NNB = {'것', '수', '때', '거', '데', '줄', '적', '바', '뿐', '등', '중', '듯', '만큼', '따름', '터', '셈', '김', '대로', '채', '척', '체', '양', '지', '게', '건', '걸', '번', '만', '리', '법', '참', '뻔', '나름'}
# 자리·정도 명사: '다음에·후에는·정도·사이에서·뒤에서·안쪽으로'처럼 때·자리를 말하는 명사는 어떤 서술어와도 붙는다(1회차 오탐).
POS_NOUNS = {'다음', '후', '전', '뒤', '앞', '안', '밖', '위', '아래', '사이', '중간', '정도', '이후', '이전', '동안', '때문', '이상', '이하', '미만', '쪽',
             '안쪽', '바깥', '직후', '직전', '당시', '순간', '경우', '사실', '대신', '나름', '마당', '가운데', '속', '옆', '끝', '처음', '시간상', '중', '내내', '내',
             '근처', '부근', '무렵', '즈음', '언저리', '주변'}   # 자리 명사(3곳 실행: '고점 근처에 산'을 살다로 읽어 걸림 — 근처는 어느 서술어에도 붙는다)
TIME_NOUNS = {  # 때 명사(3곳 첫 실행에서 '4월에 앞질렀어요'·'해에는 선정되지'·'하루에 산'처럼 자연스러운 문장이 걸림): 때는 어떤 서술어에도 붙는다
             '해', '봄', '여름', '가을', '겨울', '올해', '작년', '내년', '올가을', '오늘', '어제', '내일', '지금', '그날', '날', '하루', '초', '말', '중순', '초순', '하순', '연말', '연초'}
TIME_NUM = {'#년', '#월', '#일', '#시', '#분', '#초', '#주', '#개월', '#시간', '#분기', '#년대'}   # '#년·에'·'#월·에'도 때 — 단 '#년·을 + 들다'(사장님 지적)처럼 을·이 짝은 잰다
# 짝으로 재는 조사: 격 조사(을·이·로·에·에서·와·에게)와 주제(은·도·만, 서술어 바로 앞일 때만). 까지·부터·처럼·보다는 무엇에든 붙어 뺀다(1회차 오탐 '비행기까지 봅니다').
CORE_REL = {'을', '이', '은', 'Z', '로', '에', '에서', '와', '에게'}
# 오탐 사전 — 고유명사·공식 용어·지명은 짝의 앞말로 재지 않는다(사람 글에 드문 것은 말이 어색해서가 아니라 낱말이 드물어서).
#   말: 빼는 이유. kiwi에 고유명사(NNP)로 넣어 쪼개지지 않게 한다.
EXEMPT = {
    '선도지구': '국토교통부 공식 용어(노후계획도시 정비 선도지구) — 낱말 자체가 드물다',
    '코픽스': '은행연합회 공식 지표(COFIX) 이름',
    '분당': '지명', '일산': '지명', '평촌': '지명', '산본': '지명', '중동': '지명',
    '나스닥': '지수·거래소 이름', '나스닥100': '지수 이름', '코스피': '지수 이름', '코스닥': '지수 이름',
    '실거래가': '국토교통부 공식 자료 이름(실거래가 공개시스템)',
}

# ── kiwi ──
_KIWI = None
def kiwi():
    global _KIWI
    if _KIWI is None:
        from kiwipiepy import Kiwi
        _KIWI = Kiwi()
        for w in EXEMPT: _KIWI.add_user_word(w, 'NNP', 0)
    return _KIWI

# ── 문장 ──
_STAMP = re.compile(r'\[\d{1,2}:\d{2}(?::\d{2})?\]|\(\d{1,2}:\d{2}\)|^\s*\d{1,2}:\d{2}(?::\d{2})?\s', re.M)
def sentences(text):
    text = _STAMP.sub(' ', text.replace('​', ' ').replace('\xa0', ' '))
    out = []
    for line in text.splitlines():
        line = line.strip().lstrip('-#>*•·|').strip()
        if not line or line.startswith('[gemini') or line.startswith('http'): continue
        for s in re.split(r'(?<=[.?!…])\s+', line):
            s = s.strip()
            if len(re.sub(r'[^가-힣]', '', s)) >= 4: out.append(s)
    return out

# ── 서술 짝 뽑기 ──
REL = {'을': '을', '를': '을', 'ᆯ': '을', '이': '이', '가': '이', '께서': '이', '은': '은', '는': '은', 'ᆫ': '은', '도': '은', '만': '은',
       '에': '에', '에서': '에서', '로': '로', '으로': '로', '와': '와', '과': '와', '하고': '와', '랑': '와', '이랑': '와',
       '에게': '에게', '한테': '에게', '부터': '부터', '까지': '까지', '보다': '보다', '처럼': '처럼'}
NOUNS = ('NNG', 'NNP', 'NNB', 'NR', 'SN', 'SL', 'SH', 'NP', 'XR')

def _pred_at(toks, i):
    """i가 서술어 시작이면 (lemma, 끝 토큰 번호, 시작 토큰 번호) — VV/VA 또는 명사+하다/되다(XSV·XSA)."""
    t = toks[i]
    if t.tag.startswith('VV') or t.tag.startswith('VA'):
        return t.form + '다', i, i
    if t.tag in ('NNG', 'XR') and i + 1 < len(toks) and toks[i + 1].tag.startswith(('XSV', 'XSA')) and toks[i + 1].start == t.start + t.len:
        j = i; head = t.form
        while j - 1 >= 0 and toks[j - 1].tag == 'NNG' and toks[j - 1].start + toks[j - 1].len == toks[j].start:   # 붙어 쓴 복합어(재건축되다)
            j -= 1; head = toks[j].form + head
        return head + toks[i + 1].form + '다', i + 1, j
    return None

def _noun_head(toks, j):
    """j(명사 끝)에서 거꾸로 붙어 쓴 명사 덩어리 → (앞말 정규형, 시작 토큰, 품사) 또는 None."""
    t = toks[j]
    if t.tag == 'XSN' and j > 0: j -= 1; t = toks[j]           # -들·-쯤 같은 접미사는 앞 명사로
    if t.tag not in NOUNS and t.tag != 'SW': return None
    if t.tag in ('NP',): return None
    if t.tag == 'NNB' or (t.tag == 'NNG' and len(t.form) == 1) or t.tag == 'SW':
        if j > 0 and toks[j - 1].tag in ('SN', 'NR') and toks[j - 1].start + toks[j - 1].len == t.start:
            k = j - 1
            while k - 1 >= 0 and toks[k - 1].tag in ('SN', 'NR') and toks[k - 1].start + toks[k - 1].len == toks[k].start: k -= 1
            return '#' + t.form, k, 'NUM'
        if t.tag == 'NNB' and t.form in FUNC_NNB: return None
    if t.tag in ('SN', 'NR'): return None                     # 숫자만
    if t.tag == 'SW': return None
    k = j; form = t.form
    while k - 1 >= 0 and toks[k - 1].tag in ('NNG', 'NNP', 'XR', 'XPN') and toks[k - 1].start + toks[k - 1].len == toks[k].start:
        k -= 1; form = toks[k].form + form
        if toks[k].tag == 'XPN': break
    tag = 'NNP' if any(toks[x].tag in ('NNP', 'SL', 'SH') for x in range(k, j + 1)) else t.tag
    return form, k, tag

def _span_end(s, pos):
    m = re.search(r'\s', s[pos:])
    return len(s) if not m else pos + m.start()

def _eoj_start(s, pos):
    m = s.rfind(' ', 0, pos)
    return 0 if m < 0 else m + 1

# ── 형태소 분석이 틀린 것 바로잡기(코디 12/19: 3곳 실행 표에서 확인된 오류) ──
# ① '9%를'을 '%'+'르'+'ㄹ'로, '9%는'을 '늘다'로 읽는다 → '%'를 미리 의존명사로 못박는다(kiwi pretokenized).
_PT = lambda s: [(m.start(), m.end(), 'NNB') for m in re.finditer('%', s)]
def tok(x):
    return kiwi().tokenize(x, pretokenized=_PT)
# ② '20년을 들어도'·'20년 들었을 때'를 듣다(ㄷ 불규칙)로 읽는다. 기간을 '들고 있다'는 들다다. '1시간을 들어야'(교육을 듣다)는 맞게 읽은 것이라 시간은 넣지 않는다.
HOLD_ARGS = {'#년', '#개월', '#달', '#주', '#일', '#년간'}
# ③ '1,947세대가 사는'(살다)을 사다로 읽는다. 사는 사람·집이 주어면 살다다.
RESIDENT = {'세대', '가구', '사람', '명', '주민', '가족', '인구', '분', '가구원', '세입자', '입주민', '집주인', '노인', '#세대', '#가구', '#명'}
def _fix_lemma(lemma, arg, rel):
    if lemma == '듣다' and arg in HOLD_ARGS and rel in ('을', 'Z', '은'): return '들다'
    if lemma == '사다' and arg in RESIDENT and rel in ('이', 'Z', '은'): return '살다'
    return lemma

def pairs(s, toks=None):
    """문장 → [{'key','arg','rel','pred','kind','q','tag'}]. kind 'arg' = 앞말+조사+서술어, 'mod' = 꾸미는 서술어+명사."""
    toks = toks if toks is not None else tok(s)
    out = []
    i = 0
    while i < len(toks):
        p = _pred_at(toks, i)
        if not p: i += 1; continue
        lemma, end, start = p
        # (1) 앞말: 서술어 앞으로 조사 붙은 명사 둘까지(부사 둘까지 건너뜀)
        j = start - 1; got = 0; skipped = 0
        while j >= 0 and got < 2:
            t = toks[j]
            if t.tag in ('MAG', 'MAJ') and skipped < 2: j -= 1; skipped += 1; continue
            rel = None; jj = j
            if t.tag.startswith('J') and t.tag not in ('JKG', 'JC'):
                parts = []
                while jj >= 0 and toks[jj].tag.startswith('J') and toks[jj].tag not in ('JKG', 'JC'):
                    parts.insert(0, toks[jj].form); jj -= 1
                rel = REL.get(parts[0])
                if rel is None: break
            elif (t.tag in NOUNS or t.tag in ('XSN', 'SW')) and got == 0:
                rel = 'Z'                                      # 조사 없이 붙은 명사('20년 보유하면')
                if toks[start].start - (t.start + t.len) < 1: break   # 띄어 쓰지 않았으면 복합어 일부
            else:
                break
            h = _noun_head(toks, jj)
            if not h: break
            arg, k, tag = h
            q0 = _eoj_start(s, toks[k].start); q1 = _span_end(s, toks[end].start)
            q = s[q0:q1] if len(s[q0:q1].split()) <= 3 else (s[q0:_span_end(s, toks[k].start)] + ' ' + s[_eoj_start(s, toks[start].start):q1])
            lm = _fix_lemma(lemma, arg, rel)
            out.append({'kind': 'arg', 'arg': arg, 'rel': rel, 'pred': lm, 'tag': tag, 'q': q.strip(' ,."\''), 'key': f'{arg}\t{lm}', 'nth': got})
            got += 1
            j = k - 1
            if rel == 'Z': break
        # (2) 꾸미는 말: 서술어 + 관형 어미(ETM) + 바로 뒤 명사
        if end + 2 < len(toks) and toks[end + 1].tag == 'ETM':
            h = None; n = end + 2
            if toks[n].tag in ('NNG', 'NNP', 'NNB', 'SL'):
                m = n
                while m + 1 < len(toks) and toks[m + 1].tag in ('NNG', 'NNP') and toks[m + 1].start == toks[m].start + toks[m].len: m += 1
                h = _noun_head(toks, m)
            if h and h[2] != 'NUM':
                noun, k, tag = h
                q0 = _eoj_start(s, toks[start].start); q1 = _span_end(s, toks[m].start)
                out.append({'kind': 'mod', 'arg': noun, 'rel': 'mod', 'pred': lemma, 'tag': tag, 'q': s[q0:q1].strip(' ,."\''), 'key': f'{lemma}\t{noun}'})
        i = end + 1
    return out

def measurable(p):
    """재는 짝인가 — 가벼운 서술어·고유명사·사전 말은 뺀다."""
    if p['kind'] == 'mod': return False        # 꾸미는 짝(뽑힌 단지)은 1회차에서 사장님 문장(근거 9)과 경쟁 문장을 못 갈랐다 — 색인에만 둔다
    if p['pred'] in LIGHT: return False
    if p['rel'] not in CORE_REL or (p['rel'] == '은' and p.get('nth', 0) > 0): return False
    if p['arg'].lstrip('#') in POS_NOUNS or p['arg'] in POS_NOUNS: return False
    if (p['arg'] in TIME_NUM or p['arg'] in TIME_NOUNS) and p['rel'] in ('에', 'Z', '은'): return False   # '해에는'은 빼고 '두 해를 합치면'(을)은 잰다
    if p['tag'] in ('NNP', 'SL', 'SH'): return False
    if p['arg'] in EXEMPT or p['arg'].lstrip('#') in EXEMPT: return False
    if len(p['arg'].lstrip('#')) == 0: return False
    return True

def rel_ok(a, b):
    """조사 비교 — 같으면, 또는 은·는·도(주제)와 조사 없음은 을·이와도 맞는다(조사가 격을 가린다)."""
    if a == b: return True
    core = {'을', '이'}
    for x, y in ((a, b), (b, a)):
        if x in ('은', 'Z') and (y in core or y in ('은', 'Z')): return True
    return False

# ── (가) 로컬 말뭉치 ──
def corpus_files():
    fs = []
    for pat in ('longform/breakdown/*_transcript.txt', 'longform/ep/*/raw/tx*.txt', 'yt/UC*.txt', 'yt/*_*.txt'):
        fs += [(f, 'sub') for f in glob.glob(os.path.join(R, pat))]
    for pat in ('*/bench_raw/*.txt', '*/bench/*.txt'):
        fs += [(f, 'blog') for f in glob.glob(os.path.join(R, pat)) if not any(o in os.path.basename(f) for o in OWN)]
    return sorted(set(fs))

PARSE_VER = 2   # 분석 규칙이 바뀌면 올린다 — 색인을 다시 만든다(2: '%' 뒤 조사·듣다/들다·사다/살다 바로잡기)
def _sig(fs):
    h = hashlib.sha1(f'v{PARSE_VER}|'.encode())
    for f, k in fs: h.update(f'{f}|{os.path.getsize(f)}|{int(os.path.getmtime(f))}'.encode('utf-8', 'replace'))
    return h.hexdigest()

def build_index(quiet=False):
    fs = corpus_files()
    idx = {'sig': _sig(fs), 'files': [(os.path.relpath(f, R), k) for f, k in fs], 'arg': {}, 'mod': {}, 'nsent': 0}
    A, M = defaultdict(lambda: defaultdict(Counter)), defaultdict(Counter)
    kw = kiwi(); t0 = time.time()
    for fi, (f, kind) in enumerate(fs):
        try: text = open(f, encoding='utf-8', errors='replace').read()
        except OSError: continue
        ss = sentences(text); idx['nsent'] += len(ss)
        for s, toks in zip(ss, tok(ss)):
            for p in pairs(s, toks):
                if p['kind'] == 'arg': A[p['key']][p['rel']][fi] += 1
                else: M[p['key']][fi] += 1
        if not quiet and fi % 100 == 0: print(f'  색인 {fi}/{len(fs)} · {time.time() - t0:.0f}초', flush=True)
    idx['arg'] = {k: {r: dict(c) for r, c in v.items()} for k, v in A.items()}
    idx['mod'] = {k: dict(v) for k, v in M.items()}
    os.makedirs(CACHE, exist_ok=True)
    with open(INDEX + '.tmp', 'wb') as fp: pickle.dump(idx, fp)
    os.replace(INDEX + '.tmp', INDEX)
    return idx

_IDX = None
def index():
    """색인을 읽는다. 말뭉치 파일이 바뀌었으면 renderlock을 잡고 다시 만든다(kiwi로 수천 파일 — 노트북 부하)."""
    global _IDX
    if _IDX is not None: return _IDX
    fs = corpus_files(); sig = _sig(fs)
    if os.path.exists(INDEX):
        try:
            with open(INDEX, 'rb') as fp: idx = pickle.load(fp)
            if idx.get('sig') == sig: _IDX = _prep(idx); return _IDX
        except Exception: pass
    sys.path.insert(0, HERE)
    from renderlock import render_lock
    print('humanko: 로컬 말뭉치 색인을 새로 만든다(renderlock)…', flush=True)
    with render_lock('humanko 색인', wait_min=120):
        _IDX = _prep(build_index())
    return _IDX

def _prep(idx):
    by_arg, by_noun = defaultdict(lambda: defaultdict(Counter)), defaultdict(Counter)
    for k, rels in idx['arg'].items():
        a, p = k.split('\t')
        for r, fc in rels.items(): by_arg[a][r][p] += sum(fc.values())
    for k, fc in idx['mod'].items():
        p, n = k.split('\t'); by_noun[n][p] += sum(fc.values())
    idx['by_arg'], idx['by_noun'] = by_arg, by_noun
    return idx

def local_count(p, skip_file=None):
    idx = index()
    if p['kind'] == 'mod':
        fc = idx['mod'].get(p['key'], {})
        return sum(n for f, n in fc.items() if f != skip_file)
    rels = idx['arg'].get(p['key'], {})
    n_arg = sum(n for r, fc in rels.items() if rel_ok(r, p['rel']) for f, n in fc.items() if f != skip_file)
    fc = idx['mod'].get(f"{p['pred']}\t{p['arg']}", {})                 # 꾸미는 꼴로 붙은 것도 같은 짝(naver_count와 같은 잣대)
    return n_arg + sum(n for f, n in fc.items() if f != skip_file)

# ── (나) 네이버 통합검색 1페이지 ──
class Blocked(Exception): pass
_NC = None
_BLOCKED = False
def _ncache():
    global _NC
    if _NC is None:
        try: _NC = json.load(open(NAVER_CACHE, encoding='utf-8'))
        except Exception: _NC = {}
    return _NC

def _nsave():
    os.makedirs(CACHE, exist_ok=True)
    tmp = NAVER_CACHE + '.tmp'
    json.dump(_ncache(), open(tmp, 'w', encoding='utf-8'), ensure_ascii=False)
    for k in range(10):                    # 윈도우: 다른 프로세스가 읽는 중이면 바꿔치기가 막힌다 — 잠깐 기다려 다시
        try: os.replace(tmp, NAVER_CACHE); return
        except PermissionError:
            if k == 9: raise
            time.sleep(0.5)

_SKIP_HOST = re.compile(r'^https?://(?:m\.)?(?:search|help|nid|policy|keep|m\.help|static|ssl\.pstatic|s\.pstatic|tv\.naver\.com/l|adcr)\.|^https?://[^/]*(?:pstatic\.net|adcr\.naver|ader\.naver|naver\.com/(?:policy|rules))|^https?://link\.map\.naver|^https?://(?:m\.)?(?:dict|terms|ko\.dict|en\.dict)\.naver\.com|^https?://m\.naver\.com/?$|launchApp')

def parse_docs(h):
    """검색 결과 HTML → [(주소, 글)]. 마지막으로 본 문서 링크에 뒤따르는 글을 붙인다."""
    docs, cur, skip, glue = {}, None, False, False
    for m in re.finditer(r'<(/?)(\w+)([^>]*)>|([^<]+)', h):
        if m.group(4) is not None:
            if skip or not cur: continue
            raw = html.unescape(m.group(4)); t = raw.strip()
            if t:
                sep = '' if (glue and not raw[:1].isspace()) else ' '
                docs[cur] = docs.get(cur, '') + sep + t
                glue = not raw[-1:].isspace()
            continue
        close, tag, attrs = m.group(1), m.group(2).lower(), m.group(3)
        if tag not in ('mark', 'b', 'strong', 'em', 'i', 'span', 'u'): glue = False   # 강조 태그로 갈린 글자는 붙인다('보유<mark>한</mark>')
        if tag in ('script', 'style'): skip = not close; continue
        if tag == 'a' and not close:
            hm = re.search(r'href="([^"]+)"', attrs)
            if hm:
                u = html.unescape(hm.group(1))
                if u.startswith('http') and not _SKIP_HOST.search(u):
                    cur = re.sub(r'[?#].*$', '', u) if 'blog.naver.com' in u or 'cafe.naver.com' in u else u
    return [(u, ' '.join(t.split())) for u, t in docs.items() if len(t) > 20]

def naver(query, quoted=True):
    """검색 1페이지 문서. quoted=True면 따옴표 구절, False면 따옴표 없이(기본형 검색 — 네이버가 활용형까지 찾는다). 캐시가 있으면 그대로. 막히면 Blocked."""
    global _BLOCKED
    c = _ncache()
    ck = query if quoted else 'L|' + query
    if ck in c: return c[ck]['docs']
    if _BLOCKED: raise Blocked(query)
    os.makedirs(CACHE, exist_ok=True)
    try: last = float(open(LAST_REQ).read())
    except Exception: last = 0
    wait = last + random.uniform(*GAP) - time.time()
    if wait > 0: time.sleep(wait)
    url = 'https://m.search.naver.com/search.naver?query=' + urllib.parse.quote(f'"{query}"' if quoted else query)
    for attempt in range(2):
        r = subprocess.run(['curl', '-s', '-m', '25', '-A', UA, url], capture_output=True)
        open(LAST_REQ, 'w').write(str(time.time()))
        h = r.stdout.decode('utf-8', 'replace')
        if len(h) > 5000 and 'search.naver' in h: break
        if attempt == 0: time.sleep(60)
    else:
        _BLOCKED = True
        raise Blocked(query)
    docs = parse_docs(h)
    c[ck] = {'at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), 'docs': docs}
    _nsave()
    return docs

def _own(u, t):
    return any(o in u for o in OWN) or any(o in t for o in OWN_TEXT)

def naver_count(p):
    """→ (같은 짝이 나온 남의 문서 수, 같은 앞말에 붙은 서술어 Counter). 앞말 글자가 든 문장만 kiwi로 본다."""
    # 12/19 시험: 따옴표 없이 '압력을 주다'로 찾으면 두 낱말이 따로 든 엉뚱한 문서(압력솥 등)만 나와 근거가 늘지 않았다 — 따옴표 구절만 쓴다.
    docs = naver(p['q'])
    hit, alt = 0, Counter()
    key_arg = p['arg'].lstrip('#')
    kw = kiwi()
    nom = None
    m = re.fullmatch(r'([가-힣]{2,})(하|되)다', p['pred'])
    if p['kind'] == 'arg' and m:
        nom = re.compile(re.escape(key_arg) + r'[가-힣]{0,2}\s?' + re.escape(m.group(1)) + r'(?![가-힣]{0,1}하다)')
    for u, t in docs:
        if _own(u, t) or key_arg not in t: continue
        ss = [s for s in re.split(r'(?<=[.?!…])\s+|\s{2,}|\s[·|]\s', t) if key_arg in s and len(s) < 400]
        found = False
        for s, toks in zip(ss, tok(ss) if ss else []):
            for q in pairs(s, toks):
                if q['arg'] != p['arg']: continue
                # 같은 명사에 같은 서술어가 붙으면 꼴은 달라도 사람이 쓰는 짝이다('생활비를 원하는' ↔ '원하는 생활비'). 1회차에서 자연스러운 경쟁 문장이 꼴만 달라 걸렸다.
                if p['kind'] == 'arg' and q['kind'] == 'arg' and not rel_ok(q['rel'], p['rel']): continue
                if q['pred'] == p['pred']: found = True
                elif q['pred'] not in LIGHT: alt[q['pred']] += 1
        if not found and nom:                  # 명사+하다/되다는 이름꼴('초등학교 유치'·'20년 보유')도 같은 짝으로 센다
            found = bool(nom.search(t))
        hit += found
    return hit, alt

def alternatives(p, nalt=None):
    idx = index()
    c = Counter()
    if p['kind'] == 'mod': c.update(idx['by_noun'].get(p['arg'], {}))
    else:
        for r, pc in idx['by_arg'].get(p['arg'], {}).items():
            if rel_ok(r, p['rel']): c.update(pc)
    if nalt: c.update(nalt)
    for w in list(c):
        if w == p['pred'] or w in LIGHT: del c[w]
    return c.most_common(3)

# ── 기준값 ──
def threshold():
    try: return json.load(open(CALIB, encoding='utf-8'))['T']
    except Exception: return None

def measure(p, skip_file=None, T=None):
    """짝 하나 → dict(local, naver, score, alt, status). status: 'pass'·'block'·'unmeasured'."""
    T = threshold() if T is None else T
    loc = local_count(p, skip_file)
    r = {'local': loc, 'naver': None, 'score': loc, 'alt': [], 'status': 'pass'}
    if T is not None and loc > T: return r
    try:
        n, nalt = naver_count(p)
    except Blocked:
        r['status'] = 'unmeasured'; return r
    r['naver'] = n; r['score'] = loc + n
    if T is not None and r['score'] <= T:
        r['status'] = 'block'; r['alt'] = alternatives(p, nalt)
    return r

def check_sentences(items, T=None):
    """items: [(어디, 문장)] → [행]. 행 = (어디, 문장, 짝, 결과). 같은 문장은 한 번만."""
    T = threshold() if T is None else T
    if T is None: raise SystemExit('humanko: 기준값 없음 — py -3.12 work/humanko.py calibrate 먼저')
    seen, rows = set(), []
    kw = kiwi()
    flat = []
    for at, text in items:
        for s in sentences(text):
            if s in seen: continue
            seen.add(s); flat.append((at, s))
    toks_all = tok([s for _, s in flat]) if flat else []
    for (at, s), toks in zip(flat, toks_all):
        for p in pairs(s, toks):
            if not measurable(p): continue
            r = measure(p, T=T)
            if r['status'] != 'pass': rows.append((at, s, p, r))
    return rows

# ── 입력 모으기 ──
def ep_items(ep):
    """롱폼 편: props 글 전부(제목·부제·주석·이름표·자막) + 화면 코드에 박힌 글자 + 최신 say_v*.txt."""
    sys.path.insert(0, HERE)
    import lfrender as L
    items = []
    pp = L.props_path(ep)
    if os.path.exists(pp):
        props = json.load(open(pp, encoding='utf-8'))
        items += [(f'props {a}', t) for a, t in L.props_text(props)]
        for f in L._rel_imports(ep):
            rel = os.path.relpath(f, os.path.join(L.VID, 'src')).replace(os.sep, '/')
            items += [(f'{rel}:{n}', t) for n, t in L.tsx_text(open(f, encoding='utf-8').read())]
    elif os.path.exists(os.path.join(ep, 'screen_text.txt')):
        items += [('screen_text', l.split('] ', 1)[-1]) for l in open(os.path.join(ep, 'screen_text.txt'), encoding='utf-8') if l.startswith('[')]
    says = [f for f in glob.glob(os.path.join(ep, 'say_v*.txt'))]
    if says:
        f = max(says, key=os.path.getmtime)
        items += [(os.path.basename(f), l) for l in open(f, encoding='utf-8').read().splitlines() if l.strip()]
    return items

def pkg_items(pkg):
    items = []
    tp = os.path.join(pkg, 'title.txt')
    if os.path.exists(tp): items.append(('title.txt', open(tp, encoding='utf-8').read().strip()))
    for f in sorted(glob.glob(os.path.join(pkg, 'b[0-9]*.txt'))) or sorted(glob.glob(os.path.join(pkg, 'c[0-9]*.txt'))):   # readcheck.body_of와 같은 순서
        if not re.fullmatch(r'[cb]\d+\.txt', os.path.basename(f)): continue
        items += [(os.path.basename(f), l) for l in open(f, encoding='utf-8').read().splitlines() if l.strip()]
    return items

def items_of(path):
    if os.path.isdir(path):
        if glob.glob(os.path.join(path, 'say_v*.txt')) or os.path.exists(os.path.join(path, 'tts.json')): return ep_items(path)
        return pkg_items(path)
    return [(os.path.basename(path), l) for l in open(path, encoding='utf-8').read().splitlines() if l.strip()]

# ── 관문(길목에서 부른다) ──
def pair_label(p):
    """표·예외 파일에 쓰는 짝 이름: '금융위기·을 + 지나가다', 맨말이면 '#년 + 들다'."""
    return (f"{p['arg']}" + (f"·{p['rel']}" if p['rel'] not in ('Z', 'mod') else '') + f" + {p['pred']}") if p['kind'] == 'arg' else f"{p['pred']} → {p['arg']}"

# ── 예외 파일 humanko_ok.json (코디 12/19) ──
# 편(ep) 폴더나 카페 묶음(pkg) 폴더에 둔다. 걸린 짝이 사실 사람이 쓰는 말이면 근거를 붙여 풀어 준다.
#   {"items": [{"pair": "설명란·에 + 적다", "sent": "기준과 출처는 설명란에 적어 뒀어요.",
#               "evidence": [{"src": "work/research/.../x.txt 또는 https://…", "where": "줄 번호·문단·시각", "text": "사람 글의 실제 문장"}],
#               "search": {"engine": "네이버 블로그 검색 API", "query": "\"설명란에 적어\"", "count": 1520, "at": "2026-12-19"}}]}
#   evidence(실제 문장 1개 이상: 출처·위치·문장 모두) 또는 search(검색 건수 > 기준 T, 검색어·검색처 포함) 중 하나는 꼭 있어야 한다. 비면 예외 아님.
#   evidence 문장은 kiwi로 다시 읽어 같은 짝(앞말+서술어)이 실제로 들었는지 본다. 로컬 파일이면 그 문장이 파일에 있는지도 본다.
# 승인: 이 파일은 편집 도장 해시에 들어간다(lfrender.text_sha·editgate.files). 제작자가 혼자 넣거나 고치면 도장이 깨져 관문이 거부한다 — firemap-editor가 보고 다시 찍어야 산다.
OK_FILE = 'humanko_ok.json'

def _ev_ok(it, T):
    """(ok, 이유) — 예외 항목 하나의 근거 검사."""
    key = it.get('pair', '').strip()
    if not key or not it.get('sent', '').strip(): return False, 'pair·sent 칸이 비었다'
    m = re.fullmatch(r'(.+?)(?:·(\S+))? \+ (\S+)', key)
    if not m: return False, f"pair 꼴이 다르다('앞말·조사 + 서술어'): {key}"
    arg, pred = m.group(1), m.group(3)
    evs = [e for e in (it.get('evidence') or []) if isinstance(e, dict)]
    good = []
    for e in evs:
        src, where, text = (str(e.get(k, '')).strip() for k in ('src', 'where', 'text'))
        if not (src and where and text): continue
        if not any(q['arg'] == arg and q['pred'] == pred for q in pairs(text)):
            return False, f"근거 문장에 같은 짝이 없다: \"{text[:40]}\""
        lp = src if os.path.isabs(src) else os.path.join(R, src)
        if not src.startswith('http') and os.path.exists(lp):
            body = ' '.join(open(lp, encoding='utf-8', errors='replace').read().split())
            if ' '.join(text.split()) not in body: return False, f'근거 문장이 {src}에 없다'
        good.append(src)
    if good: return True, f"사람 글 {len(good)}곳({', '.join(good[:2])})"
    sr = it.get('search') or {}
    try: cnt = int(sr.get('count'))
    except (TypeError, ValueError): cnt = -1
    if sr.get('query') and sr.get('engine') and cnt > T: return True, f"{sr['engine']} {sr['query']} {cnt}건"
    return False, '근거 칸이 비었다(실제 문장의 출처·위치·문장, 또는 기준보다 많은 검색 건수)'

def load_ok(folder, T):
    """→ ({(pair, sent): 이유}, [무효 줄])."""
    fn = os.path.join(folder, OK_FILE) if folder and os.path.isdir(folder) else None
    if not fn or not os.path.exists(fn): return {}, []
    try: d = json.load(open(fn, encoding='utf-8'))
    except Exception as e: return {}, [f'  예외 무효 · {OK_FILE}을 못 읽음: {e}']
    ok, bad = {}, []
    for it in d.get('items', []) if isinstance(d, dict) else []:
        good, why = _ev_ok(it, T)
        if good: ok[(it['pair'].strip(), ' '.join(it['sent'].split()))] = why
        else: bad.append(f"  예외 무효 · {it.get('pair', '?')} · {why}")
    return ok, bad

def _stamped(folder):
    """(ok, 이유) — 예외 파일이 편집 도장 안에 들었는가. 편 폴더는 lfrender.edit_check, 카페 묶음은 editgate.check(도장 없으면 안 됨)."""
    sys.path.insert(0, HERE)
    try:
        if os.path.exists(os.path.join(folder, 'screen_text.txt')) or os.path.exists(os.path.join(folder, 'screen_text.edit.json')):
            import lfrender; ok, why = lfrender.edit_check(folder)
        else:
            import editgate; ok, why = editgate.check(folder)
    except Exception as e: return False, f'도장 확인 실패: {e}'
    return ok is True, why

def split_ok(rows, folder, T):
    """걸린 줄을 (남은 줄, 예외로 푼 줄, 무효 줄)로 나눈다. 못 잰 줄은 예외로 풀지 않는다.
    예외는 편집 도장(해시에 humanko_ok.json 포함)이 맞을 때만 인정한다 — 도장 없이 제작자가 넣은 예외는 무효."""
    ok, bad = load_ok(folder, T)
    if ok:
        st, why = _stamped(folder)
        if not st:
            bad = bad + [f'  예외 무효 · {OK_FILE} {len(ok)}건 — firemap-editor 도장이 없거나 맞지 않음({why})']
            ok = {}
    keep, freed = [], []
    for x in rows:
        at, s, p, r = x
        why = ok.get((pair_label(p), ' '.join(s.split()))) if r['status'] == 'block' else None
        (freed if why else keep).append((x, why) if why else x)
    return keep, [f"  예외 · {pair_label(x[2])} · {x[1][:40]} · {why}" for x, why in freed], bad

def fmt_row(at, s, p, r):
    pair = pair_label(p)
    if r['status'] == 'unmeasured':
        return f"  확인 안 함 | {at} | {s[:60]} | 짝 '{pair}' | 로컬 {r['local']} · 네이버 못 잼(막힘)"
    alt = ' · '.join(f'{w} {n}' for w, n in r['alt']) or '대안 못 찾음'
    return f"  {at} | {s[:60]} | 짝 '{pair}'(구절 \"{p['q']}\") | 근거 로컬 {r['local']} + 네이버 {r['naver']} | 대안: {alt}"

def gate(items, hard=True, what='글', folder=None):
    """(ok, [줄]). hard=False면 '참고'로만. folder의 humanko_ok.json 예외(근거 있는 것만)는 풀어 준다."""
    T = threshold()
    if T is None:
        return (not hard), [('거부' if hard else '참고') + ' · 사람 말 대조(humanko) 기준값 없음 — py -3.12 work/humanko.py calibrate']
    rows, freed, bad = split_ok(check_sentences(items, T), folder, T)
    extra = freed + bad
    blk = [x for x in rows if x[3]['status'] == 'block']; unm = [x for x in rows if x[3]['status'] == 'unmeasured']
    if not rows: return True, [f'통과 · 사람 말 대조(humanko) — {what}의 서술 짝이 모두 사람 글에서 쓰임(기준 근거 수 > {T})' + (f', 예외 {len(freed)}건' if freed else '')] + extra
    head = ('거부' if hard else '참고') + f' · 사람 말 대조(humanko) — 사람 글에 거의 없는 짝 {len(blk)}건' + (f', 확인 안 함 {len(unm)}건(검색 막힘 — 다음 회차 다시)' if unm else '') + f' · 기준 근거 수 ≤ {T}'
    return (not hard), [head] + [fmt_row(*x) for x in (blk + unm)[:40]] + extra + [f'  사람이 쓰는 말인데 걸렸으면: 근거를 {OK_FILE}에 적고 firemap-editor가 도장을 다시 찍는다(근거 칸이 비면 예외 아님)']

ENFORCE = {'BD-1', 'LEV-1'}                                  # 이 편과 ENFORCE_FROM 뒤에 만든 편 폴더는 거부, 그 밖의 옛 편은 참고(gfxgate와 같은 방식)
ENFORCE_FROM = datetime.datetime(2026, 12, 19, 2, 0)

def enforced(ep):
    if os.path.basename(os.path.normpath(ep)) in ENFORCE: return True
    try: return datetime.datetime.fromtimestamp(os.stat(ep).st_ctime) >= ENFORCE_FROM
    except OSError: return True

def ep_gate(ep, hard=True):
    return gate(ep_items(ep), hard, '화면 글자·말', folder=ep)

def pkg_problems(pkg):
    """카페 묶음 → readcheck 지적 줄 [(종류, 0, 메시지)]. 확인 안 함도 지적(못 본 글을 올리지 않는다)."""
    T = threshold()
    if T is None: return [('사람말대조', 0, '기준값 없음 — py -3.12 work/humanko.py calibrate')]
    out = []
    rows, freed, bad = split_ok(check_sentences(pkg_items(pkg), T), pkg, T)
    out += [('사람말대조-예외무효', 0, b.strip()) for b in bad]
    for at, s, p, r in rows:
        out.append(('사람말대조' if r['status'] == 'block' else '사람말대조-확인안함', 0, fmt_row(at, s, p, r).strip()))
    return out

# ── 기준 잡기 ──
OWNER_SAMPLE = [   # 사장님이 '사람이 안 쓰는 말'로 지적한 문장(원문). '12억 6천쯤'은 서술 짝이 아니라 어림 숫자라 여기서 재지 않는다(aitell.OWNER_BAN '숫자+쯤').
    # (출처, 문장, 지적된 서술어). 사장님이 짚은 건 문장 전체가 아니라 그 말 하나라서, 그 서술어의 짝만 '걸려야 함'으로 센다.
    ('사장님 12/19 · LEV-1 장면 제목', '20년을 들면 닷컴 붕괴나 금융위기를 지나간다', '지나가다'),
    ('사장님 12/18 · 쇼츠 말', '숫자로 셌다.', '세다'),
    ('사장님 12/18 · BD-1 쇼츠 bd1s_flip 말', '146곳 중에 먼저 뽑힌 단지는 12곳입니다.', '뽑히다'),
    ('사장님 12/18 · BD-1', '두 해를 통째로 합치면 더 올랐어요.', '합치다'),
    ('사장님 12/18 · BD-1 · h4 말', '그런데 비싼 순서로 줄을 세우면, 중간에 순서가 뒤집힌 곳이 있어요.', '뒤집히다'),
]

def calibrate(n_comp=100, seed=1219):
    """사장님 지적 문장(걸려야 함)과 경쟁 자막 문장(통과해야 함)의 짝 근거 수를 재고, T마다 잡힘·오탐을 센다.
    T 고르기: Youden J(=잡힘률 − 오탐률)가 가장 큰 T, 같으면 작은 T. 경쟁 문장은 자기 파일을 뺀 로컬 수로 잰다(제 말을 제가 증명하지 않게)."""
    idx = index()
    rnd = random.Random(seed)
    subs = [(i, f) for i, (f, k) in enumerate(idx['files']) if k == 'sub']
    comp = []
    tries = 0
    while len(comp) < n_comp and tries < 5000:
        tries += 1
        fi, f = rnd.choice(subs)
        ss = sentences(open(os.path.join(R, f), encoding='utf-8', errors='replace').read())
        if not ss: continue
        s = rnd.choice(ss)
        ps = [p for p in pairs(s) if measurable(p)]
        if ps and s not in [c[1] for c in comp]: comp.append((fi, s, ps))
    TMAX = 10
    def scores(ps, skip):
        out = []
        for p in ps:
            r = measure(p, skip_file=skip, T=TMAX)
            out.append((p, r))
        return out
    own = []
    for src, s, flagged in OWNER_SAMPLE:
        ps = [p for p in pairs(s) if measurable(p) and p['pred'] == flagged]
        own.append((src, s, scores(ps, None)))
    cres = []
    for fi, s, ps in comp:
        cres.append((fi, s, scores(ps, fi)))
    def smin(res):
        v = [r['score'] for p, r in res if r['status'] != 'unmeasured']
        return min(v) if v else None
    # 단위는 짝: 사장님 쪽은 지적된 말의 짝, 경쟁 쪽은 문장 속 모든 짝(전부 사람 말). 문장 단위 오탐(한 문장에 짝 하나라도 걸리면)도 같이 적는다 — 글쓴이가 실제로 겪는 수.
    cpairs = [r['score'] for _, _, res in cres for p, r in res if r['status'] != 'unmeasured']
    table = []
    for T in range(0, TMAX + 1):
        oc = sum(1 for _, _, res in own if smin(res) is not None and smin(res) <= T)
        on = sum(1 for _, _, res in own if smin(res) is not None)
        pf = sum(1 for v in cpairs if v <= T)
        cf = sum(1 for _, _, res in cres if smin(res) is not None and smin(res) <= T)
        cn = sum(1 for _, _, res in cres if smin(res) is not None)
        table.append({'T': T, 'owner_caught': oc, 'owner_n': on, 'comp_pair_flag': pf, 'comp_pair_n': len(cpairs),
                      'comp_sent_flag': cf, 'comp_sent_n': cn,
                      'J': round((oc / on if on else 0) - (pf / len(cpairs) if cpairs else 0), 3)})
    best = max(table, key=lambda x: (x['J'], -x['T']))
    unm = sum(1 for _, _, res in own + cres for p, r in res if r['status'] == 'unmeasured')
    calib = {'T': best['T'], 'rule': 'Youden J 최대(짝 단위: 지적된 짝 잡힘률 − 경쟁 짝 걸림률, 같으면 작은 T)', 'at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
             'table': table, 'owner': [{'src': src, 'sent': s, 'pairs': [[p['q'], p['arg'], p['rel'], p['pred'], r['local'], r['naver']] for p, r in res]} for src, s, res in own],
             'comp_n_sent': len(cres), 'comp_pairs': sum(len(res) for _, _, res in cres), 'unmeasured_pairs': unm,
             'corpus': {'files_sub': sum(1 for f, k in idx['files'] if k == 'sub'), 'files_blog': sum(1 for f, k in idx['files'] if k == 'blog'), 'sentences': idx['nsent']},
             'seed': seed}
    os.makedirs(os.path.dirname(CALIB), exist_ok=True)
    json.dump(calib, open(CALIB, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # 경쟁 문장 원문은 git 무시 폴더에만
    json.dump([{'file': idx['files'][fi][0], 'sent': s, 'pairs': [[p['q'], p['pred'], r['local'], r['naver'], r['status']] for p, r in res]} for fi, s, res in cres],
              open(os.path.join(CACHE, 'calib_comp.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return calib

# ── 실행 ──
def report(rows, T):
    blk = [x for x in rows if x[3]['status'] == 'block']; unm = [x for x in rows if x[3]['status'] == 'unmeasured']
    print(f'기준 근거 수 ≤ {T} 이면 막음 · 걸림 {len(blk)}건 · 확인 안 함 {len(unm)}건')
    print('| 어디 | 원문 | 걸린 짝 | 근거(로컬+네이버) | 대안(사람 글에 붙는 서술어·횟수) |')
    print('|---|---|---|---|---|')
    for at, s, p, r in blk + unm:
        pair = pair_label(p)
        ev = f"{r['local']}+{r['naver']}" if r['naver'] is not None else f"{r['local']}+확인 안 함"
        alt = ', '.join(f'{w} {n}' for w, n in r['alt']) or ('—' if r['status'] == 'unmeasured' else '대안 못 찾음')
        print(f"| {at} | {s.replace('|', '/')} | {pair} (\"{p['q']}\") | {ev} | {alt} |")

if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: print(open(__file__, encoding='utf-8').read().split('import ')[0]); sys.exit(2)
    if a[0] == 'index':
        sys.path.insert(0, HERE)
        from renderlock import render_lock
        with render_lock('humanko 색인', wait_min=120): idx = build_index()
        print(f"색인: 파일 {len(idx['files'])} · 문장 {idx['nsent']} · 짝 {len(idx['arg'])}+{len(idx['mod'])}"); sys.exit(0)
    if a[0] == 'calibrate':
        c = calibrate()
        for row in c['table']: print(row)
        print('T =', c['T'], '·', c['rule'], '· 못 잰 짝', c['unmeasured_pairs']); sys.exit(0)
    T = threshold()
    if a[0] == 'text':
        rows = check_sentences([('text', ' '.join(a[1:]))], T)
    else:
        rows, freed, bad = split_ok(check_sentences(items_of(os.path.abspath(a[0])), T), os.path.abspath(a[0]), T)
        for ln in freed + bad: print(ln.strip())
    report(rows, T)
    sys.exit(1 if rows else 0)
