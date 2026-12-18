"""LEV-1 견본 정지 화면 4장(12/18, BD-1 sample_1218과 같은 틀) — 카드 3장 + 손품 화면 1장.
영상 렌더 없음. 숫자는 loop/slot1216의 Yahoo 일봉(yh_*_1208.json)과 calib.py 방식(연 비용 맞춤)으로 다시 내고,
research.md·*_out 파일 값과 다르면 멈춘다. 손품 화면에서 새로 낸 값(기간별 수익률·분배금)은 data/sonpum_numbers.txt에 남긴다.
실행: python build_cards.py (brotli 있는 3.10)  (글꼴: public/fonts/PretendardVariable.woff2 → 임시 ttf)
금지 지킴: 운용사·증권사 로고 없음, 앱 화면 복사 없음, 목표가·전망·권유 없음. 오름 빨강·내림 파랑(한국 관례), 주황은 핵심 숫자에만.
"""
import json, datetime as dt, os, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', '..'))
SLOT = os.path.join(ROOT, 'work', 'research', 'longform', 'loop', 'slot1216')
U = dt.timezone.utc

# ── 색·크기(firemap-design-identity: 색4·그림자 없음·카드 모서리 20·TDS 글자 크기) ──
BG, CARD, INK, ORANGE = '#f6f7f9', '#ffffff', '#18191d', '#ff5a00'
SUB, MUTE, LINE, TRACK, BAR = '#4e5968', '#8b95a1', '#e5e8eb', '#f2f4f6', '#d1d6db'
UP, DOWN = '#f04452', '#3182f6'
S = 2  # 2배로 그려서 줄여 매끈하게
W, H = 1920, 1080

ttf = os.path.join(tempfile.gettempdir(), 'pretendard_lev1.ttf')
if not os.path.exists(ttf):  # brotli 있는 파이썬 필요(이 PC: python 3.10)
    f = TTFont(os.path.join(ROOT, 'public', 'fonts', 'PretendardVariable.woff2')); f.flavor = None; f.save(ttf)
_fc = {}
def font(px, w=500):
    k = (px, w)
    if k not in _fc:
        F = ImageFont.truetype(ttf, px * S); F.set_variation_by_axes([w]); _fc[k] = F
    return _fc[k]

def canvas():
    im = Image.new('RGB', (W * S, H * S), BG); return im, ImageDraw.Draw(im)
def P(*xy): return [v * S for v in xy]
def text(d, x, y, s, px, w=500, fill=INK, anchor='la'):
    d.text((x * S, y * S), s, font=font(px, w), fill=fill, anchor=anchor)
def tw(s, px, w=500): return font(px, w).getlength(s) / S
def rrect(d, x0, y0, x1, y1, r, fill): d.rounded_rectangle(P(x0, y0, x1, y1), radius=r * S, fill=fill)
def save(im, name):
    im.resize((W, H), Image.LANCZOS).save(os.path.join(HERE, name)); print('저장', name)

# ── 자료 ──
def load(s, adj=True):
    r = json.load(open(os.path.join(SLOT, f'yh_{s}_1208.json'), encoding='utf-8'))['chart']['result'][0]
    a = r['indicators']['adjclose'][0]['adjclose'] if adj else r['indicators']['quote'][0]['close']
    return [(dt.datetime.fromtimestamp(t, U).date(), x) for t, x in zip(r['timestamp'], a) if x], r
N, _ = load('NDX', False)
TQ, rT = load('TQQQ'); QL, rL = load('QLD'); QQ, rQ = load('QQQ')
T, Q2, Q1 = dict(TQ), dict(QL), dict(QQ)
LAST = N[-1][0]
COST = {3: 0.0242, 2: 0.0122}  # calib_out_1208.txt 맞춘 연 비용
def simc(k, cost):
    v = [1.0]
    for i in range(1, len(N)): v.append(v[-1] * max(0.0, 1 + k * (N[i][1] / N[i - 1][1] - 1) - cost / 252))
    return list(zip([d for d, _ in N], v))
S1, S2_, S3 = simc(1, 0), simc(2, COST[2]), simc(3, COST[3])
def from_(series, st):
    xs = [(d, v) for d, v in series if d >= st]; b = xs[0][1]; return [(d, v / b) for d, v in xs]
def mult(series, a):
    xs = [(d, v) for d, v in series if d >= a]; return xs[-1][1] / xs[0][1]

def check(name, got, want, nd):
    if round(got, nd) != want: raise SystemExit(f'숫자 안 맞음 {name}: {got} ≠ {want}')
st0 = dt.date(2000, 3, 10)
c1 = {k: from_(s, st0) for k, s in (('n', S1), ('q', S2_), ('t', S3))}
check('2000 나스닥100', c1['n'][-1][1], 5.83, 2); check('2000 QLD', c1['q'][-1][1], 3.5, 2); check('2000 TQQQ', c1['t'][-1][1], 0.29, 2)
t0 = dt.date(2010, 2, 11)
check('TQQQ 상장 이후', mult(TQ, t0), 238.1, 1); check('QLD', mult(QL, t0), 87.4, 1); check('QQQ', mult(QQ, t0), 17.2, 1)
HOLD = [('1년', 30.2), ('3년', 28.7), ('5년', 33.4), ('10년', 37.4), ('15년', 58.5), ('20년', 73.6)]  # hold_win_out_1208.txt
hw = open(os.path.join(SLOT, 'hold_win_out_1208.txt'), encoding='utf-8').read()
for _, v in HOLD:
    if str(v) not in hw: raise SystemExit(f'hold_win_out에 {v} 없음')

def header(d, s): text(d, 96, 62, s, 30, 700, SUB)
def source(d, s): text(d, 96, 1000, s, 24, 500, MUTE)
def big_left(d, num, label, pre=None, unit=None):
    x = 200
    if pre:
        text(d, x, 560, pre, 64, 700, ORANGE, 'ls'); x += tw(pre, 64, 700) + 18
    text(d, x, 560, num, 200, 800, ORANGE, 'ls')
    if unit:
        text(d, x + tw(num, 200, 800) + 8, 560, unit, 110, 800, ORANGE, 'ls')
    for i, ln in enumerate(label): text(d, 200, 650 + i * 58, ln, 40, 500, INK)

# ── 카드 1: 원금의 29% ──
def card1():
    im, d = canvas(); header(d, '3장 · 고점에 샀다면'); rrect(d, 96, 136, 1824, 944, 20, CARD)
    big_left(d, '29%', ['2000년 3월 10일 고점에 TQQQ가 있었다면,', '2026년 11월 27일에 남은 돈'], pre='원금의')
    x0, x1, y0, y1 = 1060, 1600, 220, 840
    vmax = 6.5
    def X(day): return x0 + (day - st0).days / (LAST - st0).days * (x1 - x0)
    def Y(v): return y1 - min(v, vmax) / vmax * (y1 - y0)
    d.rectangle(P(X(st0), y0, X(t0), y1), fill='#fafbfc')
    text(d, X(st0) + 10, y0 + 6, '2010년 2월 전은 계산값', 20, 500, MUTE)
    for v in (1,):
        yy = Y(v)
        for xx in range(int(x0), int(x1), 14): d.line(P(xx, yy, xx + 7, yy), fill=MUTE, width=2 * S)
        text(d, x0 - 12, yy, '원금', 20, 600, MUTE, 'rm')
    d.line(P(x0, y1, x1, y1), fill=INK, width=2 * S)
    for yr in (2000, 2010, 2020):
        xx = X(dt.date(yr, 1, 1)) if yr > 2000 else X(st0)
        text(d, xx, y1 + 14, f'{yr}', 20, 500, MUTE, 'ma')
    for k, col, wd in (('q', BAR, 4), ('n', SUB, 4), ('t', ORANGE, 6)):
        pts = [(X(day), Y(v)) for day, v in c1[k][::3]] + [(X(c1[k][-1][0]), Y(c1[k][-1][1]))]
        d.line([(a * S, b * S) for a, b in pts], fill=col, width=wd * S, joint='curve')
    ends = [('나스닥100 지수', '5.83배', c1['n'][-1][1], SUB), ('QLD', '3.5배', c1['q'][-1][1], MUTE), ('TQQQ', '0.29배', c1['t'][-1][1], ORANGE)]
    for nm, s, v, col in ends:
        yy = Y(v) if nm != 'TQQQ' else Y(v) + 6
        text(d, x1 + 18, yy - 14, s, 28, 800, col, 'lm'); text(d, x1 + 18, yy + 18, nm, 20, 600, MUTE, 'lm')
    source(d, '나스닥100 지수 일봉 Yahoo ^NDX · 2010년 2월 전 QLD·TQQQ는 지수 하루 등락 2배·3배에서 연 비용 1.22%·2.42%를 뺀 계산값 · 2000.03.10 → 2026.11.27')
    save(im, 's1_card_29.png')

# ── 카드 2: 73.6% ──
def card2():
    im, d = canvas(); header(d, '4장 · 거래일마다 샀다면'); rrect(d, 96, 136, 1824, 944, 20, CARD)
    big_left(d, '73.6%', ['20년 들고 있었을 때, TQQQ가', '나스닥100 지수보다 적게 남은 날'])
    x0, x1, top, gap, bh = 1180, 1640, 250, 100, 40
    text(d, x0 - 130, top - 60, '들고 있던 기간', 20, 600, MUTE)
    for i, (nm, v) in enumerate(HOLD):
        y = top + i * gap; last = i == len(HOLD) - 1
        text(d, x0 - 130, y + bh / 2, nm, 28, 700 if last else 600, INK if last else SUB, 'lm')
        rrect(d, x0, y, x1, y + bh, bh / 2, TRACK)
        rrect(d, x0, y, x0 + (x1 - x0) * v / 100, y + bh, bh / 2, ORANGE if last else BAR)
        text(d, x1 + 20, y + bh / 2, f'{v}%', 28, 800, ORANGE if last else SUB, 'lm')
    text(d, x0, top + 6 * gap + 4, '막대 끝 = 100%', 20, 500, MUTE)
    source(d, '1985.10.01~2026.11.27 매 거래일에 샀다고 보고 비교 · 2010년 2월 전 TQQQ는 계산값 · 지나간 날짜의 비율이며 앞으로의 확률이 아님 · FRED로 다시 계산 20년 73.8%')
    save(im, 's2_card_736.png')

# ── 카드 3: 238.1배 ──
def card3():
    im, d = canvas(); header(d, '0장 · 여는 말'); rrect(d, 96, 136, 1824, 944, 20, CARD)
    big_left(d, '238.1', ['TQQQ 상장일(2010년 2월 11일)에 산 돈,', '2026년 11월 27일 종가'], unit='배')
    base, top = 760, 280
    bars = [('QQQ', '17.2배', 17.2), ('QLD', '87.4배', 87.4), ('TQQQ', '238.1배', 238.1)]
    bw, gx, x = 150, 70, 1180
    for nm, s, v in bars:
        hh = (base - top) * v / 238.1; last = nm == 'TQQQ'
        rrect(d, x, base - max(hh, 8), x + bw, base, 16, ORANGE if last else BAR)
        d.rectangle(P(x, base - 16, x + bw, base), fill=ORANGE if last else BAR) if hh > 16 else None
        text(d, x + bw / 2, base - max(hh, 8) - 16, s, 34, 800, ORANGE if last else SUB, 'ms')
        text(d, x + bw / 2, base + 24, nm, 28, 700, INK, 'ma')
        x += bw + gx
    d.line(P(1150, base, 1760, base), fill=INK, width=2 * S)
    source(d, 'Yahoo Finance 수정 종가(분배금 다시 넣음·액면분할 반영) · 2010.02.11 → 2026.11.27 · 나스닥100 지수(배당 뺌) 15.1배')
    save(im, 's3_card_2381.png')

# ── 손품 화면: TQQQ 종목 정보(우리 자료로 다시 그림) ──
def near(series, day):
    xs = [p for p in series if p[0] <= day]; return xs[-1]
def ret(series, yrs):
    end = series[-1]; a = near(series, end[0].replace(year=end[0].year - yrs)); return end[1] / a[1] - 1
def sonpum():
    im, d = canvas()
    rrect(d, 32, 32, 1180, 1000, 20, CARD)
    text(d, 72, 72, 'TQQQ', 56, 800, INK)
    bx = 72 + tw('TQQQ', 56, 800) + 24
    for b in ('해외 ETF', '레버리지 3배'):
        wv = tw(b, 20, 700) + 28; rrect(d, bx, 90, bx + wv, 126, 8, '#fff1e8'); text(d, bx + 14, 108, b, 20, 700, ORANGE, 'lm'); bx += wv + 10
    text(d, 74, 150, '나스닥100 지수의 하루 등락을 3배로 따라가는 ETF · 2010.02.11 상장', 22, 500, MUTE)
    close = rT['indicators']['quote'][0]['close']; lastc = [c for c in close if c][-1]
    text(d, 72, 236, f'{lastc:.2f}', 56, 800, INK, 'ls'); text(d, 72 + tw(f'{lastc:.2f}', 56, 800) + 10, 236, '달러 · 2026.11.27 종가', 22, 600, MUTE, 'ls')
    cx = 72
    for i, t in enumerate(('1년', '3년', '5년', '10년', '상장 이후')):
        wv = tw(t, 20, 700) + 32; sel = i == 4
        rrect(d, cx, 262, cx + wv, 300, 19, INK if sel else TRACK); text(d, cx + wv / 2, 281, t, 20, 700, '#ffffff' if sel else SUB, 'mm'); cx += wv + 8
    # 가격 흐름(수정 종가, 상장일 = 1)
    x0, x1, y0, y1 = 110, 1010, 340, 690
    tq = [(day, v / TQ[0][1]) for day, v in TQ]; vmax = max(v for _, v in tq) * 1.05
    first = tq[0][0]
    def X(day): return x0 + (day - first).days / (LAST - first).days * (x1 - x0)
    def Y(v): return y1 - v / vmax * (y1 - y0)
    pk, lo = dt.date(2021, 11, 19), dt.date(2022, 12, 28)
    d.rectangle(P(X(pk), y0, X(lo), y1), fill='#eef4ff')
    for g in (0, 100, 200, 300):
        if g < vmax:
            d.line(P(x0, Y(g), x1, Y(g)), fill=LINE, width=1 * S); text(d, x0 - 10, Y(g), f'{g}배' if g else '0', 18, 500, MUTE, 'rm')
    d.line([(X(a) * S, Y(b) * S) for a, b in tq[::2]], fill=INK, width=3 * S, joint='curve')
    end = tq[-1]; d.ellipse(P(X(end[0]) - 7, Y(end[1]) - 7, X(end[0]) + 7, Y(end[1]) + 7), fill=ORANGE)
    text(d, X(end[0]) + 16, Y(end[1]), '238.1배', 26, 800, ORANGE, 'lm')
    text(d, (X(pk) + X(lo)) / 2, y0 + 14, '−81.7%', 24, 800, DOWN, 'ma'); text(d, (X(pk) + X(lo)) / 2, y0 + 46, '2021.11 → 2022.12', 18, 500, DOWN, 'ma')
    for yr in (2010, 2014, 2018, 2022, 2026):
        xx = X(dt.date(yr, 1, 1)) if yr > 2010 else X(first); text(d, xx, y1 + 10, str(yr), 18, 500, MUTE, 'ma')
    text(d, 1140, 330, '수정 종가 · 상장일 = 1배', 18, 500, MUTE, 'rs')
    # 고점 대비(물속 그림)
    text(d, 72, 752, '고점 대비', 24, 700, INK); text(d, 72 + tw('고점 대비', 24, 700) + 12, 752, '그날까지 가장 높았던 가격에서 얼마나 내려와 있었나', 18, 500, MUTE)
    u0, u1 = 800, 960
    def UY(p): return u0 + (-p) * (u1 - u0)
    peak, poly = 0, []
    for day, v in TQ:
        peak = max(peak, v); poly.append((X(day), UY(v / peak - 1)))
    d.polygon([(x0 * S, u0 * S)] + [(a * S, b * S) for a, b in poly[::2]] + [(x1 * S, u0 * S)], fill='#cfe0fd')
    d.line(P(x0, u0, x1, u0), fill=INK, width=2 * S)
    mdd_day = min(((day, v) for day, v in poly), key=lambda p: -p[1])
    text(d, X(lo) + 10, UY(-0.817) - 4, '−81.7%', 22, 800, DOWN, 'lm')
    for p in (0.5, 1.0): text(d, x0 - 10, UY(-p), f'−{int(p*100)}%', 16, 500, MUTE, 'rm')
    # 오른쪽 정보판
    rx0, rx1 = 1212, 1888
    rrect(d, rx0, 32, rx1, 1000, 20, CARD)
    L = rx0 + 36
    text(d, L, 76, '기간별 수익률', 26, 800, INK); text(d, rx1 - 36, 80, '2026.11.27 기준 · 수정 종가', 18, 500, MUTE, 'ra')
    cols = [('QQQ', QQ), ('QLD', QL), ('TQQQ', TQ)]; cx = [L + 210, L + 380, L + 560]
    for (nm, _), x in zip(cols, cx): text(d, x, 130, nm, 20, 700, ORANGE if nm == 'TQQQ' else SUB, 'ra')
    rows, out = [], []
    for yrs in (1, 3, 5, 10):
        rows.append((f'{yrs}년', [ret(s, yrs) for _, s in cols]))
    y = 170
    for nm, vals in rows:
        d.line(P(L, y - 18, rx1 - 36, y - 18), fill=LINE, width=1 * S)
        text(d, L, y + 4, nm, 22, 600, SUB, 'lm')
        for v, x, (cn, _) in zip(vals, cx, cols):
            s = f'{v*100:+,.1f}%'; text(d, x, y + 4, s, 22, 700, UP if v > 0 else DOWN, 'rm'); out.append(f'{nm} {cn} {s}')
        y += 46
    d.line(P(L, y - 18, rx1 - 36, y - 18), fill=LINE, width=1 * S)
    text(d, L, y + 4, '상장일부터', 22, 600, SUB, 'lm')
    for (cn, s_), x in zip(cols, cx):
        m = mult(s_, t0); text(d, x, y + 4, f'{m:.1f}배', 22, 800, ORANGE if cn == 'TQQQ' else UP, 'rm'); out.append(f'상장일부터(2010-02-11) {cn} {m:.1f}배')
    y += 50
    # 가장 크게 빠졌을 때
    d.line(P(L, y, rx1 - 36, y), fill=LINE, width=2 * S); y += 34
    text(d, L, y, '가장 크게 빠졌을 때', 26, 800, INK, 'lm'); y += 46
    for k, v, c in (('고점 → 바닥', '2021.11.19 → 2022.12.28', INK), ('빠진 폭', '−81.7%', DOWN), ('그 고점에 산 돈 원금 회복', '2024.12.04', INK)):
        text(d, L, y, k, 20, 500, MUTE, 'lm'); text(d, rx1 - 36, y, v, 24, 800, c, 'rm'); y += 42
    # 비용
    d.line(P(L, y, rx1 - 36, y), fill=LINE, width=2 * S); y += 34
    text(d, L, y, '비용', 26, 800, INK, 'lm'); y += 44
    text(d, L, y, '1년에 빠진 비용(계산값)', 20, 500, MUTE, 'lm'); text(d, rx1 - 36, y, '2.42%', 24, 800, INK, 'rm'); y += 32
    text(d, L, y, '지수 하루 등락 3배 304.4배 vs 실제 238.1배의 차이 · 2010.02~2026.11', 16, 500, MUTE, 'lm'); y += 46
    # 분배금
    d.line(P(L, y, rx1 - 36, y), fill=LINE, width=2 * S); y += 34
    text(d, L, y, '분배금', 26, 800, INK, 'lm'); text(d, rx1 - 36, y, '최근 4번 · 1주당 달러', 18, 500, MUTE, 'rm'); y += 44
    dv = sorted(rT['events']['dividends'].values(), key=lambda x: x['date'])[-4:][::-1]
    for x in dv:
        day = dt.datetime.fromtimestamp(x['date'], U).date()
        text(d, L, y, day.strftime('%Y.%m.%d'), 20, 500, SUB, 'lm'); text(d, rx1 - 36, y, f'{x["amount"]:.3f}', 22, 700, INK, 'rm'); y += 36
        out.append(f'분배금 {day} {x["amount"]:.3f}달러/주')
    # 아래 띠
    d.rectangle(P(0, 1016, W, H), fill='#3a3d42')
    text(d, 40, 1048, '가격: Yahoo Finance 수정 종가(분배금 다시 넣음·액면분할 반영) · 2026.11.27까지', 22, 500, '#ffffff', 'lm')
    text(d, W - 40, 1048, '파이어맵 · 계산·비교 자료이며 매수·매도 권유가 아닙니다', 22, 500, '#ffffff', 'rm')
    save(im, 's4_sonpum.png')
    os.makedirs(os.path.join(HERE, 'data'), exist_ok=True)
    open(os.path.join(HERE, 'data', 'sonpum_numbers.txt'), 'w', encoding='utf-8').write(
        '# s4_sonpum.png에서 새로 낸 값(build_cards.py, Yahoo yh_*_1208.json 수정 종가, 끝 2026-11-27, n년 = 끝날에서 n년 전 그날 또는 그 앞 거래일)\n' + '\n'.join(out) + '\n')

card1(); card2(); card3(); sonpum()
