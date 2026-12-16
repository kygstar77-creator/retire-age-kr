# 국민건강보험법 시행규칙 별표 1의2(피부양자 소득·재산 요건)를 법령 웹에서 브라우저로 받는다.
import sys, time, urllib.parse
from playwright.sync_api import sync_playwright
u = 'https://www.law.go.kr/' + urllib.parse.quote('법령별표서식/(국민건강보험법시행규칙,별표1의2)')
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(); pg.goto(u, timeout=60000); pg.wait_for_timeout(8000)
    t = ''
    for f in pg.frames:
        try: t += f.inner_text('body') + '\n'
        except Exception: pass
    br.close()
open(sys.argv[1], 'w', encoding='utf-8').write(f'# {u}\n# 받은 날 {time.strftime("%Y-%m-%d %H:%M")}\n\n{t}\n'); print(len(t))
