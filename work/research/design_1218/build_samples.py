"""12/18 디자인 견본 2장 — '보도 그래픽' 문법(BBC bbplot · Economist 차트 규칙 · Datawrapper 글 규칙 · Reuters 규칙)으로 다시 그린 판.
값은 기존 파일 그대로: BD-1 = sample_1218/build_props.py card3, LEV-1 = sample_1218/build_cards.py card1(같은 계산, 같은 검사).
실행: py -3.12 work/renderlock.py --label design1218 -- py -3.10 work/research/design_1218/build_samples.py
결과: a_bd1_after.png, b_lev1_after.png, 그리고 지금 판과 붙인 cmp_a_bd1.png, cmp_b_lev1.png
"""
import json, datetime as dt, os, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
from fontTools.ttLib import TTFont

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SLOT = os.path.join(ROOT, 'work', 'research', 'longform', 'loop', 'slot1216')
EP = os.path.join(ROOT, 'work', 'research', 'longform', 'ep')
U = dt.timezone.utc

# ── 토큰(tokens.md 초안과 같은 값) ──
PAPER = '#ffffff'   # 화면 전체 바탕 하나. 카드 없음(크림색 #F4F1EA 계열은 'AI 기본값'으로 꼽혀 뺌)
INK = '#1a1a1a'     # 제목·기준선·강조 아닌 숫자
TX2 = '#5c5c5c'     # 부제·축 글자
TX3 = '#8c8c8c'     # 출처·주석
GRID = '#e1e1e1'    # 가로(또는 세로) 격자 한 방향만
SHADE = '#f0f0f0'   # 구간 음영
ACC = '#ff5a00'     # 파이어맵 주황: 화면당 한 계열·한 숫자만
G1, G2 = '#4d4d4d', '#b4b4b4'  # 비교 계열: 진회색 → 연회색
S, W, H = 2, 1920, 1080
L, R = 120, 1800    # 좌우 여백 120

ttf = os.path.join(tempfile.gettempdir(), 'pretendard_lev1.ttf')
if not os.path.exists(ttf):
    f = TTFont(os.path.join(ROOT, 'public', 'fonts', 'PretendardVariable.woff2')); f.flavor = None; f.save(ttf)
_fc = {}
def font(px, w=500):
    k = (px, w)
    if k not in _fc:
        F = ImageFont.truetype(ttf, px * S); F.set_variation_by_axes([w]); _fc[k] = F
    return _fc[k]
def P(*xy): return [v * S for v in xy]
def text(d, x, y, s, px, w=500, fill=INK, anchor='la'):
    d.text((x * S, y * S), s, font=font(px, w), fill=fill, anchor=anchor)
def tw(s, px, w=500): return font(px, w).getlength(s) / S
def line(d, x0, y0, x1, y1, col, wd): d.line(P(x0, y0, x1, y1), fill=col, width=max(1, int(wd * S)))

def frame(tag, title, sub, source):
    """뼈대: 왼쪽 위 주황 띠 → 제목(결론 한 문장) → 부제(무엇을, 단위, 기간) … 아래 왼쪽 출처, 오른쪽 이름. 제목 위 꼬리표 글자·밑 가는 선 없음."""
    im = Image.new('RGB', (W * S, H * S), PAPER); d = ImageDraw.Draw(im)
    d.rectangle(P(L, 92, L + 72, 102), fill=ACC)
    text(d, L, 196, title, 60, 700, INK, 'ls')
    text(d, L, 252, sub, 30, 400, TX2, 'ls')
    text(d, L, 1030, '출처: ' + source, 22, 400, TX3, 'ls')
    text(d, R, 1030, '파이어맵', 22, 700, TX2, 'rs')
    return im, d

def save(im, name):
    p = os.path.join(HERE, name); im.resize((W, H), Image.LANCZOS).save(p); print('저장', p); return p

# ── (a) BD-1 3장: 24.7% vs 8.4% (build_props.py card3 값) ──
src = open(os.path.join(EP, 'BD-1', 'sample_1218', 'build_props.py'), encoding='utf-8').read()
for need in ("'big': '24.7%'", "'v': 24.7", "'v': 8.4", "'n': '12곳'", "'n': '120곳'"):
    if need not in src: raise SystemExit(f'BD-1 값 안 맞음: {need}')
def card_a():
    im, d = frame('3장 · 선도지구 단지가 더 올랐나', '발표 뒤 첫해, 선도지구 단지는 24.7% 올랐다',
                  '단지별 ㎡당 실거래 가운데 값이 오른 폭(%), 2023.12~2024.11 → 2024.12~2025.11',
                  '국토교통부 아파트 매매 실거래, 단지별 ㎡당 가운데 값')
    x0, x1, vmax = 640, 1640, 25
    def X(v): return x0 + v / vmax * (x1 - x0)
    top, bot = 360, 800
    for g in range(0, 26, 5):  # 세로 격자만, 눈금 글자는 위에
        line(d, X(g), top, X(g), bot, INK if g == 0 else GRID, 2 if g == 0 else 1.5)
        text(d, X(g), top - 16, f'{g}%' if g == 25 else str(g), 24, 500, TX2, 'ms')
    rows = [('선도지구 단지', '12곳', 24.7, ACC, ACC), ('선정되지 않은 단지', '120곳', 8.4, G2, G1)]
    for i, (nm, n, v, col, tcol) in enumerate(rows):
        yc = 480 + i * 190; bh = 96
        d.rectangle(P(X(0), yc - bh / 2, X(v), yc + bh / 2), fill=col)  # 모서리 각진 막대, 0에서 시작
        text(d, L, yc - 8, nm, 34, 700, INK, 'ls'); text(d, L, yc + 34, n, 26, 500, TX2, 'ls')
        text(d, X(v) + 18, yc, f'{v}%', 48, 800, tcol, 'lm')
    # 주석: 기준이 되는 사건
    line(d, x0, 850, x0, 880, TX3, 1.5); line(d, x0, 880, x0 + 24, 880, TX3, 1.5)
    text(d, x0 + 34, 880, '선도지구 선정 발표 2024.11 (국토교통부 2024-11-27)', 24, 500, TX3, 'lm')
    return save(im, 'a_bd1_after.png')

# ── (b) LEV-1 3장: 원금의 29% (build_cards.py card1과 같은 계산·검사) ──
def load(s, adj=True):
    r = json.load(open(os.path.join(SLOT, f'yh_{s}_1208.json'), encoding='utf-8'))['chart']['result'][0]
    a = r['indicators']['adjclose'][0]['adjclose'] if adj else r['indicators']['quote'][0]['close']
    return [(dt.datetime.fromtimestamp(t, U).date(), x) for t, x in zip(r['timestamp'], a) if x]
N = load('NDX', False); LAST = N[-1][0]
COST = {3: 0.0242, 2: 0.0122}
def simc(k, cost):
    v = [1.0]
    for i in range(1, len(N)): v.append(v[-1] * max(0.0, 1 + k * (N[i][1] / N[i - 1][1] - 1) - cost / 252))
    return list(zip([d for d, _ in N], v))
def from_(series, st):
    xs = [(d, v) for d, v in series if d >= st]; b = xs[0][1]; return [(d, v / b) for d, v in xs]
st0, t0 = dt.date(2000, 3, 10), dt.date(2010, 2, 11)
c1 = {k: from_(s, st0) for k, s in (('n', simc(1, 0)), ('q', simc(2, COST[2])), ('t', simc(3, COST[3])))}
for k, want in (('n', 5.83), ('q', 3.5), ('t', 0.29)):
    if round(c1[k][-1][1], 2) != want: raise SystemExit(f'LEV-1 숫자 안 맞음 {k}: {c1[k][-1][1]} ≠ {want}')

def card_b():
    im, d = frame('3장 · 고점에 샀다면', '2000년 고점에 산 TQQQ, 원금의 29%가 남았다',
                  '2000.03.10에 넣은 1이 2026.11.27까지 몇 배가 됐나, 일별',
                  '나스닥100 지수 일봉 Yahoo ^NDX. 2010년 2월 전 QLD·TQQQ는 지수 하루 등락 2배·3배에서 연 비용 1.22%·2.42%를 뺀 계산값')
    x0, x1, y0, y1, vmax = 200, 1520, 330, 900, 7
    def X(day): return x0 + (day - st0).days / (LAST - st0).days * (x1 - x0)
    def Y(v): return y1 - min(v, vmax) / vmax * (y1 - y0)
    d.rectangle(P(X(st0), y0 - 10, X(t0), y1), fill=SHADE)
    text(d, X(st0) + 14, y0 + 8, '2010년 2월 전은 계산값', 22, 500, TX2)
    for g in range(0, vmax + 1):  # 가로 격자만, 축선·눈금 없음
        if g == 1: continue
        line(d, x0, Y(g), x1, Y(g), INK if g == 0 else GRID, 2 if g == 0 else 1.5)
        text(d, x0 - 16, Y(g), f'{g}배' if g == vmax else str(g), 24, 500, TX2, 'rm')
    yy = Y(1)  # 원금 선: 격자보다 진하게, 점선
    for xx in range(int(x0), int(x1), 16): line(d, xx, yy, min(xx + 9, x1), yy, TX2, 2)
    text(d, x0 - 16, yy, '원금 1', 24, 700, INK, 'rm')
    for yr in (2005, 2010, 2015, 2020, 2025):
        text(d, X(dt.date(yr, 1, 1)), y1 + 18, str(yr), 24, 500, TX2, 'ma')
    text(d, X(st0), y1 + 18, '2000.03', 24, 500, TX2, 'ma')
    for k, col, wd in (('q', G2, 3), ('n', G1, 3), ('t', ACC, 5)):
        pts = [(X(day), Y(v)) for day, v in c1[k][::3]] + [(X(c1[k][-1][0]), Y(c1[k][-1][1]))]
        d.line([(a * S, b * S) for a, b in pts], fill=col, width=wd * S, joint='curve')
    # 선 끝에 바로 이름(범례 없음)
    for nm, s, v, col, dy in (('나스닥100 지수', '5.83배', 5.83, G1, 0), ('QLD', '3.5배', 3.5, G1, 0), ('TQQQ', '0.29배', 0.29, ACC, -18)):
        y = Y(v) + dy
        text(d, x1 + 20, y, s, 34, 800, col, 'lm')
        text(d, x1 + 30 + tw(s, 34, 800), y + 2, nm, 24, 600, TX2, 'lm')
    # 주석: 시작점
    sx, sy = X(st0), Y(1)
    d.ellipse(P(sx - 7, sy - 7, sx + 7, sy + 7), fill=INK)
    line(d, sx, sy - 10, sx + 60, sy - 110, TX3, 1.5)
    text(d, sx + 68, sy - 118, '2000.03.10 나스닥100 고점', 24, 600, INK, 'lm')
    return save(im, 'b_lev1_after.png')

def compare(before, after, name, cap_b, cap_a):
    b = Image.open(before).convert('RGB').resize((960, 540), Image.LANCZOS)
    a = Image.open(after).convert('RGB').resize((960, 540), Image.LANCZOS)
    im = Image.new('RGB', (1920 + 24, 540 + 64), '#ffffff'); d = ImageDraw.Draw(im)
    F = ImageFont.truetype(ttf, 28); F.set_variation_by_axes([700])
    d.text((0, 16), cap_b, font=F, fill=INK); d.text((960 + 24, 16), cap_a, font=F, fill=INK)
    im.paste(b, (0, 64)); im.paste(a, (960 + 24, 64))
    p = os.path.join(HERE, name); im.save(p); print('저장', p)

pa, pb = card_a(), card_b()
compare(os.path.join(EP, 'BD-1', 'sample_1218', 's1_card3.png'), pa, 'cmp_a_bd1.png', '지금 (앱 토큰 카드)', '추천안 (보도 그래픽 문법)')
compare(os.path.join(EP, 'LEV-1', 'sample_1218', 's1_card_29.png'), pb, 'cmp_b_lev1.png', '지금 (앱 토큰 카드)', '추천안 (보도 그래픽 문법)')
