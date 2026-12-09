# LEV-1(12/16 잠정 · TQQQ·QLD 10년 들고 있으면 나스닥보다 더 남을까) 썸네일 1차 — visual 2026-12-09.
#   꼴 N-2 thumb_A(CC-1 make_cc1.make)·thumb_base.KW. 결론 숫자(238배·37%·0%) 없음(C-36) — 알약 없음.
#   사진: Pexels 27742643(손에 든 휴대폰 주식 그래프, 얼굴 없음, 밝은 배경 — SN-1 교훈 '어두우면 피드에서 짐') photo/sources.json.
#   흰 줄: copywriter 'TQQQ·QLD 나스닥 3배·2배'(QLD 뜻 모름 6/6 → 흰 줄이 뜻을 받음).
#   a = copywriter 1차 제안 그대로 · b = copywriter 12/9 07:52 부탁(제목 Y1′과 겹침 줄인 판).
import os, sys, importlib
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')
O = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(O); sys.path.insert(0, V)
import thumb_base as TB
sys.path.insert(0, os.path.join(V, 'CC-1-thumb')); M = importlib.import_module('make_cc1'); sys.path.pop(0)
M.H = os.path.join(O, 'photo'); M.O = O; M.PILL = None
TOP = 'TQQQ·QLD 나스닥 3배·2배'
CAND = {  # 이름: (큰 글 두 줄, 사진, y기준, zoom, x기준)
    'lev1_a': (['10년 들고 있으면', '3배가 더 남을까?'], 'phone_chart_27742643.jpg', 0.15, 1.0, 0.5),
    'lev1_b': (['1985년부터 다시 세면', '3배가 더 남았을까?'], 'phone_chart_27742643.jpg', 0.15, 1.0, 0.5),
}
if __name__ == '__main__':
    kw = dict(TB.KW); kw.pop('top', None)
    for name, (big, pic, ya, zoom, xa) in CAND.items():
        im, g = TB.brighten(Image.open(os.path.join(M.H, pic)).convert('RGB'), 100); im.save(os.path.join(M.H, '_t.jpg'), quality=95)
        k = sum(len(t.replace(' ', '').replace('·', '')) for t in big)
        assert 16 <= k <= 24 and all(len(t.replace(' ', '').replace('·', '')) <= 12 for t in big), (name, k)
        M.TOP, M.BIG = TOP, big
        M.make(name + '.png', '_t.jpg', ya, xa=xa, zoom=zoom, top_size=150, **kw)
        TB.write_lines(os.path.join(O, name + '.png'), TOP, big, None)
        print(name, k, 'gamma', g, 'luma', round(TB.luma(os.path.join(O, name + '.png')), 1))
    os.remove(os.path.join(M.H, '_t.jpg'))
