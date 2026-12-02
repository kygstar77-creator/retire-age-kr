"""B-58a 쇼츠 표지 7장(우리 2·남 5) 위 40%에 1% 눈금 — 글자 줄 높이 픽셀로 재기 위한 판 (visual 2026-12-02)"""
import glob, os
from PIL import Image, ImageDraw, ImageFont
F = ImageFont.truetype(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'fonts', 'NotoSansKR-Black.ttf'), 22)
ids = ['VCOVO7ZSnMw', '_vxpi4wTGl8', 'MgF0kj6aD8g', '9GamGGUL5OU', 'yE-Zi3b5E90', 'FmPf9TuhCIk', 'IXJrvRpTlrc']
tiles = []
for i in ids:
    im = Image.open(f'raw/oar2_{i}.jpg').convert('RGB').resize((540, 960)); im = im.crop((0, 0, 540, 432))   # 위 45%
    d = ImageDraw.Draw(im)
    for p in range(0, 46):
        y = round(960 * p / 100); w = 40 if p % 5 == 0 else 14
        d.line([(0, y), (w, y)], fill=(255, 0, 255), width=2)
        if p % 5 == 0: d.text((44, y - 11), f'{p}', font=F, fill=(255, 0, 255))
    d.text((300, 400), i, font=F, fill=(0, 255, 0)); tiles.append(im)
sheet = Image.new('RGB', (540 * 4, 432 * 2), (30, 30, 30))
for k, t in enumerate(tiles): sheet.paste(t, ((k % 4) * 540, (k // 4) * 432))
sheet.save('ruler7.png'); print('ruler7.png')
