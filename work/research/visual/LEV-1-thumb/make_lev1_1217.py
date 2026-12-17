# LEV-1 썸네일 2차 — visual 2026-12-17. loop 12/9 3차(제목과 '1985년부터·더 남을까' 겹침 지루 2/3, 흰 줄 흐림 2/3) 고침.
#   큰 글 첫 줄 '2000년 꼭대기에 샀다면'(남은 질문, C-36 결론 숫자 없음) · 사실 ep/LEV-1/research.md: 2000-03-10 시작 3배 지금 0.29배(3장이 답)
#   흰 줄은 짧게 'TQQQ 3배 · QLD 2배'(글자 키움) + 위쪽 그늘 110→200
import os, sys, importlib
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')
O = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(O); sys.path.insert(0, V)
import thumb_base as TB
sys.path.insert(0, os.path.join(V, 'CC-1-thumb')); M = importlib.import_module('make_cc1'); sys.path.pop(0)
M.H = os.path.join(O, 'photo'); M.O = O; M.PILL = None
TOP = 'TQQQ 3배 · QLD 2배'
CAND = {'lev1_c': ['2000년 꼭대기에 샀다면', '3배는 본전 왔을까?'],
        'lev1_d': ['2000년 꼭대기에 샀다면', '지금 본전은 찾았을까?']}
kw = dict(TB.KW); kw.pop('top', None); kw['tshade'] = (400, 170)
for name, big in CAND.items():
    im, g = TB.brighten(Image.open(os.path.join(M.H, 'phone_chart_27742643.jpg')).convert('RGB'), 100); im.save(os.path.join(M.H, '_t.jpg'), quality=95)
    k = sum(len(t.replace(' ', '').replace('·', '')) for t in big)
    assert 16 <= k <= 24 and all(len(t.replace(' ', '').replace('·', '')) <= 12 for t in big), (name, k)
    M.TOP, M.BIG = TOP, big
    M.make(name + '.png', '_t.jpg', 0.15, top_size=200, **kw)
    TB.write_lines(os.path.join(O, name + '.png'), TOP, big, None)
    print(name, k, 'luma', round(TB.luma(os.path.join(O, name + '.png')), 1))
os.remove(os.path.join(M.H, '_t.jpg'))
