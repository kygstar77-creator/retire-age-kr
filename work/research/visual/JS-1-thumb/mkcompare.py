# JS-1 경쟁 5(ep/JS-1/raw/toc_search_1209.json 조회÷구독 상위 중 전세·월세 주제) + 우리 클릭률 상위 3 + 시안 2 비교판 · 위 55% 밝기
from PIL import Image, ImageDraw, ImageFont, ImageStat
import glob, os
E = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\research\longform\ep'
cs = sorted(glob.glob('comp/c_*.jpg'))
ours = [os.path.join(E, 'SQ-1', 'thumb_sq1_b2.png'), os.path.join(E, 'N-3', 'thumb_n3n_c2.png'), os.path.join(E, 'H-6', 'thumb_h6_n3.png')] + ["js1_a.png", "js1_b.png", "js1_c.png"]
F = ImageFont.truetype(r'C:\Windows\Fonts\malgun.ttf', 16)
c = Image.new('RGB', (412 * 4 + 50, (232 + 26) * 3 + 10), 'white'); d = ImageDraw.Draw(c)
rows = []
for i, p in enumerate(cs + ours):
    im = Image.open(p).convert('RGB').resize((1280, 720))
    if p in cs:  # hqdefault 4:3 레터박스 자르기
        bb = Image.open(p).convert('L').point(lambda v: 255 if v > 16 else 0).getbbox()
        if bb: im = Image.open(p).convert('RGB').crop(bb).resize((1280, 720))
    top = ImageStat.Stat(im.crop((0, 0, 1280, 396)).convert('L')).mean[0]
    rows.append((('경쟁 ' if p in cs else '우리 ') + os.path.basename(p), round(top)))
    x = (i % 4) * 422; y = (i // 4) * 258
    c.paste(im.resize((412, 232)), (x, y + 24))
    d.text((x, y + 2), f'{rows[-1][0]} · 위55% 밝기 {rows[-1][1]}', fill='black', font=F)
c.save('compare.png')
for r in rows: print(*r)
