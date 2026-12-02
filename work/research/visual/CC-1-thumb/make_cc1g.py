# CC-1 썸네일 g판 — visual 2026-12-02 09시. benchmark-loop 12/2 [지시](longform/thumb-gap-1202.md ②-1위·4위)
#   지금 판 = cc1_b1(bright1126/make_bright1126.py: p_6328948 사진·ya 0.3·thumb_base.KW·밝기 112)
#   g1 = b1 + 큰 흰 줄 안 '배당 ETF 둘'만 주황(색 추가 없음)
#   g2 = g1 + 위 줄 31자 → 'KODEX vs TIGER · 미국배당 ETF'(A112 — 412에서 약 9px. 두 운용사 브랜드 이름만, 지어낸 줄임 없음)
import os, sys, importlib, json
import numpy as np
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')
O = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(O); sys.path.insert(0, V)
import thumb_base as TB
sys.path.insert(0, os.path.join(V, 'NDX-1-thumb')); N = importlib.import_module('make_ndx1d'); sys.path.pop(0)
M = N.M; M.H = os.path.join(O, 'photo'); M.O = O; M.PILL = None
M.BIG = ['같은 1억, 배당 ETF 둘', '1년 뒤 누가 더 남았나?']; N.HOT = '배당 ETF 둘'; N.O = O
TOPS = {'cc1_g1.png': 'KODEX 미국배당커버드콜 vs TIGER 미국배당다우존스', 'cc1_g2.png': 'KODEX vs TIGER · 미국배당 ETF'}

if __name__ == '__main__':
    kw = dict(TB.KW); kw.pop('top', None); res = []
    im, g = TB.brighten(Image.open(os.path.join(M.H, 'p_6328948.jpg')).convert('RGB'), 112)
    tmp = '_tmp_g.jpg'; im.save(os.path.join(M.H, tmp), quality=95)
    for name, top in TOPS.items():
        M.TOP = top; N.make_hot(name, tmp, 0.3, **kw)
        a = np.asarray(Image.open(os.path.join(O, name)).convert('HSV').resize((640, 360))).astype(float)
        res.append(dict(file=name, top=top, top_len=len(top.replace(' ', '')), gamma=g, luma=round(TB.luma(os.path.join(O, name)), 1), sat=round(float(a[..., 1].mean()) / 255 * 100, 1)))
        print(res[-1])
    os.remove(os.path.join(M.H, tmp))
    json.dump(dict(big=M.BIG, hot=N.HOT, photo='p_6328948 (Pexels, photo/ 기록)', items=res), open(os.path.join(O, 'credits_g.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
