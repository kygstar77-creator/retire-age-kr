# NDX-1 썸네일 d판 — visual 2026-12-02 09시. benchmark-loop 12/2 [지시] 두 줄(longform/thumb-gap-1202.md ②-1위·2위)
#   d1 = b2 + 큰 흰 줄 안 '35번'만 주황(색 추가 없음 — 남 7/10 줄 안 핵심 낱말 색)
#   d2 = b2 + 노트북 화면을 우리 나스닥100 1986-01-02~ 일별 종가 선으로(로그 축, 10% 넘게 빠진 구간만 붉게, 글자·숫자 0 — SQ-1 b2 꼴)
#   d3 = d1 + d2
#   사진·문구·꼴은 b2 그대로(make_ndx1.py b2, Pexels 6801647). 선 값은 fred_NASDAQ100_1127.csv에서 다시 세고 facts.txt '35번'과 assert.
import os, sys, csv, math, importlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.stdout.reconfigure(encoding='utf-8')
O = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(O); RES = os.path.dirname(V); sys.path.insert(0, V)
import thumb_base as TB
sys.path.insert(0, os.path.join(V, 'CC-1-thumb')); M = importlib.import_module('make_cc1'); sys.path.pop(0)
M.H = os.path.join(O, 'photo'); M.O = O; M.PILL = None
M.TOP = '나스닥100 · 1986년부터 40년'
M.BIG = ['고점에 물렸던 하락 35번', '언제 본전 됐나?']
HOT = '35번'   # 흰 줄 안 주황 낱말
EP = os.path.join(RES, 'longform', 'ep', 'NDX-1')
fx = open(os.path.join(EP, 'facts.txt'), encoding='utf-8').read()
assert '1986~2026 35번(끝난 34)' in fx

# ── 우리 선: FRED NASDAQ100 일별 종가 ──
rows = [(r['observation_date'], float(r['NASDAQ100'])) for r in csv.DictReader(open(os.path.join(EP, 'fred_NASDAQ100_1127.csv'), encoding='utf-8')) if r['NASDAQ100'] not in ('.', '')]
rows = [r for r in rows if r[0] <= '2026-11-20']   # facts 기준일(11/20 종가)과 맞춤
v = np.array([x for _, x in rows]); peak = np.maximum.accumulate(v)
eps, i, n = [], 0, len(v)   # 하락 한 번 = 고점 → 10% 넘게 빠짐 → 그 고점 종가 다시 넘은 날
while i < n:
    if v[i] < peak[i] * 0.9:
        p = int(np.where(v[:i + 1] == peak[i])[0][-1]); j = i
        while j < n and v[j] < peak[i]: j += 1
        eps.append((p, j)); i = j
    else: i += 1
assert len(eps) == 35 and eps[-1][1] == n, f'하락 {len(eps)}번 — facts 35번(끝난 34)과 다름'


def chart(w, h):
    im = Image.new('RGB', (w, h), (13, 20, 34)); d = ImageDraw.Draw(im)
    L, T, R, B = w * 0.06, h * 0.44, w * 0.94, h * 0.90; lv = np.log(v); lo, hi = lv.min(), lv.max()   # 화면 위 약 35%는 사진 밖·흰 줄 뒤라 선을 아래 칸에
    X = lambda k: L + (R - L) * k / (n - 1); Y = lambda y: B - (B - T) * (y - lo) / (hi - lo)
    for g in range(5): yy = T + (B - T) * g / 4; d.line([(L, yy), (R, yy)], fill=(40, 52, 72), width=3)
    for p, j in eps: d.rectangle((X(p), T, X(min(j, n - 1)), B), fill=(58, 30, 40))
    step = max(1, n // 1400); pts = [(X(k), Y(lv[k])) for k in range(0, n, step)] + [(X(n - 1), Y(lv[-1]))]
    d.line(pts, fill=(235, 240, 248), width=9, joint='curve')
    return im


QUAD = [(596, -40), (1560, -40), (1532, 530), (604, 506)]   # 사진(1812×1300) 속 노트북 화면 네 귀(왼위·오위·오아래·왼아래), 위는 잘림


def make_hot(out, pic, ya, band=235, tshade=(380, 210), targets=(0.86, 0.80), ls=1.10, hmax=0.45, top_size=104, sw=6, tsw=5, **_):
    """make_cc1.make와 같은 자리·크기 + 첫 줄 안 HOT만 주황."""
    from PIL import ImageDraw as D
    im = M.photo(pic, y_anchor=ya); d0 = D.Draw(im); W, HH, X0 = M.W, M.HH, M.X0
    sizes = [M.fit(d0, t, 320, 'black', maxw=int(W * tg)) for t, tg in zip(M.BIG, targets)]
    hb = sum(int(s * ls) for s in sizes)
    if hb > HH * hmax: k = HH * hmax / hb; sizes = [int(s * k) for s in sizes]; hb = sum(int(s * ls) for s in sizes)
    y = HH - 30 - hb; ts = M.fit(d0, M.TOP, top_size, '700', maxw=int(W * 0.88))
    im = M.shade(im, max(0, y - 160), HH, band); im = M.shade(im, 0, tshade[0], tshade[1], top=True); d = D.Draw(im)
    d.text((X0, 36), M.TOP, font=M.f(ts, '700'), fill=M.WHITE, stroke_width=tsw, stroke_fill=M.INK)
    for k, (t, s) in enumerate(zip(M.BIG, sizes)):
        fnt = M.f(s, 'black'); yy = y - int(s * 0.12)
        d.text((X0, yy), t, font=fnt, fill=M.WHITE if k == 0 else M.ORANGE, stroke_width=sw, stroke_fill=M.INK)
        if k == 0 and HOT in t:
            x = X0 + d.textlength(t[:t.index(HOT)], font=fnt)
            d.text((x, yy), HOT, font=fnt, fill=M.ORANGE, stroke_width=sw, stroke_fill=M.INK)
        y += int(s * ls)
    sm = im.resize((1280, 720), Image.LANCZOS); sm.save(os.path.join(O, out))
    for p in (412, 168): sm.resize((p, p * 9 // 16), Image.LANCZOS).save(os.path.join(O, out.replace('.png', f'_{p}.png')))
    TB.write_lines(os.path.join(O, out), M.TOP, M.BIG, HOT)     # 12/2: 그림 글자 기록 → ytlong이 meta와 대조


if __name__ == '__main__':
    import json
    kw = dict(TB.KW); kw.pop('top', None); ya = 0.55
    raw = Image.open(os.path.join(M.H, 'ndx_hands_wait.jpg')).convert('RGB')
    scr = TB.screen_paste(raw, chart(1600, 1000).filter(ImageFilter.GaussianBlur(2.2)), QUAD)
    res = []
    for name, base, hot in (('ndx1_d1.png', raw, True), ('ndx1_d2.png', scr, False), ('ndx1_d3.png', scr, True)):
        im, g = TB.brighten(base, 100); tmp = f'_tmp_{name}.jpg'; im.save(os.path.join(M.H, tmp), quality=95)
        (make_hot if hot else M.make)(name, tmp, ya, **kw); os.remove(os.path.join(M.H, tmp))
        a = np.asarray(Image.open(os.path.join(O, name)).convert('HSV').resize((640, 360))).astype(float)
        res.append(dict(file=name, gamma=g, luma=round(TB.luma(os.path.join(O, name)), 1), sat=round(float(a[..., 1].mean()) / 255 * 100, 1)))
        print(res[-1])
    json.dump(dict(top=M.TOP, big=M.BIG, hot=HOT, photo='https://www.pexels.com/photo/6801647/', license='https://www.pexels.com/license/',
                   chart='FRED NASDAQ100 1986-01-02~2026-11-20 일별 종가, 로그 축, 10% 넘은 하락 35구간 붉은 바탕, 글자 0', items=res),
              open(os.path.join(O, 'credits_d.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
