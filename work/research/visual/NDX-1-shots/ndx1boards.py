"""NDX-1 장면 판 22장 — visual-designer 2026-12-02. NDG-1 판(ndg1boards)과 같은 꼴·같은 부품(k1boards):
구겨진 종이 바탕 · 펜 빗금 막대(hatch_bar) · 주황 #FF5A00은 그 화면의 답 하나(깊은 하락 하나) · 손 동그라미·밑줄 · 상자·카드 판 없음.
판 이름 정본 = ep/NDX-1/ndx1props.py board() 22장(PD 12/1 22:26 요청).
숫자는 ep/NDX-1 calc_out_1125·calc2_out_1127·calc3_out_1127·calc4_out_1127·research.md·script.md 값만 — 출력 파일을 그대로 읽고 assert(옮겨 적지 않음).
선 모양은 같은 원자료(fred_NASDAQ100_1127.csv, raw/ecos_731Y001_usd_1127.json)로 그리고, 그린 선에서 다시 센 값이 calc 출력과 같은지 assert.
표는 한 판 3~4줄, 짚는 칸만 손 동그라미(경쟁 4편 sb 본 결과 — PD 18:28).
'지금' 값이 들어간 판(NOW_BOARDS)은 now_*()가 calc2/calc3 '[지금]' 줄에서 읽는다 — 12/3 올리기 전 확인에서 calc가 바뀌면
  py -3.12 ndx1boards.py --now   (지금 값 판만 다시)  · assert의 지금 값(NOW_EXPECT)만 새 값으로 고친다.
사용: py -3.12 ndx1boards.py [이름 ...]   (없으면 전부) → work/video/public/bg/ndx1/board/<이름>.png
"""
import os, sys, re, csv, json, bisect, statistics as st, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'K-1-shots'))
from k1boards import (W, H, INK, GREY, OR, FADE, F_B, F_M, F_X, font, canvas, T, TF,
                      hand_ellipse, hand_under, hand_check, hand_arrow, hatch_bar)
from PIL import Image, ImageDraw, ImageFilter

def source(d, s, size=26):      # k1 source와 같되 폭 1820px 넘으면 글자를 줄임(왼쪽 잘림 막기)
    while size > 16 and font(F_M, size).getlength(s) > 1820: size -= 1
    T(d, (W - 48, H - 44), s, size, (110, 110, 116), F_M, 'rs')

sys.stdout.reconfigure(encoding='utf-8')
WORK = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'NDX-1')
OUT = os.path.join(WORK, 'video', 'public', 'bg', 'ndx1', 'board')
LINE = (206, 198, 186)
PALE = (250, 196, 160)        # 40년 골짜기 칠 — 옅은 주황(shot_plan '옅은 주황으로 칠해짐')
rd = lambda fn: open(os.path.join(EP, fn), encoding='utf-8').read()
C1, C2, C3, C4, RS, SC = (rd(f) for f in ('calc_out_1125.txt', 'calc2_out_1127.txt', 'calc3_out_1127.txt', 'calc4_out_1127.txt', 'research.md', 'script.md'))
SRC_N = 'FRED NASDAQ100(NASDAQ OMX Group) 일별 종가 · 가격지수(배당 빠짐)'
D = dt.date.fromisoformat

# ── 원자료(선 모양) ───────────────────────────────────────────────────
R = [(D(a), float(b)) for a, b in csv.reader(open(os.path.join(EP, 'fred_NASDAQ100_1203.csv'))) if a[:1].isdigit() and b not in ('', '.')]
RD = dict(R)
EC = {dt.date(int(x['TIME'][:4]), int(x['TIME'][4:6]), int(x['TIME'][6:])): float(x['DATA_VALUE'])
      for x in json.load(open(os.path.join(EP, 'raw', 'ecos_731Y001_usd_1203.json'), encoding='utf-8'))}
EKS = sorted(EC)
def e_on(d): return EC[EKS[bisect.bisect_right(EKS, d) - 1]]     # calc3와 같음: 서울 날 없으면 그 전 가장 가까운 날
def rng(a, b): return [(d, v) for d, v in R if D(a) <= d <= D(b)]

# ── calc 출력에서 그대로 읽기 ─────────────────────────────────────────
EPI = re.findall(r'^(\d{4}-\d\d-\d\d) ([\d,]+) → 바닥 (\d{4}-\d\d-\d\d) ([\d,]+) \((-[\d.]+)%\) → 회복 (\S+) · 고점에서 (\d+)일', C1, re.M)
EPI = [(D(p), int(pv.replace(',', '')), D(t), int(tv.replace(',', '')), float(x), None if r_ == '아직' else D(r_), int(n)) for p, pv, t, tv, x, r_, n in EPI]
assert len(EPI) == 35 and '고점 대비 -10% 넘게 빠진 구간 35' in C1
DONE = [e for e in EPI if e[5]]; NOWE = EPI[-1]
assert len(DONE) == 34 and NOWE[5] is None and '끝난 34' in C4
B1 = [e[6] for e in DONE if e[4] > -20]; B2 = [e[6] for e in DONE if -30 < e[4] <= -20]; B3 = [e[6] for e in DONE if e[4] <= -30]
BUCK = ((len(B1), st.median(B1)), (len(B2), st.median(B2)), (len(B3), st.median(B3)))
assert BUCK == ((26, 98.5), (4, 118.5), (4, 679)) and '10~20% 26번 가운데 98.5일 · 20~30% 4번 118.5일 · 30% 넘음 4번 679일' in RS
ALLMED = st.median(e[6] for e in DONE); IN1Y = sum(e[6] <= 365 for e in DONE)
assert (ALLMED, IN1Y) == (112, 31) and '전체 가운데 112.0' in C4 and '1년(365일) 안 회복 31' in C4
SAME = re.findall(r'  (\d{4}-\d\d-\d\d) → 바닥 (\d{4}-\d\d-\d\d) \((-[\d.]+)%, 고점에서 \d+일째 바닥\) → 회복 (\d{4}-\d\d-\d\d) · (\d+)일', C2)
assert len(SAME) == 10 and SAME[-1] == ('2025-02-19', '2025-04-08', '-22.9', '2025-06-24', '125')
assert '회복 날수 가장 짧음 103 가장 김 307 가운데 213.5' in C2
DEEP = re.findall(r'  (\d{4}-\d\d-\d\d) 고점 · -20% 첫날 (\d{4}-\d\d-\d\d) \(고점에서 (\d+)일째\) · 바닥 (\d{4}-\d\d-\d\d) (-[\d.]+)%', C2)
assert len(DEEP) == 8 and [x[2] for x in DEEP] == ['17', '32', '42', '16', '114', '22', '115', '44']
DOT = re.search(r'닷컴 고점 \(datetime.date\(2000, 3, 27\), ([\d.]+)\) 바닥 \(datetime.date\(2002, 10, 7\), ([\d.]+)\) (\d+) 일 · 바닥→회복 (\d+) 일 · 바닥에서 고점까지 필요 (\d+) %', C4).groups()
assert DOT == ('4704.73', '804.64', '924', '4775', '485') and '-82.9% → 되찾으려면 +484.8%' in C4
NEED_DOT = re.search(r'닷컴 종가 4,704\.73 ÷ 804\.64 − 1 = \+([\d.]+)%', C4).group(1)   # 12/2 PD 10:37: 반올림한 82.9 말고 종가로(calc4 종가 줄)
assert NEED_DOT == '484.7' and f"{(float(DOT[0]) / float(DOT[1]) - 1) * 100:.1f}" == NEED_DOT
GFC = re.search(r'2007 고점 \(datetime.date\(2007, 10, 31\), ([\d.]+)\) → 바닥 \(datetime.date\(2008, 11, 20\), ([\d.]+)\) (-[\d.]+) % → 2007 고점 되찾음 (\S+)', C4).groups()
assert GFC == ('2238.98', '1036.51', '-53.7', '2011-01-03')
NEED = dict(re.findall(r'^(-[\d.]+)% → 되찾으려면 \+([\d.]+)%', C4, re.M))
assert (NEED['-20'], NEED['-30'], NEED['-50']) == ('25.0', '42.9', '100.0')
assert "하루 낙폭 상위 [('1987-10-19', -15.1)" in C4
L5 = dict((k, v) for k, v in re.findall(r'\[5장\] (고점 하루 한 번에|매달 19일 같은 돈) · 달러\(지수 그대로\) → (.+)', C2))
assert L5['고점 하루 한 번에'].startswith('가장 깊은 평가 손실 2022-12-28 -35.6%(1번 넣은 때) → 본전 2023-12-15 (고점에서 756일')
assert L5['매달 19일 같은 돈'].startswith('가장 깊은 평가 손실 2022-06-16 -22.6%(7번 넣은 때) → 본전 2023-03-24 (고점에서 490일') and '17번 넣음' in L5['매달 19일 같은 돈']
assert all(s in SC for s in ('1,541.5원', '1,330.8원(−13.7%)', '아홉 달 가까이', '2000-01-19 되찾음', '2000-01-21 새 고점', '바닥 −10.5%'))

# ── 지금 값(12/3 올리기 전 확인에서 바뀔 수 있음) — 한곳에서 읽는다 ─────────
NOW_EXPECT = dict(peak=('2026-10-06', '31,224.69'), low=('2026-11-20', '25,028.98', '-19.8'), last=('2026-12-01', '27,523.77', '-11.9'),
                  need='13.4', krw_pk='2026-06-30', krw_low='-28.6', krw_last='-21.3', fx=('1541.5', '1330.8'))
C5 = rd('calc5_out_1203.txt')   # 12/3 youtube-loop 올리기 전 확인 — '마지막'·원화 마지막만 이 파일 값으로 바꿈
def now():
    m = re.search(r'\[지금\] 고점 (\S+) ([\d,.]+) · 바닥 지금까지 (\S+) ([\d,.]+) \((-[\d.]+)%\) · 마지막 (\S+) ([\d,.]+) \((-[\d.]+)%\) · 고점에서 (\d+)일째 · 고점까지 \+([\d.]+)% 필요', C2).groups()
    k = re.search(r'\[원화 지금 ECOS\] 원화 최고 (\S+) [\d,]+\(환율 \(datetime.date\(\d+, \d+, \d+\), ([\d.]+)\)\) · 그 뒤 가장 낮음 (\S+) [\d,]+ \((-[\d.]+)%\) · 마지막 (\S+) \((-[\d.]+)%\)', C3).groups()
    fx_low = re.search(re.escape(k[2]) + r" FRED [\d.]+ · ECOS \(datetime.date\(\d+, \d+, \d+\), ([\d.]+)\)", C3).group(1)
    N = dict(peak=(m[0], m[1]), low=(m[2], m[3], m[4]), last=(m[5], m[6], m[7]), need=m[9], krw_pk=k[0], krw_low=k[3], krw_last=k[5], fx=(k[1], fx_low),
             krw_low_d=k[2], krw_last_d=k[4], days_low=(D(m[2]) - D(m[0])).days)
    l5 = re.search(r"마지막 종가 \(datetime.date\((\d+), (\d+), (\d+)\), ([\d.]+)\) (-[\d.]+)% \d+ 일째 · 고점까지 \+([\d.]+)%", C5).groups()
    k5 = re.findall(r'^원화 (\S+) (-[\d.]+)% 환율', C5, re.M)
    ld5 = dt.date(int(l5[0]), int(l5[1]), int(l5[2])).isoformat()
    assert re.search(r'원화 고점 ' + N['krw_pk'], C5) and ('2026-11-20', N['krw_low']) in k5 and '1127판과 값 다른 날 0' in C5
    N.update(last=(ld5, f'{float(l5[3]):,.2f}', l5[4]), need=l5[5], krw_last=dict(k5)[ld5], krw_last_d=ld5)
    assert {x: N[x] for x in NOW_EXPECT} == NOW_EXPECT, ('calc 지금 값이 바뀜 — NOW_EXPECT 고치고 --now', N)
    # 그린 선에서 다시 셈 = calc
    assert RD[D(N['peak'][0])] == float(N['peak'][1].replace(',', '')) and RD[D(N['last'][0])] == float(N['last'][1].replace(',', ''))
    kr = [(d, v * e_on(d)) for d, v in R if d >= dt.date(2026, 1, 1)]
    pk = max(kr, key=lambda x: x[1]); lo = min((x for x in kr if x[0] >= pk[0]), key=lambda x: x[1])
    assert str(pk[0]) == N['krw_pk'] and f'{(lo[1] / pk[1] - 1) * 100:.1f}' == N['krw_low'] and f'{(kr[-1][1] / pk[1] - 1) * 100:.1f}' == N['krw_last']
    assert f"{(float(N['fx'][1]) / float(N['fx'][0]) - 1) * 100:.1f}" == '-13.7'
    return N
N = now()
def md(s): d = D(s); return f'{d.month}/{d.day}'
def pct(s): return s.replace('-', '−') + '%'

B = {}
def board(fn):
    B[fn.__name__] = fn; return fn
NOW_BOARDS = ('now_line', 'formula', 'krw_line', 'fx_bars', 'table8_2', 'need_up', 'summary_1', 'summary_2')

def slip(im, x0, y0, w, h, rot, paint, color=(246, 239, 220)):
    card = Image.new('RGBA', (w, h), (0, 0, 0, 0)); cd = ImageDraw.Draw(card); cd.rectangle((0, 0, w, h), fill=color); paint(cd, w, h)
    card = card.rotate(rot, expand=True, resample=Image.BICUBIC)
    sh = Image.new('L', card.size, 0); sh.paste(card.split()[3].point(lambda v: 70 if v else 0)); sh = sh.filter(ImageFilter.GaussianBlur(8))
    im.paste((150, 146, 140), (x0 + 8, y0 + 10), sh); im.paste(card, (x0, y0), card)

def dashed(d, a, b, color=GREY, w=4, seg=20):
    import math
    L_ = math.dist(a, b); n = int(L_ / (seg * 1.8)) + 1
    for i in range(n):
        t0 = i * seg * 1.8 / L_; t1 = min(1, t0 + seg / L_)
        d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=color, width=w)

def chart(pts, box, ymin, ymax, log=False):
    """날짜 x · 값 y 좌표 함수 둘."""
    import math
    x0, y0, x1, y1 = box; a, b = pts[0][0].toordinal(), pts[-1][0].toordinal()
    f = (lambda v: math.log(v)) if log else (lambda v: v)
    X = lambda d: x0 + (x1 - x0) * (d.toordinal() - a) / (b - a)
    Y = lambda v: y1 - (y1 - y0) * (f(v) - f(ymin)) / (f(ymax) - f(ymin))
    return X, Y

def pen(d, pts, X, Y, color=INK, w=6):
    d.line([(X(t), Y(v)) for t, v in pts], fill=color, width=w, joint='curve')

# 12/2 PD 장면 심사 '선이 글자를 지나감'(dotcom·twin_valley) → 글자 칸이 선·다른 글자와 닿지 않는지 재고, 닿으면 다음 자리
def line_mask(lines):            # lines: [(pts, X, Y, w)] — 그린 선과 같은 굵기로 가림판
    m = Image.new('L', (W, H), 0); md = ImageDraw.Draw(m)
    for pts, X, Y, w in lines: md.line([(X(t), Y(v)) for t, v in pts], fill=255, width=w + 4, joint='curve')
    return m
def tbox(xy, s, size, f=F_X, anchor='mm', pad=14):
    x0, y0, x1, y1 = ImageDraw.Draw(Image.new('L', (1, 1))).textbbox(xy, s, font=font(f, size), anchor=anchor)
    return (int(x0 - pad), int(y0 - pad), int(x1 + pad), int(y1 + pad))
def hits(m, b, placed=()):
    if m.crop(b).getbbox(): return True
    return any(not (b[2] <= q[0] or q[2] <= b[0] or b[3] <= q[1] or q[3] <= b[1]) for q in placed)
def place(d, m, placed, cands, s, size, color, f=F_X):
    for xy in cands:
        b = tbox(xy, s, size, f)
        if not hits(m, b, placed): T(d, xy, s, size, color, f); placed.append(b); return xy
    raise AssertionError(f'글자 자리 없음: {s}')

def flag(d, x, y, s, color=INK, size=52):
    d.line([(x, y), (x, y - 120)], fill=color, width=5); d.polygon([(x, y - 120), (x + 60, y - 102), (x, y - 84)], fill=color)
    T(d, (x, y - 160), s, size, color, F_X)

def xticks(d, X, years, y, size=34):
    for yy, lab in years: T(d, (X(dt.date(*yy)), y), lab, size, GREY, F_B)

# ── 1. 지금 어디쯤 ───────────────────────────────────────────────────
@board
def now_line(im):          # 2026-06 ~ 11 선 · 10/6 깃발 '최고' · 11/20 골짜기 동그라미 · 11/25 마지막
    d = ImageDraw.Draw(im); TF(d, (W // 2, 96), '나스닥100 · 올해 6월부터', 88, INK, F_X)
    pts = rng('2026-06-01', N['last'][0]); X, Y = chart(pts, (190, 370, 1600, 860), 24000, 32000)
    pen(d, pts, X, Y, INK, 7)
    pd, ld, sd = D(N['peak'][0]), D(N['low'][0]), D(N['last'][0])
    flag(d, X(pd), Y(RD[pd]) - 12, f"최고 {md(N['peak'][0])}", INK, 54)
    T(d, (X(pd) + 80, Y(RD[pd]) - 112), N['peak'][1], 40, GREY, F_B, 'lm')
    cx, cy = X(ld), Y(RD[ld]); hand_ellipse(d, (cx - 60, cy - 50, cx + 60, cy + 50), seed=11)
    T(d, (cx - 90, cy - 20), pct(N['low'][2]), 96, OR, F_X, 'rm')
    T(d, (cx - 90, cy + 55), f"{md(N['low'][0])} 가장 낮은 날", 44, OR, F_B, 'rm')
    T(d, (X(sd) + 40, Y(RD[sd]) - 80), pct(N['last'][2]), 58, INK, F_X, 'lm')
    T(d, (X(sd) + 40, Y(RD[sd]) - 20), f"{md(N['last'][0])} 종가", 38, GREY, F_B, 'lm')
    xticks(d, X, [((2026, m, 1), f'{m}월') for m in range(6, 12)], 920)
    source(d, f"{SRC_N} · 최고 {N['peak'][0]} {N['peak'][1]} · 가장 낮은 종가 {N['low'][0]} {N['low'][1]} · 세로축 24,000부터")

@board
def formula(im):           # 식 조각 — 칸마다 숫자(11/25 종가)
    d = ImageDraw.Draw(im); TF(d, (W // 2, 120), '고점 대비 몇 % 아래인가', 96, INK, F_X)
    cols = (('그날 종가', N['last'][1], INK), ('÷', None, GREY), ('그날까지 가장\n높았던 종가', N['peak'][1], INK), ('− 1', None, GREY), ('=', None, GREY), ('', pct(N['last'][2]), OR))
    xs = (270, 520, 800, 1080, 1240, 1560)
    for x, (lab, v, c) in zip(xs, cols):
        if v is None: T(d, (x, 520), lab, 110, c, F_X); continue
        T(d, (x, 520), v, 104 if c == OR else 68, c, F_X)
        for j, ln in enumerate(lab.split('\n')): T(d, (x, 660 + j * 58), ln, 46, GREY, F_B)
    T(d, (270, 420), md(N['last'][0]), 44, GREY, F_B); T(d, (800, 420), md(N['peak'][0]), 44, GREY, F_B)
    hand_under(d, 1430, 1700, 600, seed=21)
    T(d, (W // 2, 880), '장이 끝났을 때의 값(종가)으로만 셉니다', 56, INK, F_B)
    source(d, SRC_N + ' · 고점 대비 % = 그날 종가 ÷ 그날까지 가장 높았던 종가 − 1')

@board
def valley(im):            # 골짜기 하나 — 고점 · 가장 낮은 날 · 되찾은 날 · '이 사이가 며칠' (모양은 2025년 봄 실제 선)
    d = ImageDraw.Draw(im); TF(d, (W // 2, 96), '하락 한 번은 이렇게 셉니다', 92, INK, F_X)
    e = next(x for x in DONE if x[0] == D('2025-02-19')); pts = rng('2025-02-03', '2025-07-10')
    X, Y = chart(pts, (200, 250, 1720, 690), 16500, 23500)
    pen(d, pts, X, Y, INK, 7)
    yp = Y(e[1]); dashed(d, (X(e[0]), yp), (X(e[5]) + 120, yp), GREY, 4)
    for t, lab, c, dy in ((e[0], '고점', INK, -70), (e[2], '가장 낮은 날', OR, 80), (e[5], '되찾은 날', INK, -70)):
        x, y = X(t), Y(RD[t]); d.ellipse((x - 16, y - 16, x + 16, y + 16), fill=c)
        T(d, (x, y + dy), lab, 60, c, F_X)
    ya = 840; hand_arrow(d, (X(e[0]) + 20, ya), (X(e[5]) - 20, ya), INK, 6); hand_arrow(d, (X(e[5]) - 20, ya), (X(e[0]) + 20, ya), INK, 6)
    for x in (X(e[0]), X(e[5])): d.line([(x, ya - 40), (x, ya + 40)], fill=GREY, width=4)
    T(d, ((X(e[0]) + X(e[5])) / 2, ya + 55), '이 사이가 며칠', 60, INK, F_X)
    T(d, (W // 2, 960), '10%보다 얕은 하락은 뺌 · 종가가 그 고점을 다시 넘은 첫날 = 되찾은 날', 40, GREY, F_B)
    source(d, SRC_N + ' · 모양은 2025-02-19 고점 → 2025-06-24 되찾음(예시)')

# ── 2. 지난 35번 전부 ───────────────────────────────────────────────
@board
def _40y(im):              # 40년 선(로그) · 골짜기 35개 옅은 주황
    d = ImageDraw.Draw(im); TF(d, (W // 2, 96), '1986년부터 10% 넘게 빠진 35번', 88, INK, F_X)
    pts = R[::3] + [R[-1]]; X, Y = chart(pts, (170, 230, 1750, 860), 100, 40000, log=True)
    ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
    for e in EPI:
        end = e[5] or R[-1][0]
        seg = [(t, v) for t, v in R if e[0] <= t <= end]
        poly = [(X(t), Y(e[1])) for t, _ in seg] + [(X(t), Y(v)) for t, v in reversed(seg)]
        if len(poly) > 2: od.polygon(poly, fill=PALE + (235,))
    im.paste(ov, (0, 0), ov); d = ImageDraw.Draw(im)
    pen(d, pts, X, Y, INK, 4)
    xticks(d, X, [((y, 1, 1), str(y)) for y in (1990, 2000, 2010, 2020)], 910, 38)
    e = next(x for x in EPI if x[0] == D('2000-03-27'))
    T(d, (X(D('2008-06-01')), Y(e[1]) - 70), '15년', 64, OR, F_X)
    T(d, (W // 2, 985), '1년 조금 넘을 때마다 한 번꼴', 50, INK, F_B)
    source(d, SRC_N + ' · 1986-01-02 ~ 2026-11-25(40.9년) · 세로는 로그 눈금(같은 % = 같은 높이) · 칠한 곳 = 고점에서 되찾을 때까지')
B['40y'] = B.pop('_40y')

DEPTH = ('10~20%', '20~30%', '30% 넘게')
def depth_bars(im, days):
    d = ImageDraw.Draw(im)
    TF(d, (W // 2, 96), '바닥 깊이별로 나누면' if not days else '되찾기까지 보통 며칠', 92, INK, F_X)
    x0, gap, bw, base, top = 300, 200, 330, 840, 300
    vals = [b[0] for b in BUCK] if not days else [b[1] for b in BUCK]; vmax = max(vals)
    for i, (lab, v) in enumerate(zip(DEPTH, vals)):
        x = x0 + i * (bw + gap); c = OR if (days and i == 2) else INK
        yt = base - (base - top) * v / vmax
        hatch_bar(im, (x, yt, x + bw, base), c, seed=60 + i + 10 * days, step=12, width=5); d = ImageDraw.Draw(im)
        s = f'{v:g}일' if days else f'{v}번'
        T(d, (x + bw / 2, yt - 70), s, 110 if (days and i == 2) or (not days and i == 0) else 90, c, F_X)
        T(d, (x + bw / 2, base + 60), lab, 60, INK, F_B)
        if days: T(d, (x + bw / 2, base + 120), f'{BUCK[i][0]}번', 40, GREY, F_B)
    d.line([(x0 - 40, base), (x0 + 3 * bw + 2 * gap + 40, base)], fill=GREY, width=4)
    if not days:
        x = x0; hand_ellipse(d, (x - 30, 300 - 160, x + bw + 30, 300 + 20), seed=31)
        source(d, SRC_N + ' · 끝난 34번 · 바닥 깊이(고점 대비) · 지금 하락(−19.8%)은 아직 끝나지 않아 뺌 · 막대는 0부터')
    else:
        source(d, SRC_N + ' · 고점 → 되찾은 날 달력 날수(주말 포함)의 가운데 값 · 끝난 34번 · 막대는 0부터')

@board
def bars_depth(im): depth_bars(im, False)

@board
def bars_days(im): depth_bars(im, True)

# ── 3. 닷컴 ─────────────────────────────────────────────────────────
@board
def dotcom(im):            # 골짜기 크게 4,705 → 805(2년 반) · −82.9% → +484.8% · 안쪽 2007→2008 −53.7%
    d = ImageDraw.Draw(im); TF(d, (W // 2, 90), '2000년 3월 고점 → 2015년 11월 되찾음', 80, INK, F_X)
    pts = rng('1999-06-01', '2016-06-30')[::2]; X, Y = chart(pts, (170, 260, 1740, 920), 0, 5000)
    pk, bt, rc = D('2000-03-27'), D('2002-10-07'), D('2015-11-03')
    yp = Y(float(DOT[0])); dashed(d, (X(pk), yp), (X(rc), yp), GREY, 4)
    pen(d, pts, X, Y, INK, 6)
    g = rng(GFC[3][:4] + '-01-01', GFC[3]); g0, g1 = D('2007-10-31'), D('2008-11-20')
    pen(d, [(t, v) for t, v in R if g0 <= t <= g1], X, Y, GREY, 9)
    T(d, (X(D('2008-11-20')), Y(float(GFC[1])) + 60), f"2007-10 → 2008-11 {pct(GFC[2])}", 40, GREY, F_B)
    T(d, (X(pk) - 20, yp - 46), '4,705', 64, INK, F_X, 'rm')
    by = Y(float(DOT[1])); d.ellipse((X(bt) - 14, by - 14, X(bt) + 14, by + 14), fill=OR)
    T(d, (X(bt) + 30, by + 40), '805', 64, INK, F_X, 'lm')
    hand_arrow(d, (X(pk) + 20, yp + 60), (X(bt) - 10, by - 40), INK, 5); T(d, (X(D('2001-06-01')) + 60, 640), '2년 반', 54, INK, F_X, 'lm')
    T(d, (X(rc), yp - 46), '되찾음', 50, INK, F_X)
    m = line_mask([(pts, X, Y, 6)]); need = f"되찾으려면 +{NEED_DOT}%"
    for cx, cy in [(cx, cy) for cy in (420, 400, 440, 380) for cx in (960, 900, 1020, 840)]:   # 큰 숫자·문구·밑줄 셋 다 선과 안 닿는 첫 자리
        nb = tbox((cx, cy + 115), need, 60, pad=0); uy = nb[3] + 16
        if not (hits(m, tbox((cx, cy), '−82.9%', 140)) or hits(m, tbox((cx, cy + 115), need, 60))
                or m.crop((nb[0] - 14, uy - 14, nb[2] + 14, uy + 18)).getbbox()): break
    else: raise AssertionError('dotcom 글자 자리 없음')
    T(d, (cx, cy), '−82.9%', 140, OR, F_X); T(d, (cx, cy + 115), need, 60, INK, F_X)
    hand_under(d, nb[0], nb[2], uy, color=INK, seed=41)
    source(d, SRC_N + ' · 2000-03-27 4,704.73 → 2002-10-07 804.64(924일) → 2015-11-03 · 금융위기 하락은 이 안에 들어 있음')

# ── 4. 이번 하락은 표 어디에 ────────────────────────────────────────
def table(d, heads, rows, y0=330, dy=150, xs=(330, 760, 1170, 1560), sizes=(60, 66, 66, 66)):
    for x, h in zip(xs, heads): T(d, (x, y0 - 110), h, 44, GREY, F_B)
    d.line([(150, y0 - 70), (1770, y0 - 70)], fill=GREY, width=3)
    for i, (cells, col) in enumerate(rows):
        y = y0 + i * dy
        for j, (x, s) in enumerate(zip(xs, cells)):
            c = col[j] if isinstance(col, tuple) else col
            T(d, (x, y), s, sizes[j], c, F_X if j else F_B)
        if i < len(rows) - 1: d.line([(150, y + dy / 2), (1770, y + dy / 2)], fill=LINE, width=2)
    return xs

def ko(s): t = D(s); return f'{t.year}년 {t.month}월'

@board
def table10_1(im):         # 바닥이 지금과 비슷한(−15~−25%) 10번 — 마지막 3줄 + 짧게·길게·가운데, 2025 줄 동그라미
    d = ImageDraw.Draw(im); TF(d, (W // 2, 90), '바닥이 −15%~−25%에서 멈춘 10번', 84, INK, F_X)
    rows = []
    for p, t, x, r_, n in SAME[-3:]:
        c = INK if p != '2025-02-19' else OR
        rows.append(((ko(p), pct(x), r_, f'{n}일'), (INK, INK, INK, c)))   # 12/2 PD 덤: 주황은 답(며칠) 한 칸만
    xs = table(d, ('고점', '바닥', '되찾은 날', '며칠'), rows, y0=330, dy=150)
    y = 330 + 2 * 150; hand_ellipse(d, (xs[3] - 150, y - 62, xs[3] + 150, y + 62), seed=51)
    T(d, (W // 2, 840), '10번 모두: 짧으면 103일 · 길면 307일 · 가운데 213.5일', 60, INK, F_X)
    hand_under(d, 1300, 1690, 890, color=INK, seed=52)
    source(d, SRC_N + ' · 1986·1989·1992·1994·1997(2번)·1998·2015·2018·2025 · 달력 날수')

def t8(im, part):
    d = ImageDraw.Draw(im); TF(d, (W // 2, 90), f'−20%보다 깊어진 8번 ({part + 1}/2)', 84, INK, F_X)
    rows8 = DEEP[part * 4:(part + 1) * 4]; deep = min(rows8, key=lambda r_: float(r_[4]))
    rows = [((ko(p), md(x) if False else x, f'{n}일째', pct(b)), (INK, INK, INK, OR if r_ is deep else INK)) for r_ in rows8 for (p, x, n, _, b) in [r_]]
    xs = table(d, ('고점', '−20%를 처음 넘은 날', '고점에서', '바닥'), rows, y0=320, dy=140, xs=(330, 780, 1190, 1570))
    hi = min(range(4), key=lambda i: int(rows8[i][2])) if part == 0 else max(range(4), key=lambda i: int(rows8[i][2]))
    y = 320 + hi * 140; hand_ellipse(d, (xs[2] - 140, y - 58, xs[2] + 140, y + 58), seed=61 + part)
    if part == 1:
        T(d, (W // 2, 900), f"이번: {md(N['low'][0])} {pct(N['low'][2])} · 고점에서 {N['days_low']}일째 · 아직 −20% 안 넘음", 54, INK, F_X)
    else:
        T(d, (W // 2, 900), '−20% 선을 넘은 때는 저마다 달랐다', 60, INK, F_X)
    source(d, SRC_N + ' · −20% 첫날 = 종가가 고점의 80% 이하가 된 첫날 · 고점에서 16~115일째')

@board
def table8_1(im): t8(im, 0)

@board
def table8_2(im): t8(im, 1)

@board
def krw_line(im):          # 회색 달러 지수 · 주황 원화 값(지수×환율) · 주황 꼭대기 6/30 깃발
    d = ImageDraw.Draw(im); TF(d, (W // 2, 96), '달러로 센 지수 vs 원화로 센 값', 88, INK, F_X)
    pts = rng('2026-05-01', N['last'][0]); a = pts[0][1]; ka = a * e_on(pts[0][0])
    usd = [(t, v / a * 100) for t, v in pts]; krw = [(t, v * e_on(t) / ka * 100) for t, v in pts]
    X, Y = chart(pts, (190, 330, 1380, 880), min(min(v for _, v in usd), min(v for _, v in krw)) - 3, max(max(v for _, v in usd), max(v for _, v in krw)) + 3)
    pen(d, usd, X, Y, GREY, 6); pen(d, krw, X, Y, OR, 8)
    kp = D(N['krw_pk']); kv = dict(krw)[kp]; flag(d, X(kp), Y(kv) - 12, f"원화 최고 {md(N['krw_pk'])}", OR, 50)
    up = D(N['peak'][0]); uv = dict(usd)[up]; flag(d, X(up), Y(uv) - 12, f"달러 최고 {md(N['peak'][0])}", GREY, 44)
    lo = D(N['krw_low_d'])
    T(d, (1420, Y(dict(usd)[lo]) - 40), f"달러 {pct(N['low'][2])}", 54, GREY, F_X, 'lm')
    T(d, (1420, Y(dict(krw)[lo]) + 40), f"원화 {pct(N['krw_low'])}", 70, OR, F_X, 'lm')
    T(d, (1420, Y(dict(krw)[lo]) + 100), f"{md(N['krw_low_d'])} 기준", 38, GREY, F_B, 'lm')
    xticks(d, X, [((2026, m, 1), f'{m}월') for m in range(5, 12)], 930)
    source(d, f"{SRC_N} × 한국은행 ECOS 731Y001 원/달러 매매기준율 · 두 선 모두 5/1 = 같은 높이 · 원화 {N['krw_pk']} → {N['krw_low_d']} {pct(N['krw_low'])}, {N['krw_last_d']} {pct(N['krw_last'])}")

@board
def fx_bars(im):           # 환율 막대 둘 6/30 vs 11/20
    d = ImageDraw.Draw(im); TF(d, (W // 2, 100), '원/달러 환율', 96, INK, F_X)
    a, b = float(N['fx'][0]), float(N['fx'][1]); base, top, bw = 780, 330, 380
    for i, (lab, v, c) in enumerate(((md(N['krw_pk']), a, INK), (md(N['krw_low_d']), b, OR))):
        x = 470 + i * 600; yt = base - (base - top) * v / 1600
        hatch_bar(im, (x, yt, x + bw, base), c, seed=70 + i, step=12, width=5); d = ImageDraw.Draw(im)
        T(d, (x + bw / 2, yt - 64), f'{v:,.1f}원', 96, c, F_X)
        T(d, (x + bw / 2, base + 60), lab, 60, INK, F_B)
    d.line([(380, base), (1540, base)], fill=GREY, width=4)
    T(d, (W // 2, 950), '200원 넘게 내려옴 → 같은 지수라도 원화 값은 줄어듦', 56, INK, F_X)
    source(d, f'한국은행 ECOS 731Y001 원/달러 매매기준율 · {N["krw_pk"]} → {N["krw_low_d"]} −13.7% · 막대는 0원부터')

# ── 5. 매달 넣었다면 ────────────────────────────────────────────────
@board
def two_books(im):         # 통장 두 장 — 한 번에 756일 vs 매달 19일 490일
    def mk(k, sub, day, n, color):
        def paint(cd, w, h):
            T(cd, (w // 2, 80), k, 64, INK, F_X); T(cd, (w // 2, 150), sub, 40, GREY, F_B)
            cd.line([(60, 200), (w - 60, 200)], fill=LINE, width=3)
            T(cd, (w // 2, 270), '본전 날', 48, GREY, F_B); T(cd, (w // 2, 360), day, 76, color, F_X); T(cd, (w // 2, 460), n, 64, color, F_X)
        return paint
    lump = re.search(r'본전 (\S+) \(고점에서 (\d+)일', L5['고점 하루 한 번에']).groups()
    dca = re.search(r'본전 (\S+) \(고점에서 (\d+)일', L5['매달 19일 같은 돈']).groups()
    slip(im, 150, 210, 740, 540, -2.0, mk('고점 날 한 번에', '2021-11-19', lump[0], f'{lump[1]}일', INK))
    slip(im, 1030, 230, 740, 540, 1.8, mk('그날부터 매달 19일', '같은 돈 · 17번 넣음', dca[0], f'{dca[1]}일', OR))
    d = ImageDraw.Draw(im); T(d, (W // 2, 880), '아홉 달 가까이 먼저', 92, OR, F_X)   # 12/2 PD 덤: 출처 줄과 띄움(930→880)
    source(d, SRC_N + ' · 달러(지수 그대로) · 19일이 쉬는 날이면 다음 거래일 · 본전 = 가장 깊은 손실 뒤 평가액이 넣은 돈 이상인 첫날')

def books():
    start, END = D('2021-11-19'), D('2023-12-31')
    buys = []; y, m = 2021, 11
    while dt.date(y, m, 19) <= END:
        buys.append(next((t, v) for t, v in R if t >= dt.date(y, m, 19))); m += 1
        if m == 13: y, m = y + 1, 1
    lump, dca = [], []; units = paid = bi = 0; p0 = RD[start]
    for t, v in R:
        if t < start or t > D('2023-12-15'): continue
        while bi < len(buys) and buys[bi][0] <= t: units += 1 / buys[bi][1]; paid += 1; bi += 1
        lump.append((t, (v / p0 - 1) * 100)); dca.append((t, (units * v / paid - 1) * 100))
    lo1 = min(lump, key=lambda x: x[1]); lo2 = min(dca, key=lambda x: x[1])
    ev2 = next(t for t, x in dca if t > lo2[0] and x >= 0)
    assert (str(lo1[0]), f'{lo1[1]:.1f}', str(lo2[0]), f'{lo2[1]:.1f}', str(ev2)) == ('2022-12-28', '-35.6', '2022-06-16', '-22.6', '2023-03-24')
    return lump, dca, lo1, lo2, ev2

@board
def dca_lines(im):         # 평가 손실 선 둘 — 한 번에 −35.6% · 매달 −22.6% · 매달 선이 먼저 0을 넘음
    d = ImageDraw.Draw(im); TF(d, (W // 2, 96), '2021년 11월 고점부터 · 평가 손익', 88, INK, F_X)
    lump, dca, lo1, lo2, ev2 = books(); X, Y = chart(lump, (220, 230, 1700, 860), -42, 40)
    dashed(d, (X(lump[0][0]), Y(0)), (X(lump[-1][0]), Y(0)), GREY, 4); T(d, (200, Y(0)), '본전', 40, GREY, F_B, 'rm')
    pen(d, lump, X, Y, INK, 6); pen(d, dca, X, Y, OR, 8)
    T(d, (X(lo1[0]), Y(lo1[1]) + 50), '한 번에 가장 깊을 때 −35.6%', 50, INK, F_X)
    x2, y2 = X(lo2[0]), Y(lo2[1]); d.ellipse((x2 - 12, y2 - 12, x2 + 12, y2 + 12), fill=OR)
    T(d, (X(D('2022-01-20')), Y(30)), '매달 가장 깊을 때 −22.6%', 50, OR, F_X, 'lm'); dashed(d, (x2, Y(26)), (x2, y2 - 20), OR, 4)
    x = X(ev2); hand_ellipse(d, (x - 50, Y(0) - 45, x + 50, Y(0) + 45), seed=81)
    T(d, (X(D('2022-07-10')), Y(17)), '매달 본전 2023-03-24', 50, OR, F_X, 'lm'); hand_arrow(d, (X(D('2023-02-01')), Y(12)), (x - 30, Y(0) - 45), OR, 5)
    xe, ye = X(lump[-1][0]), Y(lump[-1][1])
    T(d, (xe - 10, Y(-24)), '한 번에 본전', 46, INK, F_X, 'rm'); T(d, (xe - 10, Y(-30)), '2023-12-15', 42, INK, F_B, 'rm')
    hand_arrow(d, (xe - 40, Y(-20)), (xe - 5, ye + 20), INK, 5)
    xticks(d, X, [((2022, 1, 1), '2022'), ((2023, 1, 1), '2023')], 910, 38)
    source(d, SRC_N + ' · 달러(지수 그대로) · 매달 19일(쉬는 날이면 다음 거래일) 같은 돈 · 평가 손익 = 평가액 ÷ 넣은 돈 − 1')

# ── 6. 내 경우 ──────────────────────────────────────────────────────
@board
def my_formula(im):        # 앞 식과 같은 꼴, 칸에 '내 날짜'
    d = ImageDraw.Draw(im); TF(d, (W // 2, 120), '내가 처음 산 날은 고점에서 몇 % 아래?', 90, INK, F_X)
    cols = (('내가 산 날 종가', '내 날짜', OR), ('÷', None, GREY), ('그날까지 가장\n높았던 종가', '그 전 최고', INK), ('− 1', None, GREY))
    for x, (lab, v, c) in zip((420, 760, 1120, 1520), cols):
        if v is None: T(d, (x, 500), lab, 120, c, F_X); continue
        T(d, (x, 500), v, 90, c, F_X)
        for j, ln in enumerate(lab.split('\n')): T(d, (x, 640 + j * 58), ln, 48, GREY, F_B)
    hand_under(d, 270, 570, 570, seed=91)
    T(d, (W // 2, 880), '증권 앱 차트에서 그날 값 vs 그 전까지 가장 높았던 값', 58, INK, F_B)
    source(d, '고점 대비 % = 그날 종가 ÷ 그날까지 가장 높았던 종가 − 1')

@board
def need_up(im):           # −20% → +25% · 작은 줄 −30%→+42.9% · −50%→+100% · 지금 +19.9%
    d = ImageDraw.Draw(im); TF(d, (W // 2, 110), '빠진 만큼보다 더 올라야 제자리', 90, INK, F_X)
    T(d, (520, 380), '−20%', 150, INK, F_X); hand_arrow(d, (780, 380), (980, 380), INK, 8); T(d, (1260, 380), f"+{float(NEED['-20']):g}%", 170, OR, F_X)
    hand_ellipse(d, (1060, 270, 1460, 490), seed=101)
    for i, k in enumerate(('-30', '-50')):
        T(d, (W // 2, 600 + i * 90), f"{pct(k)}  →  +{NEED[k]}%", 66, INK, F_X)
    d.line([(400, 760), (1520, 760)], fill=LINE, width=2)
    T(d, (W // 2, 850), f"{md(N['last'][0])} 종가로는 고점까지 +{N['need']}% 필요", 66, INK, F_X)
    source(d, f"되찾는 데 필요한 상승 = 1 ÷ (1 − 하락률) − 1 · {N['last'][0]} {N['last'][1]} → 고점 {N['peak'][1]}")

@board
def two_paths(im):         # 갈래 둘
    d = ImageDraw.Draw(im)
    for i, (k, lines) in enumerate((('고점 가까이 한 번에 넣었다면', ('지수가 고점을 되찾는 날', '≈ 내 본전 날', '원화라면 환율도 같이')),
                                    ('매달 넣고 있다면', ('내 본전 날이', '지수가 되찾는 날과', '다를 수 있음')))):
        cx = 500 + i * 920
        TF(d, (cx, 200), k, 62, INK, F_X, maxw=820); hand_under(d, cx - 360, cx + 360, 250, color=INK if i == 0 else OR, seed=111 + i)
        for j, ln in enumerate(lines): T(d, (cx, 380 + j * 110), ln, 64, OR if (i == 0 and j == 1) else INK, F_X)
    d.line([(W // 2, 180), (W // 2, 720)], fill=LINE, width=3)
    T(d, (W // 2, 840), '가장 정확한 건 내 계좌: 산 가격 vs 지금 평가 금액', 62, INK, F_X)
    source(d, '계산·비교 자료이며 매수·매도·추가 매수 권유가 아닙니다')

# ── 7. 놓치기 쉬운 것 ───────────────────────────────────────────────
@board
def twin_valley(im):       # 2000-01 붙은 골짜기 둘 → 3/27 고점
    d = ImageDraw.Draw(im); TF(d, (W // 2, 96), '되찾자마자 다시 빠졌다 · 2000년 초', 86, INK, F_X)
    pts = rng('1999-12-20', '2000-04-07'); X, Y = chart(pts, (200, 260, 1720, 860), 3300, 4800)
    pen(d, pts, X, Y, INK, 7)
    m = line_mask([(pts, X, Y, 7)]); placed = []
    for s in ('2000-01-03', '2000-01-19', '2000-01-21', '2000-01-28', '2000-03-27'):
        t = D(s); x, y = X(t), Y(RD[t]); placed.append((int(x - 20), int(y - 20), int(x + 20), int(y + 20)))
    # 주황(답)은 새 고점 1/21·−10.5% 두 곳만 — 나머지 먹색. 자리는 점 둘레 후보 중 선·글자와 안 닿는 첫 자리
    for s, lab, c, cand in (('2000-01-21', '새 고점 1/21', OR, ((120, -130), (150, -140), (120, -160), (0, -80))),
                            ('2000-01-28', '−10.5%', OR, ((0, 80), (40, 90), (0, 110))),
                            ('2000-01-03', '고점 1/3', INK, ((0, -70), (-40, -80), (-60, -110))),
                            ('2000-01-19', '되찾음 1/19', INK, [(dx, dy) for dy in (-190, -230, -150) for dx in (-150, -120, -180, -60)]),
                            ('2000-03-27', '3/27 고점 → 15년', INK, ((0, -70), (-60, -80)))):
        t = D(s); x, y = X(t), Y(RD[t]); d.ellipse((x - 13, y - 13, x + 13, y + 13), fill=c)
        if s != '2000-01-19': place(d, m, placed, [(x + a, y + b) for a, b in cand], lab, 52 if c == OR else 46, c); continue
        # 1/19는 1/21과 붙어 있어 멀리 놓고 손 화살표로 잇는다 — 글자 칸·화살표 둘 다 선·다른 글자와 안 닿는 첫 자리
        for a, b in cand:
            xy = (x + a, y + b); bx = tbox(xy, lab, 46)
            if hits(m, bx, placed): continue
            a0 = (xy[0], bx[3] - 4 if b < 0 else bx[1] + 4); b0 = (x - 6, y + (-20 if b < 0 else 20))
            am = Image.new('L', (W, H), 0); ImageDraw.Draw(am).line([a0, b0], fill=255, width=8)
            if any(am.crop(q).getbbox() for q in placed[5:]): continue
            mm = m.copy(); mm.paste(0, (int(x - 30), int(y - 30), int(x + 30), int(y + 30)))   # 점 둘레는 닿아도 됨
            from PIL import ImageChops
            if ImageChops.multiply(am, mm).getbbox(): continue
            T(d, xy, lab, 46, c, F_X); placed.append(bx); hand_arrow(d, a0, b0, INK, 4); break
        else: raise AssertionError('되찾음 1/19 자리 없음')
    assert f"{(RD[D('2000-01-28')] / RD[D('2000-01-21')] - 1) * 100:.1f}" == '-10.5'
    source(d, SRC_N + ' · 2000-01-03 고점 → 01-19 되찾음 → 01-21 새 고점 → 바닥 −10.5% → 02-03 되찾음 → 03-27 고점')

@board
def price_vs_etf(im):      # 지수 vs 내 계좌 — 막대 높이를 지어내지 않고 두 칸 글로
    d = ImageDraw.Draw(im); TF(d, (W // 2, 110), '이 지수 ≠ 내 계좌', 110, INK, F_X)
    for i, (k, lines) in enumerate((('나스닥100 가격지수', ('배당이 빠져 있음', '→ 실제보다 늦게', '되찾은 것처럼 보일 수')),
                                    ('내 ETF 계좌', ('배당 들어옴 (+)', 'ETF 보수 (−)', '원화로 샀다면 환율')))):
        cx = 520 + i * 880
        T(d, (cx, 300), k, 66, INK, F_X); hand_under(d, cx - 300, cx + 300, 350, color=INK, seed=121 + i)
        for j, ln in enumerate(lines): T(d, (cx, 470 + j * 110), ln, 62, OR if (i == 0 and j == 1) else INK, F_X)
    d.line([(W // 2, 260), (W // 2, 760)], fill=LINE, width=3)
    T(d, (W // 2, 900), '배당까지 넣으면 날수가 얼마나 줄어드는지는 이번에 확인하지 못함', 48, GREY, F_B)
    source(d, SRC_N)

@board
def day1987(im):           # 1987년 9~11월 하루 등락 막대 — 10/19 −15.1%
    d = ImageDraw.Draw(im); TF(d, (W // 2, 96), '1987년 가을 · 하루하루 몇 % 움직였나', 84, INK, F_X)
    pts = [(t, (v / p - 1) * 100) for (t0, p), (t, v) in zip(R, R[1:]) if D('1987-09-21') <= t <= D('1987-11-13')]
    assert next(f'{x:.1f}' for t, x in pts if t == D('1987-10-19')) == '-15.1' and next(f'{x:.1f}' for t, x in pts if t == D('1987-10-26')) == '-11.7'
    n = len(pts); x0, x1, zero, k = 200, 1720, 470, 22
    slot = (x1 - x0) / n; bw = slot * 0.62
    for i, (t, x) in enumerate(pts):
        c = OR if t == D('1987-10-19') else (INK if x < 0 else GREY)
        bx = x0 + i * slot + (slot - bw) / 2; y = zero - x * k
        if abs(x) > 0.15: hatch_bar(im, (bx, min(zero, y), bx + bw, max(zero, y)), c, seed=130 + i, step=9, width=4)
    d = ImageDraw.Draw(im); d.line([(x0 - 10, zero), (x1 + 10, zero)], fill=GREY, width=4)
    i = next(i for i, (t, _) in enumerate(pts) if t == D('1987-10-19')); bx = x0 + i * slot + slot / 2
    T(d, (bx + 60, zero + 15.1 * k - 40), '10/19 하루 −15.1%', 80, OR, F_X, 'lm')
    for m, lab in ((10, '10월'), (11, '11월')):
        j = next(j for j, (t, _) in enumerate(pts) if t.month == m); d.line([(x0 + j * slot, zero - 8), (x0 + j * slot, zero + 8)], fill=GREY, width=3); T(d, (x0 + j * slot, 890), lab, 40, GREY, F_B)
    T(d, (W // 2, 975), '종가로만 셈 · 장 중간에 더 빠진 값은 표에 없음', 50, INK, F_B)
    source(d, SRC_N + ' · 하루 등락 = 그날 종가 ÷ 전날 종가 − 1')

# ── 8. 정리 ─────────────────────────────────────────────────────────
def summary(im, rows, orange):
    d = ImageDraw.Draw(im); T(d, (W // 2, 130), '나스닥100 하락 한 장 정리', 104, INK, F_X)
    for i, (k, v) in enumerate(rows):
        y = 370 + i * 210
        TF(d, (1040, y), k, 64, GREY, F_B, 'rm', maxw=900); T(d, (1120, y), v, 110, OR if i == orange else INK, F_X, 'lm')
        if i < len(rows) - 1: d.line([(160, y + 105), (1760, y + 105)], fill=LINE, width=2)
    source(d, 'FRED NASDAQ100·DEXKOUS · 한국은행 ECOS 731Y001 · 가격지수(배당 빠짐) · 계산·비교 자료이며 매수·매도 권유가 아닙니다')

@board
def summary_1(im):
    summary(im, (('1986년부터 −10% 넘은 하락', f'{len(EPI)}번'), (f'끝난 {len(DONE)}번 중 1년 안에 되찾음', f'{IN1Y}번'),
                 ('되찾기까지 가운데 값', f'{ALLMED:g}일')), 1)

@board
def summary_2(im):
    summary(im, (('30% 넘게 빠지면 가운데 값', f'{BUCK[2][1]:g}일'), (f"지금 고점 대비 ({md(N['last'][0])})", pct(N['last'][2])),
                 (f"원화로는 ({md(N['krw_pk'])} 원화 고점 대비)", pct(N['krw_last']))), 0)

def main(names):
    os.makedirs(OUT, exist_ok=True)
    if names == ['--now']: names = list(NOW_BOARDS)
    for n in names or list(B):
        im = canvas(); B[n](im); im.save(os.path.join(OUT, n + '.png')); print(n)

if __name__ == '__main__':
    main(sys.argv[1:])
