# MD-1 큰 글 후보 6안(copywriter 2026-12-01) — make_md1.py와 같은 사진(md1_a 사진)·같은 꼴, 큰 글만 바꾼다.
import os, sys
sys.argv = sys.argv[:1]
import make_md1 as X
import thumb_base as TB
from PIL import Image
O = X.O
CAND = {
 'c0': ['14개 단지 재건축', '지금 어디까지 왔나?'],      # 디자이너 가안 A
 'c1': ['목동 재건축 단지', '지금 어디까지 왔나?'],      # 숫자 0
 'c2': ['목동 14개 단지', '재건축 어디까지 왔나?'],
 'c3': ['목동 재건축 단지', '아직 안 된 곳은 어디?'],    # 3단지 추진위 확인(정비몽땅 12/1) 뒤 확정 필요
 'c4': ['목동 재건축 14곳', '단계별로 값이 갈렸나?'],    # 실거래 단계별 묶음(③) 확정 필요
}
kw = dict(TB.KW); kw.pop('top', None)
im, g = TB.brighten(Image.open(os.path.join(X.M.H, 'apt_park_41136601.jpg')).convert('RGB'), 100)
im.save(os.path.join(X.M.H, '_t.jpg'), quality=95)
for k, big in CAND.items():
    n = sum(len(t.replace(' ', '')) for t in big); assert 16 <= n <= 24 and all(len(t.replace(' ', '')) <= 12 for t in big), (k, n)
    X.M.BIG = big; X.M.make(f'copy/{k}.png', '_t.jpg', 0.15, **kw); print(k, n, big)
os.remove(os.path.join(X.M.H, '_t.jpg'))
