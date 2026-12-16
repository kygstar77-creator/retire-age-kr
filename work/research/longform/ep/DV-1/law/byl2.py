# 법령 웹에서 (1) 별표 목록의 '별표 1의2'를 눌러 본문 글자를 받고 (2) 조특법 104의27② 세율 표를 받는다.
import sys, time, urllib.parse
from playwright.sync_api import sync_playwright
def frames(pg):
    t = ''
    for f in pg.frames:
        try: t += f.inner_text('body') + '\n'
        except Exception: pass
    return t
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page()
    pg.goto('https://www.law.go.kr/' + urllib.parse.quote('법령별표서식/(국민건강보험법시행규칙,별표1의2)'), timeout=60000); pg.wait_for_timeout(8000)
    for f in pg.frames:
        try:
            loc = f.get_by_text('[별표 1의2]', exact=False)
            if loc.count(): loc.first.click(timeout=5000); break
        except Exception as e: print('click', e)
    pg.wait_for_timeout(8000)
    t = frames(pg); i = t.find('1. 영 제41조'); i = i if i >= 0 else t.find('피부양자 자격의 인정기준 중 소득 및 재산요건(제2조제1항제2호 관련)', 3000)
    open(sys.argv[1], 'w', encoding='utf-8').write(t); print('len', len(t), 'at', i); print(t[max(i, 0):max(i, 0) + 2500])
    pg.goto('https://www.law.go.kr/' + urllib.parse.quote('법령/조세특례제한법/제104조의27'), timeout=60000); pg.wait_for_timeout(8000)
    h = ''
    for f in pg.frames:
        try: h += f.content()
        except Exception: pass
    i = h.find('다음의 세율을 적용'); seg = h[i:i + 2500]
    open(sys.argv[2], 'w', encoding='utf-8').write(seg); print('---rate', i); print(seg[:2000])
    br.close()
