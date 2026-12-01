# MD-1(12/8 후보·목동 재건축) 썸네일 **가안** — visual 2026-12-01 09시. 기획 1일차(대본·사실표 전)라 숫자 0, 남은 질문만(C-36).
#   문구는 copywriter 1위가 나오면 바꾼다(today.md 요청). 꼴 N-2 thumb_A(make_cc1.make)·공용 기본값 thumb_base.KW.
#   흰 줄 근거: plan.md 제목 앞말 '목동 재건축'(kwvol 20,670) · '1~14단지'는 toc_compare 경쟁 3·6·11번 공통 범위.
#   사진 Pexels(https://www.pexels.com/license/) — photo/sources.json. 얼굴 0. 경쟁 비교판 compare.png(조회÷구독 상위 5 + 우리 클릭률 상위 3).
import os, sys, json, importlib
sys.stdout.reconfigure(encoding='utf-8')
O = os.path.dirname(os.path.abspath(__file__)); V = os.path.dirname(O); sys.path.insert(0, V)
import thumb_base as TB
sys.path.insert(0, os.path.join(V, 'CC-1-thumb')); M = importlib.import_module('make_cc1'); sys.path.pop(0)
M.H = os.path.join(O, 'photo'); M.O = O; M.PILL = None
M.TOP = '목동 재건축 · 1단지부터 14단지까지'
M.BIG = ['14개 단지 재건축', '지금 어디까지 왔나?']
assert sum(len(t.replace(' ', '')) for t in M.BIG) in range(16, 25) and all(len(t.replace(' ', '')) <= 12 for t in M.BIG)
PH = {'41136601': ('apt_park_41136601.jpg', '공원 너머 고층 아파트 줄(맑은 날)'), '8573205': ('seoul_aerial_8573205.jpg', '해 질 녘 강변 아파트 숲 항공')}
if __name__ == '__main__':
    kw = dict(TB.KW); kw.pop('top', None); out = []
    for name, pid, ya in (('md1_a.png', '41136601', 0.15), ('md1_b.png', '8573205', 0.3)):
        from PIL import Image
        im, g = TB.brighten(Image.open(os.path.join(M.H, PH[pid][0])).convert('RGB'), 100); tmp = f'_tmp_{pid}.jpg'
        im.save(os.path.join(M.H, tmp), quality=95); M.make(name, tmp, ya, **kw); os.remove(os.path.join(M.H, tmp))
        out.append(dict(file=name, photo=pid, page=f'https://www.pexels.com/photo/{pid}/', desc=PH[pid][1], gamma=g, luma=round(TB.luma(os.path.join(O, name)), 1)))
        print(name, g, out[-1]['luma'])
    json.dump(dict(top=M.TOP, big=M.BIG, status='가안(copywriter 문구 전)', license='https://www.pexels.com/license/', items=out), open(os.path.join(O, 'credits.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
