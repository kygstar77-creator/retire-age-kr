# 롱폼 썸네일 후보 그리기 — 2026-12-03. 문구는 gen/yt/meta.py가 갈래(optimize yt_thumb)마다 만들고, 그림은 우리 채널 꼴 그대로 그린다.
#   꼴 = research/visual/CC-1-thumb/make_cc1.py(photo·shade·fit·f) + research/visual/thumb_base.py(KW·brighten·write_lines) — 새 꼴을 짓지 않는다.
#   registry 적용값을 코드로 잰다(못 지키면 problems에 적고 meta.py가 그 후보를 뺀다):
#     C-02 큰 글 아래 40~45%·두 줄 / C-13 첫 줄 흰·둘째 줄 주황 / C-35 줄마다 화면 폭 85~95% / make_cc1 큰 글 줄당 12자·합 24자(공백 빼고)
#     + 잘림(글자 상자가 1920×1080 밖) · 겹침(위 흰 줄과 큰 글, 큰 글 두 줄끼리)
#   저장: 1280×720 png(answer/72431: 16:9·폭 640 이상·JPG/PNG·50MB 이하) + 412·168 축소본(피드·검색 크기 눈 검사용) + <png>.lines.json(ytlong이 meta와 대조)
import importlib, math, os, sys
from PIL import Image, ImageDraw
YT = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(os.path.dirname(YT))
VIS = os.path.join(WORK, 'research', 'visual')
sys.path.insert(0, VIS); import thumb_base as TB
sys.path.insert(0, os.path.join(VIS, 'CC-1-thumb')); M = importlib.import_module('make_cc1'); sys.path.pop(0)
TARGET = 0.90                  # C-35 85~95%의 가운데 — 줄마다 이 폭에 맞춘 뒤 높이 한도(C-02 45%)로 줄어들면 잼에 남는다
WMIN, WMAX = 0.85, 0.95        # C-35
HMAX = 0.45                    # C-02 '아래 40~45%'의 위 끝(make_cc1 hmax 기본값과 같음)
MAXCH, MAXSUM = 12, 24         # make_cc1.py assert(큰 글 줄당 12자·합 24자, 공백 빼고)


def text_rules(top, big):
    p = []
    if len(big) != 2: p.append('C-02 큰 글 두 줄 아님')
    if any(len(t.replace(' ', '')) > MAXCH for t in big): p.append(f'큰 글 한 줄 {MAXCH}자 넘음(make_cc1)')
    if sum(len(t.replace(' ', '')) for t in big) > MAXSUM: p.append(f'큰 글 합 {MAXSUM}자 넘음(make_cc1)')
    if not top.strip(): p.append('위 흰 줄 없음')
    return p


def _lum(rgb):
    """WCAG 2.x 상대 휘도(sRGB 선형화)."""
    c = [v / 255 for v in rgb[:3]]; c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(im, xy, text, font, fill):
    """C-13 '글자-배경 대비 3:1 이상'(WCAG 큰 글) — 글자 바로 바깥 둘레(MaxFilter 5px − 글자 칠)의 평균 휘도 대 글자색.
    C-14대로 테두리가 대비를 맞추는 수단이면 둘레는 테두리 색이 된다 → 테두리가 빠지거나 얇아지면 사진이 둘레로 들어와 대비가 떨어진다."""
    import numpy as np
    from PIL import ImageFilter
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).text(xy, text, font=font, fill=255)
    fm = np.asarray(m) > 0; r = (np.asarray(m.filter(ImageFilter.MaxFilter(5))) > 0) & ~fm
    a = np.asarray(im.convert('RGB'), dtype=np.float64) / 255
    if not r.any(): return None
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4); L = (lin @ np.array([0.2126, 0.7152, 0.0722]))[r].mean()
    l1, l2 = sorted((_lum(fill), L), reverse=True)
    return round(float((l1 + 0.05) / (l2 + 0.05)), 2)


def char_range():
    """C-02(두 줄 합 높이 ≤ 화면 45%)와 C-35(줄 폭 85~95%)를 함께 지키는 줄당 글자 수(공백 빼고) — 새 기준이 아니라 두 적용값에서 나오는 셈.
    줄 높이 한도 s = 1080×0.45 ÷ (2×줄 간격 1.10) → 그 크기에서 한글 한 자 폭(NotoSansKR-Black '가')으로 85%·95% 폭을 나눈다."""
    from PIL import ImageDraw as D
    s = int(M.HH * HMAX / (2 * 1.10))
    wch = D.Draw(Image.new('RGB', (10, 10))).textlength('가', font=M.f(s, 'black'))
    lo = math.ceil(M.W * WMIN / wch); hi = min(MAXCH, math.floor(M.W * WMAX / wch))
    return lo, hi


def photos(ep):
    """배경 사진: research/visual/<편>-thumb/photo/*.jpg(출처 sources.json이 있는 것) → 없으면 ep bg_used.json에서 가장 많이 쓴 실사 영상 가운데 한 장."""
    d = os.path.join(VIS, f'{ep}-thumb', 'photo')
    got = sorted(os.path.join(d, f) for f in os.listdir(d) if f.lower().endswith(('.jpg', '.jpeg', '.png'))) if os.path.isdir(d) else []
    if got: return got, os.path.join(d, 'sources.json')
    import json, subprocess
    bu = os.path.join(WORK, 'research', 'longform', 'ep', ep, 'bg_used.json')
    if not os.path.exists(bu): return [], None
    b = sorted(json.load(open(bu, encoding='utf-8')), key=lambda x: -(x.get('used') or 0))
    out = []
    for x in b[:3]:
        src = os.path.join(WORK, 'video', 'public', x['file'])
        if not os.path.exists(src): continue
        dst = os.path.join(YT, 'out', ep, 'bg_' + x['id'] + '.jpg'); os.makedirs(os.path.dirname(dst), exist_ok=True)
        if not os.path.exists(dst):
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '2', '-i', src, '-frames:v', '1', dst], check=False)
        if os.path.exists(dst): out.append(dst)
    return out, bu


def render(out_png, photo, top, big, hot=None, ya=0.5):
    """make_cc1.make·NDX-1 make_hot과 같은 순서로 그리고 잰다. 돌려줌: dict(widths, height, sizes, boxes, problems)."""
    W, HH, X0 = M.W, M.HH, M.X0
    kw = dict(TB.KW); band, tshade, sw, tsw = kw['band'], kw['tshade'], kw['sw'], kw['tsw']
    base, gamma = TB.brighten(Image.open(photo).convert('RGB'))
    tmp = out_png + '.bg.jpg'; base.save(tmp, quality=95)
    try: im = M.photo(tmp, y_anchor=ya)
    finally: os.remove(tmp)
    d0 = ImageDraw.Draw(im)
    sizes = [M.fit(d0, t, 320, 'black', maxw=int(W * TARGET)) for t in big]
    ls = 1.10; hb = sum(int(s * ls) for s in sizes)
    if hb > HH * HMAX: k = HH * HMAX / hb; sizes = [int(s * k) for s in sizes]; hb = sum(int(s * ls) for s in sizes)
    y = HH - 30 - hb
    ts = M.fit(d0, top, 104, '700', maxw=int(W * 0.88))
    im = M.shade(im, max(0, y - 160), HH, band); im = M.shade(im, 0, tshade[0], tshade[1], top=True); d = ImageDraw.Draw(im)
    boxes = [d.textbbox((X0, 36), top, font=M.f(ts, '700'), stroke_width=tsw)]
    d.text((X0, 36), top, font=M.f(ts, '700'), fill=M.WHITE, stroke_width=tsw, stroke_fill=M.INK)
    drawn = [((X0, 36), top, M.f(ts, '700'), M.WHITE)]
    for k, (t, s) in enumerate(zip(big, sizes)):
        fnt = M.f(s, 'black'); yy = y - int(s * 0.12)
        boxes.append(d.textbbox((X0, yy), t, font=fnt, stroke_width=sw))
        d.text((X0, yy), t, font=fnt, fill=M.WHITE if k == 0 else M.ORANGE, stroke_width=sw, stroke_fill=M.INK)   # C-13
        drawn.append(((X0, yy), t, fnt, M.WHITE if k == 0 else M.ORANGE))
        if k == 0 and hot and hot in t:
            x = X0 + d.textlength(t[:t.index(hot)], font=fnt)
            d.text((x, yy), hot, font=fnt, fill=M.ORANGE, stroke_width=sw, stroke_fill=M.INK)
        y += int(s * ls)
    cr = [contrast(im, *x) for x in drawn]   # 덧칠(hot)은 같은 테두리·같은 주황이라 줄 단위로 잰다
    sm = im.resize((1280, 720), Image.LANCZOS); sm.save(out_png)
    for p in (412, 168): sm.resize((p, p * 9 // 16), Image.LANCZOS).save(out_png.replace('.png', f'_{p}.png'))
    TB.write_lines(out_png, top, big, hot, by='gen/yt/thumb.py')
    widths = [round((b[2] - b[0]) / W, 3) for b in boxes[1:]]
    prob = text_rules(top, big)
    for i, b in enumerate(boxes):
        if b[0] < 0 or b[1] < 0 or b[2] > W or b[3] > HH: prob.append(f'잘림: 글자 상자 {i} {b} 가 화면 밖')
    for i in range(len(boxes) - 1):
        if boxes[i][3] > boxes[i + 1][1]: prob.append(f'겹침: 글자 상자 {i}·{i + 1} 세로로 {boxes[i][3] - boxes[i + 1][1]}px')
    for i, w in enumerate(widths):
        if not WMIN <= w <= WMAX: prob.append(f'C-35 큰 글 {i + 1}줄 폭 {w:.0%}(85~95% 밖)')
    for i, c in enumerate(cr):
        if c is not None and c < 3: prob.append(f'C-13 대비 {c}:1 < 3:1 (글자 상자 {i})')
    big_top = min(b[1] for b in boxes[1:]) / HH
    if big_top < 1 - HMAX - 0.02: prob.append(f'C-02 큰 글이 아래 {1 - big_top:.0%}까지 올라옴')
    return dict(png=os.path.basename(out_png), photo=photo, gamma=gamma, top_px=ts, sizes=sizes, widths=widths,
                big_area=round(1 - big_top, 3), boxes=boxes, contrast=cr, luma=round(TB.luma(out_png), 1), problems=prob)
