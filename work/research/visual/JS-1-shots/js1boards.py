"""JS-1 종이 판 — visual-designer 2026-12-19 (PD 12/18 22:22 [요청], longform/ep/JS-1/shot_plan.md '# 장면 계획' 판 줄).
LEV-1 판(lev1boards)·BD-1 판과 같은 꼴·같은 부품(k1boards): 구겨진 종이 바탕 · 펜 빗금 막대 · 상자·카드·알약·아이콘 없음 · 가운데 맞춤.
주황은 판마다 답 하나. 손 동그라미·밑줄·체크는 PD가 Remotion(HandCircle·HandUnderline·HandCheck)으로 얹으니 판에 그리지 않음.
숫자: loop/slot1220 실거래 원 자료(raw/*_rent.json)를 pairs.py·pairs_amt_1209.py와 같은 기준으로 다시 세어 assert,
      out 파일(months·pairs·pairs_amt·mix·pre_calc) 값과 대본 script.md [자막]에 있는지 assert. 새 숫자 0.
지도: 서울 25개 구 경계 OpenStreetMap(Nominatim, ODbL) raw/seoul_gu_nominatim.json — 우리가 다시 그림(남의 지도 캡처 아님).
'평균' 낱말 안 씀(youtube-loop 12/18 08:53).
사용: py -3.12 js1boards.py [이름 ...] → work/video/public/bg/js1/board/<이름>.png
"""
import os, sys, re, math, json, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'K-1-shots'))
from k1boards import (W, H, INK, GREY, OR, KRAFT, KRAFT_L, F_B, F_M, F_X, font, canvas, T, TF, hand_arrow, hatch_bar, obj)
from PIL import ImageDraw

sys.stdout.reconfigure(encoding='utf-8')
WORK = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'JS-1')
SL = os.path.join(WORK, 'research', 'longform', 'loop', 'slot1220')
OUT = os.path.join(WORK, 'video', 'public', 'bg', 'js1', 'board')
LINE = (206, 198, 186); DG = (66, 66, 72); PALE = (196, 188, 174); SRC_C = (110, 110, 116)
SC = open(os.path.join(EP, 'script.md'), encoding='utf-8').read()
RS = open(os.path.join(EP, 'research.md'), encoding='utf-8').read()
rd = lambda p: open(os.path.join(SL, p), encoding='utf-8').read()
MON, PAIRS, AMT, MIX, PRE = (rd(f) for f in ('months_out_1209.txt', 'pairs_out_1209.txt', 'pairs_amt_out_1209.txt', 'mix_out_1209.txt', 'pre_calc_out_1209.txt'))
SRC_RT = '국토교통부 아파트 전월세 실거래가(공공데이터포털) · 서울 25개 구 · 2025·2026년 7~10월'
LAW = lambda f: open(os.path.join(EP, 'raw', 'law1209', f), encoding='utf-8').read()


def S(s):
    """대본(말·화면·자막)에 있는 말인지 — 판 글이 대본과 어긋나지 않게."""
    assert s in SC, ('대본에 없는 말', s); return s


def source(d, s, size=26):
    while size > 16 and font(F_M, size).getlength(s) > 1820: size -= 1
    T(d, (W - 48, H - 44), s, size, SRC_C, F_M, 'rs')


def TM(d, y, parts, size, f=F_X, maxw=1780, cx=W / 2):
    while size > 20 and sum(font(f, size).getlength(s) for s, _ in parts) > maxw: size -= 2
    x = cx - sum(font(f, size).getlength(s) for s, _ in parts) / 2
    for s, c in parts:
        d.text((x, y), s, font=font(f, size), fill=c, anchor='lm'); x += font(f, size).getlength(s)
    return size


def ttl(d, s, y=120, size=104, color=INK):
    return TF(d, (W // 2, y), s, size, color, F_X)


# ── 원 자료 ──────────────────────────────────────────────────────────
M = {}
for ym, c, w, j, g in re.findall(r'^(\d{4}-\d{2}): 계약 ([\d,]+) · 월세 낀 ([\d.]+)% · 84㎡ 전세 가운데 ([\d,]+)만원\(n \d+\) · 갱신 ([\d.]+)%', MON, re.M):
    M[ym] = dict(cnt=int(c.replace(',', '')), wol=float(w), j84=int(j.replace(',', '')), gs=float(g))
assert len(M) == 8
CNT = [(m, M[f'2025-{m:02d}']['cnt'], M[f'2026-{m:02d}']['cnt']) for m in (7, 8, 9, 10)]
assert [c for _, a, b in CNT for c in (a, b)] == [22205, 19257, 20691, 16857, 22003, 15988, 20833, 17950]
DROP = [round((b / a - 1) * 100) for _, a, b in CNT]
assert DROP == [-13, -19, -27, -14], DROP                       # 대본 '적게는 13%, 많게는 27%' · 9월 가장
for m, a, b in CNT: assert f'{m}월 {a:,} → {b:,}' in SC
W25 = [M[f'2025-{m:02d}']['wol'] for m in (7, 8, 9, 10)]; W26 = [M[f'2026-{m:02d}']['wol'] for m in (7, 8, 9, 10)]
assert (min(W25), max(W25), min(W26), max(W26)) == (44.1, 45.6, 50.9, 55.4)
S('2025년 44.1~45.6% → 2026년 50.9~55.4%')
WA25 = sum(M[f'2025-{m:02d}']['cnt'] * M[f'2025-{m:02d}']['wol'] for m in (7, 8, 9, 10)) / sum(a for _, a, _ in CNT)
WA26 = sum(M[f'2026-{m:02d}']['cnt'] * M[f'2026-{m:02d}']['wol'] for m in (7, 8, 9, 10)) / sum(b for _, _, b in CNT)
G25 = [M[f'2025-{m:02d}']['gs'] for m in (7, 8, 9, 10)]; G26 = [M[f'2026-{m:02d}']['gs'] for m in (7, 8, 9, 10)]
S(f'2025년 {min(G25)}~{max(G25)}% → 2026년 {min(G26)}~{max(G26)}%')

PR = {}
for row in PAIRS.splitlines()[1:]:
    p = [x.strip() for x in row.split('|')]
    if len(p) < 7: continue
    g84 = float(re.search(r'\(([-+][\d.]+)%\)', p[1]).group(1)); wa, wb = map(float, re.findall(r'([\d.]+)', p[5])[:2])
    PR[p[0]] = dict(g84=g84, n=int(p[2]), pm=float(p[3].rstrip('%')), wa=wa, wb=wb)
assert len(PR) == 25 and all(v['pm'] > 0 for v in PR.values())    # 같은 단지 짝 가운데 25개 구 모두 +
assert re.search(r'서울 전체 짝 3649 · 변화 가운데 \+10\.0% · 오른 짝 85%', PAIRS)

# 짝 다시 세기(pairs.py·pairs_amt_1209.py와 같은 기준) — 점 그림용
SGG = json.load(open(os.path.join(WORK, 'research', 'seoul_sgg.json'), encoding='utf-8'))
def _n(s): return int(str(s).replace(',', '') or 0)
def _load(lawd, y):
    R = []
    for m in ('07', '08', '09', '10'): R += json.load(open(os.path.join(SL, 'raw', f'{lawd}_{y}{m}_rent.json'), encoding='utf-8'))
    return R
def _grp(R):
    d = {}
    for r in R:
        if _n(r['monthlyRent']) == 0: d.setdefault((r['aptSeq'], round(float(r['excluUseAr']))), []).append(_n(r['deposit']))
    return d
PAIR = []   # (구, 비율 변화, 원 변화)
for lawd, name in SGG.items():
    ga, gb = _grp(_load(lawd, '2025')), _grp(_load(lawd, '2026'))
    for k in ga:
        if k in gb and len(ga[k]) >= 2 and len(gb[k]) >= 2:
            a, b = st.median(ga[k]), st.median(gb[k]); PAIR.append((name, b / a - 1, b - a))
NP = len(PAIR); UP = sum(r > 0 for _, r, _ in PAIR); DN = sum(r < 0 for _, r, _ in PAIR)
assert NP == 3649 and DN == 492 and round(UP / NP * 100) == 85, (NP, UP, DN)
assert round(st.median([r for _, r, _ in PAIR]) * 100, 1) == 10.0 and st.median([a for _, _, a in PAIR]) == 5500
E1 = sum(a >= 10000 for _, _, a in PAIR); E2 = sum(a >= 20000 for _, _, a in PAIR)
assert (E1, E2) == (936, 185) and '1.0억 이상 오른 짝 936 (25.7%)' in AMT and '2.0억 이상 오른 짝 185 (5.1%)' in AMT
S('1억 이상 오름 25.7% · 2억 이상 오름 5.1% · 내린 짝 13.5%')
UP100 = round(UP / NP * 100)                                     # 백 개 중 여든다섯
S('짝 백 개 중 여든다섯 개가 올랐습니다')

GU = json.load(open(os.path.join(HERE, 'raw', 'seoul_gu_nominatim.json'), encoding='utf-8'))
assert set(GU) == set(PR)

B = {}
def board(fn):
    B[fn.__name__] = fn; return fn


# ── 0. 여는 질문 ──────────────────────────────────────────────────────
def half(im, show):
    d = ImageDraw.Draw(im)
    T(d, (W // 2, 330), S('월세 낀 계약'), 150, INK, F_X)
    if show: T(d, (W // 2, 620), '절반 넘음', 260, OR, F_X)
    else: T(d, (W // 2, 620), '?', 330, OR, F_X)
    source(d, SRC_RT)
S('월세 낀 계약 · 절반 넘음')
@board
def b00_half_q(im): half(im, False)
@board
def b00_half_a(im): half(im, True)


@board
def b01_updown(im):
    d = ImageDraw.Draw(im); S("전셋값 · 올랐다? 내렸다?")
    T(d, (W // 2, 330), '전셋값', 170, INK, F_X)
    T(d, (W * 0.3, 690), '올랐다?', 170, INK, F_X); T(d, (W * 0.7, 690), '내렸다?', 170, INK, F_X)
    d.line([(W // 2, 560), (W // 2, 820)], fill=LINE, width=4)


def dots(im, box, items, r, cols=None):
    """items: 색 목록(왼쪽 위부터 세로로 채움)."""
    d = ImageDraw.Draw(im); x0, y0, x1, y1 = box; n = len(items)
    cols = cols or math.ceil(math.sqrt(n * (x1 - x0) / (y1 - y0))); rows = math.ceil(n / cols)
    sx, sy = (x1 - x0) / cols, (y1 - y0) / rows
    for i, c in enumerate(items):
        cx, cy = x0 + (i // rows + 0.5) * sx, y0 + (i % rows + 0.5) * sy
        if c is None: d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=GREY, width=2)
        else: d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c)
    return cols, rows


# ── 1. 서울 전체 ──────────────────────────────────────────────────────
@board
def b10_count(im):
    d = ImageDraw.Draw(im); ttl(d, '서울 아파트 전월세 계약 수', 110, 92)
    base, top = 800, 300; vmax = 23000; bw = 150
    xs = [330 + i * 420 for i in range(4)]
    for (m, a, b), x, dp in zip(CNT, xs, DROP):
        ya = base - (base - top) * a / vmax; yb = base - (base - top) * b / vmax
        hatch_bar(im, (x - bw - 8, ya, x - 8, base), PALE, seed=m, step=16, width=6)
        hatch_bar(im, (x + 8, yb, x + bw + 8, base), OR if m == 9 else DG, seed=m + 20, step=14, width=7)  # PD 12/19: 9월 위 빈 주황 상자(숫자 겹침) 빼고 막대 자체를 주황
        d = ImageDraw.Draw(im)
        T(d, (x - bw / 2 - 8, ya - 34), f'{a:,}', 38, GREY, F_B); T(d, (x + bw / 2 + 8, yb - 34), f'{b:,}', 38, INK, F_B)
        T(d, (x, base + 60), f'{m}월', 64, INK, F_X)
        T(d, (x, base + 140), f'{dp}%', 58, OR if m == 9 else GREY, F_X)
    d.line([(150, base), (1770, base)], fill=GREY, width=4)
    T(d, (150, 205), '왼쪽 2025 · 오른쪽 2026', 44, GREY, F_X, 'lm')
    source(d, SRC_RT)


@board
def b11_30days(im):
    d = ImageDraw.Draw(im); t = '계약 체결일부터 30일 이내'
    assert '체결일부터 30일 이내' in LAW('rtl_제6조의2.txt') and S('계약 체결일부터 30일 이내 신고')
    T(d, (W // 2, 330), '부동산 거래신고 등에 관한 법률 제6조의2', 60, GREY, F_X)
    TM(d, 560, [('계약 체결일부터 ', INK), ('30일', OR), (' 이내', INK)], 150)
    T(d, (W // 2, 760), '신고', 110, INK, F_X)
    source(d, '부동산 거래신고 등에 관한 법률 제6조의2 · 국가법령정보센터(받은 날 2026-12-09)')


@board
def b12_circles(im):  # 12/19 visual 다시(PD 10:23 ②): 원 크기 차 안 보임·범위 숫자 헷갈림 → 달마다 막대 + 절반 선, 숫자는 '절반' 하나(대본 17·46행 말 그대로)
    d = ImageDraw.Draw(im); ttl(d, '월세 낀 계약, 몫', 110, 96)
    S('작년엔 넉 달 내내 절반이 안 됐습니다'); S('올해는 넉 달 모두 절반 위였고요')
    assert max(W25) < 50 < min(W26)
    base, top = 840, 300; bw = 120; Y = lambda v: base - (base - top) * v / 100
    for i, (yr, ws, col, msg) in enumerate(((2025, W25, DG, '넉 달 내내 절반 아래'), (2026, W26, OR, '넉 달 모두 절반 위'))):
        cx = W * (0.27 + 0.46 * i); x0 = cx - 2 * bw - 45
        T(d, (cx, 230), f'{yr}년', 80, INK, F_X)
        for k, (m, v) in enumerate(zip((7, 8, 9, 10), ws)):
            x = x0 + k * (bw + 30)
            hatch_bar(im, (x, Y(100), x + bw, base), PALE, seed=90 + 10 * i + k, step=18, width=4)
            hatch_bar(im, (x, Y(v), x + bw, base), col, seed=80 + 10 * i + k, step=12, width=7)
            d = ImageDraw.Draw(im); T(d, (x + bw / 2, base + 40), f'{m}월', 40, GREY, F_B)
        xx = x0 - 40
        while xx < x0 + 4 * bw + 3 * 30 + 40: d.line([(xx, Y(50)), (min(xx + 24, x0 + 4 * bw + 130), Y(50))], fill=INK, width=5); xx += 40
        T(d, (x0 - 55, Y(50)), '절반', 44, INK, F_X, 'rm')
        T(d, (cx, base + 130), msg, 62, OR if yr == 2026 else INK, F_X)
    d.line([(W // 2, 220), (W // 2, 1000)], fill=LINE, width=3)
    source(d, '막대 = 그달 계약 중 월세 낀 계약 몫(옅은 칸 = 100%) · ' + SRC_RT, 24)


@board
def b13_84(im):
    d = ImageDraw.Draw(im); S('6억 대 중반 → 7억 안팎'); S('전용 84㎡ · 순수 전세 · 가운데 값')
    a = [M[f'2025-{m:02d}']['j84'] for m in (7, 8, 9, 10)]; b = [M[f'2026-{m:02d}']['j84'] for m in (7, 8, 9, 10)]
    assert 60000 <= min(a) and max(a) < 70000 and 69000 <= min(b) and max(b) <= 74000
    T(d, (W // 2, 210), '전용 84㎡ · 순수 전세 · 가운데 값', 64, GREY, F_X)
    T(d, (W // 2, 440), '2025년  6억 대 중반', 150, INK, F_X)
    T(d, (W // 2, 720), '2026년  7억 안팎', 170, OR, F_X)
    source(d, '84㎡ 언저리(전용 80~86㎡) 월세 없는 계약 보증금 · ' + SRC_RT, 24)


# ── 2. 지도 ──────────────────────────────────────────────────────────
def _rings(g):
    gj = GU[g]['geojson']; polys = gj['coordinates'] if gj['type'] == 'MultiPolygon' else [gj['coordinates']]
    return [p[0] for p in polys]
_all = [pt for g in GU for ring in _rings(g) for pt in ring]
LON0, LON1 = min(p[0] for p in _all), max(p[0] for p in _all); LAT0, LAT1 = min(p[1] for p in _all), max(p[1] for p in _all)
KX = math.cos(math.radians((LAT0 + LAT1) / 2))
def proj(box):
    x0, y0, x1, y1 = box; s = min((x1 - x0) / ((LON1 - LON0) * KX), (y1 - y0) / (LAT1 - LAT0))
    ox = x0 + ((x1 - x0) - (LON1 - LON0) * KX * s) / 2; oy = y0 + ((y1 - y0) - (LAT1 - LAT0) * s) / 2
    return lambda lon, lat: (ox + (lon - LON0) * KX * s, oy + (LAT1 - lat) * s)
def centroid(g, P):
    ring = max(_rings(g), key=len); pts = [P(*p) for p in ring]
    a = cx = cy = 0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        c = x0 * y1 - x1 * y0; a += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c
    return cx / (3 * a), cy / (3 * a)


def gumap(im, box, fill, labels):
    d = ImageDraw.Draw(im); P = proj(box)
    for g in GU:
        for ring in _rings(g): d.polygon([P(*p) for p in ring], fill=fill(g))
    for g in GU:
        for ring in _rings(g): d.line([P(*p) for p in ring] + [P(*ring[0])], fill=(250, 246, 238), width=3)
    for g, (txt, size, col) in labels.items():
        cx, cy = centroid(g, P)
        d.text((cx, cy), txt, font=font(F_X, size), fill=col, anchor='mm', stroke_width=4, stroke_fill=(250, 246, 238))
    return P


def mix(c0, c1, t): return tuple(int(a + (b - a) * t) for a, b in zip(c0, c1))


@board
def b20_map(im):  # PD 12/19: 관악 흰 글자 → 짙은 글자(갈색 위 안 읽힘)
    d = ImageDraw.Draw(im); ttl(d, '월세 낀 계약, 1년 사이 늘어난 폭', 100, 80)
    dl = {g: v['wb'] - v['wa'] for g, v in PR.items()}
    top = max(dl, key=dl.get); assert top == '구로구' and sorted(dl, key=dl.get)[-2] == '관악구'
    assert sorted(g for g in dl if dl[g] < 0) == ['강서구', '서초구']
    mx = max(dl.values())
    def fill(g):
        if g == top: return OR
        if dl[g] < 0: return (150, 150, 156)
        return mix((236, 224, 204), (110, 78, 46), dl[g] / mx)
    for g, (a, b) in (('구로구', (49.8, 72.2)), ('관악구', (45.1, 59.7)), ('중랑구', (42.9, 54.5)), ('은평구', (37.8, 48.0))):
        assert (PR[g]['wa'], PR[g]['wb']) == (a, b); S(f'{g[:-1]} {a}% → {b}%')
    gumap(im, (560, 200, 1440, 980), fill, {'구로구': ('구로', 46, INK), '관악구': ('관악', 46, INK),
                                            '중랑구': ('중랑', 40, INK), '은평구': ('은평', 40, INK),
                                            '서초구': ('서초', 40, INK), '강서구': ('강서', 40, INK)})
    d = ImageDraw.Draw(im)
    T(d, (520, 740), '구로', 70, OR, F_X, 'rm'); T(d, (520, 820), '49.8% → 72.2%', 50, INK, F_X, 'rm')
    T(d, (1500, 300), '진할수록', 46, GREY, F_X, 'lm'); T(d, (1500, 360), '더 늘어남', 46, GREY, F_X, 'lm')
    T(d, (1500, 440), '회색 = 줄어듦', 46, GREY, F_X, 'lm')
    source(d, '두 해 모두 계약 있는 단지만 · ' + SRC_RT + ' · 지도 © OpenStreetMap', 22)


@board
def b21_map_two(im):
    d = ImageDraw.Draw(im); ttl(d, S('거꾸로 간 곳'), 100, 96)
    two = {'서초구': (46.6, 43.1), '강서구': (44.2, 41.7)}
    for g, (a, b) in two.items(): assert (PR[g]['wa'], PR[g]['wb']) == (a, b); S(f'{g[:-1]} {a}% → {b}%')
    gumap(im, (560, 200, 1440, 980), lambda g: OR if g in two else (226, 218, 204),
          {'서초구': ('서초', 48, INK), '강서구': ('강서', 48, INK)})
    d = ImageDraw.Draw(im)
    T(d, (520, 430), '강서', 66, INK, F_X, 'rm'); T(d, (520, 505), '44.2% → 41.7%', 48, INK, F_X, 'rm')
    T(d, (1460, 800), '서초', 66, INK, F_X, 'lm'); T(d, (1460, 875), '46.6% → 43.1%', 48, INK, F_X, 'lm')
    source(d, '월세 낀 계약 몫 · 두 해 모두 계약 있는 단지만 · ' + SRC_RT + ' · 지도 © OpenStreetMap', 22)


@board
def b02_dots(im):  # 12/19 visual 다시(PD 10:23 ①): 짝 점(15% 회색)은 '모두'와 안 맞음 → 25개 구 지도 전부 주황 + 구 이름 · 짝 점은 b31
    d = ImageDraw.Draw(im); S("25개 구 모두 ↑")
    assert len(PR) == 25 and all(v['pm'] > 0 for v in PR.values())
    TM(d, 120, [('25개 구 모두 ', INK), ('↑', OR)], 110)
    P = gumap(im, (380, 210, 1540, 990), lambda g: OR, {})
    d = ImageDraw.Draw(im)
    for g in GU:
        cx, cy = centroid(g, P); nm = g[:-1]
        d.text((cx, cy), nm, font=font(F_X, 30), fill=(255, 255, 255), anchor='mm', stroke_width=3, stroke_fill=(150, 60, 10))
    T(d, (1600, 560), '같은 단지', 50, GREY, F_X, 'lm'); T(d, (1600, 625), '같은 넓이', 50, GREY, F_X, 'lm')
    T(d, (1600, 690), '가운데 값', 50, GREY, F_X, 'lm')
    source(d, f'같은 단지·같은 넓이 순수 전세 짝 {NP:,}개의 구별 가운데 변화 — 25개 구 모두 + · ' + SRC_RT + ' · 지도 © OpenStreetMap', 22)


# ── 3. 같은 단지 짝 ───────────────────────────────────────────────────
@board
def b30_pair(im):  # 12/19 visual 다시(PD 10:23 ③): '짝'이 3초에 안 잡힘 → 같은 아파트 그림 두 번(2025·2026) + 주황 이음 '짝 하나'
    d = ImageDraw.Draw(im); S('같은 단지 · 같은 넓이'); S('같은 단지, 같은 넓이 집끼리 짝을 지었습니다')
    T(d, (W // 2, 120), '같은 단지 · 같은 넓이', 100, INK, F_X)
    for i, yr in enumerate((2025, 2026)):
        cx = W * (0.25 + 0.5 * i)
        T(d, (cx, 270), f'{yr}년 전세 계약', 64, INK, F_X)
        obj(im, 'apt', cx, 560, size=400, rot=-2 if i == 0 else 2, seed=31); d = ImageDraw.Draw(im)
        T(d, (cx, 810), '순수 전세 2건 이상', 50, GREY, F_X)
    for xx in range(int(W * 0.25) + 230, int(W * 0.75) - 230, 34): d.line([(xx, 560), (xx + 18, 560)], fill=OR, width=8)
    T(d, (W // 2, 500), '짝 하나', 76, OR, F_X)
    assert '3,649개' in SC
    T(d, (W // 2, 940), f'이런 짝 {NP:,}개', 84, INK, F_X)
    source(d, '짝 = 국토부 단지 번호 + 전용면적(㎡ 반올림) · 두 해 7~10월 순수 전세 각 2건 이상 · ' + SRC_RT, 22)


def p85(im, show):
    d = ImageDraw.Draw(im)
    T(d, (W // 2, 120), '짝 100개 중 오른 짝', 92, INK, F_X)
    dots(im, (230, 230, 930, 930), [(OR if i < UP100 else PALE) if show else None for i in range(100)], 26, cols=10)
    d = ImageDraw.Draw(im)
    T(d, (1380, 560), f'{UP100}%' if show else '?', 300, OR, F_X)
    source(d, f'같은 단지 짝 {NP:,}개 중 오른 짝 {UP / NP * 100:.0f}% · ' + SRC_RT, 24)
@board
def b31_85_q(im): p85(im, False)
@board
def b31_85_a(im): p85(im, True)


@board
def b32_1e2e(im):
    d = ImageDraw.Draw(im); ttl(d, '짝마다 오른 금액', 120, 96)
    rows = (('1억 넘게', '넷에 하나', E1 / NP, DG), ('2억 넘게', '스물에 하나', E2 / NP, OR))
    assert round(NP / E1) == 4 and round(NP / E2) == 20
    x0, x1 = 560, 1700
    for i, (k, say, f, c) in enumerate(rows):
        y = 400 + i * 300
        T(d, (x0 - 40, y), k, 90, INK, F_X, 'rm')
        hatch_bar(im, (x0, y - 60, x0 + (x1 - x0) * f / 0.4, y + 60), c, seed=31 + i, step=14, width=7)
        d = ImageDraw.Draw(im)
        T(d, (x0 + (x1 - x0) * f / 0.4 + 40, y), say, 90, c if c == OR else INK, F_X, 'lm')
        T(d, (x0 + (x1 - x0) * f / 0.4 + 40, y + 80), f'{f * 100:.1f}%', 46, GREY, F_B, 'lm')
    source(d, f'같은 단지 짝 {NP:,}개의 원 단위 변화 · ' + SRC_RT, 24)


@board
def b33_gu(im):
    d = ImageDraw.Draw(im); ttl(d, '구별 같은 단지 짝 · 오른 폭 가운데', 110, 84)
    rows = [('노원구', 17.1, 293), ('도봉구', 15.4, 116), ('강북구', 15.1, 45), None, ('서초구', 8.0, 230), ('강남구', 6.3, 310)]
    for r in rows:
        if r: g, p, n = r; assert (PR[g]['pm'], PR[g]['n']) == (p, n); S(f'{g[:-1]} +{p}%({n})')
    assert max(PR, key=lambda g: PR[g]['pm']) == '노원구' and min(PR, key=lambda g: PR[g]['pm']) == '강남구'
    x0, x1 = 520, 1280; y = 290
    for r in rows:
        if r is None:
            y += 70; continue
        g, p, n = r
        T(d, (x0 - 40, y), g[:-1], 76, INK, F_X, 'rm')
        hatch_bar(im, (x0, y - 42, x0 + (x1 - x0) * p / 18, y + 42), OR if g == '노원구' else DG, seed=int(p * 10), step=14, width=7)
        d = ImageDraw.Draw(im)
        T(d, (x0 + (x1 - x0) * p / 18 + 30, y), f'+{p}%', 72, OR if g == '노원구' else INK, F_X, 'lm')
        T(d, (1860, y), f'짝 {n}개', 44, GREY, F_B, 'rm')
        y += 140
    source(d, SRC_RT)


# ── 4. '내렸다'는 구 ──────────────────────────────────────────────────
@board
def b40_flip(im):
    d = ImageDraw.Draw(im)
    rows = (('서초', -11.7, 8.0), ('은평', -14.3, 8.8), ('도봉', -10.2, 15.4))
    for g, a, b in rows: assert (PR[g + '구']['g84'], PR[g + '구']['pm']) == (a, b); S(f'{g} {a:+.1f}% / {b:+.1f}%'.replace('-', '−'))
    cx = [790, 1220, 1650]  # PD 12/19: +8.8%·+15.4% 사이 30px → 넓힘
    T(d, (560, 420), '구 가운데 값', 60, GREY, F_X, 'rm'); T(d, (560, 760), '같은 단지 짝', 60, OR, F_X, 'rm')
    for x, (g, a, b) in zip(cx, rows):
        T(d, (x, 220), g, 100, INK, F_X)
        T(d, (x, 420), f'{a:+.1f}%'.replace('-', '−'), 88, GREY, F_X)
        T(d, (x, 760), f'{b:+.1f}%', 100, OR, F_X)
    d.line([(150, 590), (1800, 590)], fill=LINE, width=3)
    source(d, '84㎡ 순수 전세 · 구 가운데 값 / 같은 단지 짝 가운데 · ' + SRC_RT, 24)


@board
def b41_seocho(im):
    d = ImageDraw.Draw(im); ttl(d, '서초구 84㎡ 전세 계약 수', 110, 92)
    rows = (('메이플자이', 177, 3, '15.00'), ('래미안원베일리', 120, 7, '15.75'))
    for nm, a, b, md in rows:
        assert re.search(rf'^{nm} \| {a}건 {md}억 \| {b}건', MIX, re.M); S(f'{nm} {a} → {b}'.replace('래미안원베일리 ', '래미안원베일리 '))
    base, top = 800, 290
    for i, (nm, a, b, md) in enumerate(rows):
        x = W * (0.3 + 0.4 * i)
        ya, yb = base - (base - top) * a / 180, base - (base - top) * b / 180
        hatch_bar(im, (x - 200, ya, x - 20, base), DG, seed=40 + i, step=14, width=7)
        hatch_bar(im, (x + 20, yb, x + 200, base), OR, seed=50 + i, step=12, width=6)
        d = ImageDraw.Draw(im)
        T(d, (x - 110, ya - 50), f'{a}건', 66, INK, F_X); T(d, (x + 110, yb - 50), f'{b}건', 66, OR, F_X)
        T(d, (x - 110, base + 46), '2025', 40, GREY, F_B); T(d, (x + 110, base + 46), '2026', 40, GREY, F_B)
        T(d, (x, base + 125), nm, 64, INK, F_X)
    d.line([(150, base), (1770, base)], fill=GREY, width=4)
    source(d, '7~10월 84㎡ 순수 전세 · 두 단지 2025년 가운데 값 15.0억·15.75억 · ' + SRC_RT, 24)
S('메이플자이 177 → 3'); S('래미안원베일리 120 → 7')


@board
def b42_dobong_ep(im):
    d = ImageDraw.Draw(im)
    assert re.search(r'^도봉롯데캐슬골든파크 \| 258건 8\.84억 \| 0건', MIX, re.M)
    assert re.search(r'^구파발9단지래미안\(901~915동\)임대BL3-3 \| 21건 3\.43억 \| 163건 2\.17억', MIX, re.M)
    S('도봉 한 단지 258 → 0'); S("은평 '임대' 단지 21 → 163")
    base, top = 800, 400
    for i, (g, k, a, b, note) in enumerate((('도봉', '한 단지', 258, 0, ('이 단지 2025년 전세', '가운데 값 8.84억')), ('은평', "'임대' 붙은 한 단지", 21, 163, ('이 단지 2026년 전세', '가운데 값 2.17억')))):
        x = W * (0.27 + 0.46 * i)
        T(d, (x, 150), g, 110, INK, F_X); T(d, (x, 250), k, 56, GREY, F_X)
        ya, yb = base - (base - top) * a / 260, base - (base - top) * b / 260
        hatch_bar(im, (x - 200, ya, x - 20, base), DG, seed=60 + i, step=14, width=7)
        if b: hatch_bar(im, (x + 20, yb, x + 200, base), OR if g == '은평' else DG, seed=70 + i, step=12, width=6)
        d = ImageDraw.Draw(im)
        T(d, (x - 110, ya - 50), f'{a}건', 66, INK, F_X); T(d, (x + 110, yb - 50), f'{b}건', 66, OR if g == '은평' else INK, F_X)
        T(d, (x - 110, base + 46), '2025', 40, GREY, F_B); T(d, (x + 110, base + 46), '2026', 40, GREY, F_B)
        T(d, (x, base + 110), note[0], 46, GREY, F_X); T(d, (x, base + 170), note[1], 50, INK, F_X)  # 12/19 visual(PD 10:23 ④): 몇 년·무엇의 가운데인지
        d.line([(x - 260, base), (x + 260, base)], fill=GREY, width=4)
    d.line([(W // 2, 160), (W // 2, 960)], fill=LINE, width=3)
    source(d, '7~10월 84㎡ 순수 전세 · ' + SRC_RT, 24)


@board
def b43_ne(im):
    d = ImageDraw.Draw(im); S('구 전체 값 ≠ 우리 단지')
    assert (PR['양천구']['g84'], PR['양천구']['pm'], PR['양천구']['n']) == (17.7, 10.5, 179); S('양천 구 가운데 +17.7% / 같은 단지 짝 +10.5%(179)')
    TM(d, 420, [('구 전체 값 ', INK), ('≠', OR), (' 우리 단지', INK)], 150)
    T(d, (W // 2, 700), '양천  구 전체 +17.7%  →  같은 단지 짝 +10.5%', 64, GREY, F_X)
    source(d, '84㎡ 순수 전세 · ' + SRC_RT, 24)


# ── 5. 갱신 ──────────────────────────────────────────────────────────
@board
def b50_ten(im):
    d = ImageDraw.Draw(im); ttl(d, '전월세 계약 열 건 중 갱신', 110, 92)
    sz, gap, x0 = 120, 22, W // 2 - (10 * 120 + 9 * 22) // 2 + 120
    for i, (yr, lab, fill, c) in enumerate(((2025, '열에 넷', 4.0, DG), (2026, '다섯 가까이', 4.7, OR))):
        y = 300 + i * 280
        T(d, (x0 - 50, y + sz / 2), f'{yr}', 64, GREY if yr == 2025 else INK, F_X, 'rm')
        for k in range(10):
            x = x0 + k * (sz + gap); d.rectangle((x, y, x + sz, y + sz), outline=GREY, width=3)
            f = max(0, min(1, fill - k))
            if f: hatch_bar(im, (x + 4, y + 4, x + 4 + (sz - 8) * f, y + sz - 4), c, seed=80 + k + i * 10, step=12, width=6); d = ImageDraw.Draw(im)
        T(d, (W // 2 + 60, y + sz + 60), lab, 64, c if c == OR else INK, F_X)
    T(d, (W // 2 + 60, 930), '갱신 건수는 거의 그대로', 52, GREY, F_X)
    source(d, f'갱신 계약 비율 7~10월 2025년 {min(G25)}~{max(G25)}% → 2026년 {min(G26)}~{max(G26)}% · ' + SRC_RT, 22)


@board
def b51_once(im):
    d = ImageDraw.Draw(im)
    assert '계약갱신요구권을 1회에 한하여 행사할 수 있다' in LAW('law_제6조의3.txt'); S('1회에 한하여')
    T(d, (W // 2, 300), '주택임대차보호법 제6조의3 ②', 60, GREY, F_X)
    T(d, (W // 2, 480), '계약갱신요구권을', 120, INK, F_X)
    TM(d, 660, [('1회', OR), ('에 한하여 행사할 수 있다', INK)], 120)
    source(d, '주택임대차보호법 제6조의3 ② · 국가법령정보센터(받은 날 2026-12-09)')


@board
def b52_window(im):
    d = ImageDraw.Draw(im); ttl(d, '갱신 요구할 수 있는 때', 120, 96)
    assert '6개월 전부터 2개월 전까지' in LAW('law_제6조의3.txt') or '6개월 전부터 2개월 전까지' in LAW('law_제6조.txt')
    S('6개월 전 ~ 2개월 전')
    # 칸 하나 = 한 달 · 칸 k는 끝나기 (n-k)개월 전 ~ (n-k-1)개월 전 → 6개월 전 선 x0+(n-6)*cw, 2개월 전 선 x0+(n-2)*cw
    n = 8; cw = 190; x0 = W // 2 - n * cw // 2; y0, y1 = 420, 620
    hatch_bar(im, (x0 + (n - 6) * cw + 6, y0 + 6, x0 + (n - 2) * cw - 6, y1 - 6), OR, seed=91, step=14, width=6); d = ImageDraw.Draw(im)
    for k in range(n): d.rectangle((x0 + k * cw, y0, x0 + (k + 1) * cw, y1), outline=GREY, width=3)
    xe = x0 + n * cw; d.line([(xe, y0 - 70), (xe, y1 + 70)], fill=INK, width=8)
    T(d, (xe, y1 + 120), '계약 끝', 60, INK, F_X)
    for m, lab in ((6, '6개월 전'), (2, '2개월 전')):
        x = x0 + (n - m) * cw; d.line([(x, y0 - 40), (x, y1 + 40)], fill=OR, width=6)
        T(d, (x, y0 - 90), lab, 66, OR, F_X)
    source(d, '주택임대차보호법 제6조의3 ① · 국가법령정보센터(받은 날 2026-12-09)')


def pct5(im, show):
    d = ImageDraw.Draw(im); S("보증금 6억 5천 × 5% = ?"); S('3,250만원')
    assert 65000 * 5 // 100 == 3250 and '20분의 1' in LAW('law_제7조.txt')
    T(d, (W // 2, 300), '갱신요구권으로 갱신하면 5%까지', 70, GREY, F_X)
    TM(d, 530, [('보증금 6억 5천 × 5%', INK)], 150)
    TM(d, 760, [('= ', INK), ('3,250만원' if show else '?', OR)], 170)
    source(d, '주택임대차보호법 제7조② 20분의 1 · 서울시 조례로 낮춘 규정 없음(국가법령정보센터 확인 2026-12-09)', 24)
@board
def b53_5pct_q(im): pct5(im, False)
@board
def b53_5pct_a(im): pct5(im, True)


@board
def b54_implied(im):
    d = ImageDraw.Draw(im); S('묵시적 갱신'); S('같은 조건')
    assert '존속기간은 2년으로 본다' in LAW('law_제6조.txt') and '존속기간은 2년으로 본다' in LAW('law_제6조의3.txt')
    cols = (('계약갱신요구권', ('세입자가 요구', '한 번만', '2년', '5%까지')),
            ('묵시적 갱신', ('아무 통지 없음', '같은 조건', '2년', '')))
    for i, (h, items) in enumerate(cols):
        x = W * (0.28 + 0.44 * i)
        T(d, (x, 210), h, 96, OR if i == 1 else INK, F_X)
        for k, s in enumerate(items):
            if s: T(d, (x, 400 + k * 150), s, 80, INK, F_X)
    d.line([(W // 2, 160), (W // 2, 940)], fill=LINE, width=3)
    source(d, '주택임대차보호법 제6조 ①·② · 제6조의3 ①·② · 국가법령정보센터(받은 날 2026-12-09)')


# ── 6. 월세로 돌릴 때 ─────────────────────────────────────────────────
@board
def b60_cap(im):
    d = ImageDraw.Draw(im); ttl(d, '보증금을 월세로 돌릴 때 상한 · 두 값 중 낮은 쪽', 120, 72)
    assert '연 1할' in LAW('dec_제9조.txt') and S('기준금리 + 2%p') and S('2026년 11월 3.25%')
    T(d, (W * 0.28, 440), '연 10%', 160, GREY, F_X)
    T(d, (W * 0.72, 440), '기준금리 + 2%p', 120, INK, F_X)
    T(d, (W * 0.72, 640), '= 5.25%', 170, OR, F_X)
    T(d, (W * 0.72, 800), '기준금리 3.25%(2026년 11월)', 52, GREY, F_X)
    d.line([(W // 2, 300), (W // 2, 860)], fill=LINE, width=3)
    source(d, '주택임대차보호법 제7조의2 · 시행령 제9조 · 한국은행 기준금리(ECOS)')


def m437(im, show):
    d = ImageDraw.Draw(im); S('1억 × 5.25% ÷ 12 = ?'); S('43만 7,500원')
    assert 100_000_000 * 525 // 10000 // 12 == 437_500
    T(d, (W // 2, 280), '보증금 1억을 월세로 돌리면 한 달 상한', 70, GREY, F_X)
    TM(d, 520, [('1억 × 5.25% ÷ 12', INK)], 160)
    TM(d, 760, [('= ', INK), ('43만 7,500원' if show else '?', OR)], 170)
    source(d, '주택임대차보호법 제7조의2 · 시행령 제9조 · 기준금리 2026년 11월 3.25%(ECOS)')
@board
def b61_437_q(im): m437(im, False)
@board
def b61_437_a(im): m437(im, True)


@board
def b62_howto(im):
    d = ImageDraw.Draw(im); S('국토교통부 실거래가 공개시스템')
    T(d, (W // 2, 170), '국토교통부 실거래가 공개시스템', 92, INK, F_X)
    steps = ('단지', '넓이', '전월세', '지난 1년')
    for k, s in enumerate(steps):
        x = W * (0.16 + 0.227 * k)
        T(d, (x, 470), '①②③④'[k], 120, GREY, F_X)
        T(d, (x, 640), s, 110, OR if s == '지난 1년' else INK, F_X)
        if k < 3: hand_arrow(d, (x + 100, 470), (x + 330, 470), GREY, 6)  # PD 12/19: 화살표를 번호 줄로(글자 줄에서 '지난 1년'과 겹침)
    source(d, '우리가 그린 순서(사이트 화면 아님) · rt.molit.go.kr')


# ── 7. 정리 ──────────────────────────────────────────────────────────
def rows3(im, head, rows, y0=310, step=190, size=70):
    d = ImageDraw.Draw(im); ttl(d, head, 130, 104)
    for k, s in enumerate(rows):
        y = y0 + k * step
        T(d, (230, y), '①②③④'[k], 80, GREY, F_X, 'mm')
        TF(d, (310, y), s, size, INK, F_X, 'lm', maxw=1450)
    return d


@board
def b70_summary(im):
    rows = ('계약 줄고 월세 낀 계약 절반 넘음', '같은 단지 짝: 25개 구 모두 전세 ↑, 가운데 +10%', '구 전체 값은 거꾸로 보일 수 있음')
    for s in rows: S(s)
    d = rows3(im, '정리', rows); source(d, SRC_RT)


@board
def b71_check(im):
    rows = ('같은 단지·같은 넓이 지난 1년', '갱신요구권 썼나', '월세 전환 상한 5.25%')
    for s in rows: S(s)
    d = rows3(im, '계약 전 확인 세 가지', rows, size=80)


@board
def b72_limits(im):
    rows = ('두 해 7~10월 넉 달', '신고된 계약만', '층·향은 못 맞춤', '이유는 자료에 없음')
    for s in rows: S(s)
    d = rows3(im, '한계', rows, y0=290, step=170, size=72)


def main(names):
    os.makedirs(OUT, exist_ok=True)
    for n in names or list(B):
        im = canvas(); B[n](im); im.save(os.path.join(OUT, n + '.png')); print(n)


if __name__ == '__main__':
    main(sys.argv[1:])
