# C-39 짝 판(visual 12/2) — 경쟁 5장 + 우리 두 판(지금·새)을 번호만 붙여 한 판에, 우리 두 판 자리를 바꾼 판 둘. 판 PNG는 경쟁 썸네일 포함이라 git add 금지(scratchpad에만).
import sys, glob
from PIL import Image, ImageDraw, ImageFont
a, b, compdir, outpre = sys.argv[1:5]
comp = sorted(glob.glob(compdir + '/*.jpg'))[:5]; font = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', 26); W, H = 412, 232
for k, (p1, p2, s1, s2) in enumerate([(a, b, 1, 5), (b, a, 1, 5)]):
    items = comp[:]; items.insert(s1, p1); items.insert(s2, p2)
    B = Image.new('RGB', (3 * W + 40, 3 * (H + 40) + 10), 'white'); d = ImageDraw.Draw(B)
    for i, p in enumerate(items):
        x = 10 + (i % 3) * (W + 10); y = 10 + (i // 3) * (H + 40)
        B.paste(Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS), (x, y)); d.text((x, y + H + 4), f'{i + 1}번', fill='black', font=font)
    B.save(f'{outpre}_{k + 1}.png'); print(outpre, k + 1, '지금' if k == 0 else '새', '=', s1 + 1, '번')
