# 고양 사진(Pexels 41136594) 벽의 단지 이름·동 번호·건설사 표시와 상가 영문 간판을 지운다 — 실제 단지·상표가 썸네일에 안 보이게(서울 편인데 고양 단지 이름이 읽히면 사실 어긋남)
from PIL import Image, ImageFilter, ImageStat
import os
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'photo')
im = Image.open(os.path.join(H, 'goyang_aerial_41136594.jpg')).convert('RGB')
def fill(box, ref):
    c = tuple(int(v) for v in ImageStat.Stat(im.crop(ref)).median)
    patch = Image.new('RGB', (box[2]-box[0], box[3]-box[1]), c)
    im.paste(patch, box[:2])
    reg = im.crop((box[0]-6, box[1]-6, box[2]+6, box[3]+6)).filter(ImageFilter.GaussianBlur(3))
    im.paste(reg, (box[0]-6, box[1]-6))
fill((836, 425, 922, 525), (836, 530, 922, 560))   # 후곡 906 롯데
fill((524, 566, 572, 602), (524, 545, 572, 562))   # 왼쪽 아래 '후'
fill((928, 572, 1045, 602), (928, 604, 1045, 620)) # POLY MAGNET
im.save(os.path.join(H, 'goyang_clean_41136594.jpg'), quality=95)
im.crop((500, 100, 1100, 650)).save(os.path.join(os.path.dirname(H), '_z.jpg'))
