# 별표 1의2 본문은 PDF 보기 틀의 글자층(.textLayer)에 있다 — textContent로 읽는다.
import sys, time, urllib.parse
from playwright.sync_api import sync_playwright
u = 'https://www.law.go.kr/' + urllib.parse.quote('법령별표서식/(국민건강보험법시행규칙,별표1의2)')
with sync_playwright() as p:
    br = p.chromium.launch(); pg = br.new_page(); pg.goto(u, timeout=60000); pg.wait_for_timeout(12000)
    t = ''
    for f in pg.frames:
        try: t += '\n'.join(f.eval_on_selector_all('.textLayer', 'els => els.map(e => Array.from(e.querySelectorAll("span,br")).map(s => s.tagName==="BR" ? "\\n" : s.textContent).join(""))'))
        except Exception as e: pass
    br.close()
open(sys.argv[1], 'w', encoding='utf-8').write(f'# {u}\n# 브라우저 PDF 글자층 · 받은 날 {time.strftime("%Y-%m-%d %H:%M")}\n\n{t}\n'); print(len(t)); print(t[:3000])
