# BD-1 썸네일 위 작은 줄 고침(visual 2026-12-09) — loop 12/8 10:49 이해 시험 3차: bd1_e 흰 줄('분당 재건축 단지 · 국토부 실거래') 412px 안 읽힘 2/3, 일산 호수공원으로 읽음 1/3.
#   고침: 흰 줄을 짧게('분당 재건축' 지명만 남김 — 출처 '국토부 실거래'는 설명란·영상 안에 있음) → 같은 폭에서 글자 키움. 큰 글·사진·자리는 bd1_e 그대로.
import os, sys, json, importlib
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')
O = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, O)
import make_bd1 as B
TB, M = B.TB, B.M
CAND = {  # 이름: (흰 줄, 흰 줄 크기)
    'bd1_g': ('분당 재건축 단지', 170),
    'bd1_h': ('분당 재건축 선도지구', 160),   # 큰 글과 '선도지구' 겹침 — 반려
    # 12/9 09:1x 40·50세 심사관 둘 다 '국토부 실거래' 붙은 판을 고름(출처가 믿음) → 출처 살리고 '단지' 빼서 글자 키움
    'bd1_i': ('분당 재건축 · 국토부 실거래', 170),
}
if __name__ == '__main__':
    kw = dict(TB.KW); kw.pop('top', None)
    big, pic, ya, zoom, xa = B.CAND['bd1_e']
    im, g = TB.brighten(Image.open(os.path.join(M.H, pic)).convert('RGB'), 100); im.save(os.path.join(M.H, '_t.jpg'), quality=95)
    for name, (top, ts) in CAND.items():
        M.TOP, M.BIG = top, big
        M.make(name + '.png', '_t.jpg', ya, xa=xa, zoom=zoom, top_size=ts, **kw)
        TB.write_lines(os.path.join(O, name + '.png'), top, big, None)
    os.remove(os.path.join(M.H, '_t.jpg'))
