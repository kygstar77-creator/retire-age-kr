# JS-1 서울 아파트 전세 썸네일 1차 — visual 2026-12-18. LEV-1 make_lev1_1217.py 꼴(N-2 thumb_A, 큰 글 아래 40~45% C-02) 사진·문구만 바꿈.
#   문구 copy/js1/titles.md '썸네일 문구 제안'·3차: 흰 줄에 '같은 아파트 같은 넓이'(뜻 헷갈림 2/3 풀기)
#   youtube-loop 12/18 08:53: 썸네일에 '평균' 쓰지 않음 → copywriter 대안 '구 평균은 내렸다는데'를 '내렸다는 구도 있는데'로(대본 0장 '어느 구는 내렸다는 말도')
#   결론 숫자(+10%·25개 구 모두) 안 씀(C-36) · 제목 #6과 큰 글 낱말 겹침 80% 미만(C-26) assert
#   사진 Pexels(photo/sources.json) — 한국 아파트(고양시) 또는 밤 창문 불빛, 얼굴 없음
import os, sys, importlib
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')
O = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(O); sys.path.insert(0, V)
import thumb_base as TB
sys.path.insert(0, os.path.join(V, 'CC-1-thumb')); M = importlib.import_module('make_cc1'); sys.path.pop(0)
M.H = os.path.join(O, 'photo'); M.O = O; M.PILL = None
TITLE = '서울 아파트 전세 재계약 앞두고 있다면, 1년 사이 같은 단지 전셋값은 어떻게 됐을까?'
TOP = '서울 아파트 전세 · 같은 아파트 같은 넓이'
CAND = {'js1_a': (['내렸다는 구도 있는데', '우리 단지 전셋값은?'], 'goyang_clean_41136594.jpg', 0.45),
        'js1_b': (['내렸다는 구도 있는데', '우리 단지 전셋값은?'], 'night_windows_10562341.jpg', 0.35),
        'js1_c': (['같은 단지끼리 보면', '전셋값은 어땠을까?'], 'goyang_clean_41136594.jpg', 0.45)}
tw = set(TITLE.replace(',', ' ').replace('?', ' ').split())
kw = dict(TB.KW); kw.pop('top', None); kw['tshade'] = (400, 170)
for name, (big, pic, ya) in CAND.items():
    assert '평균' not in ''.join(big) + TOP
    k = sum(len(t.replace(' ', '')) for t in big)
    assert 16 <= k <= 24 and all(len(t.replace(' ', '')) <= 12 for t in big), (name, k)
    words = ' '.join(big).replace('?', '').split(); ov = sum(w in tw for w in words) / len(words)
    assert ov < 0.8, (name, ov)
    im, g = TB.brighten(Image.open(os.path.join(M.H, pic)).convert('RGB'), 100); im.save(os.path.join(M.H, '_t.jpg'), quality=95)
    M.TOP, M.BIG = TOP, big
    M.make(name + '.png', '_t.jpg', ya, top_size=150, **kw)
    TB.write_lines(os.path.join(O, name + '.png'), TOP, big, None)
    print(name, k, f'제목 겹침 {ov:.0%}', 'luma', round(TB.luma(os.path.join(O, name + '.png')), 1))
os.remove(os.path.join(M.H, '_t.jpg'))

# a2: 비교판에서 a 위55% 밝기 89 < 경쟁 5 중앙 119, 전체 74 < thumb_base 기준 90(남 1126 롱폼 8장 중앙) → 사진만 더 밝게(130), 문구·자리 그대로
if len(sys.argv) > 1 and sys.argv[1] == 'a2':
    big, pic, ya = CAND['js1_a']
    im, g = TB.brighten(Image.open(os.path.join(M.H, pic)).convert('RGB'), 130); im.save(os.path.join(M.H, '_t.jpg'), quality=95)
    M.TOP, M.BIG = TOP, big
    M.make('js1_a2.png', '_t.jpg', ya, top_size=150, **kw)
    TB.write_lines(os.path.join(O, 'js1_a2.png'), TOP, big, None)
    print('js1_a2 luma', round(TB.luma(os.path.join(O, 'js1_a2.png')), 1))
    os.remove(os.path.join(M.H, '_t.jpg'))
