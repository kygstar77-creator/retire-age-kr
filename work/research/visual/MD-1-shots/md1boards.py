"""MD-1 종이 판 30장 — visual-designer 2026-12-06. NDX-1 판(ndx1boards)과 같은 꼴·같은 부품(k1boards):
구겨진 종이 바탕 · 펜 빗금 막대(hatch_bar) · 주황 #FF5A00은 그 판 답 하나 · 손 동그라미·밑줄 · 상자·카드·알약·아이콘 없음 · 가운데 맞춤.
판 이름 정본 = ep/MD-1/md1props.py board() 30장 · 내용 = ep/MD-1/board_list.md(대본 v1.7 화면 지시·자막 그대로).
숫자는 ep/MD-1 calc_out_1202.txt·gosi_1201.md·research.md '# 대조'·raw/law39_1202.txt·raw/law72_1204.txt·script.md 값만 —
원문 파일을 그대로 읽고 assert(옮겨 적지 않음). 판에 쓰는 말은 S()로 script.md(또는 board_list.md)에 그대로 있는지 assert.
점 그림(5단지 7건·14단지 84㎡)은 calc_1201.py와 같은 방식으로 raw/rt1201에서 다시 세어 calc 출력과 같은지 assert.
사용: py -3.12 md1boards.py [이름 ...]   (없으면 전부) → work/video/public/bg/md1/board/<이름>.png
"""
import os, sys, re, glob, json, statistics as st, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'K-1-shots'))
from k1boards import (W, H, INK, GREY, OR, FADE, KRAFT, F_B, F_M, F_X, font, canvas, T, TF,
                      hand_ellipse, hand_under, hand_check, hand_arrow, hatch_bar)
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding='utf-8')
WORK = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'MD-1')
OUT = os.path.join(WORK, 'video', 'public', 'bg', 'md1', 'board')
LINE = (206, 198, 186)
rd = lambda fn: open(os.path.join(EP, fn), encoding='utf-8').read()
CO, GO, RS, SC, BL, L39, L72 = (rd(f) for f in ('calc_out_1202.txt', 'gosi_1201.md', 'research.md', 'script.md', 'board_list.md',
                                                 os.path.join('raw', 'law39_1202.txt'), os.path.join('raw', 'law72_1204.txt')))
DZ = RS[RS.index('# 대조'):RS.index('# 미리 살핌')]
BIG = 100            # 큰 글자 = 화면 높이 9%(97px) 이상
TBIG = 126           # 12/7 관문: 판은 영상에서 약 0.82배 카드라 100px 제목이 7.5~7.9% — 1.26배로 영상 안 9% 넘김(OCR 상자 흔들림 여유)


def S(s, src=None):
    """판 글이 대본(또는 board_list 화면 지시)에 그대로 있는지 — 새 말 짓지 않기."""
    assert s in (src if src is not None else SC + BL), ('대본·목록에 없는 말', s)
    return s


def source(d, s, size=26):
    while size > 16 and font(F_M, size).getlength(s) > 1820: size -= 1
    T(d, (W - 48, H - 44), s, size, (110, 110, 116), F_M, 'rs')


def TM(d, y, parts, size, f=F_X, maxw=1780):
    """한 줄 가운데 맞춤, 조각마다 색 — parts: [(글, 색)]"""
    while size > 20 and sum(font(f, size).getlength(s) for s, _ in parts) > maxw: size -= 2
    x = W / 2 - sum(font(f, size).getlength(s) for s, _ in parts) / 2
    for s, c in parts:
        d.text((x, y), s, font=font(f, size), fill=c, anchor='lm'); x += font(f, size).getlength(s)
    return size


def dashed(d, a, b, color=GREY, w=4, seg=20):
    import math
    L_ = math.dist(a, b); n = int(L_ / (seg * 1.8)) + 1
    for i in range(n):
        t0 = i * seg * 1.8 / L_; t1 = min(1, t0 + seg / L_)
        d.line([(a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0), (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)], fill=color, width=w)


def dashed_circle(d, cx, cy, r, color=GREY, w=5, n=16):
    for i in range(n):
        d.arc((cx - r, cy - r, cx + r, cy + r), i * 360 / n, i * 360 / n + 360 / n * 0.55, fill=color, width=w)


# ── calc_out_1202 그대로 읽기 ─────────────────────────────────────────
m = re.search(r'거래\(해제 뺌\): (\d+) · 최근 1년 (\d+) · 그 전 1년 (\d+)', CO)
TOT, NEW, OLD = (int(x) for x in m.groups())
assert (NEW, OLD) == (415, 805) and '805건' in SC and '415건' in SC
ROWS = {int(k): dict(stage=s, na=int(a), nb=int(b), ma=ma, mb=mb, chg=c)
        for k, s, a, b, ma, mb, c in re.findall(r'^(\d+)\|(\S+?)\|(\d+)\|(\d+)\|([\d,]+)\|([\d,]+)\|([+-][\d.]+%)$', CO, re.M)}
assert len(ROWS) == 14 and sum(r['na'] for r in ROWS.values()) == OLD and sum(r['nb'] for r in ROWS.values()) == NEW
assert [k for k in ROWS if ROWS[k]['stage'] != '조합설립인가'] == [3] and ROWS[3]['stage'] == '추진위원회승인'
MED = re.search(r'단지 가운데 변화 ([+-][\d.]+%) · 오른 곳 (\d+) / (\d+) · 최대 (\d+) · 최소 (\d+)', CO).groups()
assert MED == ('+17.8%', '14', '14', '10', '5')
# 대본 83행 자막과 표 값이 같은지
for k, r in ROWS.items(): assert f"{k}단지 {r['na']}→{r['nb']}" in SC, k
for k, r in ROWS.items(): assert f"{k}단지 {r['chg']}" in SC or (k == 5 and '5단지 +3.8%(최근 1년 7건)' in SC), k
MON = [(int(a), int(b)) for a, b in re.findall(r'\((\d{6}), (\d+)\)', re.search(r'^월별 (.+)$', CO, re.M).group(1))]
assert len(MON) == 24 and sum(v for _, v in MON) == TOT and MON[0][0] == 202412 and MON[-1] == (202611, 12)
MD_ = dict(MON); assert (MD_[202503], MD_[202504], MD_[202506], MD_[202609]) == (134, 114, 128, 7)
assert '2025-03 134건 · 2025-04 114건 · 2025-06 128건' in SC and '2026-09 7건' in SC and '2026-11 12건(신고 기한 30일 안, 더 늘 수 있음)' in SC
P84 = {int(k): (int(n), v) for k, n, v in re.findall(r'^(\d+)단지 84㎡대 최근1년 (\d+)건 가운데 ([\d.]+)억$', CO, re.M)}
assert P84 == {1: (1, '26.10'), 2: (1, '25.50'), 7: (2, '29.00'), 14: (3, '24.80')}
assert '1단지 26.10억(1건) · 2단지 25.50억(1건) · 7단지 29.00억(2건) · 14단지 24.80억(3건)' in SC
O14 = re.search(r'^14단지 84㎡대 그전1년 (\d+)건 가운데 ([\d.]+)억 · 최근1년 (\d+)건$', CO, re.M).groups()
assert O14 == ('11', '20.45', '3') and '그 전 1년 11건 가운데 20.45억 · 최근 1년 3건 가운데 24.80억' in SC

# ── 점 그림용 낱건 — calc_1201.py와 같은 방식으로 원자료에서 다시 셈 ────────────
DD = {1: ('목동', 901), 2: ('목동', 902), 3: ('목동', 903), 4: ('목동', 904), 5: ('목동', 912), 6: ('목동', 911), 7: ('목동', 925),
      8: ('신정동', 314), 9: ('신정동', 312), 10: ('신정동', 311), 11: ('신정동', 325), 12: ('신정동', 326), 13: ('신정동', 327), 14: ('신정동', 329)}
KEY = {v: k for k, v in DD.items()}
TX = []
for f in sorted(glob.glob(os.path.join(EP, 'raw', 'rt1201', '11470_*_trade.json'))):
    for r in json.load(open(f, encoding='utf-8')):
        if (r.get('cdealType') or '').strip(): continue
        k = KEY.get((r['umdNm'].strip(), int(r['bonbun'] or 0)))
        if not k or '목동신시가지' not in r['aptNm']: continue
        amt = int(r['dealAmount'].replace(',', '')) * 10000; ar = float(r['excluUseAr'])
        TX.append(dict(k=k, ym=int(r['dealYear']) * 100 + int(r['dealMonth']), amt=amt, ar=ar, ppm=amt / ar))
assert len(TX) == TOT
isnew = lambda r: r['ym'] >= 202512
P5 = sorted(r['ppm'] / 1e4 for r in TX if r['k'] == 5 and isnew(r))
assert len(P5) == 7 and f'{st.median(P5):,.0f}' == ROWS[5]['mb'] == '3,098'
A14 = sorted(r['amt'] / 1e8 for r in TX if r['k'] == 14 and not isnew(r) and 80 <= r['ar'] <= 90)
B14 = sorted(r['amt'] / 1e8 for r in TX if r['k'] == 14 and isnew(r) and 80 <= r['ar'] <= 90)
assert (len(A14), f'{st.median(A14):.2f}', len(B14), f'{st.median(B14):.2f}') == (11, '20.45', 3, '24.80')

# ── 고시(gosi_1201.md) ─────────────────────────────────────────────
GOSI = [(int(k), no, dt.date.fromisoformat(d)) for k, no, d in re.findall(r'^\| (\d+) \| 서울특별시 고시 (제\d{4}-\d+호) \| (\d{4}-\d\d-\d\d) \|', GO, re.M)]
assert len(GOSI) == 12 and {k for k, *_ in GOSI} == set(range(1, 15)) - {5, 9}
assert '| 5 | 확인 안 함' in GO and '| 9 | 확인 안 함' in GO
GD = {k: d for k, _, d in GOSI}
assert GD[6] == dt.date(2024, 8, 16) and GD[1] == GD[2] == GD[3] == dt.date(2025, 12, 4)
assert '6단지 서울특별시 고시 제2024-401호(2024-08-16)' in SC and '1·2·3단지 제2025-673~675호(2025-12-04)' in SC
# 대조표 확인
for s in ('| 805건 |', '| 415건 · 거의 반 |', '| 14/14 |', '+17.8%', '13/14(3단지 추진위원회승인)', '1·2·5·9·10·11·13·14단지',
          '6단지 2024-08-16 제2024-401호', '11건 20.45억 / 3건 24.80억', '서울 25개 구', '7가지'):
    assert s in DZ, s

B = {}
def board(fn):
    B[fn.__name__] = fn; return fn


# ── 0·2. 거래 막대 둘 ─────────────────────────────────────────────────
def two_bars(im, show_old, show_new):
    d = ImageDraw.Draw(im); TF(d, (W // 2, 110), S('목동신시가지 1~14단지') + ' 매매', BIG, INK, F_X)
    base, top, bw = 810, 380, 360
    for i, (lab, per, v, show) in enumerate(((S('그 전 1년'), '2024-12~2025-11', OLD, show_old), (S('최근 1년'), '2025-12~2026-11', NEW, show_new))):
        S(f'{lab}({per})'); x = 470 + i * 620; yt = base - (base - top) * v / OLD
        hatch_bar(im, (x, yt, x + bw, base), INK, seed=11 + i, step=13, width=5); d = ImageDraw.Draw(im)
        ans = (i == 1 and show_new) or (i == 0 and show_old and not show_new)
        T(d, (x + bw / 2, yt - 80), f'{v}건' if show else '?', 130, OR if ans else INK, F_X)
        if i == 1 and show_new: hand_ellipse(d, (x + bw / 2 - 245, yt - 165, x + bw / 2 + 245, yt + 5), seed=19)
        T(d, (x + bw / 2, base + 66), lab, 70, INK, F_X); T(d, (x + bw / 2, base + 140), per, 44, INK, F_B)
    d.line([(380, base), (1540, base)], fill=GREY, width=4)
    source(d, S('국토교통부 매매 실거래 신고분') + ' · 계약 해제된 거래 뺌 · 막대는 0건부터')


@board
def bars_q(im): two_bars(im, False, False)

@board
def bars_805(im): two_bars(im, True, False)

@board
def bars_415(im): two_bars(im, True, True)


# ── 1. 단계 ───────────────────────────────────────────────────────────
@board
def consent70(im):
    d = ImageDraw.Draw(im); TF(d, (W // 2, 110), S('재건축 조합 설립') + ' 동의', BIG, INK, F_X)
    x0, x1, y0, y1 = 260, 1660, 330, 440; X = lambda p: x0 + (x1 - x0) * p / 100
    hatch_bar(im, (x0, y0, X(70), y1), INK, seed=21, step=13, width=5); d = ImageDraw.Draw(im)
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]; d.line(pts, fill=GREY, width=4)
    T(d, (W // 2, y0 - 50), S('전체 집주인'), 56, INK, F_X)
    d.line([(X(70), y0 - 30), (X(70), y1 + 40)], fill=OR, width=9); T(d, (X(70) - 20, y1 + 100), '70%', 120, OR, F_X, 'rm')
    dashed(d, (X(75), y0 - 30), (X(75), y1 + 40), GREY, 5); T(d, (X(75) + 20, y1 + 80), '옛 75%', 56, GREY, F_X, 'lm')
    assert '전체 구분소유자 70% 이상' in SC and '예전 75%보다 낮은 70%' in SC
    # 동마다 절반 넘게 — 작은 막대 여럿, 절반 눈금
    bx0, by0, by1, bw = 600, 700, 880, 70
    for j in range(6):
        x = bx0 + j * 130; ym = (by0 + by1) / 2
        hatch_bar(im, (x, ym - 18, x + bw, by1), FADE, seed=30 + j, step=11, width=4); d = ImageDraw.Draw(im)
        d.line([(x, by0), (x + bw, by0), (x + bw, by1), (x, by1), (x, by0)], fill=GREY, width=3)
        d.line([(x - 10, ym), (x + bw + 10, ym)], fill=INK, width=4)
    T(d, (bx0 - 40, (by0 + by1) / 2), S('동마다 절반 넘게'), 56, INK, F_X, 'rm')
    source(d, S('도시 및 주거환경정비법 제35조 제3항(2025-01-31 개정·2025-05-01 시행)') + ' · 동별 구분소유자 과반수 + 전체 구분소유자 70% 이상 + 토지면적 70% 이상')


LADDER = [s.strip() for s in re.search(r"아래부터 '([^']+)'", SC).group(1).split('→')]
assert LADDER == ['정비구역 지정', '추진위', '조합설립인가', '사업시행인가', '관리처분인가', '이주·철거', '착공', '입주']

@board
def ladder_three(im):
    d = ImageDraw.Draw(im); TF(d, (W // 2, 105), '재건축 단계', TBIG, INK, F_X)   # 12/7 관문: 영상 안 9% 넘게
    hi = {'조합설립인가', '사업시행인가', '관리처분인가'}; assert S('이 세 칸, 조합설립인가와 사업시행인가, 관리처분인가만')
    x0, tw, rise, y0 = 170, 200, 86, 930
    for i, lab in enumerate(LADDER):
        x, y = x0 + i * tw, y0 - (i + 1) * rise
        c, w = (INK, 12) if lab in hi else (GREY, 5)
        d.line([(x, y + rise), (x, y)], fill=GREY, width=5); d.line([(x, y), (x + tw, y)], fill=c, width=w)
        if lab in hi: T(d, (x + 14, y + 46), lab, 58, INK, F_X, 'lm')
        elif lab in (LADDER[0], LADDER[-1]): T(d, (x + 14, y + 42), lab, 42, GREY, F_B, 'lm')   # 12/7: 사다리 전체는 앞 장면에서 봤다 — 끝점만, 계단 선은 남김
    d.line([(x0 - 60, y0), (x0, y0)], fill=GREY, width=5)
    a = x0 + 2 * tw; hand_under(d, a + 10, a + 3 * tw + 120, y0 - 3 * rise + 100, color=OR, seed=33)
    source(d, S('도시 및 주거환경정비법상 순서를 줄인 것') + ' · ' + S('단지·방식(조합·신탁)에 따라 이름과 순서가 조금 다를 수 있음'))


@board
def six_first(im):
    d = ImageDraw.Draw(im)
    assert '사업시행인가까지 간 단지는 아직 한 곳도 없습니다' in SC and '| 0곳(' in DZ
    TM(d, 130, [(S('사업시행인가') + ' ', INK), ('0곳', OR)], 130)
    T(d, (W // 2, 330), S('가장 앞선 곳'), 50, GREY, F_B)
    TF(d, (W // 2, 420), '6단지 · ' + S('사업시행계획 인가 신청'), 84, INK, F_X)
    TF(d, (W // 2, 530), S('양천구 주민 공람 2026년 11월 19일~12월 3일'), 62, INK, F_X)
    T(d, (W // 2, 620), S('(아직 인가 전)'), 62, INK, F_X)
    d.line([(420, 710), (1500, 710)], fill=LINE, width=3)
    TF(d, (W // 2, 810), S('9단지 통합심의 접수(2026년 5월 15일)').replace('9단지 ', '9단지 · '), 68, INK, F_X)
    source(d, S('정비몽땅 추진경과·양천구 공람 보도') + ' · 사업장 목록 진행단계 칸 2026-12-01 확인')


T0, T1 = dt.date(2024, 8, 1), dt.date(2025, 12, 31)
def timeline_base(im, dash):
    d = ImageDraw.Draw(im); TF(d, (W // 2, 105), S('정비구역 지정 고시'), BIG, INK, F_X)
    xa, xb, yl = 230, 1690, 470 if dash else 500
    X = lambda t: xa + (xb - xa) * (t - T0).days / (T1 - T0).days
    d.line([(xa - 30, yl), (xb + 40, yl)], fill=INK, width=6)
    for y_, mth, lab in ((2024, 8, '2024년 8월'), (2025, 12, '2025년 12월')):
        x = X(dt.date(y_, mth, 1)) if mth == 8 else X(dt.date(y_, mth, 31)); d.line([(x, yl - 14), (x, yl + 14)], fill=INK, width=5)
        T(d, (x if mth == 8 else x + 60, yl + 60), lab, 50, INK, F_X)   # 오른쪽 끝 글자는 11단지 지시선 밖으로
    x25 = X(dt.date(2025, 1, 1)); d.line([(x25, yl - 10), (x25, yl + 10)], fill=GREY, width=4); T(d, (x25, yl + 45), '2025년 1월', 34, GREY, F_B)
    groups = {}
    for k, _, t in GOSI: groups.setdefault(t, []).append(k)
    order = sorted(groups)
    LVL = {(6,): 0, (14,): 0, (8, 13, 12): 1, (10,): 0, (4,): 1, (7,): 0, (11,): 1, (1, 2, 3): 0}
    for t in order:
        ks = groups[t]; x = X(t)
        lvl = LVL[tuple(ks)]          # 붙은 묶음은 위·아래로 나눔(지시선이 다른 번호·끝 달 글자를 지나가지 않게)
        ly = yl - 150 if lvl == 0 else yl + 150
        lab = '·'.join(str(k) for k in ks)
        first = ks == [6]
        d.ellipse((x - 12, yl - 12, x + 12, yl + 12), fill=OR if first else INK)
        d.line([(x, yl - 14), (x, ly + 46)] if lvl == 0 else [(x, yl + 14), (x, ly - 46)], fill=GREY, width=3)
        T(d, (x, ly), lab, 110 if first else 72, OR if first else INK, F_X)
    assert [groups[t] for t in order] == [[6], [14], [8, 13, 12], [10], [4], [7], [11], [1, 2, 3]]
    return d, X, yl


@board
def timeline(im):
    d, X, yl = timeline_base(im, False)
    a, b = X(GD[6]), X(GD[1]); ya = 790
    hand_arrow(d, (a + 10, ya), (b - 10, ya), INK, 6); hand_arrow(d, (b - 10, ya), (a + 10, ya), INK, 6)
    T(d, ((a + b) / 2, ya + 75), S('1년 반이 조금 안'), 70, INK, F_X)
    source(d, '토지이음 고시정보 · 서울특별시 고시 제2024-401호(2024-08-16) ~ 제2025-673~675호(2025-12-04)')


@board
def timeline_dash(im):
    d, X, yl = timeline_base(im, True)
    for j, k in enumerate((5, 9)):
        cx = 560 + j * 170; dashed_circle(d, cx, 790, 62, GREY, 6); T(d, (cx, 790), str(k), 78, GREY, F_X)
    T(d, (830, 790), S('고시 원문 확인 못 함'), 58, GREY, F_X, 'lm')
    assert '서울시 자료로는 13곳이고, 3단지는 아직 추진위' in SC
    TM(d, 935, [('13곳', OR), (' · 3단지 추진위', INK)], 76); S('13곳 · 3단지 추진위')
    source(d, '토지이음 고시정보 · 5·9단지는 토지이음 고시 목록에 없음 · 서울시 정비몽땅 사업장 목록 2026-12-01 확인')


@board
def trust8(im):
    d = ImageDraw.Draw(im); TF(d, (W // 2, 110), S("신탁 방식 '사업시행자 지정'"), BIG, INK, F_X)
    nums = S('1·2·5·9·10·11·13·14단지')
    TF(d, (W // 2, 330), nums, 120, INK, F_X); w = font(F_X, 120).getlength(nums)
    hand_under(d, W / 2 - w / 2, W / 2 + w / 2, 410, color=INK, seed=41)
    hand_arrow(d, (W // 2, 480), (W // 2, 600), INK, 7)
    T(d, (W // 2, 680), S('사업장 목록 진행단계 칸엔'), 64, INK, F_X)
    TM(d, 800, [("'", INK), ('조합설립인가', OR), ("'로 표시", INK)], 110); S("'조합설립인가'로 표시")
    T(d, (W // 2, 915), S('이 편은 목록 칸을 따름'), 50, INK, F_B)
    source(d, S('정비몽땅 추진경과') + ' · 예: 9단지 양천구 고시 제2025-107호·1단지 제2026-16호')


# ── 2. 거래 ───────────────────────────────────────────────────────────
@board
def monthly(im):
    d = ImageDraw.Draw(im); TF(d, (W // 2, 105), S('월별 거래') + ' · 14개 단지', TBIG, INK, F_X)
    x0, x1, base, top = 200, 1720, 820, 320; slot = (x1 - x0) / 24; bw = slot * 0.6; vmax = max(v for _, v in MON)
    Y = lambda v: base - (base - top) * v / vmax
    dashed(d, (x0 - 20, Y(100)), (x1 + 20, Y(100)), GREY, 3); T(d, (x0 - 30, Y(100)), '100건', 40, INK, F_X, 'rm')
    for i, (ym, v) in enumerate(MON):
        bx = x0 + i * slot + (slot - bw) / 2
        c = OR if ym == 202609 else (FADE if ym == 202611 else INK)
        hatch_bar(im, (bx, Y(v), bx + bw, base), c, seed=50 + i, step=9, width=4); d = ImageDraw.Draw(im)
        if ym == 202609: T(d, (bx + bw / 2 - 110, Y(v) - 250), '7건', 80, OR, F_X); hand_arrow(d, (bx + bw / 2 - 90, Y(v) - 200), (bx + bw / 2, Y(v) - 15), OR, 5)
        if ym == 202611: T(d, (bx + bw / 2 + 20, Y(v) - 150), S('아직 덜 쌓임'), 44, GREY, F_X, 'mm'); hand_arrow(d, (bx + bw / 2 + 10, Y(v) - 120), (bx + bw / 2, Y(v) - 20), GREY, 4)
    d.line([(x0 - 20, base), (x1 + 20, base)], fill=GREY, width=4)
    for yr, a, b in ((2025, 1, 12), (2026, 13, 23)):
        xa, xb = x0 + a * slot + 6, x0 + (b + 1) * slot - 6
        d.line([(xa, base + 30), (xb, base + 30)], fill=INK, width=4)
        for x in (xa, xb): d.line([(x, base + 18), (x, base + 42)], fill=INK, width=4)
        T(d, ((xa + xb) / 2, base + 90), f'{yr}년', 60, INK, F_X)
    T(d, (x0 + slot / 2, base + 90), '24.12', 34, INK, F_B)
    source(d, S('국토교통부 아파트 매매 실거래') + ' · 2024-12~2026-11 · ' + S('2026-11 12건(신고 기한 30일 안, 더 늘 수 있음)'))


def table14(im, mark):
    d = ImageDraw.Draw(im); TF(d, (W // 2, 105), '단지별 거래 · ' + S('그 전 1년 → 최근 1년'), BIG, INK, F_X)
    for c, cx in enumerate((520, 1400)):
        T(d, (cx - 120, 230), '단지', 40, GREY, F_B); T(d, (cx + 130, 230), '그 전 → 최근', 40, GREY, F_B)
        for j in range(7):
            k = c * 7 + j + 1; r = ROWS[k]; y = 315 + j * 96
            hot = k in mark
            col = OR if (hot and mark == (5,)) else INK
            T(d, (cx - 60, y), f'{k}단지', 56, INK, F_B, 'rm')
            T(d, (cx + 20, y), f"{r['na']} → {r['nb']}", 66, col, F_X, 'lm')
            if hot: hand_ellipse(d, (cx - 250, y - 50, cx + 330, y + 50), color=OR, seed=60 + k)
            if j < 6: d.line([(cx - 300, y + 48), (cx + 360, y + 48)], fill=LINE, width=2)
    d.line([(W // 2, 220), (W // 2, 950)], fill=LINE, width=3)
    source(d, S('국토교통부 아파트 매매 실거래') + ' · 그 전 1년 2024-12~2025-11 · 최근 1년 2025-12~2026-11 · 계약 해제 뺌')


@board
def table14_(im): table14(im, (5,))

@board
def table14_37(im): table14(im, (3, 7))
B['table14'] = B.pop('table14_')


# ── 3. 값 ─────────────────────────────────────────────────────────────
@board
def formula(im):
    d = ImageDraw.Draw(im); TF(d, (W // 2, 105), S('1㎡당 가격'), BIG, INK, F_X)
    for j, s in enumerate((S('거래값 ÷ 전용면적'), S('단지별로 줄 세워 가운데'), S('그 전 1년 vs 최근 1년'))):
        y = 290 + j * 185; T(d, (W // 2, y), s, 84, INK, F_X)
        hand_arrow(d, (W // 2, y + 55), (W // 2, y + 125), GREY, 6)
    T(d, (W // 2, 870), '?', 220, OR, F_X)
    source(d, S('국토교통부 실거래 자체 계산') + ' · ㎡당 = 거래값 ÷ 전용면적 · 단지마다 가운데 값(중앙값)')


def rise(im, ends):
    d = ImageDraw.Draw(im); TF(d, (W // 2, 100), S('㎡당 가운데 값 변화'), BIG, INK, F_X)
    order = sorted(ROWS, key=lambda k: -float(ROWS[k]['chg'][:-1]))
    assert order[0] == 10 and order[-1] == 5
    x0, k_, y0, dy = 430, 1120 / 40, 270, 52; med = float(MED[0][:-1]); xm = x0 + med * k_
    for i, k in enumerate(order):
        v = float(ROWS[k]['chg'][:-1]); y = y0 + i * dy
        hot = ends and k in (10, 5); c = OR if hot else (FADE if ends else INK)
        hatch_bar(im, (x0, y - 16, x0 + v * k_, y + 16), c, seed=80 + k, step=10, width=4); d = ImageDraw.Draw(im)
        T(d, (x0 - 24, y), f'{k}단지', 50 if hot else 38, INK,   # 작은 회색 줄 금지 — 흐린 건 막대만
          F_X if hot else F_B, 'rm')
        sz = 56 if hot else 38; lx = x0 + v * k_ + 22; lw = font(F_X, sz).getlength(ROWS[k]['chg'])
        if lx - 12 < xm < lx + lw + 12: lx = xm + 22          # 가운데 선을 글자가 밟지 않게
        T(d, (lx, y), ROWS[k]['chg'], sz, OR if hot else INK, F_X, 'lm')
    xm = x0 + med * k_; dashed(d, (xm, y0 - 50), (xm, y0 + 13 * dy + 30), GREY if ends else OR, 5)
    T(d, (xm, y0 - 75), '가운데 ' + MED[0], 50, GREY if ends else OR, F_X)
    source(d, S('국토교통부 실거래 자체 계산') + ' · 그 전 1년 → 최근 1년 ㎡당 가운데 값 · 5단지는 최근 1년 7건 · 막대는 0%부터')


@board
def rise_bars(im): rise(im, False)

@board
def rise_bars_ends(im): rise(im, True)


def dot_strip(d, vals, y, x0, x1, lo, hi, mcol, drop=None, r=24, mlab=None):
    X = lambda v: x0 + (x1 - x0) * (v - lo) / (hi - lo)
    d.line([(x0 - 30, y), (x1 + 30, y)], fill=GREY, width=4)
    keep = [v for i, v in enumerate(vals) if i != drop]
    placed = []
    for i, v in enumerate(vals):
        x = X(v); yy = y
        while any(abs(x - px) < 2 * r + 4 and abs(yy - py) < 2 * r + 4 for px, py in placed): yy -= 2 * r + 6
        placed.append((x, yy))
        if i == drop: dashed_circle(d, x, yy, r, GREY, 4, 10)
        else: d.ellipse((x - r, yy - r, x + r, yy + r), fill=INK)
    xm = X(st.median(keep)); d.line([(xm, y - 85), (xm, y + 85)], fill=mcol, width=9)
    if mlab: T(d, (xm, y + 125), mlab, 56, mcol, F_X)
    return X


@board
def dots5(im):
    d = ImageDraw.Draw(im); TF(d, (W // 2, 105), '5단지 · ' + S('최근 1년 7건'), BIG, INK, F_X)
    lo, hi = P5[0] - (P5[-1] - P5[0]) * 0.08, P5[-1] + (P5[-1] - P5[0]) * 0.08; x0, x1 = 520, 1700
    T(d, (x0 - 80, 380), S('7개 가운데'), 60, INK, F_X, 'rm')
    X = dot_strip(d, P5, 380, x0, x1, lo, hi, INK, mlab='가운데 ' + ROWS[5]['mb'] + '만 원')
    T(d, (x0 - 80, 760), S('6개 가운데'), 60, OR, F_X, 'rm')
    dot_strip(d, P5, 760, x0, x1, lo, hi, OR, drop=6)
    xo = X(st.median(P5)); xn = X(st.median(P5[:6])); dashed(d, (xo, 760 - 85), (xo, 760 + 85), GREY, 4)
    hand_arrow(d, (xo - 6, 760 + 120), (xn + 10, 760 + 120), OR, 6)
    T(d, (x1 + 20, 300), '㎡당 값 →', 36, GREY, F_B, 'rm')
    source(d, S('국토교통부 실거래 자체 계산') + ' · 5단지 최근 1년(2025-12~2026-11) 거래 7건 · 점 하나 = 거래 하나 · 아래는 가장 비싼 한 건을 뺀 것')


@board
def two_rows(im):
    d = ImageDraw.Draw(im)
    top = [6, 14, 13, 1, 2, 3]
    assert S('6단지(2024-08) +26.9% · 14단지(2025-03) +26.3% · 13단지(2025-03) +10.9% · 1단지(2025-12) +18.6% · 2단지(2025-12) +11.9% · 3단지(2025-12) +24.3%')
    bot = sorted(top, key=lambda k: -float(ROWS[k]['chg'][:-1])); assert bot == [6, 14, 3, 1, 2, 13]
    xs = [360 + i * 240 for i in range(6)]
    T(d, (W // 2, 120), S('정비구역 지정 순서(빠른 → 늦은)'), 70, INK, F_X)
    for x, k in zip(xs, top):
        T(d, (x, 270), f'{k}', 110, OR if k == 3 else INK, F_X); T(d, (x, 355), GD[k].strftime('%Y-%m'), 38, INK, F_B)
    for k in top:
        a, b = xs[top.index(k)], xs[bot.index(k)]
        d.line([(a, 390), (b, 650)], fill=OR if k == 3 else GREY, width=9 if k == 3 else 5)
    for x, k in zip(xs, bot):
        T(d, (x, 720), f'{k}', 110, OR if k == 3 else INK, F_X); T(d, (x, 815), ROWS[k]['chg'], 50, OR if k == 3 else INK, F_X)
    T(d, (W // 2, 930), S('1년 오름폭') + '(큰 → 작은)', 70, INK, F_X)
    source(d, '토지이음 정비구역 지정 고시 · ' + S('국토교통부 실거래 자체 계산') + ' · ㎡당 가운데 값 변화 · 같은 달 지정은 고시 날짜 순')


# ── 4. 법 ─────────────────────────────────────────────────────────────
@board
def law39(im):
    d = ImageDraw.Draw(im); TF(d, (W // 2, 110), S('도시 및 주거환경정비법 제39조 ②'), BIG, INK, F_X)
    for s in ('투기과열지구', '로 지정된 지역에서 재건축사업을 시행하는 경우에는 조합설립인가 후', '양수한 자는', '조합원이 될 수 없다'):   # 원문은 '투기과열지구(이하 …)로'
        assert s in L39, s
    S("'투기과열지구로 지정된 지역에서 재건축사업을 시행하는 경우에는 조합설립인가 후 … 양수한 자는 … 조합원이 될 수 없다'")
    T(d, (230, 300), '“', 160, GREY, F_X)
    for j, s in enumerate(('투기과열지구로 지정된 지역에서', '재건축사업을 시행하는 경우에는', '조합설립인가 후 … 양수한 자는 …')):
        T(d, (W // 2, 330 + j * 110), s, 72, INK, F_X)
    T(d, (W // 2, 720), '조합원이 될 수 없다', 140, OR, F_X)
    w = font(F_X, 140).getlength('조합원이 될 수 없다'); hand_under(d, W / 2 - w / 2, W / 2 + w / 2, 810, color=OR, seed=91)
    source(d, S('법제처 국가법령정보센터') + ' · 도시 및 주거환경정비법 제39조 제2항(시행 2026. 7. 1.) · 2026-12-02 확인')


GU = json.load(open(os.path.join(WORK, 'research', 'seoul_sgg.json'), encoding='utf-8'))
TILE = ((None, None, None, None, '도봉구', '노원구', None),
        (None, None, '은평구', '강북구', '성북구', '중랑구', None),
        (None, '마포구', '서대문구', '종로구', '동대문구', None, None),
        (None, None, '용산구', '중구', '성동구', '광진구', '강동구'),
        ('강서구', '양천구', '영등포구', '동작구', '서초구', '강남구', '송파구'),
        (None, '구로구', '금천구', '관악구', None, None, None))

@board
def seoul25(im):
    d = ImageDraw.Draw(im)
    names = [n for row in TILE for n in row if n]; assert sorted(names) == sorted(GU.values()) and len(names) == 25
    TM(d, 105, [('서울 ', INK), ('25개 구 모두', OR), (' 투기과열지구', INK)], 104); S('서울 25개 구 모두 투기과열지구')
    tw, th, sx, sy, x0, y0 = 172, 92, 190, 108, (W - 7 * 190) / 2 + 9, 215
    for r, row in enumerate(TILE):
        for c, n in enumerate(row):
            if not n: continue
            x = x0 + c * sx + ((r * 7 + c) % 3 - 1) * 4; y = y0 + r * sy + (50 if r >= 4 else 0) + ((r + c) % 2) * 5
            hatch_bar(im, (x, y, x + tw, y + th), KRAFT, seed=100 + r * 7 + c, step=12, width=5); d = ImageDraw.Draw(im)
            T(d, (x + tw / 2, y + th / 2), n, 40 if len(n) < 4 else 36, INK, F_X)
            if n == '양천구': hand_ellipse(d, (x - 16, y - 14, x + tw + 16, y + th + 14), color=INK, width=6, seed=111)
    import math
    yr = y0 + 4 * sy + 22; d.line([(x0 - 40 + i * 12, yr + 8 * math.sin(i / 6)) for i in range(int((7 * sx + 60) / 12))], fill=GREY, width=6, joint='curve')
    source(d, S('국토교통부 투기과열지구 지정 공고(법제처)') + ' · ' + S('현행 공고 제2026-883호(2026-10-19 확인)') + ' · 구 자리는 대략(자체 그림)')


# ── 5. 84㎡ ───────────────────────────────────────────────────────────
K84 = (1, 2, 7, 14); X84 = (300, 740, 1180, 1620)
def cards(im, open_):
    d = ImageDraw.Draw(im); TF(d, (W // 2, 105), S('최근 1년 84㎡ 거래'), BIG, INK, F_X)
    for j, (k, x) in enumerate(zip(K84, X84)):
        n, v = P84[k]
        T(d, (x, 300), f'{k}단지', 96, INK, F_X); T(d, (x, 395), f'{n}건', 56, INK, F_B)
        hot = open_ and k == 7
        T(d, (x, 590), f'{v}억' if open_ else '?', (100 if hot else 88) if open_ else 160, OR if hot else INK, F_X)
        if hot: hand_ellipse(d, (x - 215, 515, x + 215, 665), seed=121)
        if open_:
            for i in range(n): cx = x + (i - (n - 1) / 2) * 70; d.ellipse((cx - 24, 800 - 24, cx + 24, 800 + 24), fill=INK)
        if j < 3: d.line([((x + X84[j + 1]) / 2, 260), ((x + X84[j + 1]) / 2 + 6, 880)], fill=LINE, width=3)
    if open_: T(d, (W // 2, 900), '점 하나 = 거래 하나', 44, INK, F_B)
    source(d, S('국토교통부 실거래') + ' · 전용 84㎡대(80~90㎡) · ' + S('최근 1년(2025-12~2026-11) 가운데 값'))


@board
def cards84(im): cards(im, False)

@board
def cards84_dots(im): cards(im, True)


@board
def md14_84(im):
    d = ImageDraw.Draw(im); TF(d, (W // 2, 100), S('14단지 전용 84㎡대'), BIG, INK, F_X)
    lo, hi = min(A14 + B14) - 0.6, max(A14 + B14) + 0.6; ya, yb = 830, 260
    Y = lambda v: ya - (ya - yb) * (v - lo) / (hi - lo)
    for cx, vals, lab, mv, col in ((560, A14, S('그 전 1년 11건'), O14[1], INK), (1240, B14, S('최근 1년 3건'), P84[14][1], OR)):
        seen = []
        for v in vals:
            x = next(cx + o for o in (0, -54, 54, -108, 108, -162, 162) if all(abs(cx + o - px) >= 48 or abs(Y(v) - py) >= 48 for px, py in seen))
            seen.append((x, Y(v)))                                   # 값이 붙은 점은 옆으로 나란히
            d.ellipse((x - 22, Y(v) - 22, x + 22, Y(v) + 22), fill=INK)
        ym = Y(st.median(vals)); d.line([(cx - 170, ym), (cx + 170, ym)], fill=col, width=9)
        T(d, (cx + 190, ym), f'{mv}억', 100 if col == OR else 76, col, F_X, 'lm')
        T(d, (cx, 930), lab, 64, INK, F_X)
    assert f'{float(P84[14][1]) - float(O14[1]):.2f}' == '4.35' and '4.35억' in DZ
    T(d, (150, yb - 30), '값 ↑', 38, GREY, F_B, 'lm')
    source(d, S('국토교통부 실거래') + ' · 전용 80~90㎡ · 그 전 1년 2024-12~2025-11 · 최근 1년 2025-12~2026-11 · 선 = 가운데 값')


# ── 6. 처지별 ─────────────────────────────────────────────────────────
# 12/6 23시 심사 '못함' → 세 칸 모두 큰 말 한 줄 + 받침 줄(대본 6장 173~191행 말 그대로), 조문은 아래 출처 줄로.
WAYS = (S('이미 가진 사람'), S('사려는 사람'), S('전세로 사는 사람'))
WAY_BIG = (S('분담금'), S('세 가지'), S('이주'))                                  # 174 · 180 · 189행
WAY_SUB = ((S('통지받는 건'), S('사업시행인가 뒤')),                                # 177행
           ('1 ' + S('조합설립인가 뒤인지'), '2 ' + S('법의 예외에 드는지'), '3 ' + S('몇 건으로 센 값인지')),  # 181~183행
           (S('관리처분인가 뒤'), S('두 계단이 더 남아')))                          # 189 · 191행
S('통지받는 건 사업시행인가 뒤'); S('이주는 관리처분인가 뒤'); S('두 계단이 더 남아 있어요')   # 끊은 두 줄이 대본 한 문장
def ways(im, hot):
    d = ImageDraw.Draw(im); TF(d, (W // 2, 110), S('같은 숫자도 처지에 따라'), BIG, INK, F_X)
    for i, (s, big, sub, x) in enumerate(zip(WAYS, WAY_BIG, WAY_SUB, (340, 960, 1580))):
        h = i == hot; T(d, (x, 300), s, 64, INK, F_X)
        if h:
            w = font(F_X, 64).getlength(s); hand_under(d, x - w / 2, x + w / 2, 350, color=OR, seed=131 + i)
        T(d, (x, 490), big, 130, OR if h else INK, F_X)
        for j, ln in enumerate(sub): TF(d, (x, 660 + j * 84), ln, 56, INK, F_X, maxw=540)
        if i < 2: d.line([(x + (310 if i == 0 else 320), 260), (x + (316 if i == 0 else 326), 900)], fill=LINE, width=3)


@board
def three_ways(im):
    for s in ('사업시행계획인가의 고시가 있은 날', '90일', '분양대상자별 분담금의 추산액'): assert s in L72, s
    ways(im, 0)
    source(ImageDraw.Draw(im), S('도시 및 주거환경정비법 제72조 제1항 · 사업시행계획인가 고시일부터 90일 안(한 번 30일 연장 가능)')
           + ' · ' + S('분양대상자별 분담금 추산액·분양신청기간 통지') + ' · 법제처 · ' + S('2026-12-04 확인'))


@board
def three_ways_rent(im):
    ways(im, 2)
    source(ImageDraw.Draw(im), S('지금 공식 날짜가 나온 단지는 없습니다') + ' · 도시 및 주거환경정비법상 순서: 사업시행인가 → 관리처분인가 → 이주·철거')


@board
def exceptions(im):
    d = ImageDraw.Draw(im); TF(d, (W // 2, 105), S('예외는 법에 일곱 가지'), TBIG, INK, F_X)
    for n in ('1. ', '2. ', '3. ', '4. ', '7. '): assert '\n' + n in L39
    items = ((S('오래 갖고 살았던 집 한 채만 가진 사람이 파는 경우'),), (S('일이나 1년 넘는 치료 때문에'), S('세대 전체가 서울 밖으로 옮기는 경우')),
             (S('상속받은 집'),), (S('해외 이주'),))
    y = 270
    for j, lines in enumerate(items):
        for k, ln in enumerate(lines):
            T(d, (W // 2, y), ln, 58, INK, F_X)
            if k == 0: hand_check(d, W / 2 - font(F_X, 58).getlength(ln) / 2 - 80, y, 46, INK, 7)
            y += 80
        y += 34
    d.line([(420, y - 10), (1500, y - 10)], fill=LINE, width=3)
    TM(d, y + 80, [(S('토지거래허가구역') + ' · ', INK), (S('양천구청 확인'), OR)], 84)
    source(d, '법제처 도시 및 주거환경정비법 제39조 제2항 각 호(1~7호) 중 넷 · ' + S('서울시 토지거래허가구역 · 허가 조건·실거주 의무는 양천구청 확인'))


# ── 7. 함정 ───────────────────────────────────────────────────────────
@board
def trap1(im):
    d = ImageDraw.Draw(im)
    T(d, (W // 2, 250), S('함정 1'), 130, INK, F_X)
    T(d, (W // 2, 500), S('조합원 지위'), 190, OR, F_X)
    T(d, (W // 2, 730), S('도시정비법 제39조'), 70, INK, F_X)
    w = font(F_X, 70).getlength('도시정비법 제39조'); hand_under(d, W / 2 - w / 2, W / 2 + w / 2, 785, color=INK, seed=141)
    source(d, S('도시정비법 제39조 제3항 · 조합원 자격을 얻지 못한 경우 사업시행자가 손실보상'))


@board
def trap2(im):
    d = ImageDraw.Draw(im)
    T(d, (W // 2, 170), S('함정 2'), 120, INK, F_X)
    T(d, (W // 2, 330), S('거래가 적은 단지의 값'), 110, INK, F_X)
    lo, hi = P5[0] - (P5[-1] - P5[0]) * 0.08, P5[-1] + (P5[-1] - P5[0]) * 0.08
    T(d, (W // 2, 520), '5단지 · ' + S('최근 1년 7건'), 60, INK, F_X)
    dot_strip(d, P5, 680, 360, 1560, lo, hi, OR)
    T(d, (W // 2, 860), S('몇 건으로 센 값인지 먼저'), 64, INK, F_X)
    source(d, S('국토교통부 실거래 자체 계산') + ' · 점 하나 = 거래 하나 · 세로선 = 가운데 값(㎡당)')


@board
def trap3(im):
    d = ImageDraw.Draw(im)
    T(d, (W // 2, 180), S('함정 3'), 120, INK, F_X)
    T(d, (W // 2, 350), S('호가와 실거래'), 120, INK, F_X)
    S("'부르는 값(호가)'"); S("'신고된 값(실거래)'")
    T(d, (520, 620), '부르는 값', 104, GREY, F_X); T(d, (520, 740), '(호가)', 72, GREY, F_X)
    T(d, (1400, 620), '신고된 값', 104, OR, F_X); T(d, (1400, 740), '(실거래)', 72, OR, F_X)
    w = font(F_X, 104).getlength('신고된 값'); hand_under(d, 1400 - w / 2, 1400 + w / 2, 800, color=OR, seed=151)
    d.line([(W // 2, 530), (W // 2 + 6, 830)], fill=LINE, width=3)
    source(d, S('국토교통부 실거래가 공개시스템 rt.molit.go.kr'))


@board
def rt_steps(im):
    d = ImageDraw.Draw(im); TF(d, (W // 2, 105), S('실거래가 공개시스템'), BIG, INK, F_X)
    steps = (S('단지 고르기'), S('면적 고르기'), S('계약 기간'), S("'해제' 표시 빼기"))
    xs = (300, 740, 1180, 1620)
    for i, (s, x) in enumerate(zip(steps, xs)):
        T(d, (x, 360), str(i + 1), 130, INK, F_X); hand_ellipse(d, (x - 90, 270, x + 90, 450), color=INK, width=6, seed=161 + i)
        TF(d, (x, 560), s, 60, INK, F_X, maxw=420)
        if i == 2: T(d, (x, 640), S('1년씩 두 번'), 48, INK, F_B)
        if i < 3: hand_arrow(d, (x + 120, 360), (xs[i + 1] - 120, 360), GREY, 6)
    T(d, (W // 2, 820), S('rt.molit.go.kr'), 110, OR, F_X)
    source(d, '국토교통부 실거래가 공개시스템 · ' + S('화면 캡처 아님') + '(자체 그림) · 단지 재건축 단계는 서울시 정비몽땅 cleanup.seoul.go.kr')


# ── 8. 정리 ───────────────────────────────────────────────────────────
@board
def summary(im):
    d = ImageDraw.Draw(im); TF(d, (W // 2, 110), S('목동신시가지 1~14단지'), TBIG, INK, F_X)
    rows = (('단계', (S('13곳 조합설립인가·사업시행인가 0곳'),)), ('거래', (S('1년 새 절반 가까이'),)),
            ('값', (S('14곳 모두 ㎡당 올라 가운데 18%쯤'), S('단지마다 4~37%'))))
    ys = (320, 530, 760)
    for i, ((k, vals), y) in enumerate(zip(rows, ys)):
        # 12/7 관문: 이름(회색)과 값이 한 줄로 읽히게 붙임 — 세로 칸선을 빼고 틈을 줄여 글자 줄 상자 3개를 덜어냄(문구·숫자 그대로)
        T(d, (530, y), k, 80, GREY, F_X, 'rm')
        for j, v in enumerate(vals):
            TF(d, (562, y + j * 100), v, 84 if j == 0 else 64, OR if i == 2 and j == 0 else INK, F_X, 'lm', maxw=1250)
        if i < 2: d.line([(200, (y + ys[i + 1]) / 2 - 10), (1720, (y + ys[i + 1]) / 2 - 10)], fill=LINE, width=2)
    source(d, S('국토교통부 실거래·서울시·법제처') + ' · ' + S('계산·비교 자료이며 매수·매도 권유가 아닙니다'))


def main(names):
    os.makedirs(OUT, exist_ok=True)
    for n in names or list(B):
        im = canvas(); B[n](im); im.save(os.path.join(OUT, n + '.png')); print(n)


if __name__ == '__main__':
    main(sys.argv[1:])
