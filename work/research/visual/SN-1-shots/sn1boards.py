"""SN-1 종이 판 41장 — visual-designer 2026-12-07. NDX-1·MD-1 판(ndx1boards·md1boards)과 같은 꼴·같은 부품(k1boards):
구겨진 종이 바탕 · 펜 빗금 막대(hatch_bar) · 손 동그라미·밑줄 · 상자·카드·알약·아이콘 없음 · 가운데 맞춤.
색(board_list·motion.md): 나스닥100 = 주황 #FF5A00 · S&P500 = 짙은 회색 — 격자 MonthGrid와 같은 뜻. 반반 판은 반반이 주황.
판 이름 정본 = ep/SN-1/sn1props.py board() · 내용 = ep/SN-1/board_list.md(대본 v1.8 화면 지시·자막 그대로, 새 숫자 0).
숫자: calc_out_1203.txt를 그대로 읽고 assert. 선·격자·막대는 calc.py와 같은 원자료(raw/fred_NASDAQ100_1203.csv·raw/fred_DEXKOUS_1203.csv·
loop/slot1210/yh_GSPC_1202.json)로 다시 세어, 다시 센 값이 calc 출력·대본 자막과 같은지 assert.
판 글은 S()로 script.md(또는 board_list.md)에 그대로 있는지 assert — 새 말 짓지 않기.
사용: py -3.12 sn1boards.py [이름 ...]   (없으면 전부) → work/video/public/bg/sn1/board/<이름>.png
"""
import os, sys, re, csv, json, math, statistics as st, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'K-1-shots'))
from k1boards import (W, H, INK, GREY, OR, FADE, F_B, F_M, F_X, font, canvas, T, TF,
                      hand_ellipse, hand_under, hand_check, hand_arrow, hatch_bar)
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding='utf-8')
WORK = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'SN-1')
SL = os.path.join(WORK, 'research', 'longform', 'loop', 'slot1210')
OUT = os.path.join(WORK, 'video', 'public', 'bg', 'sn1', 'board')
LINE = (206, 198, 186)
DG = (66, 66, 72)              # S&P500 짙은 회색
PALE = (214, 206, 192)
rd = lambda fn: open(os.path.join(EP, fn), encoding='utf-8').read()
CO, SC, BL = rd('calc_out_1203.txt'), rd('script.md'), rd('board_list.md')
BIG = 126
SRC_IX = 'FRED NASDAQ100 · Yahoo ^GSPC(2차) · 월말 종가 · 가격지수(배당 빠짐)'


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


def TM(d, y, parts, size, f=F_X, maxw=1780):
    while size > 20 and sum(font(f, size).getlength(s) for s, _ in parts) > maxw: size -= 2
    x = W / 2 - sum(font(f, size).getlength(s) for s, _ in parts) / 2
    for s, c in parts:
        d.text((x, y), s, font=font(f, size), fill=c, anchor='lm'); x += font(f, size).getlength(s)
    return size


# ── calc_out_1203 그대로 읽기 ─────────────────────────────────────────
def blk(h):
    return CO[CO.index(f'[{h}년] 시작'):].split('\n\n')[0]
HB = {}
for h in (5, 10, 15, 20):
    b = blk(h)
    n, wn, ws, p = re.search(r'시작 (\d+)번 .* 나스닥100 더 남음 (\d+) · S&P500 더 남음 (\d+) \(([\d.]+)%\)', b).groups()
    mn, ms_ = re.search(r'배수 가운데 나스닥100 ([\d.]+) · S&P500 ([\d.]+)', b).groups()
    ln, ls = re.search(r'손해\(배수<1\) 나스닥100 (\d+)번 · S&P500 (\d+)번', b).groups()
    wst = re.search(r'나스닥100 최악 시작 \((\d+), (\d+)\) x([\d.]+) \(그때 S&P500 x([\d.]+)\) · S&P500 최악 \((\d+), (\d+)\) x([\d.]+)', b).groups()
    bst = re.search(r'나스닥100 최고 시작 \((\d+), (\d+)\) x([\d.]+) \(S&P500 x([\d.]+)\)', b).groups()
    kl = re.search(r'원화\(DEXKOUS\) \d+번: 손해 나스닥100 (\d+) · S&P500 (\d+) · 승패 뒤집힘 (\d+)', b).groups()
    HB[h] = dict(n=int(n), wn=int(wn), ws=int(ws), p=p, mn=mn, ms=ms_, ln=int(ln), ls=int(ls), wst=wst, bst=bst, kl=tuple(int(x) for x in kl))
assert [(HB[h]['n'], HB[h]['ws'], HB[h]['p']) for h in (5, 10, 15, 20)] == [(431, 44, '10.2'), (371, 27, '7.3'), (311, 12, '3.9'), (251, 1, '0.4')]
assert (HB[10]['mn'], HB[10]['ms']) == ('3.78', '2.40') and HB[10]['bst'] == ('1990', '8', '21.06', '4.71')
assert HB[10]['wst'][:4] == ('2000', '2', '0.43', '0.81') and HB[5]['wst'] == ('2000', '3', '0.34', '0.79', '2004', '2', '0.64')
assert HB[15]['wst'][:3] == ('2000', '3', '0.99') and (HB[15]['ln'], HB[15]['ls']) == (1, 0)
assert [(HB[h]['ln'], HB[h]['ls']) for h in (5, 10, 15, 20)] == [(53, 83), (28, 28), (1, 0), (0, 0)]
assert HB[10]['kl'] == (29, 48, 0) and all(HB[h]['kl'][2] == 0 for h in HB)
assert '1998-11~2001-01(27)' in blk(10) and '1999-11~2000-10(12)' in blk(15) and '2000-02~2000-02(1)' in blk(20)
Y1997 = re.search(r'^  1997: (\d+)/(\d+) · N x([\d.]+) S x([\d.]+)', CO, re.M).groups()
assert Y1997 == ('0', '12', '2.02', '1.70')
DEP = re.findall(r'^  (고점\(0%\)|0~-10%|-10~-30%|-30% 넘게): (\d+)번 중 S&P500 이김 (\d+)', CO, re.M)
assert [(a, int(b), int(c)) for a, b, c in DEP] == [('고점(0%)', 78, 12), ('0~-10%', 86, 6), ('-10~-30%', 53, 6), ('-30% 넘게', 154, 3)]
assert '예 (2001, 1) 시작 때 깊이 -41.0% · N x0.88 S x0.94' in CO and '2001-02 뒤 시작 190번 · S&P500 이김 0' in CO
QQ = re.search(r'\[분배 재투자 10년\] QQQ vs SPY \(1999, 4\)~\(2016, 11\) (\d+)번 · QQQ 더 남음 (\d+) · SPY (\d+) .*\n  같은 시작 달 가격지수 승패와 다른 것 (\d+)/', CO).groups()
assert QQ == ('212', '189', '23', '1')
EX = re.search(r'예시 \(2016, 11\)→\(2026, 11\): 1억 → 나스닥100 ([\d.]+)억 · S&P500 ([\d.]+)억 · 원화 N ([\d.]+) S ([\d.]+) \(환율 ([\d.]+)→([\d.]+)\)', CO).groups()
assert EX == ('5.63', '3.34', '6.43', '3.82', '1175.9', '1343.1')
HALF = re.search(r'\[10년 반반 그대로\] 가운데 x([\d.]+) · 손해 (\d+)번', CO).groups()
assert HALF == ('3.07', '28')
# 대본 자막과 같은지
for s in ('나스닥100 더 남음 344번 · S&P500 더 남음 27번(7.3%)', '나스닥100 3.78배 · S&P500 2.40배', '1990-08 · 나스닥100 21.06배 · S&P500 4.71배',
          '2000-02 · 0.43배 · 그때 S&P500 0.81배', '1997년 시작 10년 12번 · S&P500 이긴 수 0 · 배수 가운데 나스닥100 2.02배 · S&P500 1.70배',
          '고점(0%) 78번 중 12 · 0~−10% 86번 중 6 · −10~−30% 53번 중 6 · −30% 넘게 154번 중 3', '고점 시작 12/78(15.4%) · 30% 넘게 빠진 뒤 시작 3/154(1.9%)',
          '2001-01 시작 때 나스닥100 고점 대비 −41.0% · 10년 뒤 나스닥100 0.88배 · S&P500 0.94배', 'S&P500 더 남음 44번(10.2%)', 'S&P500 더 남음 12번(3.9%) · 1999-11 ~ 2000-10 시작',
          'S&P500 더 남음 1번(2000-02 시작)', '나스닥100 2000-03 시작 0.34배(같은 달 S&P500 0.79배) · S&P500 최악은 2004-02 시작 0.64배',
          '5년 나스닥100 53 · S&P500 83 · 10년 28 · 28 · 15년 1 · 0 · 20년 0 · 0', '15년 손해 나스닥100 1번(2000-03 시작 0.99배) · S&P500 0번',
          '1억 → 나스닥100 5.63억 · S&P500 3.34억', '원/달러 2016-11 1,175.9원 → 2026-11 1,343.1원', '원화 · 나스닥100 6.43억 · S&P500 3.82억',
          '달러 나스닥100 28 · S&P500 28 → 원화 29 · 48', '20개 · 그중 1997-12 ~ 1998-09 시작 9개, 2001-02 ~ 2001-04 시작 3개',
          '배수 가운데 3.07배 · 나스닥100만 3.78배 · S&P500만 2.40배', '반반 28번 · 나스닥100만 28번 · S&P500만 28번',
          '나스닥100만 0.43배 · S&P500만 0.81배 · 반반 (0.43+0.81)÷2 = 0.62배', '1999-04 ~ 2016-11 시작 10년 212번 · QQQ 더 남음 189 · SPY 23 · 같은 시작 달 가격지수 승패와 다른 것 1번'):
    assert s in SC, s
assert f'{(float(HB[10]["wst"][2]) + float(HB[10]["wst"][3])) / 2:.2f}' == '0.62'
assert f'{12 / 78 * 100:.1f}' == '15.4' and f'{3 / 154 * 100:.1f}' == '1.9'

# ── 원자료에서 다시 셈(calc.py와 같은 규칙) ───────────────────────────
def fred_monthly(path):
    o = {}
    for a, b in csv.reader(open(path)):
        if a[:1].isdigit() and b not in ('', '.'):
            d = dt.date.fromisoformat(a); o[(d.year, d.month)] = (d, float(b))
    return o
_n = fred_monthly(os.path.join(EP, 'raw', 'fred_NASDAQ100_1203.csv'))
NX = {k: v[1] for k, v in _n.items()}
if _n[max(NX)][0].day < 25: NX.pop(max(NX))
FX = {k: v[1] for k, v in fred_monthly(os.path.join(EP, 'raw', 'fred_DEXKOUS_1203.csv')).items()}
_r = json.load(open(os.path.join(SL, 'yh_GSPC_1202.json'), encoding='utf-8'))['chart']['result'][0]
SP = {}
for t, a in zip(_r['timestamp'], _r['indicators']['quote'][0]['close']):
    if a is None: continue
    d = dt.datetime.fromtimestamp(t, dt.UTC); SP[(d.year, d.month)] = a
SP = {k: v for k, v in SP.items() if k <= max(NX)}
MS = [m for m in sorted(NX) if m in SP]
assert (MS[0], MS[-1], len(MS)) == ((1986, 1), (2026, 11), 491)
ROWS = {}
for h in (5, 10, 15, 20):
    rows = []
    for i in range(len(MS) - h * 12):
        a, b = MS[i], MS[i + h * 12]
        if b != (a[0] + h, a[1]): continue
        rn, rs = NX[b] / NX[a], SP[b] / SP[a]
        kn, ks = rn * FX[b] / FX[a], rs * FX[b] / FX[a]
        rows.append((a, rn, rs, kn, ks))
    ROWS[h] = rows
    assert len(rows) == HB[h]['n'] and sum(r[2] > r[1] for r in rows) == HB[h]['ws'], h
    assert (sum(r[1] < 1 for r in rows), sum(r[2] < 1 for r in rows)) == (HB[h]['ln'], HB[h]['ls']), h
    assert (sum(r[3] < 1 for r in rows), sum(r[4] < 1 for r in rows)) == HB[h]['kl'][:2], h
    assert sum((r[1] > r[2]) != (r[3] > r[4]) for r in rows) == 0
R10 = {r[0]: r for r in ROWS[10]}
assert f'{st.median(r[1] for r in ROWS[10]):.2f}' == '3.78' and f'{st.median((r[1] + r[2]) / 2 for r in ROWS[10]):.2f}' == HALF[0]
FLIP = [r[0] for r in ROWS[10] if (r[1] >= 1) != (r[3] >= 1) or (r[2] >= 1) != (r[4] >= 1)]
assert len(FLIP) == 20
assert sum((1997, 12) <= m <= (1998, 9) for m in FLIP) == 9 and sum((2001, 2) <= m <= (2001, 4) for m in FLIP) == 3
assert f'{NX[(2000, 3)]:,.2f}' == '4,397.84' and f'{NX[(2002, 9)]:,.2f}' == '832.52' and f'{SP[(2000, 8)]:,.2f}' == '1,517.68' and f'{SP[(2002, 9)]:,.2f}' == '815.28'
_v = [(m, NX[m]) for m in MS if (1998, 1) <= m <= (2012, 12)]
assert max(_v, key=lambda x: x[1])[0] == (2000, 3) and min((x for x in _v if x[0] > (2000, 3)), key=lambda x: x[1])[0] == (2002, 9)
assert f'{(NX[(2002, 9)] / NX[(2000, 3)] - 1) * 100:.1f}' == '-81.1' and f'{(SP[(2002, 9)] / SP[(2000, 8)] - 1) * 100:.1f}' == '-46.3'
assert '4,397.84 → 2002-09 832.52(−81.1%)' in SC and '1,517.68 → 2002-09 815.28(−46.3%)' in SC

B = {}
def board(fn):
    B[fn.__name__] = fn; return fn


def ttl(d, s, y=110, size=BIG, color=INK):
    return TF(d, (W // 2, y), s, size, color, F_X)


def vbars(im, items, base=840, top=330, bw=300, gap=180, vmax=None, unit=None, nsize=BIG, lsize=62, below=False):
    """items: (이름, 값 또는 None, 색, 위 글, 위 글 색, 아래 작은 줄). 값 None = 빈 점선 막대 자리."""
    d = ImageDraw.Draw(im); n = len(items); vmax = vmax or max(v for _, v, *_ in items if v)
    tot = n * bw + (n - 1) * gap; x = (W - tot) // 2; Yv = lambda v: base - (base - top) * v / vmax; xs = []
    for i, (lab, v, col, tx, tcol, sub) in enumerate(items):
        if v is None:
            yt = top + (base - top) * 0.35
            for a, b in (((x, yt), (x + bw, yt)), ((x, yt), (x, base)), ((x + bw, yt), (x + bw, base))): dashed(d, a, b, GREY, 4)
        else:
            yt = Yv(v); hatch_bar(im, (x, yt, x + bw, base), col, seed=31 + i, step=13, width=5); d = ImageDraw.Draw(im)
        if below:     # 원금 점선 아래 막대 — 숫자가 점선을 밟지 않게 이름 밑에
            TF(d, (x + bw / 2, base + 52), lab, lsize, INK, F_X, maxw=bw + gap - 20)
            if sub: TF(d, (x + bw / 2, base + 108), sub, 38, GREY, F_B, maxw=bw + gap - 20)
            T(d, (x + bw / 2, base + (210 if sub else 165)), tx, nsize, tcol, F_X)
        else:
            T(d, (x + bw / 2, yt - nsize * 0.55), tx, nsize, tcol, F_X)
            TF(d, (x + bw / 2, base + 62), lab, lsize, INK, F_X, maxw=bw + gap - 20)
            if sub: TF(d, (x + bw / 2, base + 128), sub, 40, GREY, F_B, maxw=bw + gap - 20)
        xs.append((x, x + bw)); x += bw + gap
    d.line([(xs[0][0] - 80, base), (xs[-1][1] + 80, base)], fill=GREY, width=4)
    return Yv, xs


def principal(d, Yv, xs, label='원금 1억'):
    y = Yv(1); dashed(d, (xs[0][0] - 80, y), (xs[-1][1] + 80, y), INK, 5)
    T(d, (xs[-1][1] + 96, y), label, 44, INK, F_X, 'lm')


# ── 1. 두 지수 ────────────────────────────────────────────────────────
def wobbly_rect(d, box, color, w=7, seed=1):
    import random
    rnd = random.Random(seed); x0, y0, x1, y1 = box; pts = []
    for (ax, ay, bx, by) in ((x0, y0, x1, y0), (x1, y0, x1, y1), (x1, y1, x0, y1), (x0, y1, x0, y0)):
        n = max(3, int(math.hypot(bx - ax, by - ay) / 40))
        for i in range(n + 1):
            t = i / n; pts.append((ax + (bx - ax) * t + rnd.uniform(-2.5, 2.5), ay + (by - ay) * t + rnd.uniform(-2.5, 2.5)))
    d.line(pts, fill=color, width=w, joint='curve')

@board
def boxes500(im):
    d = ImageDraw.Draw(im)
    # 왼쪽 큰 상자 500(S&P500 짙은 회색) · 오른쪽 작은 상자 100(나스닥100 주황) — 손으로 그린 테두리, 안에 칸 점
    L = (170, 230, 890, 790); R = (1170, 450, 1530, 790)
    wobbly_rect(d, L, DG, 8, 3); wobbly_rect(d, R, OR, 8, 5)
    T(d, ((L[0] + L[2]) / 2, (L[1] + L[3]) / 2), '500', 260, DG, F_X)
    T(d, ((R[0] + R[2]) / 2, (R[1] + R[3]) / 2), '100', 170, OR, F_X)
    s = S('금융 회사 뺌'); T(d, (R[2] + 20, R[1] - 120), s, 62, INK, F_X, 'rm')
    w = font(F_X, 62).getlength(s); hand_under(d, R[2] + 20 - w, R[2] + 20, R[1] - 72, color=OR, seed=7)
    T(d, ((L[0] + L[2]) / 2, 860), 'S&P500', 72, DG, F_X); T(d, ((L[0] + L[2]) / 2, 945), S('미국 대형주 500'), 50, INK, F_B)
    T(d, ((R[0] + R[2]) / 2, 860), '나스닥100', 72, OR, F_X); TF(d, ((R[0] + R[2]) / 2, 945), S('나스닥 상장 비금융 대형주 100'), 50, INK, F_B, maxw=760)
    source(d, 'S&P500: S&P Dow Jones Indices · 나스닥100: Nasdaq 지수 방법서(금융 업종 제외)')


def lines_chart(im, a=(1986, 1), b=(2026, 11), hi=None, box=(220, 250, 1560, 880)):
    """1986 → 2026 로그 눈금, 같은 점(1억)에서 출발. hi=(시작, 끝)이면 그 구간만 진하게, 나머지는 옅게."""
    d = ImageDraw.Draw(im); ms = [m for m in MS if a <= m <= b]
    n0, s0 = NX[ms[0]], SP[ms[0]]
    sn = [(m, NX[m] / n0) for m in ms]; ss = [(m, SP[m] / s0) for m in ms]
    lo = min(v for _, v in sn + ss); hi_v = max(v for _, v in sn + ss)
    x0, y0, x1, y1 = box; idx = {m: i for i, m in enumerate(ms)}
    X = lambda m: x0 + (x1 - x0) * idx[m] / (len(ms) - 1)
    Y = lambda v: y1 - (y1 - y0) * (math.log(v) - math.log(lo * 0.9)) / (math.log(hi_v * 1.1) - math.log(lo * 0.9))
    for ser, c, w in ((ss, DG, 7), (sn, OR, 8)):
        cc = PALE if hi else c
        d.line([(X(m), Y(v)) for m, v in ser], fill=cc, width=w, joint='curve')
        if hi: d.line([(X(m), Y(v)) for m, v in ser if hi[0] <= m <= hi[1]], fill=c, width=w + 2, joint='curve')
    for yy in sorted({ms[0][0], 2000, ms[-1][0]}):
        if (yy, 1) in idx or yy == ms[-1][0]:
            m = (yy, 1) if (yy, 1) in idx else ms[-1]
            T(d, (X(m), y1 + 46), str(yy), 40, GREY, F_B)
    return X, Y, sn, ss

@board
def lines86(im):
    d = ImageDraw.Draw(im); X, Y, sn, ss = lines_chart(im)
    ttl(d, S('1986 → 2026'), 110)
    m0 = MS[0]; d.ellipse((X(m0) - 14, Y(1) - 14, X(m0) + 14, Y(1) + 14), fill=INK)
    T(d, (X(m0) - 24, Y(1) - 50), '1억', 72, INK, F_X, 'rm'); S('같은 점(1억)')
    T(d, (X(sn[-1][0]) + 24, Y(sn[-1][1])), '나스닥100', 58, OR, F_X, 'lm')
    T(d, (X(ss[-1][0]) + 24, Y(ss[-1][1])), 'S&P500', 58, DG, F_X, 'lm')
    source(d, SRC_IX + ' · 1986-01 월말 = 1억 · 세로축 로그 눈금')

@board
def valley(im):
    d = ImageDraw.Draw(im); X, Y, sn, ss = lines_chart(im, hi=((2000, 1), (2002, 12)))
    ttl(d, S('2000년 무렵'), 120)
    pk = max((x for x in sn if (1999, 1) <= x[0] <= (2002, 12)), key=lambda x: x[1]); tr = min((x for x in sn if pk[0] <= x[0] <= (2003, 6)), key=lambda x: x[1])
    cx = (X(pk[0]) + X(tr[0])) / 2; cy = (Y(pk[1]) + Y(tr[1])) / 2
    hand_ellipse(d, (X(pk[0]) - 70, Y(pk[1]) - 60, X(tr[0]) + 70, Y(tr[1]) + 70), color=OR, width=8, seed=13)
    T(d, (X(sn[-1][0]) + 24, Y(sn[-1][1])), '나스닥100', 58, OR, F_X, 'lm')
    T(d, (X(ss[-1][0]) + 24, Y(ss[-1][1])), 'S&P500', 58, DG, F_X, 'lm')
    source(d, SRC_IX + ' · 1986-01 월말 = 1억 · 세로축 로그 눈금 · 밝게 칠한 곳 2000~2002년')

@board
def price_only(im):
    d = ImageDraw.Draw(im)
    T(d, (W // 2, 400), '주가만 셈', 200, INK, F_X)
    T(d, (W // 2, 660), '배당 빠짐', 200, OR, F_X)
    w = font(F_X, 200).getlength('배당 빠짐'); hand_under(d, W / 2 - w / 2, W / 2 + w / 2, 790, color=OR, seed=17)
    S('주가만 셈 · 배당 빠짐')
    TF(d, (W // 2, 900), S('배당까지 넣으면 달라지는지는 뒤에서 따로 봅니다'), 48, GREY, F_B)
    source(d, SRC_IX)


# ── 2. 371번 전부 ─────────────────────────────────────────────────────
def mult(im, show):
    d = ImageDraw.Draw(im); ttl(d, S('10년 배수 가운데 값'), 110)
    n, s = float(HB[10]['mn']), float(HB[10]['ms'])
    items = (('나스닥100', n if show else 1, OR, f"{HB[10]['mn']}배" if show else '?배', OR, None),
             ('S&P500', s if show else 1, DG, f"{HB[10]['ms']}배" if show else '?배', DG, None))
    Yv, xs = vbars(im, items, vmax=n, top=360); d = ImageDraw.Draw(im); principal(d, Yv, xs)
    source(d, SRC_IX + ' · 1986-01~2016-11 시작 371번 · 10년 묻기 배수를 줄 세운 딱 가운데')

@board
def mult_q(im): mult(im, False)

@board
def mult_open(im): mult(im, True)

@board
def best(im):
    d = ImageDraw.Draw(im); ttl(d, S('가장 좋았던 시작 달'), 105)
    y, m, n, s = HB[10]['bst']; T(d, (W // 2, 225), f'{y}-{int(m):02d} 시작', 64, INK, F_X)
    items = (('나스닥100', float(n), OR, f'{n}배', OR, None), ('S&P500', float(s), DG, f'{s}배', DG, None))
    Yv, xs = vbars(im, items, top=440); d = ImageDraw.Draw(im); principal(d, Yv, xs)
    source(d, SRC_IX + ' · 10년 묻기 371번 중 나스닥100이 가장 많이 남은 시작 달')

def worst(im, show):
    d = ImageDraw.Draw(im); ttl(d, S('가장 나빴던 달'), 105)
    y, m, n, s = HB[10]['wst'][:4]
    if show: T(d, (W // 2, 225), f'{y}-{int(m):02d} 시작', 64, INK, F_X)
    else: T(d, (W // 2, 225), '?', 64, GREY, F_X)
    items = (('처음', 1, INK, '1억', INK, None),
             ('나스닥100', float(n) if show else None, OR, f'{n}배' if show else '?', OR, None),
             ('S&P500', float(s) if show else None, DG, f'{s}배' if show else '?', DG, None))
    Yv, xs = vbars(im, items, vmax=1, top=330, base=720, bw=280, gap=150, nsize=110, below=True); d = ImageDraw.Draw(im)
    dashed(d, (xs[0][0] - 60, Yv(1)), (xs[-1][1] + 60, Yv(1)), INK, 4)
    source(d, SRC_IX + ' · 10년 묻기 371번 중 나스닥100이 가장 적게 남은 시작 달 · 점선 = 원금 1억')

@board
def worst_q(im): worst(im, False)

@board
def worst_open(im): worst(im, True)


# ── 3. S&P500이 이긴 27번 ─────────────────────────────────────────────
@board
def valley9812(im):
    d = ImageDraw.Draw(im); ttl(d, '1998 ~ 2012', 105, 110)
    ms = [m for m in MS if (1998, 1) <= m <= (2012, 12)]; idx = {m: i for i, m in enumerate(ms)}
    x0, y0, x1, y1 = 150, 260, 960, 880
    X = lambda m: x0 + (x1 - x0) * idx[m] / (len(ms) - 1)
    pkN, trN, pkS, trS = (2000, 3), (2002, 9), (2000, 8), (2002, 9)
    Y = lambda v: y1 - (y1 - y0) * v / 1.05          # 각 지수 제 고점 = 1(위 끝), 세로 0부터
    d.rectangle((X(pkN), y0 - 20, X(trN), y1), fill=(236, 230, 220))  # 12/7 PD: 2000~2002 골짜기만 칠함 — 2009 S&P500 더 낮은 바닥과 헷갈리지 않게(새 심사관 지적)
    for ser, pk, c, w in ((SP, pkS, DG, 7), (NX, pkN, OR, 8)):
        d.line([(X(m), Y(ser[m] / ser[pk])) for m in ms], fill=c, width=w, joint='curve')
    for ser, pk, tr, c in ((NX, pkN, trN, OR), (SP, pkS, trS, DG)):
        for m in (pk, tr):
            xx, yy = X(m), Y(ser[m] / ser[pk]); d.ellipse((xx - 13, yy - 13, xx + 13, yy + 13), fill=c)
    T(d, (x1 + 16, Y(NX[ms[-1]] / NX[pkN])), '나스닥100', 46, OR, F_X, 'lm'); T(d, (x1 + 16, Y(SP[ms[-1]] / SP[pkS]) - 10), 'S&P500', 46, DG, F_X, 'lm')
    for m, lab in (((1998, 1), '1998'), ((2002, 9), '2002-09'), ((2012, 12), '2012')): T(d, (X(m), y1 + 40), lab, 38, GREY, F_B)
    # 오른쪽: 고점에서 바닥까지 막대가 아래로
    top, depth = 330, 620
    for x, (pk, tr, ser, c, lab, name) in zip((1360, 1640), ((pkN, trN, NX, OR, '−81.1%', '나스닥100'), (pkS, trS, SP, DG, '−46.3%', 'S&P500'))):
        f = 1 - ser[tr] / ser[pk]
        hatch_bar(im, (x - 80, top, x + 80, top + depth * f), c, seed=41 if c == OR else 43, step=12, width=5); d = ImageDraw.Draw(im)
        T(d, (x, top - 60), name, 52, c, F_X); T(d, (x, top + depth * f + 70), lab, 100, c, F_X)
    d.line([(1230, top), (1770, top)], fill=GREY, width=4); T(d, (1500, top - 130), '2000년 고점 → 2002년 9월', 44, INK, F_B)
    S('고점부터 바닥까지')
    source(d, S('월말 종가 기준 · 나스닥100 2000-03 4,397.84 → 2002-09 832.52(−81.1%) · S&P500 2000-08 1,517.68 → 2002-09 815.28(−46.3%)') + ' · 왼쪽 선은 각 지수 고점 = 위 끝')


@board
def y1997(im):
    d = ImageDraw.Draw(im); ttl(d, S('1997년 시작 10년 12번'), 105)
    TM(d, 245, [(S('S&P500 이긴 수') + ' ', INK), (Y1997[0], OR)], 90)
    items = (('나스닥100', float(Y1997[2]), OR, f'{Y1997[2]}배', OR, None), ('S&P500', float(Y1997[3]), DG, f'{Y1997[3]}배', DG, None))
    Yv, xs = vbars(im, items, top=530, base=860, nsize=110); d = ImageDraw.Draw(im); principal(d, Yv, xs)
    T(d, (W // 2, 360), S('배수 가운데'), 50, GREY, F_X)
    source(d, SRC_IX + ' · 1997-01~1997-12 시작 10년 12번')

TROWS = (('고점', '고점(0%)'), ('0~10% 아래', '0~−10%'), ('10~30% 아래', '−10~−30%'), ('30% 넘게 아래', '−30% 넘게'))
def tab4(im, show):
    d = ImageDraw.Draw(im); ttl(d, S('시작 때 나스닥100 위치'), 105, 104)
    cx = (520, 1020, 1440); ys = (420, 560, 700, 840)
    T(d, (cx[1], 280), '시작 달', 54, GREY, F_X); T(d, (cx[2], 280), S('S&P500 이긴 수'), 54, GREY, F_X)
    d.line([(220, 330), (1700, 330)], fill=LINE, width=3)
    for i, ((lab, _), (_, n, w), y) in enumerate(zip(TROWS, DEP, ys)):
        S(lab); T(d, (cx[0] + 160, y), lab, 66, INK, F_X, 'rm')
        T(d, (cx[1], y), f'{n}번 중', 66, INK, F_X)
        T(d, (cx[2], y), str(w) if show else '?', 96, INK if show else GREY, F_X)
        if show and i in (0, 3):
            pct = '15.4%' if i == 0 else '1.9%'
            T(d, (cx[2] + 120, y), pct, 70, OR, F_X, 'lm')
            ww = font(F_X, 70).getlength(pct); hand_under(d, cx[2] + 120, cx[2] + 120 + ww, y + 46, color=OR, seed=50 + i)
    source(d, SRC_IX + ' · 10년 묻기 371번 · 위치 = 시작 달 월말이 그때까지 가장 높았던 월말보다 몇 % 아래인가')

@board
def table4_q(im): tab4(im, False)

@board
def table4(im): tab4(im, True)

@board
def jan2001(im):
    d = ImageDraw.Draw(im); ttl(d, '2001-01 시작', 105)
    TM(d, 250, [(S('고점 대비') + ' ', INK), ('−41.0%', OR)], 100)
    items = (('나스닥100', 0.88, OR, '0.88배', OR, None), ('S&P500', 0.94, DG, '0.94배', DG, None))
    Yv, xs = vbars(im, items, vmax=1, top=420, base=730, nsize=110, below=True); d = ImageDraw.Draw(im); principal(d, Yv, xs)
    T(d, (W // 2, 360), '10년 뒤', 50, GREY, F_X)
    assert '10년 뒤 나스닥100 0.88배' in SC
    source(d, SRC_IX + ' · 2001-01 월말 나스닥100 = 그때까지 가장 높았던 월말(2000-03)보다 41.0% 아래')


# ── 4. 들고 있는 길이 ─────────────────────────────────────────────────
def hold(im, k):
    d = ImageDraw.Draw(im); ttl(d, S('S&P500이 이긴 몫'), 105)
    labs = ('5년', '10년', '15년', '20년'); base, top, bw, gap = 820, 300, 230, 150
    x = (W - (4 * bw + 3 * gap)) // 2; vmax = 12.0
    for i, h in enumerate((5, 10, 15, 20)):
        p = float(HB[h]['p']); yt = base - (base - top) * p / vmax
        hatch_bar(im, (x, yt, x + bw, base), DG, seed=60 + i, step=12, width=5); d = ImageDraw.Draw(im)
        if i < k:
            tx = '1번' if h == 20 else f"{HB[h]['p']}%"
            T(d, (x + bw / 2, yt - 70), tx, 110, OR if i == k - 1 else INK, F_X)
            T(d, (x + bw / 2, base + 135), f"{HB[h]['n']}번 중 {HB[h]['ws']}번", 40, GREY if i != k - 1 else INK, F_B)
        else:
            T(d, (x + bw / 2, yt - 70), '?', 110, GREY, F_X)
        T(d, (x + bw / 2, base + 62), labs[i], 64, INK, F_X); x += bw + gap
    d.line([(260, base), (1660, base)], fill=GREY, width=4)
    note = {3: '1999-11 ~ 2000-10 시작', 4: '2000-02 시작'}.get(k)
    if note: T(d, (W - 60, 210), S(note), 44, INK, F_B, 'rm')
    source(d, SRC_IX + ' · 시작 1986-01부터 · 막대 높이 = S&P500이 더 남긴 시작 달 몫')

@board
def hold_q(im): hold(im, 0)
@board
def hold_5(im): hold(im, 1)
@board
def hold_10(im): hold(im, 2)
@board
def hold_15(im): hold(im, 3)
@board
def hold_20(im): hold(im, 4)

def ltable(im, title, rows, hi, colw=(560, 1060, 1460), ys=None, size=96):
    d = ImageDraw.Draw(im); ttl(d, title, 105)
    hc = INK if any(j == 1 for _, j in hi) else OR  # 12/7 PD: 주황 칸이 S&P500 열에 있으면 머리글 주황을 빼서 '나스닥 숫자'로 안 읽히게(새 심사관)
    T(d, (colw[1], 280), '나스닥100', 60, hc, F_X); T(d, (colw[2], 280), 'S&P500', 60, DG, F_X)
    d.line([(260, 335), (1680, 335)], fill=LINE, width=3)
    ys = ys or [430 + i * 140 for i in range(len(rows))]
    for (lab, a, b), y in zip(rows, ys):
        T(d, (colw[0], y), lab, 70, INK, F_X, 'rm')
        for j, (v, x) in enumerate(((a, colw[1]), (b, colw[2]))):
            c = OR if (lab, j) in hi else INK; T(d, (x, y), str(v), size, c, F_X)
            if (lab, j) in hi:
                w = font(F_X, size).getlength(str(v)); hand_ellipse(d, (x - w / 2 - 50, y - 70, x + w / 2 + 50, y + 70), color=OR, width=7, seed=70 + j)
    return d

@board
def loss_table(im):
    rows = [(f'{h}년', HB[h]['ln'], HB[h]['ls']) for h in (5, 10, 15, 20)]
    d = ltable(im, S('원금보다 줄어든 때'), rows, {('5년', 1)})
    source(d, SRC_IX + ' · 달러 기준 · 묻은 기간 끝에 배수가 1보다 작은 시작 달 수')

@board
def loss_depth(im):
    d = ImageDraw.Draw(im); ttl(d, '5년 최악', 105)
    w = HB[5]['wst']
    items = (('나스닥100', float(w[2]), OR, f'{w[2]}배', OR, f'{w[0]}-{int(w[1]):02d} 시작'),
             ('S&P500', float(w[3]), DG, f'{w[3]}배', DG, '같은 달'),
             ('S&P500 최악', float(w[6]), DG, f'{w[6]}배', DG, f'{w[4]}-{int(w[5]):02d} 시작'))
    S('같은 달 S&P500'); S('S&P500 최악')
    Yv, xs = vbars(im, items, vmax=1, top=300, base=680, bw=260, gap=170, nsize=110, lsize=54, below=True); d = ImageDraw.Draw(im); principal(d, Yv, xs)
    source(d, SRC_IX + ' · 5년 묻기 431번 · 점선 = 원금 1억')

@board
def loss15(im):
    d = ImageDraw.Draw(im); ttl(d, S('15년 손해'), 105)
    TM(d, 300, [('나스닥100 ', INK), ('1번', OR), ('   ·   S&P500 ', INK), ('0번', DG)], 110)
    x0, x1, base, top = 560, 1360, 900, 470; Y = lambda v: base - (base - top) * v
    hatch_bar(im, (x0 + 290, Y(0.99), x1 - 290, base), OR, seed=81, step=12, width=5); d = ImageDraw.Draw(im)
    dashed(d, (x0, Y(1)), (x1, Y(1)), INK, 5); T(d, (x1 + 20, Y(1)), '원금 1억', 44, INK, F_X, 'lm')
    T(d, (x0 + 270, Y(0.99) + 60), '0.99배', 110, OR, F_X, 'rm')
    T(d, (W // 2, base + 50), '2000-03 시작', 52, INK, F_X)
    d.line([(x0, base), (x1, base)], fill=GREY, width=4)
    source(d, SRC_IX + ' · 15년 묻기 311번 · 원금보다 1% 모자람')


# ── 5. 원화로 세면 ────────────────────────────────────────────────────
@board
def fx_formula(im):
    d = ImageDraw.Draw(im); ttl(d, S('원화로 세면'), 105)
    S('원화 배수 = 달러 배수 × (판 달 환율 ÷ 산 달 환율)')
    rows = ((330, (('원화 배수', OR), (' =', GREY))), (620, (('달러 배수', INK), (' × (', GREY), ('판 달 환율', INK), (' ÷ ', GREY), ('산 달 환율', INK), (')', GREY))))
    for y, parts in rows:
        size = 112
        while sum(font(F_X, size).getlength(t) for t, _ in parts) > 1760: size -= 2
        x = W / 2 - sum(font(F_X, size).getlength(t) for t, _ in parts) / 2
        for t, c in parts:
            w = font(F_X, size).getlength(t); d.text((x, y), t, font=font(F_X, size), fill=c, anchor='lm')
            if c != GREY:
                dashed(d, (x + 10, y + 175), (x + w - 10, y + 175), GREY, 5); T(d, (x + w / 2, y + 128), '?', 72, OR if c == OR else GREY, F_X)
            x += w
    source(d, S('환율 FRED DEXKOUS(연준 H.10 뉴욕 정오) 월말 값'))


@board
def fx_bars(im):
    d = ImageDraw.Draw(im); ttl(d, S('2016년 11월') + ' → ' + S('2026년 11월'), 105)
    items = (('나스닥100', float(EX[0]), OR, f'{EX[0]}억', OR, None), ('S&P500', float(EX[1]), DG, f'{EX[1]}억', DG, None))
    Yv, xs = vbars(im, items, top=450); d = ImageDraw.Draw(im); principal(d, Yv, xs)
    T(d, (W // 2, 225), '달러 배수', 56, GREY, F_X)
    source(d, SRC_IX + ' · 2016-11 말 → 2026-11 말 · 1억을 넣었다면')

@board
def fx_rate(im):
    d = ImageDraw.Draw(im); ttl(d, '원/달러', 105)
    a, b = f'{float(EX[4]):,.1f}원', f'{float(EX[5]):,.1f}원'
    assert a == '1,175.9원' and b == '1,343.1원'
    T(d, (520, 520), a, 150, INK, F_X); T(d, (1420, 520), b, 150, OR, F_X)
    hand_arrow(d, (840, 520), (1080, 520), INK, 9)
    T(d, (520, 680), '2016-11', 64, GREY, F_X); T(d, (1420, 680), '2026-11', 64, GREY, F_X)
    w = font(F_X, 150).getlength(b); hand_under(d, 1420 - w / 2, 1420 + w / 2, 610, color=OR, seed=91)
    source(d, S('환율 FRED DEXKOUS(연준 H.10 뉴욕 정오) 월말 값') + ' · ' + S('DEXKOUS 2026-11-23 값'))

@board
def fx_krw(im):
    d = ImageDraw.Draw(im); ttl(d, '원화', 105)
    items = (('나스닥100', float(EX[2]), OR, f'{EX[2]}억', OR, None), ('S&P500', float(EX[3]), DG, f'{EX[3]}억', DG, None))
    Yv, xs = vbars(im, items, top=450); d = ImageDraw.Draw(im); principal(d, Yv, xs)
    for (x0, x1), v in zip(xs, (float(EX[0]), float(EX[1]))):     # 달러 배수 높이 = 점선
        dashed(d, (x0 - 20, Yv(v)), (x1 + 20, Yv(v)), GREY, 4)
    T(d, (W // 2, 230), S('순서는 그대로'), 64, INK, F_X)
    source(d, SRC_IX + ' · 원화 배수 = 달러 배수 × (2026-11 환율 ÷ 2016-11 환율) · 회색 점선 = 달러 배수')


def grid(d, x0, y0, cw, ch, val, years=range(1986, 2017), gap=4, label=True, lsize=26):
    for r, y in enumerate(years):
        for m in range(1, 13):
            v = val((y, m))
            if v is None: continue
            bx = x0 + (m - 1) * cw; by = y0 + r * ch
            d.rectangle((bx + gap / 2, by + gap / 2, bx + cw - gap / 2, by + ch - gap / 2), fill=v)
        if label and (y % 5 == 1 or y == 2016): T(d, (x0 - 12, y0 + r * ch + ch / 2), str(y), lsize, GREY, F_B, 'rm')

def wcol(r, krw=False):
    n, s = (r[3], r[4]) if krw else (r[1], r[2])
    return OR if n > s else DG

@board
def two_grids(im):
    d = ImageDraw.Draw(im); cw, ch = 46, 21
    for x0, krw, lab in ((260, False, '달러'), (1060, True, '원화')):
        T(d, (x0 + 6 * cw, 150), S(lab), 90, INK, F_X)
        grid(d, x0, 230, cw, ch, lambda m: wcol(R10[m], krw) if m in R10 else None)
    T(d, (W // 2, 935), S('뒤집힌 시작 달 0번'), 80, OR, F_X)
    source(d, SRC_IX + ' · 10년 묻기 371칸 · 주황 = 나스닥100이 더 남음 · 회색 = S&P500이 더 남음')

@board
def loss_fx(im):
    rows = [('달러', HB[10]['ln'], HB[10]['ls']), ('원화', HB[10]['kl'][0], HB[10]['kl'][1])]
    d = ltable(im, S('10년 원금보다 줄어든 시작 달'), rows, {('원화', 0), ('원화', 1)}, ys=(480, 720), size=130)
    hand_arrow(d, (300, 540), (300, 680), GREY, 6)
    source(d, SRC_IX + ' · 10년 묻기 371번 · 원화 = DEXKOUS 월말 환율로 바꿈')

@board
def fx_flip(im):
    d = ImageDraw.Draw(im)
    TM(d, 110, [('20개', OR)], 140)
    TF(d, (W // 2, 230), S('달러로는 늘었는데 원화로는 줄어든(또는 반대) 10년 시작 달'), 56, INK, F_X)
    cw, ch, x0, y0 = 100, 66, 560, 330; fl = set(FLIP)
    yrs = range(1997, 2003)
    for r, y in enumerate(yrs):
        T(d, (x0 - 20, y0 + r * ch + ch / 2), str(y), 44, INK, F_X, 'rm')
        for m in range(1, 13):
            bx, by = x0 + (m - 1) * cw, y0 + r * ch
            if (y, m) in fl: d.rectangle((bx + 5, by + 5, bx + cw - 5, by + ch - 5), fill=OR)
            else: d.rectangle((bx + 5, by + 5, bx + cw - 5, by + ch - 5), outline=PALE, width=3)
    for m in (1, 6, 12): T(d, (x0 + (m - 0.5) * cw, y0 - 30), f'{m}월', 32, GREY, F_B)
    assert all((1997, 1) <= m <= (2002, 12) for m in FLIP), FLIP
    ya = y0 + len(yrs) * ch + 60
    TF(d, (W // 2, ya), S('그중 1997-12 ~ 1998-09 시작 9개') + ' · ' + S('2001-02 ~ 2001-04 시작 3개 등'), 54, INK, F_X)  # 12/7 PD: 대본 자막 '그중 … 등' 그대로(9+3≠20 오독, editor 지적)
    source(d, SRC_IX + ' · 원화 = DEXKOUS 월말 환율 · 주황 칸 = 원금 위·아래가 달러와 원화에서 갈린 10년 시작 달')


# ── 6. 하나만, 아니면 반반 ────────────────────────────────────────────
def three(im, show):
    d = ImageDraw.Draw(im); ttl(d, S('반반 그대로 10년'), 105)
    vals = (float(HB[10]['mn']), float(HALF[0]), float(HB[10]['ms']))
    labs = (S('나스닥100만'), S('반반'), S('S&P500만')); cols = (INK, OR, DG)
    items = [(l, v if show else 1, c, f'{v:.2f}배' if show else '?', OR if (show and l == '반반') else (INK if show else GREY), None)
             for l, v, c in zip(labs, vals, cols)]
    Yv, xs = vbars(im, items, vmax=vals[0], top=450, bw=280, gap=170); d = ImageDraw.Draw(im); principal(d, Yv, xs)
    T(d, (W // 2, 225), S('배수 가운데'), 56, GREY, F_X)
    source(d, SRC_IX + ' · 처음 1억을 반씩 나눠 넣고 그대로 둠 · 371번 줄 세운 가운데')

@board
def three_q(im): three(im, False)
@board
def three_open(im): three(im, True)

@board
def three_loss(im):
    d = ImageDraw.Draw(im); ttl(d, S('10년 원금보다 줄어든 시작 달'), 105, 100)
    xs = (420, 960, 1500)
    for x, l in zip(xs, (S('나스닥100만'), S('반반'), S('S&P500만'))):
        T(d, (x, 500), f'{HALF[1]}번', 170, INK, F_X); T(d, (x, 680), l, 64, INK, F_X)
    hand_under(d, 250, 1670, 610, color=OR, seed=101)
    TF(d, (W // 2, 860), S('원금 아래로 끝난 횟수가 셋 다 같았습니다'), 70, OR, F_X)
    source(d, SRC_IX + ' · 달러 기준 · 371번')

@board
def three_2000(im):
    d = ImageDraw.Draw(im); ttl(d, '2000-02 시작 10년', 105)
    n, s = float(HB[10]['wst'][2]), float(HB[10]['wst'][3]); h = (n + s) / 2
    items = ((S('나스닥100만'), n, INK, f'{n:.2f}배', INK, None), (S('반반'), h, OR, f'{h:.2f}배', OR, None), (S('S&P500만'), s, DG, f'{s:.2f}배', DG, None))
    Yv, xs = vbars(im, items, vmax=1, top=360, base=700, bw=280, gap=170, nsize=110, below=True); d = ImageDraw.Draw(im); principal(d, Yv, xs)
    T(d, (W // 2, 240), S('(0.43+0.81)÷2 = 0.62배'), 72, OR, F_X)
    source(d, SRC_IX + ' · 나스닥100이 가장 나빴던 10년 시작 달')

@board
def three_between(im):
    d = ImageDraw.Draw(im); ttl(d, S('반반은 가장 나쁜 쪽 끝에 서지 않는 대신'), 105, 90)
    y = 520; x0, x1 = 300, 1620
    d.line([(x0, y), (x1, y)], fill=GREY, width=6)
    for x, l, c in ((x0, S('S&P500만'), DG), (x1, S('나스닥100만'), INK)):
        d.ellipse((x - 22, y - 22, x + 22, y + 22), fill=c); T(d, (x, y + 90), l, 64, c, F_X)
    xm = (x0 + x1) / 2; d.ellipse((xm - 26, y - 26, xm + 26, y + 26), fill=OR); T(d, (xm, y + 90), S('반반'), 72, OR, F_X)
    hand_ellipse(d, (xm - 170, y - 110, xm + 170, y + 150), color=OR, width=7, seed=111)
    T(d, (xm, y - 170), '가운데', 90, OR, F_X); S("'가운데' 꼬리표")
    TF(d, (W // 2, 860), S('가장 좋은 쪽 끝에도 서지 않습니다'), 72, INK, F_X)
    source(d, SRC_IX + ' · 같은 시작 달이면 반반 배수 = 두 지수 배수의 한가운데')

@board
def my_period(im):
    d = ImageDraw.Draw(im); S('고르는 건 숫자가 아니라 내 기간')
    T(d, (W // 2, 420), '고르는 건 숫자가 아니라', 140, INK, F_X)
    T(d, (W // 2, 640), '내 기간', 220, OR, F_X)
    w = font(F_X, 220).getlength('내 기간'); hand_under(d, W / 2 - w / 2, W / 2 + w / 2, 780, color=OR, seed=121)
    source(d, SRC_IX + ' · 지난 40년 한 번의 역사에서 나온 숫자')


# ── 7. 함정 ───────────────────────────────────────────────────────────
@board
def trap1(im):
    d = ImageDraw.Draw(im); T(d, (180, 130), '1', 150, OR, F_X)
    hand_ellipse(d, (100, 40, 260, 220), color=OR, width=7, seed=131)
    T(d, (W // 2, 330), S('지수 ≠ 내 계좌'), 170, INK, F_X)
    T(d, (W // 2, 620), S('가격지수(배당 빠짐)'), 84, GREY, F_X)
    hand_arrow(d, (W // 2, 690), (W // 2, 790), INK, 7)
    T(d, (W // 2, 870), S('분배금 재투자'), 96, INK, F_X)
    source(d, '분배금 재투자 대조 = QQQ·SPY 월봉 수정 종가(Yahoo, 2차)')

@board
def trap1_etf(im):
    d = ImageDraw.Draw(im); ttl(d, S('분배 재투자 대조'), 105)
    T(d, (W // 2, 225), S('1999-04 ~ 2016-11 시작 10년 212번'), 56, INK, F_X)
    items = (('QQQ 더 남음', int(QQ[1]), OR, QQ[1], OR, None), ('SPY 더 남음', int(QQ[2]), DG, QQ[2], DG, None))
    S('QQQ 더 남음'); Yv, xs = vbars(im, items, top=420, base=740, bw=280, gap=260, nsize=110, lsize=56); d = ImageDraw.Draw(im)
    TF(d, (W // 2, 930), S('같은 시작 달 가격지수 승패와 다른 것 1번'), 66, OR, F_X)
    source(d, S('QQQ·SPY 월봉 수정 종가(Yahoo, 2차)') + ' · QQQ 자료 1999-04부터')

@board
def trap1_fee(im):
    d = ImageDraw.Draw(im); ttl(d, S('빼지 않은 숫자'), 105)
    items = (S('수수료'), S('세금·환전'), S('환헤지'), S('한 번에 넣은 경우만(적립 안 셈)'))
    for i, s in enumerate(items):
        y = 320 + i * 170
        T(d, (420, y), str(i + 1), 90, GREY, F_X)
        T(d, (520, y), s, 88, INK, F_X, 'lm')
    hand_under(d, 520, 520 + font(F_X, 88).getlength(items[3]), 320 + 3 * 170 + 60, color=OR, seed=141)
    source(d, S('세금과 환전 수수료도 빼지 않은 숫자') + ' · 내 돈이 몇 배가 됐는지는 ' + S('증권 앱의 내 수익률') + '로')

@board
def trap2(im):
    d = ImageDraw.Draw(im); T(d, (180, 130), '2', 150, OR, F_X); hand_ellipse(d, (100, 40, 260, 220), color=OR, width=7, seed=151)
    v = sorted(r[1] for r in ROWS[10]); assert len(v) == 371 and f'{v[185]:.2f}' == HB[10]['mn']
    x0, x1, base, top = 160, 1760, 860, 300; bw = (x1 - x0) / len(v); vmax = max(v)
    for i, a in enumerate(v):
        x = x0 + i * bw; y = base - (base - top) * a / vmax
        d.rectangle((x, y, x + max(1, bw - 1.2), base), fill=OR if i == 185 else PALE)
    xm = x0 + 185 * bw + bw / 2; ym = base - (base - top) * v[185] / vmax
    hand_arrow(d, (xm - 260, ym - 210), (xm - 14, ym - 20), OR, 7)
    TF(d, (xm - 280, ym - 260), S('가운데 값도 한 칸일 뿐'), 84, OR, F_X, 'mm', maxw=1100)
    d.line([(x0, base), (x1, base)], fill=GREY, width=4)
    T(d, (W // 2, base + 60), '371개 배수 막대', 52, INK, F_X); S('371개 배수 막대')
    source(d, SRC_IX + ' · 나스닥100 10년 묻기 배수 371개를 작은 것부터 줄 세움')

@board
def trap3(im):
    d = ImageDraw.Draw(im); T(d, (180, 130), '3', 150, OR, F_X); hand_ellipse(d, (100, 40, 260, 220), color=OR, width=7, seed=161)
    cw, ch, x0, y0 = 50, 17, 700, 110
    grid(d, x0, y0, cw, ch, lambda m: (wcol(R10[m]) if m in R10 else None), label=True, lsize=22)
    yrs = range(2016, 2027); yb = y0 + 30 * ch
    for r, y in enumerate(yrs):
        for m in range(1, 13):
            if (y, m) in R10 or (y, m) > (2026, 11): continue
            bx, by = x0 + (m - 1) * cw, yb + r * ch
            d.rectangle((bx + 2, by + 2, bx + cw - 2, by + ch - 2), outline=GREY, width=1)
            d.line([(bx + 4, by + ch - 4), (bx + cw - 4, by + 4)], fill=GREY, width=2)
        if y in (2021, 2026): T(d, (x0 - 12, yb + r * ch + ch / 2), str(y), 22, GREY, F_B, 'rm')
    ye = yb + len(yrs) * ch
    T(d, (x0 + 12 * cw + 40, yb + 4 * ch), S('2017년 뒤 시작'), 64, INK, F_X, 'lm')
    T(d, (x0 + 12 * cw + 40, yb + 4 * ch + 90), '= ' + S('아직 10년이 안 됨'), 64, OR, F_X, 'lm')
    source(d, SRC_IX + ' · 2016-12 이후 시작 달은 10년 끝 달이 아직 안 옴 · 회색 빗금 칸')
    assert ye < H - 70


# ── 8. 정리 ───────────────────────────────────────────────────────────
@board
def summary(im):
    d = ImageDraw.Draw(im); ttl(d, S('10년 묻기 371번'), 100)
    rows = (('승자', [(f"나스닥100 {HB[10]['wn']} · S&P500 {HB[10]['ws']}", INK)], S('1998-11~2001-01 시작 한 덩어리')),
            ('길이', [(f"5년 {HB[5]['p']}% · 15년 {HB[15]['p']}% · 20년 1번", INK)], 'S&P500이 이긴 몫'),
            ('원화', [('뒤집힘 0 · 원금 아래 28·28 → ', INK), ('29·48', OR)], None))
    assert '나스닥100 344 · S&P500 27' in BL and '5년 10.2% · 15년 3.9% · 20년 1번' in BL and '원화로 뒤집힘 0' in BL and '원금 아래 28·28 → 29·48' in BL
    ys = (320, 560, 790)
    for i, ((k, parts, sub), y) in enumerate(zip(rows, ys)):
        T(d, (470, y), k, 76, GREY, F_X, 'rm')
        x = 510; size = 78
        while sum(font(F_X, size).getlength(s) for s, _ in parts) > 1300: size -= 2
        for s, c in parts: d.text((x, y), s, font=font(F_X, size), fill=c, anchor='lm'); x += font(F_X, size).getlength(s)
        if sub: T(d, (510, y + 82), sub, 46, GREY, F_B, 'lm')
        if i < 2: d.line([(200, (y + ys[i + 1]) / 2 + 20), (1720, (y + ys[i + 1]) / 2 + 20)], fill=LINE, width=2)
    source(d, 'FRED NASDAQ100·DEXKOUS · Yahoo ^GSPC(2차) · 가격지수(배당 빠짐) · ' + S('계산·비교 자료이며 매수·매도 권유가 아닙니다'))


def main(names):
    os.makedirs(OUT, exist_ok=True)
    for n in names or list(B):
        im = canvas(); B[n](im); im.save(os.path.join(OUT, n + '.png')); print(n)


if __name__ == '__main__':
    main(sys.argv[1:])
