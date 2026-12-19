# 손품 쪽 넘김 순서 페이드 확인 시트(12/19, 코디 급건 'BD-1 프레임 7200 두 쪽 겹침').
#   py -3.12 pagefade_sheet.py <프레임 폴더>   → pagefade_sheet.png
#   한 줄에 쪽 바뀜 앞뒤 프레임을 나란히: 옛 쪽이 다 사라진 뒤 새 쪽이 나타나는지 본다.
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); D = sys.argv[1]
FONT = 'C:/Windows/Fonts/malgunbd.ttf'; f1, f2 = ImageFont.truetype(FONT, 30), ImageFont.truetype(FONT, 22)
ROWS = [('BD-1 장면 31 손품 · 쪽 바뀜 7195(C→B) — 옛 방식은 7200에서 두 쪽이 반씩 겹쳤다', 'BD1', [7194, 7196, 7198, 7200, 7202, 7204, 7206], (1000, 0, 1920, 1080)),
        ('LEV-1 장면 13 손품 · 쪽 바뀜 4013(1쪽→2쪽)', 'LEV1', [4012, 4015, 4017, 4019, 4022], (0, 0, 1920, 1080))]
TW = 340
rows = []
for what, cid, frs, box in ROWS:
    ims = [Image.open(os.path.join(D, f'{cid}_f{f}.png')).convert('RGB').crop(box) for f in frs]
    h = round(TW * (box[3] - box[1]) / (box[2] - box[0])); rows.append((what, frs, [im.resize((TW, h), Image.LANCZOS) for im in ims], h))
W = 30 + max(len(r[1]) for r in rows) * (TW + 10) + 20
sheet = Image.new('RGB', (W, 80 + sum(70 + r[3] + 40 for r in rows)), 'white'); dr = ImageDraw.Draw(sheet)
dr.text((30, 20), '손품 쪽 넘김 — 옛 쪽이 5프레임에 사라진 뒤 새 쪽이 5프레임에 나타난다(바뀜 전체 10프레임 그대로)', font=f1, fill='#18191d')
y = 80
for what, frs, ims, h in rows:
    dr.text((30, y), what, font=f1, fill='#18191d')
    for i, (f, im) in enumerate(zip(frs, ims)):
        x = 30 + i * (TW + 10); sheet.paste(im, (x, y + 50)); dr.text((x, y + 56 + h), f'프레임 {f}', font=f2, fill='#5c5c5c')
    y += 70 + h + 40
out = os.path.join(HERE, 'pagefade_sheet.png'); sheet.save(out, optimize=True); print('저장', out, sheet.size)
