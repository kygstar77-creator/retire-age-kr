# 운용사 공식 분배 내역 읽기 — Schwab SCHD(HTTP 403 → Playwright chromium), Invesco QQQ · 2026-12-01 firemap-write
import sys, re
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright
U = {'SCHD': 'https://www.schwabassetmanagement.com/products/schd', 'QQQ': 'https://www.invesco.com/qqq-etf/en/about.html'}
with sync_playwright() as p:
    b = p.chromium.launch(headless=True); pg = b.new_page(user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36')
    for s, u in U.items():
        try:
            pg.goto(u, timeout=45000, wait_until='domcontentloaded'); pg.wait_for_timeout(6000)
            t = pg.inner_text('body')
            open(f'raw/{s}_official.txt', 'w', encoding='utf-8').write(t)
            for m in re.finditer(r'(?i)(distribution|dividend|ex-date|ex date|pay date)', t):
                pass
            idx = [m.start() for m in re.finditer(r'(?i)distribution', t)][:6]
            print(s, len(t)); [print('  ', t[i:i+300].replace('\n', ' | ')) for i in idx[:4]]
        except Exception as e: print(s, 'ERR', e)
    b.close()
