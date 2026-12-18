"""그래프 장면 관문 — 12/18 사장님 채택안(work/research/design_1218/tokens.md)의 옛 꼴이 다시 들어오지 않게 렌더 전에 막는다.
lfrender.py gates()가 부른다. 따로:  py -3.12 work/gfxgate.py <ep폴더>

막는 것(지도·사진·손품·투어·질문·브롤 장면은 대상 아님):
 1. 그래프 장면이 gfx 부품을 안 씀 — 옛 칸 kind(big·pair·rows·bars·lb·table·deals·ask·list5 등)가 props에 있거나,
    컴포지션 KIND에 gfx가 ./parts/gfx 부품으로 이어져 있지 않음.            (tokens.md 머리말: 공용 부품만 조립)
 2. 큰 둥근 모서리(>8px)·알약 막대·회색 트랙·카드 그림자 — gfx 장면을 그리는 코드(parts/gfx/*, 편 tsx의 gfx 칸)와 gfx props에서. (tokens.md 1·4절)
 3. 막대가 0에서 시작하지 않음 — min·base·from·domain 같은 시작값, 음수, max보다 큰 값.  (tokens.md 4절 bar.zero, FT Visual Vocabulary)
 4. 제목이 'N장 ·' 꼬리표뿐이거나 결론 문장이 없음(8자 미만·chapter와 같음).     (tokens.md 2절 type.title, Datawrapper)
 덤: 선 그래프 값이 y.max를 넘어 잘림.

적용 범위: ENFORCE 편(BD-1·LEV-1)과 ENFORCE_FROM 뒤에 만든 편 폴더는 거부, 그 밖의 옛 편은 '참고'로만 찍는다
(하루 한 편 롱폼이 오늘 밤 막히지 않게 — 옛 편을 gfx로 옮기면 ENFORCE에 넣는다).
"""
import math, os, re, sys, json, glob, datetime
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__))
VID = os.path.join(HERE, 'video')
GFX = os.path.join(VID, 'src', 'parts', 'gfx')
ENFORCE = {'BD-1', 'LEV-1'}
ENFORCE_FROM = datetime.datetime(2026, 12, 18, 22, 0)
OLD_CHART_KINDS = {'big', 'pair', 'rows', 'bars', 'lb', 'table', 'deals', 'chart', 'line', 'barh', 'barv', 'col', 'cols', 'ask', 'list5'}
CHARTS = ('barh', 'barv', 'line', 'list', 'none', 'ask')
RADIUS_MAX = 8
CHIP = re.compile(r'^\s*\d+(-\d+)?\s*장\s*[·.:|-]?')
BAD_KEYS = {'radius', 'rounded', 'borderRadius', 'track', 'shadow', 'boxShadow', 'pill'}   # 어디에 있든 막음
BAR_START_KEYS = {'min', 'base', 'from0', 'domain', 'start0', 'yMin', 'xMin'}              # barh·barv 안에서만 막음(선의 x.min은 필수값)

# 부품 tokens.ts layout·plotTop·fitBarH·fitList와 같은 식(고치면 둘 다)
CAPTION_H = (862, 962)   # 롱폼 자막(CapLift) 상자 — BD-1 스틸 실측 y 865~960 — 그래프 글자가 여기 들어오면 가림
SOURCE_H = 1000          # 출처 줄 글자 위 끝(출처 y 1030, 22px)
LAYOUT = {'h': dict(y0=330, y1=800, titleY=196, titleLH=72, subGap=56, subLH=40),
          'v': dict(y0=0, y1=1380, titleY=330, titleLH=74, subGap=58, subLH=40)}
# 12/19 최소 글자(registry '그래프 글자 최소 크기'): 휴대폰 세로 화면(가로 393pt, iPhone 15·16)에 1920 영상이 꽉 차면 1px = 393/1920pt.
#   Apple HIG iOS 최소 글자 11pt(typography 표 'iOS, iPadOS 17 pt / 11 pt') → 11 × 1920 / 393 = 53.7 → 54px. 출처 줄·이름(오른쪽 아래)만 예외(B-48: 경쟁 출처 줄 20~22px@1080).
#   MIN_ENFORCE는 공용 글자 크기를 견본 확인 뒤 바꿀 때 켠다(지금 켜면 24px 눈금인 BD-1·LEV-1이 모두 막힘). 견본은 size_problems로 같은 검사를 받는다.
MIN_PX, MIN_ENFORCE = 54, False
MIN_EXEMPT = {'source'}
SZ = dict(title=60, sub=30, labelStrong=34, valueHl=48, axis=24, note=24, endV=34, endN=24, shade=22, barSub=26)   # tokens T·T_EXTRA(견본은 바꿔서 잰다)
LO, FIT = {}, {}   # 견본 layout·fitList 덮어쓰기(tokens GfxSample lo·fit)
def tokens_sizes(vid=None):
    """tokens.ts의 T·T_EXTRA 글자 크기(px) — {이름: px}."""
    src = open(os.path.join(vid or VID, 'src', 'parts', 'gfx', 'tokens.ts'), encoding='utf-8').read(); out = {}
    for blk in re.findall(r'export const (?:T|T_EXTRA) = \{(.*?)\}', src, re.S):
        for k, v in re.findall(r'(\w+): \[(\d+), \d+\]', blk): out[k] = int(v)
    return out
def literal_sizes(vid=None):
    """gfx 부품 안에 숫자로 박힌 글자 크기 {파일:줄: px} — 토큰을 거치지 않은 글자도 최소 크기 검사를 받게."""
    out = {}
    for f in glob.glob(os.path.join(vid or VID, 'src', 'parts', 'gfx', '*.tsx')):
        for i, ln in enumerate(open(f, encoding='utf-8'), 1):
            if 'source' in ln or 'brand' in ln: continue   # 출처 줄·이름은 예외(MIN_EXEMPT)
            for m in re.finditer(r'(?:size|fontSize)(?:=\{|: )(\d+)', ln): out[f'{os.path.basename(f)}:{i}'] = int(m.group(1))
    return out
def size_problems(sizes, tag='글자 크기'):
    return [f'{tag}: {k} {v}px < 최소 {MIN_PX}px(휴대폰 11pt)' for k, v in sorted(sizes.items())
            if k not in MIN_EXEMPT and k not in ('ask', 'askW') and v < MIN_PX]
TITLE_PX = 60   # 제목 글자(tokens T.title). 12/19 큰 글자 견본 시트만 바꿔서 잰다(sample_check) — 편 관문은 60 고정
def title_layout(L, px=None):
    """tokens.ts titleLayout과 같은 식: 제목이 커지면 제목·부제 자리를 내린다."""
    px = TITLE_PX if px is None else px; d = px - 60; r = lambda x: int(math.floor(x + 0.5))   # JS Math.round과 같게
    return dict(L, **LO) if d == 0 else dict(L, **{**dict(titleY=L['titleY'] + r(d * 0.5), titleLH=r(px * 1.2), subGap=L['subGap'] + r(d * 0.45)), **LO})
def _n(x): return 0 if x in (None, '') else (len(x) if isinstance(x, list) else 1)
_FONTS = {}
def text_w(s, size, bold=True):
    """Pretendard로 잰 글자 폭(px). PIL·글꼴이 없으면 None(확인 안 함)."""
    try:
        from PIL import ImageFont
        k = (size, bold)
        if k not in _FONTS: _FONTS[k] = ImageFont.truetype(os.path.join(VID, 'public', 'fonts', 'pd700.ttf' if bold else 'pd500.ttf'), size)
        return _FONTS[k].getlength(s)
    except Exception: return None
ASK_SIZE, ASK_W = 84, {'h': 1560, 'v': 952}
def wrap_n(s, size, lim, bold=True):
    """keep-all(띄어쓰기에서만 줄바꿈)으로 lim px 안에 넣을 때 줄 수. 잴 수 없으면 None."""
    if text_w('가', size, bold) is None: return None
    n, cur = 1, ''
    for w in s.split():
        t = (cur + ' ' + w) if cur else w
        if cur and text_w(t, size, bold) > lim: n, cur = n + 1, w
        else: cur = t
    return n
def width_check(tag, d):
    o = 'v' if d.get('orient') == 'v' else 'h'; W = 1680 if o == 'h' else 952; out = []
    def chk(items, size, bold, lim, what):
        for t in (items if isinstance(items, list) else [items]):
            if not t: continue
            w = text_w(str(t), size, bold)
            if w is not None and w > lim: out.append(f'{tag}: {what} "{str(t)[:24]}…" 폭 {w:.0f}px가 칸 {lim}px를 넘음 — 줄을 나누거나(배열) 줄일 것')
    ch = d.get('chart')
    if ch == 'none':   # 카드 배치(Card): 결론 문장 84/800 최대 2줄 · 부제 30 한 줄씩 · 값 48 + label 30 한 줄
        AW = ASK_W[o]; tt = d.get('title')
        for t in (tt if isinstance(tt, list) else [tt]):
            nl = wrap_n(str(t or ''), ASK_SIZE, AW)
            if nl is not None and (nl > 2 or (isinstance(tt, list) and len(tt) > 2)): out.append(f'{tag}: none 카드 제목 "{str(t)[:24]}…"이 {ASK_SIZE}px로 {nl}줄 — 2줄까지')
        chk(d.get('sub'), 30, False, AW, '부제')
        nn = d.get('none') or {}
        if nn.get('value'):
            w1, w2 = text_w(str(nn['value']), 48, True), text_w(str(nn.get('label') or ''), 30, False)
            if w1 is not None and w1 + 24 + (w2 or 0) > AW: out.append(f'{tag}: none 값+label 폭 {w1 + 24 + (w2 or 0):.0f}px가 {AW}px를 넘음 — label을 줄일 것')
        return out
    if ch == 'ask':   # 장 카드: 질문 84/800, 줄 폭 1560(세로 952), keep-all 줄바꿈 최대 2줄 — List.tsx AskCard·tokens T.ask·askW
        AW = ASK_W[o]
        for t in (d.get('title') if isinstance(d.get('title'), list) else [d.get('title')]):
            if not t: continue
            nl = wrap_n(str(t), ASK_SIZE, AW)
            if nl is not None and (nl > 2 or (isinstance(d.get('title'), list) and len(d['title']) > 2)):
                out.append(f'{tag}: 장 카드 질문 "{str(t)[:24]}…"이 {ASK_SIZE}px로 {nl}줄 — 2줄까지. 줄이거나 장면을 나눌 것')
        hint = (d.get('ask') or {}).get('hint') or d.get('sub')
        if hint and wrap_n(_title_text(hint), 30, AW, False) not in (None, 1): out.append(f'{tag}: 장 카드 hint가 한 줄({AW}px)을 넘음 — 줄일 것')
        return out
    chk(d.get('title'), TITLE_PX, True, W, '제목'); chk(d.get('sub'), SZ['sub'], False, W, '부제')
    if ch == 'barv' and o == 'h':
        cols = (d.get('barv') or {}).get('cols') or []
        for c in cols: chk(c.get('name'), SZ['labelStrong'], True, (1720 - 200 - 3 * (SZ['axis'] - 24)) / max(1, len(cols)) - 10, '막대 이름')
    if ch == 'barh' and o == 'h':
        for r in (d.get('barh') or {}).get('rows') or []: chk(r.get('name'), 34, True, 500, '막대 이름')
    if ch == 'list' and o == 'h':
        lst = d.get('list') or {}
        for r in lst.get('rows') or []: chk(r.get('name'), SZ['labelStrong'], True, (lst.get('nameW') or 620) - 30, 'list 이름')
        k = max([len(r['value']) if isinstance(r.get('value'), list) else 1 for r in lst.get('rows') or []] or [1]); colW = (1800 - 120 - (lst.get('nameW') or 620)) / k
        for r in lst.get('rows') or []: chk(r.get('value'), SZ['valueHl'], True, colW - 20, 'list 값')
        chk(lst.get('head'), SZ['axis'], False, colW - 20, 'list 머리')
    return out
def plot_y(d):
    o = 'v' if d.get('orient') == 'v' else 'h'; L = title_layout(LAYOUT[o])
    sub = d.get('sub') if d.get('chart') != 'ask' else (d.get('sub') or (d.get('ask') or {}).get('hint'))
    tl, sl = max(1, _n(d.get('title'))), max(1, _n(sub))
    return o, max(L['y0'], L['titleY'] + (tl - 1) * L['titleLH'] + L['subGap'] + (sl - 1) * L['subLH'] + L.get('plotPad', 78)), L['y1']
def fit_barh(n, note, o, y0, y1, sub=True):
    top, base, minp, nh = y0 + 30, (190 if o == 'h' else 230), ((84 if sub else 64) if o == 'h' else 130), (92 if note else 0)
    need = lambda p: top + 25 + p * (n - 0.5) + min(96, p / 2) / 2 + min(82, p * 0.43) + nh
    p = base
    while p > minp and need(p) > y1: p -= 1
    return p, need(p) > y1
def fit_list(n, head, note, sub, o, y0, y1):
    top = y0 + (FIT.get('head', 70) if head else 20); avail = y1 - top - (80 if note else 0)
    base = (128 if n <= 5 else 96) if o == 'h' else (176 if n <= 5 else 140); minp = FIT.get('minP', (84 if sub else 60) if o == 'h' else 120)
    p = max(minp, min(base, avail // max(1, n)))
    return p, p * n > avail


def _name(ep): return os.path.basename(os.path.normpath(ep))
def comp_id(ep): return _name(ep).replace('-', '')
def props_path(ep, vid=VID): return os.path.join(vid, comp_id(ep).lower() + '.json')


def enforced(ep):
    if _name(ep) in ENFORCE: return True
    try: return datetime.datetime.fromtimestamp(os.stat(ep).st_ctime) >= ENFORCE_FROM
    except OSError: return True


# ── 2. 코드 모양 검사 ──
STYLE = [
    (re.compile(r'borderRadius\s*:\s*(\d+(?:\.\d+)?)'), lambda m: float(m.group(1)) > RADIUS_MAX, '둥근 모서리 borderRadius>8'),
    (re.compile(r'\brx\s*=\s*\{?\s*(\d+(?:\.\d+)?)'), lambda m: float(m.group(1)) > RADIUS_MAX, '둥근 모서리 rx>8'),
    (re.compile(r'rounded_rectangle'), lambda m: True, '둥근 사각형'),
    (re.compile(r'borderRadius\s*:\s*[^,}\n]*(?:/\s*2\b|999|50%)'), lambda m: True, '알약 모양(높이/2·999·50%)'),
    (re.compile(r'\brx\s*=\s*\{[^}]*/\s*2\s*\}'), lambda m: True, '알약 모양 rx=높이/2'),
    (re.compile(r'boxShadow|drop-shadow|feDropShadow|textShadow'), lambda m: True, '그림자'),
    (re.compile(r'\b(TRACK|track)\b|#f2f4f6', re.I), lambda m: True, '회색 트랙'),
]

def style_hits(src, where):
    out = []
    for ln, line in enumerate(src.splitlines(), 1):
        code = line.split('//')[0]
        for rx, bad, what in STYLE:
            for m in rx.finditer(code):
                if bad(m): out.append(f'{where}:{ln} {what} — {code.strip()[:90]}')
    return out


def _const_body(src, name):
    m = re.search(r'\nconst\s+' + re.escape(name) + r'\b', src)
    if not m: return ''
    n = re.search(r'\n(?:const|export|function)\s', src[m.end():])
    return src[m.start(): m.end() + (n.start() if n else len(src))]


def tsx_check(ep, vid=VID):
    """(문제 목록, 설명). 편 tsx에 gfx 칸이 ./parts/gfx 부품으로 이어졌는지 + 그 칸과 gfx 부품 코드 모양."""
    main = os.path.join(vid, 'src', comp_id(ep) + '.tsx')
    probs = []
    for f in sorted(glob.glob(os.path.join(GFX, '*.tsx')) + glob.glob(os.path.join(GFX, '*.ts'))):
        probs += style_hits(open(f, encoding='utf-8').read(), os.path.relpath(f, vid))
    if not os.path.exists(main): return probs + [f'컴포지션 파일 없음 {main}'], ''
    src = open(main, encoding='utf-8').read()
    imp = re.search(r"import\s*\{([^}]*)\}\s*from\s*'\./parts/gfx(?:/index)?'", src)
    names = {x.strip().split(' as ')[-1] for x in imp.group(1).split(',')} if imp else set()
    km = re.search(r'\bgfx\s*:\s*([A-Za-z_]\w*)', src)
    if not imp: probs.append(f"{comp_id(ep)}.tsx가 './parts/gfx'를 가져오지 않음")
    if not km: probs.append(f'{comp_id(ep)}.tsx KIND에 gfx 칸이 없음 (gfx: GfxK 꼴)')
    else:
        comp = km.group(1); body = src if comp in names else _const_body(src, comp)
        if comp not in names and not any(re.search(r'<' + n + r'\b', body) for n in names):
            probs.append(f'KIND gfx → {comp}가 gfx 부품({", ".join(sorted(names)) or "없음"})을 그리지 않음')
        if comp not in names: probs += style_hits(body, f'{comp_id(ep)}.tsx {comp}')
    return probs, ''


# ── 1·2·3·4. props 검사 ──
def _keys(x, path=''):
    if isinstance(x, dict):
        for k, v in x.items():
            yield path + '.' + k, k
            yield from _keys(v, path + '.' + k)
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from _keys(v, f'{path}[{i}]')

def _title_text(t): return ' '.join(t) if isinstance(t, list) else (t or '')

def scene_check(i, s):
    probs, kind, d = [], s.get('kind'), s.get('data') or {}
    tag = f'장면 {i}({kind})'
    if kind in OLD_CHART_KINDS:
        return [f'{tag}: 옛 그래프 칸 — gfx 부품(kind "gfx", data = GfxSceneProps)으로 바꿀 것']
    if kind != 'gfx': return []
    for p, k in _keys(d):
        if k in BAD_KEYS: probs.append(f'{tag}: 쓰면 안 되는 설정 {p}')
    for ck in ('barh', 'barv'):
        for p, k in _keys(d.get(ck) or {}, '.' + ck):
            if k in BAR_START_KEYS: probs.append(f'{tag}: 막대는 0에서 시작 — 시작값 설정 {p} 금지')
    ch = d.get('chart')
    if d.get('orient') == 'v':
        probs.append(f'{tag}: 세로판(orient v)은 아직 쓰지 않음 — 쇼츠 글자 안전 영역(x 48~888, y 288~1248, 자막 y 1126~1210, 1248 아래는 유튜브 제목 자리)에 맞추기 전')
    t = _title_text(d.get('title')).strip()
    if ch == 'ask':
        if not t: probs.append(f'{tag}: 질문 장면인데 제목(질문)이 없음')
        elif CHIP.match(t): probs.append(f"{tag}: 질문 앞 'N장 ·' 꼬리표를 빼고 질문만")
        elif len(t.replace(' ', '')) < 6: probs.append(f'{tag}: 질문이 너무 짧음 — "{t}"')
    elif not t: probs.append(f'{tag}: 제목(결론 문장) 없음')
    elif CHIP.match(t) and len(CHIP.sub('', t).strip()) < 8: probs.append(f"{tag}: 제목이 'N장 ·' 꼬리표뿐 — 결론 문장으로")
    elif CHIP.match(t): probs.append(f"{tag}: 제목 앞 'N장 ·' 꼬리표를 빼고 결론 문장만")
    elif len(t.replace(' ', '')) < 8: probs.append(f'{tag}: 제목이 너무 짧음(결론 문장 8자 이상) — "{t}"')
    elif d.get('chapter') and t == str(d['chapter']).strip(): probs.append(f'{tag}: 제목이 장 이름과 같음 — 결론 문장으로')
    probs += width_check(tag, d)
    if not d.get('source') and ch != 'ask': probs.append(f'{tag}: 출처 없음')
    if ch in ('barh', 'barv'):
        b = d.get(ch) or {}; rows = b.get('rows' if ch == 'barh' else 'cols') or []
        if not rows: probs.append(f'{tag}: 그림 칸이 빔 — {ch} 막대가 0개. 내용을 넣거나 장 카드·한 문장이면 chart "ask"로')
        mx = b.get('max')
        if not isinstance(mx, (int, float)) or mx <= 0: probs.append(f'{tag}: 막대 max 없음/0 이하')
        for r in rows:
            v = r.get('v')
            if not isinstance(v, (int, float)): probs.append(f'{tag}: 막대 값 없음 {r.get("name")}'); continue
            if v < 0: probs.append(f'{tag}: 음수 막대 {r.get("name")}={v} — 0 기준 막대로 못 그림')
            if isinstance(mx, (int, float)) and v > mx: probs.append(f'{tag}: {r.get("name")}={v}가 max {mx}를 넘어 잘림')
        if sum(1 for r in rows if r.get('hl') or r.get('tone') == 'acc') > 1: probs.append(f'{tag}: 주황 강조가 둘 이상(화면당 하나)')
        if ch == 'barh' and rows:
            o, y0, y1 = plot_y(d); pch, over = fit_barh(len(rows), bool(b.get('note')), o, y0, y1, any(r.get('sub') for r in rows))
            if over: probs.append(f'{tag}: 가로 막대 {len(rows)}줄이 그래프 칸(y {y0}~{y1})을 넘침 — 간격 하한 {pch}px에서도 안 들어감. 줄을 나누거나 note·부제 줄을 줄일 것')
    elif ch == 'line':
        ln = d.get('line') or {}; ymax = (ln.get('y') or {}).get('max')
        if not any(len(s2.get('pts') or []) >= 2 for s2 in ln.get('series') or []): probs.append(f'{tag}: 그림 칸이 빔 — 점이 2개 이상인 선이 없음')
        for s2 in ln.get('series') or []:
            top = max((p[1] for p in s2.get('pts') or []), default=0)
            if isinstance(ymax, (int, float)) and top > ymax: probs.append(f'{tag}: 선 {s2.get("name")} 최고 {top:.2f}가 y.max {ymax}를 넘어 잘림')
        if sum(1 for s2 in ln.get('series') or [] if s2.get('tone') == 'acc') > 1: probs.append(f'{tag}: 주황 강조 선이 둘 이상')
        ymin = (ln.get('y') or {}).get('min', 0) or 0
        o, py0, py1 = plot_y(d); ymax = (ln.get('y') or {}).get('max') or 1; xs = ln.get('x') or {}
        ly1 = py1 - int(math.floor((SZ['axis'] - 24) * 0.8 + 0.5)); xb = ly1 + 18 + int(math.floor(SZ['axis'] * 1.25 + 0.5))   # Line.tsx y1 · 기본(24px)이면 py1+48
        if o == 'h' and xb > CAPTION_H[0]: probs.append(f'{tag}: x축 글자 바닥 {xb}가 자막 띠({CAPTION_H[0]}~)에 걸림')
        py1 = ly1
        for a in ln.get('annots') or []:
            try:
                yy = py1 - (a['v'] - ymin) / (ymax - ymin) * (py1 - py0) + a.get('dy', -110) - 8
                lx0 = 200 + int(math.floor((SZ['axis'] - 24) * 3 + 0.5))
                xx = lx0 + (a['t'] - xs['min']) / (xs['max'] - xs['min']) * (1520 - lx0) + a.get('dx', 60) + 8
            except (KeyError, TypeError, ZeroDivisionError): continue
            tw = text_w(a.get('text', ''), SZ['note'], True) or 0; hh = SZ['note'] * 0.6
            if o == 'h' and (yy + hh > CAPTION_H[0] or yy - hh < 270 or xx < 120 or xx + tw > 1800):
                probs.append(f'{tag}: 주석 "{a.get("text", "")[:20]}" 글자 자리(x {xx:.0f}, y {yy:.0f})가 그래프 칸 밖·자막 띠·제목에 걸림 — dx·dy 조정')
        if ymin != 0 and not (ln.get('y') or {}).get('note'): probs.append(f'{tag}: 선 그래프 세로축이 {ymin}부터 — y.note로 0이 아님을 밝힐 것')
    elif ch == 'list':
        rows = (d.get('list') or {}).get('rows') or []
        if not rows: probs.append(f'{tag}: 그림 칸이 빔 — list 행이 0개. 내용을 넣거나 장 카드·한 문장이면 chart "ask"로')
        for r in rows:
            v = r.get('value')
            if not r.get('name') or v in (None, '', []): probs.append(f'{tag}: list 행에 name·value가 비었음 {r}')
            elif not all(isinstance(x, str) for x in (v if isinstance(v, list) else [v])): probs.append(f'{tag}: list value는 글자(문자열)로 — {r.get("name")}')
        if sum(1 for r in rows if r.get('hl') is not None and r.get('hl') is not False) > 1: probs.append(f'{tag}: 주황 강조가 둘 이상(화면당 하나)')
        for r in rows:   # 12/18 BD-1 장면 51: hl=true인 두 칸 줄이 '분당동 66'·'선도지구 아님' 둘 다 주황 → 칸 번호로 하나만
            nv = len(r['value']) if isinstance(r.get('value'), list) else 1
            if r.get('hl') is True and nv > 1: probs.append(f'{tag}: 한 줄 안 값 {nv}개가 모두 주황 — hl에 칠할 칸 번호(0부터) 하나만 {r.get("name")}')
            elif nv > 1 and isinstance(r.get('hl'), int) and not isinstance(r.get('hl'), bool) and not 0 <= r['hl'] < nv: probs.append(f'{tag}: hl 칸 번호 {r["hl"]}가 값 칸 밖 {r.get("name")}')
        if rows:
            lst = d.get('list') or {}; o, y0, y1 = plot_y(d)
            pch, over = fit_list(len(rows), bool(lst.get('head')), bool(lst.get('note')), any(r.get('sub') for r in rows), o, y0, y1)
            if over: probs.append(f'{tag}: list {len(rows)}줄이 그래프 칸(y {y0}~{y1})을 넘침 — 간격 하한 {pch}px. 장면을 나눌 것')
    elif ch == 'none':
        v = (d.get('none') or {}).get('value')
        if v is not None and not isinstance(v, str): probs.append(f'{tag}: none 값 이름표는 글자 하나')
        elif not v:   # 12/18 LEV-1 접촉 시트: 값 없는 none은 왼쪽 위 제목 한 줄 + 빈 흰 화면(덜 만든 화면). label만으로는 그리지 않는다
            probs.append(f'{tag}: 그림 칸이 빔 — none에 value가 없어 제목 한 줄만 남음. 장 카드·한 문장이면 chart "ask"(가운데 큰 글자 배치), 내용이 있으면 list 등으로')
    elif ch == 'ask':
        a = d.get('ask') or {}
        bad = sorted(set(a) - {'hint', 'n'})
        if bad: probs.append(f'{tag}: ask 설정은 hint·n만 — {", ".join(bad)}는 그려지지 않음')
        if (d.get('ask') or {}).get('hint') and d.get('sub'): probs.append(f'{tag}: ask에 hint와 sub가 둘 다 — hint 하나만')
    else:
        probs.append(f'{tag}: chart는 {"·".join(CHARTS)} 중 하나')
    for p2, k in _keys(d):
        if k in ('size', 'fontSize') : probs.append(f'{tag}: 글자 크기를 props로 바꾸지 않음(토큰 고정, 200px 큰 숫자 금지) {p2}')
    return probs


def check(ep, vid=VID, props=None):
    """(ok, [줄]). 적용 대상 편이 아니면 문제가 있어도 ok=True, 줄 머리에 '참고'."""
    pp = props_path(ep, vid)
    if props is None:
        if not os.path.exists(pp): return False, [f'거부 · 그래프 관문: props 없음 {pp}']
        props = json.load(open(pp, encoding='utf-8'))
    scenes = props.get('scenes') if isinstance(props, dict) else None
    if not isinstance(scenes, list): return True, ['통과 · 그래프 관문(장면 목록 없는 props — 확인 안 함)']
    probs = []
    for i, s in enumerate(scenes):
        if isinstance(s, dict): probs += scene_check(i, s)
    n_gfx = sum(1 for s in scenes if isinstance(s, dict) and s.get('kind') == 'gfx')
    if n_gfx and MIN_ENFORCE: probs += size_problems(tokens_sizes(vid), '공용 글자 크기(tokens.ts)') + size_problems(literal_sizes(vid), '부품에 박힌 글자 크기')
    if n_gfx:
        tp, _ = tsx_check(ep, vid); probs += tp
    if not probs: return True, [f'통과 · 그래프 관문(gfx 장면 {n_gfx}개, 옛 그래프 칸 0)']
    hard = enforced(ep)
    head = ('거부' if hard else '참고') + f' · 그래프 관문 문제 {len(probs)}건' + ('' if hard else '(옛 편이라 막지 않음 — gfxgate.ENFORCE)')
    return (not hard), [head] + ['  ' + p for p in probs[:40]] + ([f'  … 외 {len(probs) - 40}건'] if len(probs) > 40 else [])


if __name__ == '__main__':
    if len(sys.argv) < 2: print(__doc__); sys.exit(2)
    ok, out = check(os.path.abspath(sys.argv[1]))
    print(*out, sep='\n'); sys.exit(0 if ok else 1)
