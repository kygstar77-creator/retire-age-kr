import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch()
    for code in ('KR7133690008', 'KR7448300004'):
        pg = b.new_page()
        pg.goto(f'https://investments.miraeasset.com/tigeretf/ko/product/search/detail/index.do?ksdFund={code}', timeout=60000)
        pg.wait_for_timeout(4000)
        t = pg.inner_text('body')
        open(f'r1130/tiger_{code}.txt', 'w', encoding='utf-8').write(t)
        import re
        print(code, re.findall(r'총보수[^\n]{0,40}', t)[:2], '환헤지를 실시함' in t, '환헤지를 하지 아니함' in t, '환노출형' in t)
    b.close()
