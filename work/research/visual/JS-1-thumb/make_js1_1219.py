# JS-1 썸네일 2차 — visual 2026-12-19. youtube-loop 12/18 18:48 요청: 큰 글 '내렸다는 구도 있는데'의 '구도'가 構圖로 읽힘 3/3
#   → '어느 구는 내렸다는데'(대본 0장 '어느 구는 내렸다는 말도'와 같은 말, youtube-loop 후보 1) · 둘째 줄 그대로
#   같이: 어둡다 3/3 → js1_e는 맑은 하늘 같은 단지 사진(Pexels 41136598)으로 밝게 · 벽 단지 이름·건설사 표시 지움
#   꼴·글꼴·자리는 make_js1.py 그대로(N-2 thumb_A, 큰 글 아래 40~45% C-02)
import os, sys, importlib
from PIL import Image, ImageFilter, ImageStat
sys.stdout.reconfigure(encoding='utf-8')
O = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(O); sys.path.insert(0, V)
import thumb_base as TB
sys.path.insert(0, os.path.join(V, 'CC-1-thumb')); M = importlib.import_module('make_cc1'); sys.path.pop(0)
M.H = os.path.join(O, 'photo'); M.O = O; M.PILL = None
TITLE = '서울 아파트 전세 재계약 앞두고 있다면, 1년 사이 같은 단지 전셋값은 어떻게 됐을까?'
TOP = '서울 아파트 전세 · 같은 아파트 같은 넓이'
BIG = ['어느 구는 내렸다는데', '우리 단지 전셋값은?']

# 41136598 벽 '후곡 906 롯데' 지우기(41136594 clean_sign.py와 같은 방법)
src = os.path.join(M.H, 'apt_day_clean_41136598.jpg')
if not os.path.exists(src):
    im = Image.open(os.path.join(M.H, 'apt_day_41136598.jpg')).convert('RGB')
    def fill(box, ref):
        c = tuple(int(v) for v in ImageStat.Stat(im.crop(ref)).median)
        im.paste(Image.new('RGB', (box[2]-box[0], box[3]-box[1]), c), box[:2])
        reg = im.crop((box[0]-6, box[1]-6, box[2]+6, box[3]+6)).filter(ImageFilter.GaussianBlur(3))
        im.paste(reg, (box[0]-6, box[1]-6))
    fill((352, 492, 438, 630), (352, 640, 438, 700))
    im.save(src, quality=95)

CAND = {'js1_d': ('goyang_clean_41136594.jpg', 0.45, 100),
        'js1_e': ('apt_day_clean_41136598.jpg', 0.30, 110)}
tw = set(TITLE.replace(',', ' ').replace('?', ' ').split())
kw = dict(TB.KW); kw.pop('top', None); kw['tshade'] = (400, 170)
assert '평균' not in ''.join(BIG) + TOP and '구도' not in ''.join(BIG)
k = sum(len(t.replace(' ', '')) for t in BIG)
assert 16 <= k <= 24 and all(len(t.replace(' ', '')) <= 12 for t in BIG), k
words = ' '.join(BIG).replace('?', '').split(); ov = sum(w in tw for w in words) / len(words)
assert ov < 0.8, ov
for name, (pic, ya, br) in CAND.items():
    im, g = TB.brighten(Image.open(os.path.join(M.H, pic)).convert('RGB'), br); im.save(os.path.join(M.H, '_t.jpg'), quality=95)
    M.TOP, M.BIG = TOP, BIG
    M.make(name + '.png', '_t.jpg', ya, top_size=150, **kw)
    TB.write_lines(os.path.join(O, name + '.png'), TOP, BIG, None)
    print(name, k, f'제목 겹침 {ov:.0%}', 'luma', round(TB.luma(os.path.join(O, name + '.png')), 1))
os.remove(os.path.join(M.H, '_t.jpg'))
