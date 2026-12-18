"""LEV-1 종이 판 — visual-designer 2026-12-17 (PD 16:21 [요청], shot_plan.md 장면 계획 판 줄).
BD-1 판(bd1boards)과 같은 꼴·같은 부품(k1boards): 구겨진 종이 바탕 · 펜 빗금 막대 · 손 밑줄 · 상자·카드·알약·아이콘 없음 · 가운데 맞춤.
색: 1배 짙은 회색 · 2배 청록 · 3배 주황 막대는 판마다 답 하나만 주황(나머지 3배는 짙은 주황 빗금 없이 회색 계열).
숫자: loop/slot1216 원 자료(yh_*_1208.json)와 출력(calib·hold_win·pre_calc·real2021·real_hold)을 그대로 읽고
대본(script.md v1.6) 화면 지시와 같은지 assert. 새 숫자 0. 2010년 앞 2배·3배는 판에 '다시 만든 값' 표시.
손 동그라미는 PD가 Remotion(HandCircle)으로 얹으니 판에 그리지 않음.
사용: py -3.12 lev1boards.py [이름 ...] → work/video/public/bg/lev1/board/<이름>.png
"""
import os, sys, re, math, json, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'K-1-shots'))
from k1boards import (W, H, INK, GREY, OR, F_B, F_M, F_X, font, canvas, T, TF, hand_under, hand_arrow, hatch_bar)
from PIL import ImageDraw

sys.stdout.reconfigure(encoding='utf-8')
WORK = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'LEV-1')
SL = os.path.join(WORK, 'research', 'longform', 'loop', 'slot1216')
OUT = os.path.join(WORK, 'video', 'public', 'bg', 'lev1', 'board')
LINE = (206, 198, 186); DG = (66, 66, 72); TE = (0, 128, 122); PALE = (196, 188, 174)
rd = lambda p: open(os.path.join(SL, p), encoding='utf-8').read()
SC = open(os.path.join(EP, 'script.md'), encoding='utf-8').read()
RS = open(os.path.join(EP, 'research.md'), encoding='utf-8').read()
CAL, HW, PRE, R21, RH = (rd(f) for f in ('calib_out_1208.txt', 'hold_win_out_1208.txt', 'pre_calc_out_1208.txt',
                                          'real2021_out_1209.txt', 'real_hold_out_1209.txt'))
RECON = '2배·3배 = 다시 만든 값'
SRC_Y = 'Yahoo Finance 일봉(^NDX·QQQ·QLD·TQQQ 수정 종가) · 환율·세금 뺀 달러 기준'


def S(s):
    assert s in SC, ('대본에 없는 말', s); return s


def source(d, s, size=26):
    while size > 16 and font(F_M, size).getlength(s) > 1820: size -= 1
    T(d, (W - 48, H - 44), s, size, (110, 110, 116), F_M, 'rs')


def TM(d, y, parts, size, f=F_X, maxw=1780, cx=W / 2):
    while size > 20 and sum(font(f, size).getlength(s) for s, _ in parts) > maxw: size -= 2
    x = cx - sum(font(f, size).getlength(s) for s, _ in parts) / 2
    for s, c in parts:
        d.text((x, y), s, font=font(f, size), fill=c, anchor='lm'); x += font(f, size).getlength(s)
    return size


def dashed(d, a, b, color=GREY, w=4, seg=20):
    L_ = math.dist(a, b); n = int(L_ / (seg * 1.8)) + 1
    for i in range(n):
        t0 = i * seg * 1.8 / L_; t1 = min(1, t0 + seg / L_)
        d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=color, width=w)


# ── 원 자료 그대로 읽기 ─────────────────────────────────────────────
def load(s, adj=True):
    r = json.load(open(os.path.join(SL, f'yh_{s}_1208.json'), encoding='utf-8'))['chart']['result'][0]
    a = r['indicators']['adjclose'][0]['adjclose'] if adj else r['indicators']['quote'][0]['close']
    return [(dt.datetime.fromtimestamp(t, dt.UTC).date(), x) for t, x in zip(r['timestamp'], a) if x]
N = load('NDX', False); TQ = dict(load('TQQQ')); QL = dict(load('QLD')); QQ = dict(load('QQQ'))
assert len(N) == 10370 and N[0][0] == dt.date(1985, 10, 1) and N[-1][0] == dt.date(2026, 11, 27)
t0 = min(TQ); last = N[-1][0]; ND = dict(N)
mul = lambda D: D[max(D)] / D[min(k for k in D if k >= t0)]
X_T, X_L, X_Q, X_N = round(mul(TQ), 1), round(mul(QL), 1), round(mul(QQ), 1), round(ND[last] / ND[t0], 1)
assert (X_T, X_L, X_Q, X_N) == (238.1, 87.4, 17.2, 15.1), (X_T, X_L, X_Q, X_N)
for k in ('238.1', '87.4', '17.2', '15.1'): assert k in RS


def simc(k, cost):
    v = [1.0]
    for i in range(1, len(N)): v.append(v[-1] * max(0.0, 1 + k * (N[i][1] / N[i - 1][1] - 1) - cost / 252))
    return dict(zip([d for d, _ in N], v))
C3 = float(re.search(r'3배 실제 238.1 맞춘 연비용 ([\d.]+)%', CAL).group(1)) / 100
C2 = float(re.search(r'2배 실제 87.4 맞춘 연비용 ([\d.]+)%', CAL).group(1)) / 100
S1, S2, S3 = simc(1, 0), simc(2, C2), simc(3, C3)


def from_(Sx, st):
    ks = [k for k in sorted(Sx) if k >= st]; b = Sx[ks[0]]; return [(k, Sx[k] / b) for k in ks]
P00 = {n: from_(Sx, dt.date(2000, 3, 10)) for n, Sx in (('1배', S1), ('2배', S2), ('3배', S3))}
# 소수 둘째 자리 반올림 경계를 견디게: calib 출력 값과 0.02 안
for n, want in (('1배', 5.83), ('2배', 3.5), ('3배', 0.29)):
    assert abs(P00[n][-1][1] - want) < 0.02, (n, P00[n][-1][1])
    assert re.search(rf'2000-03-10 {n} 최저 .* 지금배수 {want}\b', CAL)
assert re.search(r'2007-10-31 1배 .*지금배수 11.94', CAL) and re.search(r'2007-10-31 3배 .*지금배수 49.98', CAL)
# 보유 기간별(1985~) · 2010 뒤 실제
HWR = {int(y): (float(a), float(c)) for y, a, c in re.findall(r'^\s*(\d+)년 표본\s+\d+\s+3배<1배\s+([\d.]+)%\s+2배<1배\s+[\d.]+%\s+3배<2배\s+([\d.]+)%', HW, re.M)}
assert [HWR[y][0] for y in (1, 3, 5, 10, 15, 20)] == [30.2, 28.7, 33.4, 37.4, 58.5, 73.6]
assert (HWR[10][1], HWR[20][1]) == (52.2, 78.9)
RHR = {int(y): float(a) for y, a in re.findall(r'^\s*(\d+)년 표본\s+\d+\s+3배<1배\s+([\d.]+)%', RH, re.M)}
assert RHR == {1: 24.1, 3: 15.6, 5: 3.4, 10: 0.0}
MDD = re.findall(r'^(\d)배 최대낙폭 (-[\d.]+)%', PRE, re.M)
assert MDD == [('1', '-82.9'), ('2', '-98.6'), ('3', '-100.0')]
R2 = {s: (float(lo), float(now)) for s, lo, now in re.findall(r'^(QQQ|QLD|TQQQ) 시작 2021-11-19 최저 \S+ ([\d.]+) % 지금 \S+ ([\d.]+) 배', R21, re.M)}
assert R2 == {'QQQ': (64.9, 1.66), 'QLD': (36.3, 1.57), 'TQQQ': (18.3, 1.16)}

B = {}
def board(fn):
    B[fn.__name__] = fn; return fn


def ttl(d, s, y=110, size=110, color=INK):
    return TF(d, (W // 2, y), s, size, color, F_X)


def r0(v): return f'{v:.0f}'


# ── 0. 여는 질문 ──────────────────────────────────────────────────────
@board
def b00_names(im):
    d = ImageDraw.Draw(im); cx = W // 2 + 40
    rows = (('QQQ', '나스닥100 그대로'), ('QLD', '하루 움직임 2배'), ('TQQQ', '하루 움직임 3배'))
    for i, (a, b) in enumerate(rows):
        S(f'{a} = {b}'); y = 300 + i * 230
        T(d, (cx - 60, y), a, 130, OR if a == 'TQQQ' else INK, F_X, 'rm')
        T(d, (cx - 10, y), '=', 90, GREY, F_X, 'mm')
        T(d, (cx + 40, y), b, 96, INK, F_X, 'lm')
    d.line([(cx - 10, 190), (cx - 10, 880)], fill=LINE, width=3)
    source(d, 'QQQ·QLD·TQQQ = 나스닥100 지수를 하루 1배·2배·3배로 따라가는 미국 상장 ETF')


@board
def b01_238(im):
    d = ImageDraw.Draw(im)
    T(d, (W // 2, 450), f'{X_T:.0f}배', 330, OR, F_X)
    TF(d, (W // 2, 760), S('TQQQ 2010년 2월 상장 → 2026년 11월 27일 종가'), 64, INK, F_X)
    w = font(F_X, 64).getlength('2010년 2월 상장'); x0 = W / 2 - font(F_X, 64).getlength(S('TQQQ 2010년 2월 상장 → 2026년 11월 27일 종가')) / 2 + font(F_X, 64).getlength('TQQQ ')
    source(d, f'TQQQ 2010-02-11 → 2026-11-27 수정 종가(분배금 다시 넣음) {X_T}배 · Yahoo Finance')


def logline(im, series, box, colors, widths, years, vmin, vmax, fade_before=None, band=None, ends=None):
    """series: [(이름, [(date, v)])] · 로그 축 흐름선. ends: {이름: (글, 색)} 끝 글."""
    d = ImageDraw.Draw(im); x0, y0, x1, y1 = box
    da, db = min(s[0][0] for _, s in series), max(s[-1][0] for _, s in series)
    X = lambda k: x0 + (x1 - x0) * (k - da).days / (db - da).days
    Y = lambda v: y1 - (y1 - y0) * (math.log(max(v, vmin)) - math.log(vmin)) / (math.log(vmax) - math.log(vmin))
    if band:
        a, b, lab = band; xa, xb = X(a), X(b)
        hatch_bar(im, (xa, y0, xb, y1), PALE, seed=77, step=22, width=3); d = ImageDraw.Draw(im)
        T(d, ((xa + xb) / 2, y0 - 34), lab, 46, GREY, F_X)
    d.line([(x0, y1), (x1, y1)], fill=GREY, width=4)
    for yv in years:
        k = dt.date(yv, 1, 1)
        if da <= k <= db: T(d, (X(k), y1 + 46), str(yv), 40, GREY, F_B)
    lab = []
    for (nm, s), c, w in zip(series, colors, widths):
        step = max(1, len(s) // 900); pts = [(X(k), Y(v)) for k, v in s[::step]] + [(X(s[-1][0]), Y(s[-1][1]))]
        if fade_before:
            i = next(j for j, (k, _) in enumerate(s[::step]) if k >= fade_before)
            if i > 1: d.line(pts[:i + 1], fill=PALE, width=w, joint='curve')
            d.line(pts[i:], fill=c, width=w, joint='curve')
        else:
            d.line(pts, fill=c, width=w, joint='curve')
        if ends and nm in ends: lab.append([pts[-1][1], ends[nm]])
    lab.sort(key=lambda a: a[0])
    for i in range(1, len(lab)):
        if lab[i][0] - lab[i - 1][0] < 74: lab[i][0] = lab[i - 1][0] + 74
    for y, (tx, tc) in lab: T(d, (x1 + 24, y), tx, 64, tc, F_X, 'lm')
    return X, Y


@board
def b02_1985line(im):
    d = ImageDraw.Draw(im); ttl(d, S('1985년부터 하루씩'), 110, 120)
    T(d, (W // 2, 225), S('나스닥100 지수 1985-10-01~2026-11-27 · 거래일 1만 370일'), 46, GREY, F_B)
    s = [(k, v / N[0][1]) for k, v in N]
    X, Y = logline(im, [('nd', s)], (150, 330, 1770, 900), [INK], [7], range(1985, 2027, 5), 0.8, s[-1][1] * 1.3)
    d = ImageDraw.Draw(im); xv = X(t0); dashed(d, (xv, 320), (xv, 900), OR, 5)
    T(d, (xv - 20, 360), S('2010년 앞 2배·3배는 다시 만든 값'), 40, GREY, F_X, 'rm')
    T(d, (xv + 20, 360), 'TQQQ 상장 2010-02-11', 40, OR, F_X, 'lm')
    source(d, '나스닥100 지수 일봉 Yahoo ^NDX(로그 눈금) · 둘째 출처 FRED NASDAQ100')


# ── 1. 하루 단위 ──────────────────────────────────────────────────────
def seesaw(im, show):
    d = ImageDraw.Draw(im); S('100 → 하루 +10% → 다음 날 −10% → ?')
    TM(d, 130, [('100 → 하루 +10% → 다음 날 −10% → ', INK), ('?', OR)], 84)
    rows = (('1배', 110, 99, INK), ('3배', 130, 91, OR))
    assert round(100 * 1.1 * 0.9) == 99 and round(100 * 1.3 * 0.7) == 91
    for i, (k, a, b, c) in enumerate(rows):
        y = 430 + i * 290
        T(d, (360, y), k, 120, INK, F_X)
        T(d, (720, y), '100', 120, GREY, F_X); hand_arrow(d, (830, y), (930, y), GREY, 6)
        T(d, (1060, y), str(a), 120, GREY, F_X); hand_arrow(d, (1180, y), (1280, y), GREY, 6)
        T(d, (1440, y), str(b) if show else '?', 150, c if (show and k == '3배') or not show else INK, F_X)
    d.line([(200, 575), (1720, 575)], fill=LINE, width=3)
    if show:
        w = font(F_X, 150).getlength('91'); hand_under(d, 1440 - w / 2, 1440 + w / 2, 800, color=OR, seed=12)
    source(d, '산수 예 · 1배 1.1×0.9=0.99 · 3배 1.3×0.7=0.91 (비용 뺌)')


@board
def b10_seesaw_q(im): seesaw(im, False)
@board
def b10_seesaw_a(im): seesaw(im, True)


def three_up(im, show):
    d = ImageDraw.Draw(im); ttl(d, S('사흘 내리 +10%'), 130, 120)
    v1, v3 = round((1.1 ** 3 - 1) * 100), round((1.3 ** 3 - 1) * 100)
    assert (v1, v3) == (33, 120) and S('1배 +33% · 3배 +120%')
    for i, (k, v, c) in enumerate((('1배', v1, INK), ('3배', v3, OR))):
        cx = W / 2 + (i - 0.5) * 760
        T(d, (cx, 430), k, 120, INK, F_X)
        T(d, (cx, 680), f'+{v}%' if show else '?', 220, c if show else OR, F_X)
    if show:
        w = font(F_X, 220).getlength('+120%'); cx = W / 2 + 380; hand_under(d, cx - w / 2, cx + w / 2, 820, color=OR, seed=13)
    source(d, '산수 예 · 1배 1.1³=1.331 · 3배 1.3³=2.197 (비용 뺌)')


@board
def b11_three_up_q(im): three_up(im, False)
@board
def b11_three_up_a(im): three_up(im, True)


# ── 2. 2010년부터 ─────────────────────────────────────────────────────
def vbars(im, items, base=840, top=300, bw=300, gap=180, vmax=None, nsize=120, lsize=64):
    d = ImageDraw.Draw(im); n = len(items); vmax = vmax or max(v for _, v, *_ in items if v is not None)
    tot = n * bw + (n - 1) * gap; x = (W - tot) // 2; Yv = lambda v: base - (base - top) * v / vmax; xs = []
    for i, (lab, v, col, tx, tcol, sub) in enumerate(items):
        yt = Yv(v) if v else base - 6
        hatch_bar(im, (x, min(yt, base - 6), x + bw, base), col, seed=31 + i, step=13, width=5); d = ImageDraw.Draw(im)
        if tx: T(d, (x + bw / 2, yt - nsize * 0.55), tx, nsize, tcol, F_X)
        TF(d, (x + bw / 2, base + 62), lab, lsize, INK, F_X, maxw=bw + gap - 20)
        if sub: TF(d, (x + bw / 2, base + 128), sub, 40, GREY, F_B, maxw=bw + gap - 20)
        xs.append((x, x + bw)); x += bw + gap
    d.line([(xs[0][0] - 80, base), (xs[-1][1] + 80, base)], fill=GREY, width=4)
    return xs


@board
def b20_since2010(im):
    d = ImageDraw.Draw(im); ttl(d, '2010-02-11 → 2026-11-27', 100, 90)
    S('QQQ(배당 넣음) 17배'); S('QLD 87배'); S('TQQQ 238배')
    vbars(im, (('QQQ', X_Q, DG, f'{X_Q:.0f}배', INK, '배당 넣음'), ('QLD', X_L, TE, f'{X_L:.0f}배', INK, None),
               ('TQQQ', X_T, OR, f'{X_T:.0f}배', OR, None)), vmax=X_T, top=400, base=820)
    T(d, (W // 2, 205), S('나스닥100 지수(배당 뺌) 15배'), 48, GREY, F_X)
    source(d, f'수정 종가 QQQ {X_Q} · QLD {X_L} · TQQQ {X_T}배 · 지수 {X_N}배 · Yahoo Finance')


@board
def b21_ndx2010(im):
    d = ImageDraw.Draw(im); ttl(d, '나스닥100 · 2010~2026', 110, 100)
    s = [(k, v / ND[t0]) for k, v in N if k >= t0]
    lo = min((k for k, _ in N if dt.date(2022, 1, 1) <= k <= dt.date(2022, 12, 31)), key=lambda k: ND[k])
    pk = max((k for k, _ in N if dt.date(2021, 6, 1) <= k <= lo), key=lambda k: ND[k])
    logline(im, [('nd', s)], (150, 300, 1640, 880), [INK], [8], range(2010, 2027, 2), 0.85, s[-1][1] * 1.25,
            band=(pk, lo, '2022년 내림'), ends={'nd': (f'{X_N:.0f}배', INK)})
    source(ImageDraw.Draw(im), f'나스닥100 지수(배당 뺌) 일봉 · 로그 눈금 · 옅은 띠 {pk}~{lo} · Yahoo ^NDX')


# ── 3. 꼭대기 ─────────────────────────────────────────────────────────
def peak2000(im, show):
    d = ImageDraw.Draw(im); ttl(d, '2000-03-10 → 2026-11-27', 100, 90)
    T(d, (W // 2, 200), S(RECON), 46, GREY, F_X)
    fin = {'1배': '6배', '2배': '3.5배', '3배': '0.29배'}; S('1배 6배쯤 · 2배 3.5배쯤 · 3배 0.29배')
    # editor 12/18: 선 이름 없으면 색만으로 못 가름 → 끝 글에 '1배·2배·3배' 이름을 같이(선 색 그대로)
    col = {'1배': INK, '2배': TE, '3배': OR}
    ends = {n: (f'{n}  {fin[n] if show else "?"}', col[n]) for n in fin}
    logline(im, [(n, P00[n]) for n in ('1배', '2배', '3배')], (140, 280, 1460, 900), [INK, TE, OR], [7, 6, 6],
            range(2000, 2027, 5), 0.0006, 8, ends=ends)
    source(ImageDraw.Draw(im), '2000-03-10 시작 · 1배 5.83 · 2배 3.5 · 3배 0.29배 · 2배·3배는 실제 상품 비용에 맞춰 다시 만든 값(로그 눈금)')


@board
def b30_peak2000_q(im): peak2000(im, False)
@board
def b30_peak2000_a(im): peak2000(im, True)


@board
def b31_peak2021(im):
    d = ImageDraw.Draw(im); ttl(d, '2021-11-19 시작 · 실제 상품', 110, 96)
    S('가장 낮을 때 QQQ 65% · QLD 36% · TQQQ 18%'); S('지금 QQQ 1.7 · QLD 1.6 · TQQQ 1.2')
    cx = [560, 1060, 1500]
    # editor 12/18: '가장 낮을 때'가 빠진 폭으로 읽힘 → 남은 비율임을 밝힘
    T(d, (cx[1], 290), '가장 낮을 때 남은 돈', 56, GREY, F_X); T(d, (cx[2], 290), '지금', 62, GREY, F_X)
    d.line([(260, 345), (1700, 345)], fill=LINE, width=3)
    for i, s in enumerate(('QQQ', 'QLD', 'TQQQ')):
        y = 470 + i * 180; lo, now = R2[s]; hi = s == 'TQQQ'
        T(d, (cx[0] + 140, y), s, 110, INK, F_X, 'rm')
        T(d, (cx[1], y), f'{lo:.0f}%', 110, INK, F_X)
        T(d, (cx[2], y), f'{now:.1f}배', 130 if hi else 110, OR if hi else INK, F_X)
        if hi:
            w = font(F_X, 130).getlength(f'{now:.1f}배'); hand_under(d, cx[2] - w / 2, cx[2] + w / 2, y + 80, color=OR, seed=31)
    source(d, 'QQQ 64.9%·1.66 · QLD 36.3%·1.57 · TQQQ 18.3%·1.16배(2026-11-27) · 실제 수정 종가 Yahoo')


@board
def b32_2007(im):
    d = ImageDraw.Draw(im); ttl(d, '2007-10-31 시작', 110, 110); S('2007-10-31 시작 · 1배 12배 · 3배 50배')
    T(d, (W // 2, 215), '3배 = 다시 만든 값', 46, GREY, F_X)
    vbars(im, (('1배', 11.94, DG, '12배', INK, None), ('3배', 49.98, OR, '50배', OR, None)), vmax=50, top=420, base=840, bw=320, gap=320, nsize=140)
    source(d, '2007-10-31 시작 · 1배 11.94배 · 3배 49.98배(다시 만든 값) · Yahoo ^NDX')


# ── 4. 하루씩 옮겨 가며 ───────────────────────────────────────────────
@board
def b40_note(im):
    d = ImageDraw.Draw(im); S('지나간 시작일 가운데 몇 번 — 앞으로의 확률 아님')
    T(d, (W // 2, 420), '지나간 시작일 가운데 몇 번', 130, INK, F_X)
    w = font(F_X, 130).getlength('지나간 시작일 가운데 몇 번'); hand_under(d, W / 2 - w / 2, W / 2 + w / 2, 510, color=OR, seed=41)
    T(d, (W // 2, 680), '앞으로의 확률 아님', 100, GREY, F_X)


YRS = (1, 3, 5, 10, 15, 20)
def windows(im, show):
    d = ImageDraw.Draw(im); ttl(d, '3배가 1배보다 적게 남은 시작일', 105, 92)
    T(d, (W // 2, 205), '1985-10-01부터 매 거래일 시작 · 2010년 앞 3배 = 다시 만든 값', 44, GREY, F_B)
    x0, x1 = 420, 1600; S('1년·3년·5년·10년·15년·20년'); S('20년 막대 74%')
    for i, y_ in enumerate(YRS):
        v = HWR[y_][0]; y = 330 + i * 115; hi = y_ == 20
        T(d, (x0 - 40, y), f'{y_}년', 64, INK, F_X, 'rm')
        hatch_bar(im, (x0, y - 38, x0 + (x1 - x0) * v / 100, y + 38), OR if hi and show else DG, seed=50 + i, step=13, width=5); d = ImageDraw.Draw(im)
        T(d, (x0 + (x1 - x0) * v / 100 + 30, y), f'{r0(v)}%' if show else '?', 80, (OR if hi else INK) if show else OR, F_X, 'lm')
    d.line([(x0, 270), (x0, 1010)], fill=GREY, width=4)
    source(d, '3배<1배 ' + ' · '.join(f'{y}년 {HWR[y][0]}%' for y in YRS) + ' · Yahoo ^NDX')


@board
def b40_windows_q(im): windows(im, False)
@board
def b40_windows_a(im): windows(im, True)


@board
def b41_from1985_vs2010(im):
    d = ImageDraw.Draw(im); ttl(d, '3배가 1배보다 적게 남은 시작일', 105, 92)
    S('1985년부터 센 것'); S('2010년부터 센 것')
    base, top = 840, 420; bw = 120; groups = (1, 3, 5, 10); gx = [330, 700, 1070, 1500]
    for i, y_ in enumerate(groups):
        big = y_ == 10; a, b = HWR[y_][0], RHR[y_]; bwi = bw * (1.5 if big else 1)
        for j, (v, col) in enumerate(((a, DG), (b, OR if big else PALE))):
            x = gx[i] + j * (bwi + 24); yt = base - (base - top) * v / 40
            hatch_bar(im, (x, min(yt, base - 6), x + bwi, base), col, seed=60 + i * 2 + j, step=13, width=5); d = ImageDraw.Draw(im)
            T(d, (x + bwi / 2, min(yt, base - 6) - (60 if big else 44)), f'{r0(v)}%' if v else '0번', 100 if big else 60,
              (OR if j and big else INK), F_X)
        T(d, (gx[i] + bwi + 12, base + 62), f'{y_}년', 84 if big else 56, INK, F_X)
    d.line([(240, base), (1800, base)], fill=GREY, width=4)
    for j, (lab, col) in enumerate((('1985년부터 센 것', DG), ('2010년부터 센 것 · 실제 상품', PALE))):
        x = 420 + j * 700; hatch_bar(im, (x - 70, 220, x - 20, 260), col, seed=90 + j, step=10, width=4); d = ImageDraw.Draw(im)
        T(d, (x, 240), lab, 48, INK, F_X, 'lm')
    source(d, '1985~ 3배<1배 30.2·28.7·33.4·37.4% · 2010-02-11~ 실제 TQQQ vs QQQ 24.1·15.6·3.4·0.0% · Yahoo')


# ── 5. 낙폭 · 2배 vs 3배 ──────────────────────────────────────────────
@board
def b50_mdd(im):
    d = ImageDraw.Draw(im); ttl(d, S('1985년부터 가장 크게 빠진 폭'), 105, 100)
    T(d, (W // 2, 205), RECON, 44, GREY, F_X)
    top, bot = 330, 900; bw, gap = 300, 180; x = (W - (3 * bw + 2 * gap)) // 2
    labs = (('1배', 82.9, DG, '−83%'), ('2배', 98.6, TE, '−99%'), ('3배', 100.0, OR, '사실상 −100%'))
    S('1배 −83% · 2배 −99% · 3배 사실상 −100%')
    for i, (k, v, c, tx) in enumerate(labs):
        T(d, (x + bw / 2, top - 50), k, 70, INK, F_X)
        hatch_bar(im, (x, top, x + bw, top + (bot - top - 60) * v / 100), c, seed=70 + i, step=13, width=5); d = ImageDraw.Draw(im)
        TF(d, (x + bw / 2, top + (bot - top - 60) * v / 100 + 70), tx, 84 if i < 2 else 64, OR if i == 2 else INK, F_X, maxw=bw + gap - 10)
        x += bw + gap
    d.line([(300, top), (1620, top)], fill=GREY, width=4)
    source(d, '최대 낙폭(꼭대기→바닥) 1배 −82.9% · 2배 −98.6% · 3배 −100.0% · 2000-03 꼭대기 뒤 · Yahoo ^NDX')


@board
def b51_3v2_dots(im):
    d = ImageDraw.Draw(im); ttl(d, S('3배가 2배보다 적었던 시작일'), 105, 100)
    for g, (y_, cx) in enumerate(((10, 560), (20, 1360))):
        v = HWR[y_][1]; k = round(v); s = 46; ox = cx - 4.5 * s; oy = 290
        for i in range(100):
            r, c = divmod(i, 10); px, py = ox + c * s, oy + r * s
            d.ellipse((px - 15, py - 15, px + 15, py + 15), fill=(OR if g else DG) if i < k else PALE)
        T(d, (cx, 820), f'{y_}년', 72, INK, F_X); T(d, (cx, 930), f'{k}%', 110, OR if g else INK, F_X)
    assert (round(HWR[10][1]), round(HWR[20][1])) == (52, 79) and S('10년 52% · 20년 79%')
    source(d, '1985-10~ 시작 · 3배<2배 10년 52.2% · 20년 78.9% · 둘 다 다시 만든 값(2010년 앞) · Yahoo ^NDX')


# ── 6·7·8 ─────────────────────────────────────────────────────────────
@board
def b60_rule(im):
    d = ImageDraw.Draw(im); s = '해외 사전교육 1시간(’25.12 시행)'; S(s)
    T(d, (W // 2, 470), '해외 사전교육 1시간', 150, INK, F_X)
    w = font(F_X, 150).getlength('해외 사전교육 1시간'); hand_under(d, W / 2 - w / 2, W / 2 + w / 2, 570, color=OR, seed=61)
    T(d, (W // 2, 680), '(’25.12 시행)', 80, GREY, F_X)
    source(d, S('금융위원회 보도자료 2026-01-30') + ' · fsc.go.kr/no010101/86178')


@board
def b70_who(im):
    d = ImageDraw.Draw(im); S('한 번에 넣은 목돈'); S('매달 나눠 넣는 돈'); S('이번 편 밖')
    T(d, (W * 0.28, 480), '한 번에 넣은 목돈', 104, INK, F_X)
    w = font(F_X, 104).getlength('한 번에 넣은 목돈'); hand_under(d, W * 0.28 - w / 2, W * 0.28 + w / 2, 560, color=OR, seed=71)
    T(d, (W * 0.72, 480), '매달 나눠 넣는 돈', 104, PALE, F_X)
    T(d, (W * 0.72, 640), '이번 편 밖', 70, PALE, F_X)
    d.line([(W // 2, 300), (W // 2, 780)], fill=LINE, width=3)


@board
def b80_summary(im):
    d = ImageDraw.Draw(im); ttl(d, '정리', 120, 110)
    rows = (('기간', '1985년부터 세면 오래 들수록 3배가 1배에 진 시작일 ↑'),
            ('시작일', '2000년 3월 0.29배 vs 2007년 10월 50배'),
            ('2010년 뒤만', '10년 들고 진 날 0번'))
    for k, v in rows: S(f'{k}: {v}')
    for i, (k, v) in enumerate(rows):
        y = 330 + i * 200
        T(d, (520, y), k, 76, GREY, F_X, 'rm'); TF(d, (610, y), v, 66, INK, F_X, 'lm', maxw=1220)
    d.line([(560, 250), (560, 800)], fill=LINE, width=3)
    source(d, S('계산·비교 자료이며 매수·매도 권유가 아닙니다'))


def main(names):
    os.makedirs(OUT, exist_ok=True)
    for n in names or list(B):
        im = canvas(); B[n](im); im.save(os.path.join(OUT, n + '.png')); print(n)


if __name__ == '__main__':
    main(sys.argv[1:])
