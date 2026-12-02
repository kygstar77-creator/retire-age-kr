# 12/2 PD 10:1x: 12/1 motion 교체 실사 6줄 비교 그림 다시 — 왼쪽 = 옛 그림의 경쟁 칸 그대로, 오른쪽 = 새 클립 2초 프레임
import subprocess, os, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
EP = os.path.dirname(os.path.abspath(__file__))
STOCK = os.path.normpath(os.path.join(EP, '..', '..', '..', '..', '..', 'video', 'public', 'bg', 'cc1', 'stock'))
F = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', 22)
ROWS_ALL = [('r33', '9057574', '5. 매달 얼마 · 고르게 들어온 돈 — 달력 날짜에 표시하는 손'),
        ('r35', '4818259', '5. 매달 얼마 · 생활비로 쓰신다면 — 장 본 채소를 장바구니에 옮기는 손'),
        ('r40', '5636967', '6. 세금 · 분배금 전부는 아님 — 놋쇠 저울'),
        ('r41', '6963965', '6. 세금 · 이자·배당 합 2천만원 — 계산기·공책에 적는 손'),
        ('r44', '6550134', '6. 세금 · ISA·IRP는 계산 밖 — 카드 서랍 여는 손'),
        ('r57', '6963965', '8. 끝 · 계산기 안내·구독 — 계산기·공책에 적는 손')]
import sys
ROWS = [x for x in ROWS_ALL if len(sys.argv) < 2 or x[0] in sys.argv[1:]]
for r, clip, lab in ROWS:
    old = Image.open(os.path.join(EP, r + '.jpg')).convert('RGB')
    fr = os.path.join(EP, f'_{clip}.png')
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-ss', '2', '-i', os.path.join(STOCK, clip + '.mp4'), '-frames:v', '1', fr], check=True)
    im = Image.open(fr).convert('RGB')
    W, H = 940, 530
    s = max(W / im.width, H / im.height); im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1))
    l, t = (im.width - W) // 2, (im.height - H) // 2; im = im.crop((l, t, l + W, t + H))
    out = old.copy(); d = ImageDraw.Draw(out)
    d.rectangle((962, 0, old.width, old.height), fill=(250, 249, 246))
    d.text((980, 18), '우리 · ' + lab, font=F, fill=(40, 40, 40))
    out.paste(im, (970, 56)); out.save(os.path.join(EP, r + '_1202.jpg'), quality=88); os.remove(fr)
    print(r, 'ok')
