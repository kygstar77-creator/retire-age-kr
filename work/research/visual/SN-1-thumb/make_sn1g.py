# SN-1 썸네일 2차 — visual 2026-12-08. 12/4 피드 판 우리 0/9('등만 보이고 어둡다' 2/3, 위55% 밝기 60 vs 경쟁 중앙 80) 고치기.
#   같은 사진(Pexels 7567522)·같은 계산 선(make_sn1 rows, 371·344·27 assert) — 바꾼 것은 화면만:
#   g = 화면을 밝은 판(영상 SN-1 종이 판과 같은 색 뜻: 나스닥100 주황·S&P500 짙은 회색) + 선 굵게
#   h = g + 선 끝에 지수 이름 큰 글(큰 글 두 줄은 12자 한도라 지수 이름을 못 넣음 → 화면 안에)
#   큰 글은 sn1_a2 그대로('아무 달에 사서 10년 / 어느 쪽이 더 남았을까?', 12/4 심사관 '누가=사람' 고침).
import os, sys, json
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.stdout.reconfigure(encoding='utf-8')
O = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, O)
import make_sn1 as S
TB, M, D = S.TB, S.M, S.D
FONT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(O)))), 'work', 'fonts', 'pd700.ttf')
OR, GR, BG = (255, 90, 0), (58, 62, 70), (236, 238, 241)


def chart(w, h, label=False):
    im = Image.new('RGB', (w, h), BG); d = ImageDraw.Draw(im); rn, rs, n = S.rn, S.rs, S.n
    L, T, R, B = w * 0.40, h * 0.07, w * (0.70 if label else 0.96), h * 0.58; lo, hi = min(rn.min(), rs.min()), max(rn.max(), rs.max())
    X = lambda k: L + (R - L) * k / (n - 1); Y = lambda y: B - (B - T) * (y - lo) / (hi - lo)
    for g in range(5): yy = T + (B - T) * g / 4; d.line([(L, yy), (R, yy)], fill=(214, 218, 224), width=3)
    d.line([(L, Y(0)), (R, Y(0))], fill=(170, 176, 186), width=4)       # 배수 1(본전) 선
    d.line([(X(k), Y(rs[k])) for k in range(n)], fill=GR, width=16, joint='curve')
    d.line([(X(k), Y(rn[k])) for k in range(n)], fill=OR, width=16, joint='curve')
    if label:
        f = ImageFont.truetype(FONT, int(h * 0.085)); xe = R + w * 0.015
        yn, ys = Y(rn[-1]), Y(rs[-1])
        if abs(yn - ys) < h * 0.10: m = (yn + ys) / 2; yn, ys = (m - h * 0.055, m + h * 0.055) if yn < ys else (m + h * 0.055, m - h * 0.055)
        d.text((xe, yn), '나스닥100', font=f, fill=OR, anchor='lm'); d.text((xe, ys), 'S&P500', font=f, fill=GR, anchor='lm')
    return im


if __name__ == '__main__':
    raw = Image.open(os.path.join(M.H, 'back_screen_7567522.jpg')).convert('RGB')
    keep = S.person_mask(raw)
    kw = dict(TB.KW); kw.pop('top', None); ya = 0.25; out = []
    top, big = '미국 지수 S&P500·나스닥100', ['아무 달에 사서 10년', '어느 쪽이 더 남았을까?']
    k = sum(len(t.replace(' ', '')) for t in big); assert 16 <= k <= 24 and all(len(t.replace(' ', '')) <= 12 for t in big)
    for name, lab in (('sn1_g', False), ('sn1_h', True)):
        scr = TB.screen_paste(raw, chart(1600, 930, lab).filter(ImageFilter.GaussianBlur(1.2)), S.QUAD, keep=keep)
        M.TOP, M.BIG = top, big; D.M = M; D.O = O; D.HOT = '\0'
        im, g = TB.brighten(scr, 100); tmp = f'_tmp_{name}.jpg'; im.save(os.path.join(M.H, tmp), quality=95)
        D.make_hot(name + '.png', tmp, ya, **kw); os.remove(os.path.join(M.H, tmp))
        TB.write_lines(os.path.join(O, name + '.png'), top, big, None)
        from PIL import Image as I; import numpy as np
        a = np.asarray(I.open(os.path.join(O, name + '.png')).convert('RGB').resize((640, 360)).convert('L'))
        out.append(dict(file=name + '.png', top=top, big=big, gamma=g, luma=round(TB.luma(os.path.join(O, name + '.png')), 1), top55=round(float(np.median(a[:198])), 1)))
        print(out[-1])
    c = json.load(open(os.path.join(O, 'credits.json'), encoding='utf-8'))
    c['items'] = [x for x in c['items'] if x['file'] not in ('sn1_g.png', 'sn1_h.png')] + out
    json.dump(c, open(os.path.join(O, 'credits.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
