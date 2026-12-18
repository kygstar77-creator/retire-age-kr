# 세로 막대(BarV) 그래프 칸 채움 전후 시트(12/19, 코디 'LEV-1 두 줄 제목 아래 막대가 얇은 띠').
#   py -3.12 barfill_sheet.py <전 스틸 폴더> <후 스틸 폴더>   → barfill_sheet.png
#   한 줄: 전(960) · 후(960) · 후 휴대폰 세로 크기(393×221) · 작은 막대 높이(px, 식으로 계산)
import os, sys, json
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
B0, B1 = sys.argv[1], sys.argv[2]
FONT = 'C:/Windows/Fonts/malgunbd.ttf'
SCENES = [2, 8, 11, 20, 25, 28, 31, 33]   # LEV-1 barv 장면 전부
P = json.load(open(os.path.join(HERE, '..', '..', '..', 'video', 'lev1.json'), encoding='utf-8'))

def geo(d, new):   # Bars.tsx BarV 세로 자리(가로판, 글자 기본 크기)와 같은 식
    b = d['barv']; cols = b['cols']; mx = b['max']; note = bool(b.get('note'))
    n = lambda x: len(x) if isinstance(x, list) else (1 if x else 0)
    py0 = max(330, 186 + (max(1, n(d['title'])) - 1) * 124 + 88 + (max(1, n(d.get('sub'))) - 1) * 70 + 44)
    sub = any(c.get('sub') for c in cols)
    if not new: return py0 + 64, 800 - (128 if sub else 62) - 29 - (44 if note else 0)
    y1 = 862 - 6 - ((62 + 29 + 68) if sub else 91) - (70 if note else 0)
    vmax = max(c['v'] for c in cols)
    return max(py0 + 24, y1 - (y1 - (py0 + 64)) * mx / vmax), y1

BIG, PH = (960, 540), (393, 221)
f1, f2 = ImageFont.truetype(FONT, 30), ImageFont.truetype(FONT, 22)
W = 30 + BIG[0] * 2 + 30 + PH[0] + 60
sheet = Image.new('RGB', (W, 80 + len(SCENES) * (70 + BIG[1] + 30)), '#ffffff'); dr = ImageDraw.Draw(sheet)
dr.text((30, 20), 'LEV-1 세로 막대 — 왼쪽 전 · 가운데 후 · 오른쪽 후의 휴대폰 세로 크기(가로 393pt)', font=f1, fill='#18191d')
y = 80
for i in SCENES:
    fn = f'LEV1_{i}_90.png'; d = P['scenes'][i]['data']; b = d['barv']
    sm = min(c['v'] for c in b['cols'] if c['v'] > 0)
    (a0, a1), (n0, n1) = geo(d, False), geo(d, True)
    t = ' / '.join(d['title']) if isinstance(d['title'], list) else d['title']
    dr.text((30, y), f'장면 {i} · {t}', font=f1, fill='#18191d')
    dr.text((30, y + 38), f'막대 칸 {a1 - a0:.0f} → {n1 - n0:.0f}px · 가장 작은 막대({sm:g}) {sm / b["max"] * (a1 - a0):.1f} → {sm / b["max"] * (n1 - n0):.1f}px', font=f2, fill='#5c5c5c')
    im0 = Image.open(os.path.join(B0, fn)).convert('RGB'); im1 = Image.open(os.path.join(B1, fn)).convert('RGB')
    sheet.paste(im0.resize(BIG, Image.LANCZOS), (30, y + 70)); sheet.paste(im1.resize(BIG, Image.LANCZOS), (30 + BIG[0] + 10, y + 70))
    dr.text((36, y + 76), '전', font=f1, fill='#ff5a00'); dr.text((46 + BIG[0], y + 76), '후', font=f1, fill='#ff5a00')
    x = 30 + BIG[0] * 2 + 40
    dr.rectangle([x - 6, y + 64, x + PH[0] + 6, y + 70 + PH[1] + 6], outline='#18191d', width=3)
    sheet.paste(im1.resize(PH, Image.LANCZOS), (x, y + 70)); dr.text((x, y + 70 + PH[1] + 14), '후 · 휴대폰 세로 393pt', font=f2, fill='#8a909b')
    y += 70 + BIG[1] + 30
sheet = sheet.crop((0, 0, W, y + 10))
out = os.path.join(HERE, 'barfill_sheet.png'); sheet.save(out, optimize=True); print('저장', out, sheet.size)
