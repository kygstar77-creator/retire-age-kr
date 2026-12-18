"""build_samples.py(PIL) 결과와 gfx 부품(Remotion) 스틸을 나란히 + 차이 수치. py -3.10 cmp_gfx.py"""
import os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFont
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__))
for pil, rem, out in (('a_bd1_after.png', 'gfx_out/gfx_a_f89.png', 'cmp_gfx_a.png'), ('b_lev1_after.png', 'gfx_out/gfx_b_f89.png', 'cmp_gfx_b.png')):
    a = Image.open(os.path.join(H, pil)).convert('L'); b = Image.open(os.path.join(H, rem)).convert('L')
    d = ImageChops.difference(a, b); hist = d.histogram(); n = a.size[0] * a.size[1]
    big = sum(hist[40:]) / n
    print(f'{out}: 크기 {a.size}/{b.size} · 평균 차 {sum(i * c for i, c in enumerate(hist)) / n:.2f}/255 · 40 넘게 다른 점 {big * 100:.2f}%')
    A = Image.open(os.path.join(H, pil)).convert('RGB').resize((960, 540)); B = Image.open(os.path.join(H, rem)).convert('RGB').resize((960, 540))
    im = Image.new('RGB', (1944, 604), 'white'); im.paste(A, (0, 64)); im.paste(B, (984, 64))
    dr = ImageDraw.Draw(im); F = ImageFont.truetype('C:/Windows/Fonts/NotoSansKR-VF.ttf', 28)
    dr.text((0, 14), 'build_samples.py (PIL)', font=F, fill='black'); dr.text((984, 14), 'gfx 부품 (Remotion, 끝 프레임)', font=F, fill='black')
    im.save(os.path.join(H, out))
