# MD-1 큰 글 2차 후보(copywriter 2026-12-02) — 이해 시험 1차(12/2 05시, ep/MD-1/understand_test.md 8행) 3/3 '제목(값)↔썸네일(단계) 다른 이야기'·큰 글에 '목동' 없음·작은 줄 412px 겨우 2/3을 고친다.
#   같은 사진(md1_a)·같은 꼴. 큰 글을 제목과 같은 물음(값)으로, '목동'을 큰 글 첫 줄에. 작은 줄은 짧게. 알약은 거래 건수(calc_out_1202 1행: 그 전 1년 805 → 최근 1년 415) — 값 결론(+17.8%·14/14)은 안 건다(C-36).
import os, sys
sys.argv = sys.argv[:1]
import make_md1 as X
import thumb_base as TB
from PIL import Image
CAND = {
 'd1': (['목동 재건축 14개 단지', '1년 전보다 비싸졌나?'], '국토부 실거래 1년씩 비교', '거래 805→415건'),
 'd2': (['목동 재건축 14개 단지', '1년 전보다 비싸졌나?'], '국토부 실거래 1년씩 비교', None),
 'd3': (['거래 줄어든 목동 재건축', '값은 내렸을까?'], '1단지~14단지 국토부 실거래', '거래 805→415건'),
 'd3b': (['거래 줄어든 목동 재건축', '값은 내렸을까?'], '1단지~14단지 국토부 실거래', '1년 새 거래 805→415건'),  # 2차 이해 시험 3/3 '어느 기간끼리?' → 알약에 기간
}
kw = dict(TB.KW); kw.pop('top', None)
im, g = TB.brighten(Image.open(os.path.join(X.M.H, 'apt_park_41136601.jpg')).convert('RGB'), 100)
im.save(os.path.join(X.M.H, '_t.jpg'), quality=95)
for k, (big, top, pill) in CAND.items():
    n = sum(len(t.replace(' ', '')) for t in big); assert 16 <= n <= 24 and all(len(t.replace(' ', '')) <= 12 for t in big), (k, n)
    X.M.BIG, X.M.TOP, X.M.PILL = big, top, pill
    X.M.make(f'copy/{k}.png', '_t.jpg', 0.15, **kw); print(k, n, big, top, pill)
os.remove(os.path.join(X.M.H, '_t.jpg'))
