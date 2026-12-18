# 선 그래프 끝 이름표 전후 시트(12/19, 코디 'LEV-1 future 판 이름표가 x축 끝 바깥에 붙음').
#   py -3.12 lineend_sheet.py <전 스틸 폴더> <후 스틸 폴더> [점선 견본 스틸]   → lineend_sheet.png
#   한 줄: 전(960) · 후(960) · 후 휴대폰 세로 크기(393×221) · 전후 다른 픽셀 수(8 넘게 다른 픽셀)
import os, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
B0, B1 = sys.argv[1], sys.argv[2]
DASH = sys.argv[3] if len(sys.argv) > 3 else None
FONT = 'C:/Windows/Fonts/malgunbd.ttf'
ROWS = [('LEV1_44_95.png', 'LEV-1 장면 44 future 판 — 이름표가 선 끝(2026-11-27) 옆으로'),
        ('LEV1_16_95.png', 'LEV-1 장면 16 — 선 끝 ≈ x축 끝(3.9px 차이): 그대로'),
        ('LEV1_3_95.png', 'LEV-1 장면 3 — 선 끝 ≈ x축 끝(2.6px 차이): 그대로'),
        ('BD1_51_95.png', 'BD-1 장면 51 — 선 끝 = x축 끝: 그대로'),
        ('BD1_52_95.png', 'BD-1 장면 52 — 선 끝 = x축 끝: 그대로')]
BIG, PH = (960, 540), (393, 221)
f1, f2 = ImageFont.truetype(FONT, 30), ImageFont.truetype(FONT, 22)
W = 30 + BIG[0] * 2 + 30 + PH[0] + 60
n = len(ROWS) + (1 if DASH else 0)
sheet = Image.new('RGB', (W, 80 + n * (70 + BIG[1] + 30)), '#ffffff'); dr = ImageDraw.Draw(sheet)
dr.text((30, 20), '선 그래프 끝 이름표 — 왼쪽 전 · 가운데 후 · 오른쪽 후의 휴대폰 세로 크기(가로 393pt)', font=f1, fill='#18191d')
y = 80
for fn, what in ROWS:
    a = Image.open(os.path.join(B0, fn)).convert('RGB'); b = Image.open(os.path.join(B1, fn)).convert('RGB')
    diff = int((np.asarray(ImageChops.difference(a, b)).max(axis=2) > 8).sum())
    dr.text((30, y), what, font=f1, fill='#18191d'); dr.text((30, y + 38), f'{fn} · 전후 다른 픽셀 {diff:,}개', font=f2, fill='#5c5c5c')
    sheet.paste(a.resize(BIG, Image.LANCZOS), (30, y + 70)); sheet.paste(b.resize(BIG, Image.LANCZOS), (30 + BIG[0] + 10, y + 70))
    dr.text((36, y + 76), '전', font=f1, fill='#ff5a00'); dr.text((46 + BIG[0], y + 76), '후', font=f1, fill='#ff5a00')
    x = 30 + BIG[0] * 2 + 40
    dr.rectangle([x - 6, y + 64, x + PH[0] + 6, y + 70 + PH[1] + 6], outline='#18191d', width=3)
    sheet.paste(b.resize(PH, Image.LANCZOS), (x, y + 70)); dr.text((x, y + 70 + PH[1] + 14), '후 · 휴대폰 세로 393pt', font=f2, fill='#8a909b')
    y += 70 + BIG[1] + 30
if DASH:
    d = Image.open(DASH).convert('RGB')
    dr.text((30, y), '견본: 같은 future 판에 shade.dash = true (편 props는 안 바꿈, 임시 사본으로 렌더)', font=f1, fill='#18191d')
    sheet.paste(d.resize(BIG, Image.LANCZOS), (30 + BIG[0] + 10, y + 70))
    x = 30 + BIG[0] * 2 + 40
    dr.rectangle([x - 6, y + 64, x + PH[0] + 6, y + 70 + PH[1] + 6], outline='#18191d', width=3)
    sheet.paste(d.resize(PH, Image.LANCZOS), (x, y + 70))
    y += 70 + BIG[1] + 30
sheet = sheet.crop((0, 0, W, y + 10))
out = os.path.join(HERE, 'lineend_sheet.png'); sheet.save(out, optimize=True); print('저장', out, sheet.size)
