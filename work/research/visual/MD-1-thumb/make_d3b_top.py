# MD-1 본안 d3b(copywriter 12/2 07:56 1위) + 흰 줄 크기 판(visual 2026-12-04 09시).
#   까닭: 2차 이해 시험 60세 '흰 작은 줄 노안에 거의 안 보임' 1/3(ep/MD-1/understand_test.md). 흰 줄 104px(412에서 약 22px) → 136·160px. 알약 글자 크기는 120px로 그대로(pk로 맞춤).
#   글·사진·꼴 0 변경(make_copy2 d3b와 같음). 사진 Pexels 41136601(photo/sources.json).
import os, sys
sys.argv = sys.argv[:1]
import make_md1 as X
import thumb_base as TB
from PIL import Image
BIG = ['거래 줄어든 목동 재건축', '값은 내렸을까?']; TOP = '1단지~14단지 국토부 실거래'; PILL = '1년 새 거래 805→415건'
kw = dict(TB.KW); kw.pop('top', None)
im, g = TB.brighten(Image.open(os.path.join(X.M.H, 'apt_park_41136601.jpg')).convert('RGB'), 100)
im.save(os.path.join(X.M.H, '_t.jpg'), quality=95)
X.M.BIG, X.M.TOP, X.M.PILL = BIG, TOP, PILL
for name, ts in (('md1_d3b.png', 104), ('md1_d3b_t136.png', 136), ('md1_d3b_t160.png', 160)):
    X.M.make(name, '_t.jpg', 0.15, top_size=ts, pk=round(104 * 1.15 / ts, 4), **kw)
os.remove(os.path.join(X.M.H, '_t.jpg'))
