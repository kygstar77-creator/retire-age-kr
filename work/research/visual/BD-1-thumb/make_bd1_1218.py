# BD-1 썸네일 12/18 채택안 — 공공누리 제1유형 사진(경기도, 샛별마을 항공) 위에 흰 글자 두 줄, 왼쪽 정렬, 주황은 띠 한 곳.
#   결론 숫자·막대 그림 없음(C-36, 코디 12/18 22:0x '답을 넌지시 보여 주는 것도 결론'). 글꼴 Pretendard 700(OFL).
#   py -3.12 work/research/visual/BD-1-thumb/make_bd1_1218.py  → bd1_j.png (+ .lines.json, 412·168 축소본)
import os, sys
from PIL import Image, ImageDraw, ImageFont
sys.stdout.reconfigure(encoding='utf-8')
O = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(O))
import thumb_base as TB
WORK = os.path.normpath(os.path.join(O, '..', '..', '..'))
PHOTO = os.path.join(WORK, 'video', 'public', 'bg', 'bd1', 'photo', 'p01_saetbyeol_aerial.jpg')
FONT = os.path.join(WORK, 'video', 'public', 'fonts', 'pd700.ttf')
TOP = '분당 재건축, 국토부 실거래'
BIG = ['선도지구 단지,', '정말 더 올랐을까']
ACC, W, H, L = (255, 90, 0), 1280, 720, 72


def make(name='bd1_j.png', ya=0.55, xa=0.62):
    im = Image.open(PHOTO).convert('RGB')
    s = max(W / im.width, H / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x0 = round((im.width - W) * xa); y0 = round((im.height - H) * ya); im = im.crop((x0, y0, x0 + W, y0 + H))
    # 왼쪽 글자 자리만 어둡게(흰 글자 대비) — 오른쪽 단지는 그대로
    sh = Image.new('L', (W, H))
    px = sh.load()
    for x in range(W):
        a = int(200 * min(1.0, max(0.0, (1080 - x) / 420)))
        for y in range(H): px[x, y] = a
    im = Image.composite(Image.new('RGB', (W, H), (14, 14, 14)), im, sh)
    d = ImageDraw.Draw(im)
    ft, fb = ImageFont.truetype(FONT, 46), ImageFont.truetype(FONT, 112)
    d.rectangle([L, 196, L + 64, 205], fill=ACC)
    d.text((L, 270), TOP, font=ft, fill=(255, 255, 255), anchor='ls')
    for i, t in enumerate(BIG): d.text((L, 420 + i * 132), t, font=fb, fill=(255, 255, 255), anchor='ls')
    p = os.path.join(O, name); im.save(p)
    for w in (412, 168): im.resize((w, round(w * H / W)), Image.LANCZOS).save(p.replace('.png', f'_{w}.png'))
    TB.write_lines(p, TOP, BIG, None)
    return p


if __name__ == '__main__':
    print(make())
