"""BD-1 종이 판 40장 — visual-designer 2026-12-08. SN-1·MD-1 판(sn1boards·md1boards)과 같은 꼴·같은 부품(k1boards):
구겨진 종이 바탕 · 펜 빗금 막대(hatch_bar) · 손 밑줄 · 상자·카드·알약·아이콘 없음 · 가운데 맞춤.
색(board_list.md): 1차 = 주황 #FF5A00 · 2차 = 청록 · 그 밖 = 짙은 회색. 묶음이 아닌 판(나이·크기)은 회색 막대 + 답 숫자만 주황.
판 이름 정본 = ep/BD-1/bd1props.py board() · 내용 = ep/BD-1/board_list.md(대본 v1.6 화면 지시·자막 그대로, 새 숫자 0).
숫자: loop/slot1214/calc_out_1207m_e·f·g·h·k.txt를 그대로 읽고 대본 자막과 같은지 assert. size8 막대 길이만 calc_1207h.py를
그대로 불러 단지별 값을 받음(판에 숫자 글자는 안 씀 · 8곳·가운데 값은 calc_out과 assert).
판 글은 S()로 script.md·board_list.md에 그대로 있는지 assert — 새 말 짓지 않기.
사용: py -3.12 bd1boards.py [이름 ...]   (없으면 전부) → work/video/public/bg/bd1/board/<이름>.png
"""
import os, sys, re, math, io, importlib.util, statistics as st, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'K-1-shots'))
from k1boards import (W, H, INK, GREY, OR, F_B, F_M, F_X, font, canvas, T, TF, hand_under, hand_arrow, hatch_bar)
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding='utf-8')
WORK = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'BD-1')
SL = os.path.join(WORK, 'research', 'longform', 'loop', 'slot1214b')
OUT = os.path.join(WORK, 'video', 'public', 'bg', 'bd1', 'board')
LINE = (206, 198, 186)
DG = (66, 66, 72)              # 그 밖
TE = (0, 128, 122)             # 2차 청록
PALE = (196, 188, 174)
rd = lambda p: open(p, encoding='utf-8').read()
SC, BL = rd(os.path.join(EP, 'script.md')), rd(os.path.join(EP, 'board_list.md'))
CE, CF, CG, CH, CK = (rd(os.path.join(SL, f'calc_out_1216_{k}.txt')) for k in 'efghk')
RAW1 = rd(os.path.join(os.path.dirname(SL), 'slot1214', 'raw', 'sd_1127.txt'))
BIG = 120
SRC_RT = '국토교통부 아파트 매매 실거래(성남시 분당구) · 해제 뺌 · 단지별 ㎡당 거래가 가운데 값'


def S(s, src=None):
    assert s in (src if src is not None else SC + BL), ('대본·목록에 없는 말', s)
    return s


def source(d, s, size=26):
    while size > 16 and font(F_M, size).getlength(s) > 1820: size -= 1
    T(d, (W - 48, H - 44), s, size, (110, 110, 116), F_M, 'rs')


def dashed(d, a, b, color=GREY, w=4, seg=20):
    L_ = math.dist(a, b); n = int(L_ / (seg * 1.8)) + 1
    for i in range(n):
        t0 = i * seg * 1.8 / L_; t1 = min(1, t0 + seg / L_)
        d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=color, width=w)


def TM(d, y, parts, size, f=F_X, maxw=1780, cx=W / 2):
    while size > 20 and sum(font(f, size).getlength(s) for s, _ in parts) > maxw: size -= 2
    x = cx - sum(font(f, size).getlength(s) for s, _ in parts) / 2
    for s, c in parts:
        d.text((x, y), s, font=font(f, size), fill=c, anchor='lm'); x += font(f, size).getlength(s)
    return size


# ── calc_out 그대로 읽기 + 대본 자막 대조 ─────────────────────────────
def grp(txt, name):
    m = re.search(name + r' · 발표 전 해\(Y0→Y1\) \+([\d.]+)% · 발표 뒤 1년\(Y1→Y2\) \+([\d.]+)% · 그다음 해\(Y2→Y3\) \+([\d.]+)% · 3년 통틀어\(Y1→Y3\) \+([\d.]+)%', txt)
    return tuple(m.groups())
G1, G2, GX, GO = grp(CE, '1차 12곳'), grp(CE, '2차 14곳'), grp(CE, '그밖 120곳'), grp(CE, '그밖1996전 72곳')
assert G1 == ('9.6', '24.7', '20.8', '54.9') and GX == ('5.9', '8.4', '29.0', '43.4') and G2 == ('7.1', '10.4', '31.1', '44.4') and GO == ('5.9', '9.8', '37.3', '51.2')
assert re.search(r'거래\(해제 뺌\) 네 해 17946', CE) and '네 해 모두 5건 이상 단지 146곳' in CE
for s in ('1차 12곳 +9.6% · 그 밖 120곳 +5.9%', '1차 12곳 +24.7% · 그 밖 120곳 +8.4%', '1차 12곳 +20.8% · 그 밖 120곳 +29.0%',
          '1차 12곳 +54.9% · 2차 14곳 +44.4% · 그 밖 120곳 +43.4%', '그 밖 1996년 이전 72곳 +51.2%', '2차 14곳 · +7.1% · +10.4% · +31.1%',
          '해제 뺌 17,946건', '146곳의 가운데 +44.6%'):
    assert s in SC, s
assert '145곳 가운데 3년(Y1→Y3) +44.6%' in CF
AGE = re.search(r'1996 이전 98곳 3년 \+([\d.]+)% .*\n  1997 이후 48곳 3년 \+([\d.]+)%', CF).groups()
assert AGE == ('50.3', '26.6') and '1996년 이전 98곳 +50.3% · 1997년 이후 48곳 +26.6%' in SC
# 1차 단지별(g)
P1 = []
for nm, a, b, ns in re.findall(r'^  (.+)\(\S+?동,\d{4}\) .*? · Y1→Y3 \+([\d.]+)% · 발표 뒤 첫해 \+([\d.]+)% · 건수 \[([\d, ]+)\]', CG, re.M):
    P1.append([nm, float(a), float(b), [int(x) for x in ns.split(",")]])
assert len(P1) == 12 and P1[0][0] == '시범현대' and P1[0][1] == 64.6 and min(p[1] for p in P1) == 21.1 and min(p[2] for p in P1) == 5.8
BIG20 = [p for p in P1 if min(p[3]) > 20]
assert len(BIG20) == 6 and '해마다 20건 넘는 여섯 곳만' in BL
assert '시범현대 +64.6% · 1차 최하위 1곳 +21.1%' in SC and '가장 덜 오른 단지 +5.8%' in SC
assert re.search(r'시범현대\(서현동,1991\) 1277 / 1495 / 1926 / 2460', CE)
assert f'{1495 * 84 / 10000:.1f}' == '12.6' and f'{2460 * 84 / 10000:.1f}' == '20.7' and '12.6억 → 20.7억' in SC
# 2차 파크타운(h ②)
PK = dict(re.findall(r'^  파크타운\((\S+?)\)\(수내동,1993\) 3년 \+([\d.]+)%', CH, re.M))
assert PK == {'서안': '55.1', '대림': '48.0', '롯데': '33.8', '삼익': '30.4'} and '서안 +55.1% · 구역 안 다른 세 단지 +30.4~48.0%' in SC
# 20건+ 37곳(h ③)
TOP = re.findall(r'^  상 한솔마을\((\d)단지\)\(주공\)\(정자동,\d+,그밖\) \+([\d.]+)%', CH, re.M)
assert TOP == [('4', '81.5'), ('5', '76.8'), ('6', '73.9')] and '한솔마을 4단지(주공) +81.5% · 5단지(주공) +76.8%' in SC and '한솔마을 6단지(주공) +73.9%' in SC
PV = re.search(r'하 파크뷰\(정자동,2004,그밖\) \+([\d.]+)%', CH).group(1); M37 = re.search(r'20건\+ 41곳 가운데 3년 \+([\d.]+)%', CH).group(1)
assert (PV, M37) == ('17.6', '51.4') and '파크뷰(2004년 준공) +17.6% · 41곳 가운데 +51.4%' in SC
# 면적(h ④·④-2·④-3)
SZ = re.findall(r'^  (60㎡ 이하|60~85㎡|85㎡ 넘음) (\d+)칸 3년 \+([\d.]+)%', CH, re.M)
assert SZ[:3] == [('60㎡ 이하', '55', '60.2'), ('60~85㎡', '66', '46.0'), ('85㎡ 넘음', '63', '29.8')]
assert SZ[3:6] == [('60㎡ 이하', '46', '62.0'), ('60~85㎡', '49', '47.9'), ('85㎡ 넘음', '38', '33.5')]
assert '60㎡ 이하 55칸 +60.2% · 60~85㎡ 66칸 +46.0% · 85㎡ 넘음 63칸 +29.8%' in SC and '60㎡ 이하 46칸 +62.0% · 60~85㎡ 49칸 +47.9% · 85㎡ 넘음 38칸 +33.5%' in SC
assert '8곳 · 작은 쪽 가운데 +68.5% · 큰 쪽 +32.7% · 작은 쪽이 더 오른 곳 8곳' in CH and '8곳 모두 작은 쪽이 더 오름' in SC
# 거래 건수(h ①)
D1 = re.search(r'1차 12곳 합 \[\d+, (\d+), (\d+), \d+\] · Y1→Y2 \+([\d.]+)%', CH).groups()
DX = re.search(r'그밖 120곳 합 \[\d+, (\d+), (\d+), \d+\] · Y1→Y2 \+([\d.]+)%', CH).groups()
assert D1 == ('373', '473', '26.8') and DX == ('3173', '4750', '49.7') and '1차 12곳 373 → 473건(+26.8%) · 그 밖 120곳 3,173 → 4,750건(+49.7%)' in SC
# 구역 호수(S1 원문)
Z1 = {'샛별마을': 2843, '양지마을': 4392, '시범단지': 3713}
for v in Z1.values(): assert f'호 {v:,}' in RAW1
assert sum(Z1.values()) == 10948 and '호 10,948' in RAW1 and '분당 선도지구 3구역 10,948호' in SC
Z2 = {'이매촌1': 1734, '시범단지1': 4200, '파크타운': 3025, '푸른마을': 2598, '한솔마을2': 1872}
assert sum(Z2.values()) == 13429 and ' · '.join(f'{k} {v:,}' for k, v in Z2.items()) in SC and '5개 구역 13,429호' in SC
# 동별(f) — 대본 자막과 같은지만 (판은 motion 지도)
assert '구미동 14곳 +59.1%' in CF and '대장동 4곳 +14.1%' in CF

# size8: calc_1207h.py를 그대로 불러 pair 받기(출력은 버림)
def _load_pair():
    spec = importlib.util.spec_from_file_location('h', os.path.join(SL, 'calc_1207h.py')); m = importlib.util.module_from_spec(spec)
    cwd = os.getcwd(); os.chdir(SL)
    try:
        _o = sys.stdout; sys.stdout = open(os.devnull, 'w', encoding='utf-8')
        try: spec.loader.exec_module(m)
        finally: sys.stdout.close(); sys.stdout = _o
    finally: os.chdir(cwd)
    return m.pair
PAIR = None


B = {}
def board(fn):
    B[fn.__name__] = fn; return fn


def ttl(d, s, y=110, size=BIG, color=INK):
    return TF(d, (W // 2, y), s, size, color, F_X)


def vbars(im, items, base=840, top=330, bw=300, gap=180, vmax=None, nsize=BIG, lsize=62):
    """items: (이름, 값, 색, 위 글, 위 글 색, 아래 작은 줄). 값 None = 빈 점선 막대 자리."""
    d = ImageDraw.Draw(im); n = len(items); vmax = vmax or max(v for _, v, *_ in items if v)
    tot = n * bw + (n - 1) * gap; x = (W - tot) // 2; Yv = lambda v: base - (base - top) * v / vmax; xs = []
    for i, (lab, v, col, tx, tcol, sub) in enumerate(items):
        if v is None:
            yt = top + (base - top) * 0.55
            for a, b in (((x, yt), (x + bw, yt)), ((x, yt), (x, base)), ((x + bw, yt), (x + bw, base))): dashed(d, a, b, PALE, 4)
        else:
            yt = Yv(v); hatch_bar(im, (x, yt, x + bw, base), col, seed=31 + i, step=13, width=5); d = ImageDraw.Draw(im)
        if tx: T(d, (x + bw / 2, yt - nsize * 0.55), tx, nsize, tcol, F_X)
        TF(d, (x + bw / 2, base + 62), lab, lsize, INK if v is not None else PALE, F_X, maxw=bw + gap - 20)
        if sub: TF(d, (x + bw / 2, base + 128), sub, 40, GREY if v is not None else PALE, F_B, maxw=bw + gap - 20)
        xs.append((x, x + bw)); x += bw + gap
    d.line([(xs[0][0] - 80, base), (xs[-1][1] + 80, base)], fill=GREY, width=4)
    return Yv, xs


def pct(v): return f'+{v}%'


# ── 0. 여는 질문 ──────────────────────────────────────────────────────
@board
def myth_q(im):
    d = ImageDraw.Draw(im); S('선도지구로 뽑히면 → 더 오른다?')
    T(d, (W // 2, 330), '선도지구로 뽑히면', 150, INK, F_X)
    hand_arrow(d, (W // 2, 450), (W // 2, 560), INK, 8)
    TM(d, 690, [('더 오른다', INK), ('?', OR)], 190)
    w = font(F_X, 190).getlength('더 오른다?'); hand_under(d, W / 2 - w / 2, W / 2 + w / 2, 820, color=OR, seed=11)


@board
def deals18k(im):
    d = ImageDraw.Draw(im)
    T(d, (W // 2, 470), S('1만 8천 건'), 300, OR, F_X)
    TF(d, (W // 2, 740), S('2022년 12월~2026년 11월 계약 · 해제 거래 뺌'), 66, INK, F_X)
    source(d, S('국토교통부 아파트 매매 실거래(성남시 분당구) · 2022-12~2026-11 계약 · 해제 뺌 17,946건'))


# ── 2. 선도지구가 뭔가 ────────────────────────────────────────────────
@board
def law_line(im):
    d = ImageDraw.Draw(im); S('지은 지 20년 넘은 100만㎡ 이상 계획도시')
    T(d, (W // 2, 360), '지은 지 20년 넘은', 140, INK, F_X)
    T(d, (W // 2, 560), '100만㎡ 이상 계획도시', 140, INK, F_X)
    w = font(F_X, 140).getlength('100만㎡ 이상 계획도시'); hand_under(d, W / 2 - w / 2, W / 2 + w / 2, 650, color=OR, seed=21)
    TF(d, (W // 2, 790), S('노후계획도시 정비 및 지원에 관한 특별법 제2조'), 56, GREY, F_B)
    source(d, '노후계획도시 정비 및 지원에 관한 특별법 제2조 제1호 · ' + S('법제처 2026-12-07 확인'))


def zone_row(im, names, color, y=520, size=112):
    d = ImageDraw.Draw(im); n = len(names); cw = (W - 160) / n
    for i, (nm, v) in enumerate(names):
        cx = 80 + cw * (i + 0.5); s = TF(d, (cx, y), S(nm), size, INK, F_X, maxw=cw - 40)
        w = font(F_X, s).getlength(nm); hand_under(d, cx - w / 2, cx + w / 2, y + s * 0.62, color=color, width=10, seed=40 + i)
        T(d, (cx, y + s * 0.62 + 90), f'{v:,}호', 64, GREY, F_X)
        if i: d.line([(80 + cw * i, y - 110), (80 + cw * i, y + 200)], fill=LINE, width=3)


@board
def zone1_cards(im):
    d = ImageDraw.Draw(im); S('1차'); S('2024년 11월')
    TM(d, 150, [('1차', OR), ('  ·  2024년 11월  ·  ', INK), (f'{sum(Z1.values()):,}호', INK)], 96)
    zone_row(im, list(Z1.items()), OR, y=520, size=150)
    source(d, S('국토교통부 보도자료 2024-11-27') + ' · 참고1 분당 신도시 선도지구 선정 결과 · 목련마을 연립 1,107호 별도')


@board
def zone2_cards(im):
    d = ImageDraw.Draw(im); S('2차'); S('2026년 9월')
    TM(d, 150, [('2차', TE), ('  ·  2026년 9월  ·  ', INK), (f'{sum(Z2.values()):,}호', INK)], 96)
    zone_row(im, list(Z2.items()), TE, y=520, size=100)
    source(d, S('비전성남 2026-09-29') + ' · 2026년 분당 특별정비구역 5개 구역 · ' + S('12월 지정·고시 계획'))


# ── 3. 네 해 ──────────────────────────────────────────────────────────
YR = ['2022-12~2023-11', '2023-12~2024-11', '2024-12~2025-11', '2025-12~2026-11']
@board
def cal_strip(im):
    d = ImageDraw.Draw(im); ttl(d, '1년씩 네 칸', 110); S('1년씩'); S('네 칸')
    x0, x1, y0, y1 = 140, 1780, 430, 600; cw = (x1 - x0) / 4
    for i, s in enumerate(YR):
        a, b = x0 + cw * i + 14, x0 + cw * (i + 1) - 14
        hatch_bar(im, (a, y0, b, y1), PALE if i != 1 else (150, 144, 132), seed=60 + i, step=18, width=3); d = ImageDraw.Draw(im)
        T(d, ((a + b) / 2, y1 + 56), s, 44, INK, F_X)
    for i, lab in enumerate((S('발표 전 해'), S('발표 뒤 첫해'), S('그다음 해'))):
        ca, cb = x0 + cw * (i + 0.5), x0 + cw * (i + 1.5); yy = y0 - 40
        d.arc((ca, yy - 120, cb, yy + 120), 200, 340, fill=OR if i == 1 else INK, width=7)
        hand_arrow(d, (cb - 34, yy - 52), (cb - 8, yy - 18), OR if i == 1 else INK, 6)
        T(d, ((ca + cb) / 2, yy - 150), lab, 60, OR if i == 1 else INK, F_X)
    xv = x0 + cw * 2; d.line([(xv, y0 - 30), (xv, y1 + 120)], fill=OR, width=8)
    T(d, (xv, y1 + 175), S('1차 발표'), 64, OR, F_X); T(d, (xv, y1 + 240), '2024-11-27', 40, GREY, F_B)
    source(d, SRC_RT + ' · 1년 = 12월~이듬해 11월 계약')


def gbars(im, title, sub, v1, vx, show, lab1='1차 12곳', labx='그 밖 120곳', fmt=pct):
    d = ImageDraw.Draw(im); ttl(d, title, 105)
    if sub: T(d, (W // 2, 210), sub, 44, GREY, F_B)
    items = ((S(lab1), float(v1), OR, fmt(v1) if show else '?', OR, None), (S(labx), float(vx), DG, fmt(vx) if show else '?', DG, None))
    vbars(im, items, vmax=60, top=330, base=800)
    source(ImageDraw.Draw(im), SRC_RT + ' · 네 해 모두 5건 이상 146곳')


@board
def pre_q(im): gbars(im, S('발표 전 해'), YR[0] + ' → ' + YR[1], G1[0], GX[0], False)
@board
def pre_a(im): gbars(im, S('발표 전 해'), YR[0] + ' → ' + YR[1], G1[0], GX[0], True)
@board
def first_q(im): gbars(im, S('발표 뒤 첫해'), YR[1] + ' → ' + YR[2], G1[1], GX[1], False)
@board
def first_a(im): gbars(im, S('발표 뒤 첫해'), YR[1] + ' → ' + YR[2], G1[1], GX[1], True)
@board
def second_a(im): gbars(im, S('그다음 해'), YR[2] + ' → ' + YR[3], G1[2], GX[2], True)
@board
def span_a(im): gbars(im, S('발표 전 1년 → 최근 1년'), YR[1] + ' → ' + YR[3], G1[3], GX[3], True)


def sameage(im, show):
    d = ImageDraw.Draw(im); ttl(d, S('1996년 이전 준공끼리'), 105); T(d, (W // 2, 210), S('발표 전 1년 → 최근 1년'), 44, GREY, F_B)
    items = (('1차', float(G1[3]), OR, pct(G1[3]) if show else '?', OR, '12곳 · 1991~1994 준공'),
             ('그 밖', float(GO[3]), DG, pct(GO[3]) if show else '?', DG, S('1996년 이전 72곳')),
             ('그 밖', None, PALE, None, PALE, S('1997년 이후')))
    S('1991~1994 준공')
    vbars(im, items, vmax=60, top=330, base=800, bw=260, gap=230, nsize=100)
    source(d, SRC_RT)


@board
def sameage_q(im): sameage(im, False)
@board
def sameage_a(im): sameage(im, True)


# ── 3-1. 1차끼리 ──────────────────────────────────────────────────────
@board
def p1_dots(im):
    d = ImageDraw.Draw(im); ttl(d, '1차 12곳', 100); T(d, (W // 2, 205), S('발표 전 1년→최근 1년 오른 폭'), 50, GREY, F_X)
    x0, x1, yb = 180, 1740, 640; lo, hi = 15, 70; X = lambda v: x0 + (x1 - x0) * (v - lo) / (hi - lo)
    d.line([(x0, yb), (x1, yb)], fill=GREY, width=4)
    for t in range(20, 71, 10):
        d.line([(X(t), yb - 12), (X(t), yb + 12)], fill=GREY, width=3); T(d, (X(t), yb + 50), f'+{t}%', 38, GREY, F_B)
    # 점 쌓기: 같은 자리(점 지름 안)면 위로
    placed = []
    for p in sorted(P1, key=lambda p: p[1]):
        x = X(p[1]); lvl = 0
        while any(abs(x - px) < 46 and lvl == pl for px, pl in placed): lvl += 1
        placed.append((x, lvl)); p.append((x, yb - 34 - lvl * 50))
    big = {p[0] for p in BIG20}
    lab_y = {'양지마을(5단지)(한양515-529)': 820, '시범현대': 330, '양지마을(5단지)(한양501-514)': 820, '시범우성': 440, '샛별마을(우방)': 330, '양지마을(금호1)': 440}
    lab_a = {'양지마을(5단지)(한양515-529)': 'rm', '시범현대': 'mm', '양지마을(5단지)(한양501-514)': 'mm', '시범우성': 'rm', '샛별마을(우방)': 'lm', '양지마을(금호1)': 'rm'}
    lab_dx = {'양지마을(5단지)(한양515-529)': -6, '시범현대': 0, '양지마을(5단지)(한양501-514)': 0, '시범우성': 14, '샛별마을(우방)': -14, '양지마을(금호1)': -6}
    for p in P1:
        x, y = p[4]; c = OR
        r = 20 if p[0] in big else 15
        d.ellipse((x - r, y - r, x + r, y + r), fill=c if p[0] in big else (255, 170, 120))
    for p in P1:
        if p[0] not in big: continue
        x, y = p[4]; ly = lab_y[p[0]]; up = ly < y
        nm = p[0].replace('양지마을(5단지)(한양501-514)', '양지마을 5단지(한양501-514)').replace('샛별마을(우방)', '샛별마을 우방').replace('양지마을(5단지)(한양515-529)', '양지마을 5단지(한양515-529)').replace('양지마을(금호1)', '양지마을 금호1')
        S(p[0], open(os.path.join(SL, 'calc_out_1216_g.txt'), encoding='utf-8').read())
        if up: d.line([(x, y - 24), (x, ly + 30)], fill=GREY, width=3)
        else: d.line([(x, yb + 4), (x, ly - 30)], fill=GREY, width=3)
        hi_ = p[0] == '시범현대'
        anc = lab_a[p[0]]; xx = x + lab_dx[p[0]]
        T(d, (xx, ly), nm, 52 if hi_ else 42, OR if hi_ else INK, F_X, anc)
        if hi_: T(d, (xx, ly - 62), pct(p[1]), 64, OR, F_X)
    lo_p = min(P1, key=lambda p: p[1]); x, y = lo_p[4]
    T(d, (x, 330), pct(lo_p[1]), 54, INK, F_X); d.line([(x, 366), (x, y - 20)], fill=GREY, width=3)
    T(d, (W // 2, 940), '큰 점 = ' + S('해마다 20건 넘는') + ' 단지', 40, GREY, F_B)
    source(d, SRC_RT)


def p1_low(im, show):
    d = ImageDraw.Draw(im); ttl(d, S('발표 뒤 첫해'), 105)
    lo = min(p[2] for p in P1); assert f'{lo:.1f}' == '5.8' and G1[1] == '24.7'   # 12/9 반올림 섞임 → 앞 판과 같은 소수 한 자리
    items = ((S('1차 12곳 가운데'), float(G1[1]), OR, pct(G1[1]) if show else '?', OR, None),
             (S('가장 덜 오른 단지'), lo, OR, pct(f'{lo:.1f}') if show else '?', INK, None))
    assert round(float(G1[1])) == 25 and round(min(p[2] for p in P1)) == 6
    S("'1차 12곳 가운데' 25% · '가장 덜 오른 단지' 6%")
    vbars(im, items, vmax=30, top=330, base=800)
    source(d, SRC_RT + ' · ' + S('발표 뒤 첫해 1차 12곳 가운데 +24.7% · 가장 덜 오른 단지 +5.8%'))


@board
def p1_low_q(im): p1_low(im, False)
@board
def p1_low_a(im): p1_low(im, True)


def won84(im, show):
    d = ImageDraw.Draw(im); ttl(d, S('시범현대') + ' · ' + S('전용 84㎡'), 105)
    rows = ((S('첫 발표 전 1년'), S('㎡당 1,495만원 × 84'), '12억 6천', INK), (S('최근 1년'), S('㎡당 2,460만원 × 84'), '20억 7천', OR))
    for i, (k, f, a, c) in enumerate(rows):
        y = 470 + i * 300
        T(d, (W // 2, y - 95), k, 46, GREY, F_X)
        TM(d, y, [(f, INK), ('  =  ', GREY), (a if show else '?', c if show else GREY)], 100)
    S('12억 6천 → 20억 7천')
    source(d, S('84㎡ 환산은 계산 예시(실제 거래 면적 섞임)') + ' · ㎡당 가운데 2023-12~2024-11 → 2025-12~2026-11')


@board
def won84_q(im): won84(im, False)
@board
def won84_a(im): won84(im, True)


# ── 4. 어디가 더 ──────────────────────────────────────────────────────
def p2(im, show):
    d = ImageDraw.Draw(im); ttl(d, '2차 14곳', 105); S('2차 14곳')
    vals = [round(float(v)) for v in G2[:3]]; assert vals == [7, 10, 31]; S('7%·10%·30%')
    items = tuple((lab, v, TE, f'{v}%' if show else '?', TE, yr) for lab, v, yr in
                  zip((S('발표 전 해'), S('발표 뒤 첫해'), S('그다음 해')), vals, (YR[0][:4] + '→' + YR[1][:4] + '년', YR[1][:4] + '→' + YR[2][:4] + '년', YR[2][:4] + '→' + YR[3][:4] + '년')))
    Yv, xs = vbars(im, items, vmax=36, top=330, base=800, bw=280, gap=160, lsize=56); d = ImageDraw.Draw(im)
    xv = xs[2][1] + 60; d.line([(xv, 300), (xv, 800)], fill=TE, width=7)
    T(d, (xv + 20, 330), S('2026년 9월'), 44, TE, F_X, 'lm'); T(d, (xv + 20, 385), '2차 발표', 44, TE, F_X, 'lm')
    source(d, SRC_RT + ' · 12월~이듬해 11월 1년씩 · ' + S('2차 발표 2026-09-29'))


@board
def p2_bars_q(im): p2(im, False)
@board
def p2_bars_a(im): p2(im, True)


def parktown(im, show):
    d = ImageDraw.Draw(im); ttl(d, S('파크타운') + ' 구역', 105); T(d, (W // 2, 210), S('발표 전 1년 → 최근 1년') + ' · 수내동', 44, GREY, F_B)
    vs = sorted(((k, float(v)) for k, v in PK.items()), key=lambda x: -x[1])
    # 12/9 PD: 값 없는 셋째 막대가 빈 막대로 읽힘 → 넷 다 값 열기(이름은 서안만, 33.7%는 자막 범위 30.4~46.2% 안)
    assert 30.4 <= float(PK['롯데']) <= 48.0
    items = tuple((S('서안') if k == '서안' else '', v, TE, pct(PK[k]) if show else '?', OR if k == '서안' else TE, None) for k, v in vs)
    Yv, xs = vbars(im, items, vmax=60, top=330, base=800, bw=250, gap=120, nsize=90, lsize=56); d = ImageDraw.Draw(im)
    a, b = xs[1][0], xs[3][1]; hand_under(d, a, b, 900, color=GREY, width=5, seed=71)
    T(d, ((a + b) / 2, 950), S('구역 안 다른 단지'), 56, INK, F_X)
    source(d, SRC_RT + ' · ' + S('구역 구성 하우징워치 보도'))


@board
def parktown_q(im): parktown(im, False)
@board
def parktown_a(im): parktown(im, True)


def agebars(im, title, rows, vmax, src):
    d = ImageDraw.Draw(im); ttl(d, title, 105); T(d, (W // 2, 210), S('발표 전 1년 → 최근 1년'), 44, GREY, F_B)
    top = max(float(v) for _, v in rows)
    items = tuple((lab, float(v), DG, pct(v), OR if float(v) == top else INK, None) for lab, v in rows)
    vbars(im, items, vmax=vmax, top=330, base=800, bw=280 if len(rows) == 3 else 320, gap=160 if len(rows) == 3 else 220, lsize=58)
    source(d, src)


@board
def age_a(im):
    agebars(im, '준공연도', ((S('1996년 이전 준공 98곳'), AGE[0]), (S('1997년 이후 48곳'), AGE[1])), 60, SRC_RT + ' · 146곳')
    S('준공연도')


@board
def hansol456(im):
    d = ImageDraw.Draw(im); S('한솔마을 주공 4단지')
    TM(d, 150, [('정자동 ', GREY), ('한솔마을 주공', INK), ('  ·  ', GREY), ('구미동 ', GREY), (S('무지개 12단지'), INK)], 84)
    MU = re.search(r'상 무지개\(12단지\)\(주공\)\(구미동,\d+,그밖\) \+([\d.]+)%', CH).group(1); assert MU == '76.8'
    cols = (('한솔 4단지', TOP[0][1]), ('한솔 5단지', TOP[1][1]), ('무지개 12단지', MU), ('한솔 6단지', TOP[2][1])); cw = (W - 160) / 4
    for i, (nm, v) in enumerate(cols):
        cx = 80 + cw * (i + 0.5); s = TF(d, (cx, 440), nm, 84, INK, F_X, maxw=cw - 40)
        T(d, (cx, 600), pct(v), 110, OR if i == 0 else INK, F_X)
        if i: d.line([(80 + cw * i, 330), (80 + cw * i, 680)], fill=LINE, width=3)
    nt = S('어느 선도지구에도 들지 않') + '은 단지'          # 12/9 PD: "묶음 '그 밖'" 뜻 모름 → 대본 146행 말
    T(d, (W // 2, 820), nt, 72, DG, F_X)
    w = font(F_X, 72).getlength(nt); hand_under(d, W / 2 - w / 2, W / 2 + w / 2, 870, color=DG, seed=91)
    source(d, SRC_RT + ' · ' + S('해마다 20건 넘게 거래된 단지 중 발표 전 1년→최근 1년 상위'))


@board
def parkview(im):
    d = ImageDraw.Draw(im); ttl(d, S('해마다 20건 넘게 거래된 41곳 중'), 105, 84)
    items = (('41곳 가운데', float(M37), DG, pct(M37), INK, None), (S('파크뷰(2004년 준공)'), float(PV), DG, pct(PV), OR, S('선도지구 1차·2차가 아닌') + ' 단지'))
    S('41곳 가운데')
    vbars(im, items, vmax=60, top=330, base=800, lsize=56)
    source(d, SRC_RT + ' · ' + S('발표 전 1년→최근 1년'))


# ── 4-1. 집 크기 ─────────────────────────────────────────────────────
def size_b(im, show, rows, title):
    d = ImageDraw.Draw(im); ttl(d, title, 105); T(d, (W // 2, 210), S('발표 전 1년 → 최근 1년') + ' · 전용면적', 44, GREY, F_B)
    S('전용')
    top = max(float(v) for _, _, v in rows)
    items = tuple((S(b), float(v), DG, pct(v) if show else '?', (OR if float(v) == top else INK) if show else GREY, f'{n}칸') for b, n, v in rows)
    vbars(im, items, vmax=70, top=330, base=800, bw=280, gap=160, lsize=60)
    source(d, S('146곳 안 단지×면적대(네 해 모두 5건 이상)') + ' · ㎡당 가운데')


@board
def size_q(im): size_b(im, False, SZ[:3], '집 크기별')
@board
def size_a(im): size_b(im, True, SZ[:3], '집 크기별')
@board
def size_old_a(im): size_b(im, True, SZ[3:6], S('1996년 이전 준공 단지만'))


@board
def size8(im):
    global PAIR
    PAIR = PAIR or _load_pair()
    assert len(PAIR) == 8 and all(p[1] > p[2] for p in PAIR)
    assert f'{st.median(p[1] for p in PAIR) * 100:+.1f}' == '+68.5' and f'{st.median(p[2] for p in PAIR) * 100:+.1f}' == '+32.7'
    d = ImageDraw.Draw(im); ttl(d, S('같은 단지 안'), 90, 96)
    TM(d, 185, [('■ ', OR), (S('60㎡ 이하'), INK), ('     ■ ', DG), (S('85㎡ 넘음'), INK)], 46, F_X)
    rows = sorted(PAIR, key=lambda p: -p[1]); vmax = max(p[1] for p in rows)
    x0, x1, y = 760, 1760, 255; rh = 84
    for i, (k, a, c) in enumerate(rows):
        yy = y + i * rh; nm = k[0]
        TF(d, (x0 - 30, yy + 30), nm, 40, INK, F_X, 'rm', maxw=600)
        hatch_bar(im, (x0, yy + 4, x0 + (x1 - x0) * a / vmax, yy + 30), OR, seed=100 + i, step=10, width=3)
        hatch_bar(im, (x0, yy + 36, x0 + (x1 - x0) * max(c, 0.005) / vmax, yy + 62), DG, seed=200 + i, step=10, width=3); d = ImageDraw.Draw(im)
    d.line([(x0, y - 10), (x0, y + 8 * rh)], fill=GREY, width=4)
    T(d, (W // 2, y + 8 * rh + 42), S('8곳 모두 작은 쪽이 더 오름'), 50, OR, F_X)
    source(d, S('같은 단지 안 60㎡ 이하·85㎡ 넘음 둘 다 네 해 5건 이상 8곳') + ' · 발표 전 1년→최근 1년 ㎡당 가운데 · 막대 길이 = 오른 폭')


# ── 5. 거래 건수 ──────────────────────────────────────────────────────
def deals(im, show):
    d = ImageDraw.Draw(im); ttl(d, '거래 건수', 105); S('거래 건수')
    T(d, (W // 2, 210), S('해제 뺀 매매 건수') + ' · 발표 전 해 → 발표 뒤 첫해', 44, GREY, F_B)
    base, h0 = 820, 230                                          # 발표 전 해 막대 높이를 같게 두고 늘어난 비율만 비교
    for cx, (a, b, g), col, lab in ((W * 0.29, D1, OR, '1차 12곳'), (W * 0.71, DX, DG, '그 밖 120곳')):
        a, b = int(a), int(b); bw = 200
        for j, (v, xx) in enumerate(((a, cx - bw - 30), (b, cx + 30))):
            ht = h0 * v / a; hatch_bar(im, (xx, base - ht, xx + bw, base), col if j else PALE, seed=300 + j + int(cx), step=13, width=5); d = ImageDraw.Draw(im)
            T(d, (xx + bw / 2, base - ht - 40), f'{v:,}건', 50, INK, F_X)
            T(d, (xx + bw / 2, base + 44), ('발표 전 해', '발표 뒤 첫해')[j], 38, GREY, F_X)
        d.line([(cx - bw - 70, base), (cx + bw + 70, base)], fill=GREY, width=4)
        T(d, (cx, base + 120), S(lab), 64, INK, F_X)
        ans = float(g) == max(float(D1[2]), float(DX[2]))      # 12/9 PD: 답 거꾸로 읽힘 → 큰 값만 주황
        T(d, (cx, 320), f'+{g}%' if show else '?', 100, (OR if ans else INK) if show else GREY, F_X)
        if show and ans:
            w = font(F_X, 100).getlength(f'+{g}%'); hand_under(d, cx - w / 2, cx + w / 2, 385, color=OR, seed=37)
    source(d, S('2023-12~2024-11 → 2024-12~2025-11') + ' · 막대는 발표 전 해를 같은 높이로 맞춤')


@board
def deals_q(im): deals(im, False)
@board
def deals_a(im): deals(im, True)


@board
def ask_vs_real(im):
    d = ImageDraw.Draw(im)
    for cx, a, b, c in ((W * 0.27, S('부르는 값'), '(호가)', GREY), (W * 0.73, S('실제 팔린 값'), '(실거래)', OR)):
        T(d, (cx, 470), a, 130, c, F_X); T(d, (cx, 620), b, 80, c, F_X)
    S("'부르는 값(호가)'"); S("'실제 팔린 값(실거래)'")
    T(d, (W / 2, 520), '≠', 180, INK, F_B)
    w = font(F_X, 130).getlength('실제 팔린 값'); hand_under(d, W * 0.73 - w / 2, W * 0.73 + w / 2, 700, color=OR, seed=33)


# ── 6. 누구라면 ──────────────────────────────────────────────────────
@board
def three_roads(im):
    # 12/9 PD: 세 갈래 뜻 모름·숫자 없음 → 갈래 이름 = 대본 188·192·203행 말, 숫자 = 그 갈래 자막 값 하나
    d = ImageDraw.Draw(im); o = (W / 2, 985)
    M45 = re.search(r'구미동 14곳 \+([\d.]+)%', CF).group(1), re.search(r'대장동 4곳 \+([\d.]+)%', CF).group(1)
    S('2027년 9,286호 지정 계획')
    cols = ((330, ('먼저 뽑힌 단지를', '가지고 있다면'), OR, [('같은 나이끼리', 40)], [(f'{pct(G1[3])} vs {pct(GO[3])}', 76)]),
            (W / 2, ('안 뽑힌 단지를', '가지고 있다면'), DG, [('성남시 일정', 40)], [('2027년', 64), ('9,286호 지정', 64)]),
            (W - 330, ('사려는 쪽이라면', ''), INK, [('동에 따라', 40)], [(f'{pct(M45[0])} vs {pct(M45[1])}', 76)]))
    S('먼저 뽑힌 단지를 가지고 있다면'); S('안 뽑힌 단지를 가지고 있다면'); S('사려는 쪽이라면'); S('같은 나이 단지끼리'); S('동에 따라')
    for cx, (l1, l2), c, sub, big in cols:
        T(d, (cx, 150), l1, 64, c, F_X); l2 and T(d, (cx, 232), l2, 64, c, F_X)
        y = 350
        for t, z in sub: T(d, (cx, y), t, z, GREY, F_X); y += 70
        for t, z in big: TF(d, (cx, y + 10), t, z, c, F_X, maxw=560); y += 78
        hand_arrow(d, o, (cx + (o[0] - cx) * 0.12, y + 40), c, 8)
    d.ellipse((o[0] - 18, o[1] - 18, o[0] + 18, o[1] + 18), fill=INK)
    source(d, SRC_RT + ' · 발표 전 1년→최근 1년 · ' + S('비전성남 2026-11-25'))


def calendar(im, year, dots, title, color=OR, hi=None):
    d = ImageDraw.Draw(im); ttl(d, title, 100)
    x0, y0, cw, ch = 260, 230, 350, 230
    for m in range(1, 13):
        r, c = (m - 1) // 4, (m - 1) % 4; x, y = x0 + c * cw, y0 + r * ch
        T(d, (x + 30, y + 40), f'{m}월', 54, INK if m in dots or m == hi else PALE, F_X, 'lm')
        d.line([(x + 10, y + ch - 20), (x + cw - 30, y + ch - 20)], fill=LINE, width=3)
        if m in dots:
            d.ellipse((x + 200, y + 18, x + 244, y + 62), fill=color)
            TF(d, (x + 30, y + 130), dots[m], 48, INK, F_X, 'lm', maxw=cw - 50)
        if m == hi:
            T(d, (x + 30, y + 130), S('지정·고시?'), 58, OR, F_X, 'lm')
            w = font(F_X, 58).getlength('지정·고시?'); hand_under(d, x + 30, x + 30 + w, y + 175, color=OR, seed=51)
    return d


@board
def cal2027(im):
    dots = {2: S('자문 신청'), 4: S('평가 제안'), 5: S('결과'), 6: S('주민 동의서'), 7: S('주민 동의서'), 9: S('지정·고시')}
    d = calendar(im, 2027, dots, '2027년 ' + S('성남시') + ' 일정', DG)
    source(d, S('비전성남 2026-11-25') + ' · ' + S('자문 신청 2027-02-22~26 · 평가 제안 4/15~16 · 결과 5/21 · 본안(주민 동의서) 6/1~7/30 · 9월 이후 접수 순 지정·고시'))


@board
def cal2027_dec(im):
    # 대본 199~201행 '나중에 뽑힌 단지라면, 성남시가 12월에 하겠다고 한' = 2026년 12월(비전성남 2026-09-29) — 2027년 달력이 아님
    d = calendar(im, 2026, {9: '2차 발표'}, S('2026년') + ' · 2차 5구역', TE, hi=12)
    source(d, S("비전성남 2026-09-29 '12월 지정·고시 계획'") + ' · ' + S('올리기 전 다시 확인'))


# ── 7. 놓치기 쉬운 것 ─────────────────────────────────────────────────
def mini_bars(im, cx, vals, base=820, h=300, bw=110, gap=40):
    d = ImageDraw.Draw(im); n = len(vals); x = cx - (n * bw + (n - 1) * gap) / 2; vmax = 70
    for i, (lab, v) in enumerate(vals):
        t = base - h * float(v) / vmax; hatch_bar(im, (x, t, x + bw, base), DG, seed=400 + i + int(cx), step=11, width=4); d = ImageDraw.Draw(im)
        T(d, (x + bw / 2, t - 32), pct(v), 40, INK, F_X); TF(d, (x + bw / 2, base + 36), lab, 30, GREY, F_X, maxw=bw + gap)
        x += bw + gap
    d.line([(cx - 260, base), (cx + 260, base)], fill=GREY, width=3)


@board
def two_traps_age(im):
    d = ImageDraw.Draw(im)
    for cx, s in ((W * 0.27, S('아파트 나이')), (W * 0.73, S('집 크기'))):
        T(d, (cx, 230), s, 120, INK, F_X)
    d.line([(W / 2, 150), (W / 2, 950)], fill=LINE, width=3)
    mini_bars(im, W * 0.27, (('1996년 이전', AGE[0]), ('1997년 이후', AGE[1])), bw=150, gap=60)
    mini_bars(im, W * 0.73, [(b, v) for b, _, v in SZ[:3]])
    source(ImageDraw.Draw(im), SRC_RT + ' · 발표 전 1년→최근 1년 · 앞 장 막대')


@board
def two_traps_price(im):
    d = ImageDraw.Draw(im)
    for cx, a, b, c in ((W * 0.27, S('부르는 값'), '(호가)', GREY), (W * 0.73, S('팔린 값'), '(실거래)', OR)):
        T(d, (cx, 470), a, 140, c, F_X); T(d, (cx, 620), b, 80, c, F_X)
    T(d, (W / 2, 520), '?', 150, INK, F_X)
    w = font(F_X, 140).getlength('팔린 값'); hand_under(d, W * 0.73 - w / 2, W * 0.73 + w / 2, 700, color=OR, seed=35)


@board
def unfold_names(im):
    d = ImageDraw.Draw(im); d.line([(W / 2, 150), (W / 2, 950)], fill=LINE, width=3)
    for cx, zone, kids in ((W * 0.27, S('파크타운'), [S(k) for k in ('롯데', '대림', '삼익', '서안')]),
                           (W * 0.73, S('한솔마을2'), ['1단지', '2단지', '3단지'] if S('한솔마을 1·2·3단지') else [])):
        T(d, (cx, 230), zone, 120, TE, F_X); w = font(F_X, 120).getlength(zone); hand_under(d, cx - w / 2, cx + w / 2, 300, color=TE, seed=61)
        n = len(kids); y0 = 430; step = 130 if n == 4 else 160
        for i, k in enumerate(kids):
            y = y0 + i * step; hand_arrow(d, (cx - 160, y - 46 if i == 0 else y - step + 30), (cx - 160, y), GREY, 4) if False else None
            T(d, (cx, y), k, 90, INK, F_X)
        hand_arrow(d, (cx, 330), (cx, 375), GREY, 6)
    source(d, S('파크타운 구역 = 롯데·대림·삼익·서안 · 한솔마을2(38구역) = 한솔마을 1·2·3단지 · 언론 보도 기준(하우징워치·스마트투데이·한국경제)'))


# ── 8. 정리 ───────────────────────────────────────────────────────────
@board
def summary(im):
    # 12/9 PD: 반올림 섞임(25%↔24.7%) → 앞 판과 같은 소수 한 자리 · 주황은 답 칸 하나(그다음 해 그 밖) · 44%가 무엇인지 적기
    d = ImageDraw.Draw(im); ttl(d, '정리', 90, 96)
    T(d, (1060, 220), '1차 12곳', 56, INK, F_X); T(d, (1460, 220), '그 밖 120곳', 56, DG, F_X)
    d.line([(200, 270), (1720, 270)], fill=LINE, width=3)
    rows = ((S('발표 뒤 첫해'), G1[1], GX[1], False), (S('그다음 해'), G1[2], GX[2], True), (S('발표 전 1년→최근 1년'), G1[3], GX[3], False),
            (S('같은 나이끼리'), G1[3], GO[3], False))
    for i, (k, a, b, hi) in enumerate(rows):
        y = 340 + i * 118
        TF(d, (820, y), k, 54, INK, F_X, 'rm', maxw=640)
        T(d, (1060, y), pct(a), 72, INK, F_X); T(d, (1460, y), pct(b), 72, OR if hi else INK, F_X)
        if hi: w = font(F_X, 72).getlength(pct(b)); hand_under(d, 1460 - w / 2, 1460 + w / 2, y + 48, color=OR, seed=93)
    T(d, (1460, 340 + 3 * 118 + 50), '(1996년 이전 72곳)', 30, GREY, F_B)
    M145 = re.search(r'145곳 가운데 3년\(Y1→Y3\) \+([\d.]+)%', CF).group(1); assert M145 == '44.6'
    y = 340 + 4 * 118 + 60; d.line([(200, y - 60), (1720, y - 60)], fill=LINE, width=3)
    TM(d, y + 10, [('분당 146곳 오른 폭 가운데 값 ', INK), (pct(M145), INK), ('    ·    60㎡ 이하 ', INK), (pct(SZ[0][2]), INK), (' vs 85㎡ 넘음 ', INK), (pct(SZ[2][2]), INK)], 50)
    source(d, SRC_RT + ' · 발표 전 1년→최근 1년 · ' + S('계산·비교 자료이며 매수·매도 권유가 아닙니다'))


def main(names):
    os.makedirs(OUT, exist_ok=True)
    for n in names or list(B):
        im = canvas(); B[n](im); im.save(os.path.join(OUT, n + '.png')); print(n)


if __name__ == '__main__':
    main(sys.argv[1:])
