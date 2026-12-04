# SN-1(12/10 · S&P500과 나스닥100, 아무 달에 사서 10년) 썸네일 시안 — visual 2026-12-04 09시.
#   꼴: N-2 thumb_A(make_cc1.make) + 우리 계산 선을 사진 속 화면에(SQ-1 b2 꼴 — 우리 롱폼 클릭률 상위, 12/2 benchmark-loop 지시).
#   사진 Pexels 7567522(큰 화면 앞 뒷모습, 얼굴 0) — photo/sources.json. SQ-1·NDX-1 사진과 다름(재탕 금지).
#   선은 화면 오른쪽 60%에만(사람 뒤에 S&P500이 앞선 1998-11~2001-01 구간이 가리지 않게).
#   화면 선: 시작 달(1986-01~2016-11)마다 10년 배수 — 흰 선 나스닥100(FRED NASDAQ100 월말)·파란 선 S&P500(Yahoo ^GSPC 월말),
#     ep/SN-1/calc.py와 같은 규칙으로 다시 세고 calc_out_1203 '[10년] 371번·344·27'과 assert. 글자·숫자 0(선만).
#   문구: copywriter 12/4 07:57 제안(copy/sn1/titles.md) a · 흰 줄 보강판 b · b의 '내가 산 달' 주황 c. 답 숫자(344·27번) 안 걸음(C-36).
import os, sys, csv, json, importlib, datetime as dt
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
sys.stdout.reconfigure(encoding='utf-8')
O = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(O); RES = os.path.dirname(V); sys.path.insert(0, V)
import thumb_base as TB
sys.path.insert(0, os.path.join(V, 'CC-1-thumb')); M = importlib.import_module('make_cc1'); sys.path.pop(0)
sys.path.insert(0, os.path.join(V, 'NDX-1-thumb')); D = importlib.import_module('make_ndx1d'); sys.path.pop(0)
M.H = os.path.join(O, 'photo'); M.O = O; M.PILL = None
EP = os.path.join(RES, 'longform', 'ep', 'SN-1'); SL = os.path.join(RES, 'longform', 'loop', 'slot1210')
assert '[10년] 시작 371번 ((1986, 1)~(2016, 11)) · 나스닥100 더 남음 344 · S&P500 더 남음 27' in open(os.path.join(EP, 'calc_out_1203.txt'), encoding='utf-8').read()

# ── 10년 배수 (calc.py 규칙: 시작 달 말 종가에 사서 10년 뒤 같은 달 말) ──
N, Nd = {}, {}
for a, b in csv.reader(open(os.path.join(EP, 'raw', 'fred_NASDAQ100_1203.csv'))):
    if a[:1].isdigit() and b not in ('', '.'): d = dt.date.fromisoformat(a); N[(d.year, d.month)] = float(b); Nd[(d.year, d.month)] = d
if Nd[max(N)].day < 25: N.pop(max(N))
r = json.load(open(os.path.join(SL, 'yh_GSPC_1202.json'), encoding='utf-8'))['chart']['result'][0]
S = {}
for t, c in zip(r['timestamp'], r['indicators']['quote'][0]['close']):
    if c is not None: d = dt.datetime.fromtimestamp(t, dt.UTC); S[(d.year, d.month)] = c
ms = [m for m in sorted(N) if m in S and m <= max(N)]
rows = [(a, N[(a[0] + 10, a[1])] / N[a], S[(a[0] + 10, a[1])] / S[a]) for a in ms if (a[0] + 10, a[1]) in N and (a[0] + 10, a[1]) in S]
w = sum(x[1] > x[2] for x in rows)
assert (len(rows), w, len(rows) - w) == (371, 344, 27), (len(rows), w)
rn = np.log([x[1] for x in rows]); rs = np.log([x[2] for x in rows]); n = len(rows)
lose = [i for i, x in enumerate(rows) if x[2] > x[1]]   # S&P500이 더 남은 시작 달(1998-11~2001-01)


def chart(w, h, band=False):
    im = Image.new('RGB', (w, h), (12, 18, 32)); d = ImageDraw.Draw(im)
    L, T, R, B = w * 0.40, h * 0.06, w * 0.96, h * 0.56; lo, hi = min(rn.min(), rs.min()), max(rn.max(), rs.max())
    X = lambda k: L + (R - L) * k / (n - 1); Y = lambda y: B - (B - T) * (y - lo) / (hi - lo)
    for g in range(5): yy = T + (B - T) * g / 4; d.line([(L, yy), (R, yy)], fill=(38, 50, 70), width=3)
    if band: d.rectangle((X(lose[0]), T, X(lose[-1]), B), fill=(70, 34, 22))
    d.line([(L, Y(0)), (R, Y(0))], fill=(90, 100, 120), width=4)       # 배수 1(본전) 선
    d.line([(X(k), Y(rs[k])) for k in range(n)], fill=(110, 170, 240), width=10, joint='curve')
    d.line([(X(k), Y(rn[k])) for k in range(n)], fill=(240, 244, 250), width=10, joint='curve')
    return im


QUAD = [(285, 195), (1635, 189), (1629, 975), (276, 960)]   # 사진(1880×1253) 속 화면 네 귀


def person_mask(base):
    """화면 앞 사람(머리·셔츠)을 grabCut으로 남김."""
    a = np.asarray(base.convert('RGB'))[..., ::-1].copy(); m = np.full(a.shape[:2], cv2.GC_BGD, np.uint8)
    m[300:1253, 380:1080] = cv2.GC_PR_BGD
    m[330:1253, 430:1050] = cv2.GC_PR_FGD
    m[620:1100, 520:950] = cv2.GC_FGD; m[390:520, 650:800] = cv2.GC_FGD   # 셔츠 가운데·머리 가운데
    bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(a, m, None, bg, fg, 6, cv2.GC_INIT_WITH_MASK)
    k = np.where((m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    nl, lab, st, _ = cv2.connectedComponentsWithStats(k)
    if nl > 1: k = ((lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))) * 255).astype(np.uint8)
    k = cv2.morphologyEx(k, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))   # 구멍 메움
    k = cv2.erode(k, np.ones((9, 9), np.uint8))   # 가장자리 옛 화면 조각(봉·글자) 안 남게
    return Image.fromarray(k)


CAND = {
 'sn1_a': ('미국 지수 S&P500·나스닥100', ['아무 달에 사서 10년', '누가 더 남았을까?'], None),
 'sn1_b': ('미국 지수 S&P500·나스닥100', ['내가 산 달에 10년 묻었다면', '누가 더 남았을까?'], None),
 'sn1_a2': ('미국 지수 S&P500·나스닥100', ['아무 달에 사서 10년', '어느 쪽이 더 남았을까?'], None),   # 12/4 심사관 3/3 '누가=사람?' → '어느 쪽이'
 'sn1_c': ('미국 지수 S&P500·나스닥100', ['내가 산 달에 10년 묻었다면', '누가 더 남았을까?'], '내가 산 달'),
}
if __name__ == '__main__':
    raw = Image.open(os.path.join(M.H, 'back_screen_7567522.jpg')).convert('RGB')
    keep = person_mask(raw); keep.save(os.path.join(O, '_mask.png'))
    scr = TB.screen_paste(raw, chart(1600, 930).filter(ImageFilter.GaussianBlur(1.6)), QUAD, keep=keep)
    kw = dict(TB.KW); kw.pop('top', None); ya = 0.25; out = []
    for name, (top, big, hot) in CAND.items():
        k = sum(len(t.replace(' ', '')) for t in big); assert 16 <= k <= 24 and all(len(t.replace(' ', '')) <= 12 for t in big), (name, k)
        M.TOP, M.BIG = top, big; D.M = M; D.O = O; D.HOT = hot or '\0'
        im, g = TB.brighten(scr, 100); tmp = f'_tmp_{name}.jpg'; im.save(os.path.join(M.H, tmp), quality=95)
        D.make_hot(name + '.png', tmp, ya, **kw); os.remove(os.path.join(M.H, tmp))
        TB.write_lines(os.path.join(O, name + '.png'), top, big, hot)
        out.append(dict(file=name + '.png', top=top, big=big, hot=hot, gamma=g, luma=round(TB.luma(os.path.join(O, name + '.png')), 1)))
        print(out[-1])
    json.dump(dict(photo='https://www.pexels.com/photo/7567522/', license='https://www.pexels.com/license/', chart='10년 배수 시작 달 371번(assert 344·27)', items=out),
              open(os.path.join(O, 'credits.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
