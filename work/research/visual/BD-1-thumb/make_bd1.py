# BD-1(12/14 잠정 · 분당 재건축 선도지구, 뽑힌 단지가 더 올랐을까) 썸네일 시안 — visual 2026-12-07 17시.
#   꼴 N-2 thumb_A(CC-1 make_cc1.make)·공용 기본값 thumb_base.KW. 결론 숫자 없음(C-36) — 알약 없음.
#   사진: 위키미디어 'Bundang Central Park.JPG'(Jfranklee, 2007, 공용 도메인) — 분당 중앙공원 너머 옛 단지 줄. photo/sources.json.
#     Pexels '분당' 검색 20장은 설명에 분당이 없음(용인·고양·안산) → 지명 확인된 사진만 씀(H-5 교훈).
#   문구: a = copywriter 12/7 07:54 제안 그대로 · b·c = '된 곳'이 '다 지은 곳'으로 읽힐 위험(copywriter 메모) → 대본 v1.3 말 '뽑힌/안 뽑힌'.
#   흰 줄: 표본 수(145)는 대본 확정 전이라 숫자 빼고 '분당 재건축 단지 · 국토부 실거래'.
import os, sys, json, importlib
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')
O = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(O); sys.path.insert(0, V)
import thumb_base as TB
sys.path.insert(0, os.path.join(V, 'CC-1-thumb')); M = importlib.import_module('make_cc1'); sys.path.pop(0)
M.H = os.path.join(O, 'photo'); M.O = O; M.PILL = None
TOP = '분당 재건축 단지 · 국토부 실거래'
B1 = ['선도지구 된 곳 안 된 곳', '어느 쪽이 더 올랐나']; B2 = ['선도지구 뽑힌 곳·안 뽑힌 곳', '어느 쪽이 더 올랐나']
CP, P9, P14 = 'bundang_central_park_wm.jpg', 'scp_pond9.jpg', 'scp_pond14.jpg'
CAND = {  # 이름: (큰 글 두 줄, 사진, y기준, zoom, x기준)
    'bd1_a': (B1, CP, 0.0, 1.0, 0.5),
    'bd1_b': (B2, CP, 0.0, 1.0, 0.5),
    'bd1_c': (B2, CP, 0.05, 1.55, 0.25),   # 단지 줄 당겨 보기 — 반려(하늘 흐림·단지 여전히 작음)
    # 12/7 17시 추가: 성남중앙공원 연못 건너 옛 단지 줄(Jocelyndurrey, CC BY-SA 4.0) — 단지가 화면 위쪽을 채움(경쟁 4/5 단지 사진)
    'bd1_d': (B2, P9, 0.30, 1.45, 0.55),
    'bd1_e': (B2, P14, 0.20, 1.35, 0.60),
    'bd1_f': (B1, P9, 0.30, 1.45, 0.55),
}
if __name__ == '__main__':
    kw = dict(TB.KW); kw.pop('top', None); out = []
    for name, (big, pic, ya, zoom, xa) in CAND.items():
        im, g = TB.brighten(Image.open(os.path.join(M.H, pic)).convert('RGB'), 100); im.save(os.path.join(M.H, '_t.jpg'), quality=95)
        k = sum(len(t.replace(' ', '').replace('·', '')) for t in big)
        assert 16 <= k <= 24 and all(len(t.replace(' ', '').replace('·', '')) <= 12 for t in big), (name, k)
        M.TOP, M.BIG = TOP, big
        M.make(name + '.png', '_t.jpg', ya, xa=xa, zoom=zoom, **kw)
        TB.write_lines(os.path.join(O, name + '.png'), TOP, big, None)
        out.append(dict(file=name + '.png', photo=pic, top=TOP, big=big, chars=k, gamma=g, luma=round(TB.luma(os.path.join(O, name + '.png')), 1)))
    os.remove(os.path.join(M.H, '_t.jpg'))
    json.dump(dict(sources='photo/sources.json', items=out),
              open(os.path.join(O, 'credits.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for x in out: print(x)
