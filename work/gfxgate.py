"""그래프 장면 관문 — 12/18 사장님 채택안(work/research/design_1218/tokens.md)의 옛 꼴이 다시 들어오지 않게 렌더 전에 막는다.
lfrender.py gates()가 부른다. 따로:  py -3.12 work/gfxgate.py <ep폴더>

막는 것(지도·사진·손품·투어·질문·브롤 장면은 대상 아님):
 1. 그래프 장면이 gfx 부품을 안 씀 — 옛 그래프 kind(big·pair·rows·bars·lb·table·deals·chart·line)가 props에 있거나,
    컴포지션 KIND에 gfx가 ./parts/gfx 부품으로 이어져 있지 않음.            (tokens.md 머리말: 공용 부품만 조립)
 2. 큰 둥근 모서리(>8px)·알약 막대·회색 트랙·카드 그림자 — gfx 장면을 그리는 코드(parts/gfx/*, 편 tsx의 gfx 칸)와 gfx props에서. (tokens.md 1·4절)
 3. 막대가 0에서 시작하지 않음 — min·base·from·domain 같은 시작값, 음수, max보다 큰 값.  (tokens.md 4절 bar.zero, FT Visual Vocabulary)
 4. 제목이 'N장 ·' 꼬리표뿐이거나 결론 문장이 없음(8자 미만·chapter와 같음).     (tokens.md 2절 type.title, Datawrapper)
 덤: 선 그래프 값이 y.max를 넘어 잘림.

적용 범위: ENFORCE 편(BD-1·LEV-1)과 ENFORCE_FROM 뒤에 만든 편 폴더는 거부, 그 밖의 옛 편은 '참고'로만 찍는다
(하루 한 편 롱폼이 오늘 밤 막히지 않게 — 옛 편을 gfx로 옮기면 ENFORCE에 넣는다).
"""
import os, re, sys, json, glob, datetime
try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__))
VID = os.path.join(HERE, 'video')
GFX = os.path.join(VID, 'src', 'parts', 'gfx')
ENFORCE = {'BD-1', 'LEV-1'}
ENFORCE_FROM = datetime.datetime(2026, 12, 18, 22, 0)
OLD_CHART_KINDS = {'big', 'pair', 'rows', 'bars', 'lb', 'table', 'deals', 'chart', 'line', 'barh', 'barv', 'col', 'cols'}
RADIUS_MAX = 8
CHIP = re.compile(r'^\s*\d+(-\d+)?\s*장\s*[·.:|-]?')
BAD_KEYS = {'radius', 'rounded', 'borderRadius', 'track', 'shadow', 'boxShadow', 'pill', 'min', 'base', 'from0', 'domain', 'start0'}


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
    t = _title_text(d.get('title')).strip()
    if not t: probs.append(f'{tag}: 제목(결론 문장) 없음')
    elif CHIP.match(t) and len(CHIP.sub('', t).strip()) < 8: probs.append(f"{tag}: 제목이 'N장 ·' 꼬리표뿐 — 결론 문장으로")
    elif CHIP.match(t): probs.append(f"{tag}: 제목 앞 'N장 ·' 꼬리표를 빼고 결론 문장만")
    elif len(t.replace(' ', '')) < 8: probs.append(f'{tag}: 제목이 너무 짧음(결론 문장 8자 이상) — "{t}"')
    elif d.get('chapter') and t == str(d['chapter']).strip(): probs.append(f'{tag}: 제목이 장 이름과 같음 — 결론 문장으로')
    if not d.get('source'): probs.append(f'{tag}: 출처 없음')
    ch = d.get('chart')
    if ch in ('barh', 'barv'):
        b = d.get(ch) or {}; rows = b.get('rows' if ch == 'barh' else 'cols') or []
        mx = b.get('max')
        if not isinstance(mx, (int, float)) or mx <= 0: probs.append(f'{tag}: 막대 max 없음/0 이하')
        for r in rows:
            v = r.get('v')
            if not isinstance(v, (int, float)): probs.append(f'{tag}: 막대 값 없음 {r.get("name")}'); continue
            if v < 0: probs.append(f'{tag}: 음수 막대 {r.get("name")}={v} — 0 기준 막대로 못 그림')
            if isinstance(mx, (int, float)) and v > mx: probs.append(f'{tag}: {r.get("name")}={v}가 max {mx}를 넘어 잘림')
        if sum(1 for r in rows if r.get('hl') or r.get('tone') == 'acc') > 1: probs.append(f'{tag}: 주황 강조가 둘 이상(화면당 하나)')
    elif ch == 'line':
        ln = d.get('line') or {}; ymax = (ln.get('y') or {}).get('max')
        for s2 in ln.get('series') or []:
            top = max((p[1] for p in s2.get('pts') or []), default=0)
            if isinstance(ymax, (int, float)) and top > ymax: probs.append(f'{tag}: 선 {s2.get("name")} 최고 {top:.2f}가 y.max {ymax}를 넘어 잘림')
        if sum(1 for s2 in ln.get('series') or [] if s2.get('tone') == 'acc') > 1: probs.append(f'{tag}: 주황 강조 선이 둘 이상')
    else:
        probs.append(f'{tag}: chart는 barh·barv·line 중 하나')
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
