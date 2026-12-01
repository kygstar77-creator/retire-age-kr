# MD-1 본안 시안 c — visual 2026-12-01 17시. 문구 = copywriter 15:13 1위(c0과 같음). 사진만 '목동 실제 풍경'으로 바꿈(경쟁 4/5가 목동 실사).
# 사진: 위키미디어 "Anyangcheon Willow Trees" by Ox1997cow, CC BY-SA 3.0 — 안양천 건너 목동 하이페리온·현대41타워. 얼굴 0.
#   CC BY-SA라 영상 설명란에 출처 한 줄 필수(credits.json attribution). 재건축 대상 옛 단지 사진은 아님(무료 CC에서 못 찾음).
import os, sys, json
sys.argv = sys.argv[:1]
import make_md1 as X
import thumb_base as TB
from PIL import Image
M = X.M
SRC = 'mokdong_anyangcheon_wm130113393.jpg'
kw = dict(TB.KW); kw.pop('top', None)
im, g = TB.brighten(Image.open(os.path.join(M.H, SRC)).convert('RGB'), 100)
im.save(os.path.join(M.H, '_c.jpg'), quality=95)
M.make('md1_c.png', '_c.jpg', 0.0, **kw); os.remove(os.path.join(M.H, '_c.jpg'))
lu = round(TB.luma(os.path.join(X.O, 'md1_c.png')), 1); print('md1_c', g, lu)
p = os.path.join(X.O, 'credits.json'); c = json.load(open(p, encoding='utf-8'))
c['items'] = [i for i in c['items'] if i['file'] != 'md1_c.png'] + [dict(file='md1_c.png', photo='wikimedia curid=130113393', page='https://commons.wikimedia.org/w/index.php?curid=130113393', desc='안양천 건너 목동 하이페리온·현대41타워(실제 목동)', license='CC BY-SA 3.0 https://creativecommons.org/licenses/by-sa/3.0/', attribution='"Anyangcheon Willow Trees" by Ox1997cow (Wikimedia Commons), CC BY-SA 3.0', gamma=g, luma=lu)]
json.dump(c, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
