# 12/8 motion: 고친 5장면 비교 그림 — mk1207.py 틀, 오른쪽은 띠 대신 그 장면 대표 스틸(실제 크기 판단용) · 장 카드는 7장 보드
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mk1207 import comp_tile, ours, fit, F, EP
from PIL import Image, ImageDraw
ROWS = [('c0_open', 20, 'motion_preview/st/open_0.png', '0장 · 첫 줄 큰 물음(격자 깔리기 전)'),
        ('c3_s27', 7, 'motion_preview/st/s27_2.png', '3장 · 27칸 덩어리 확대'),
        ('c5_grids', 17, 'motion_preview/st/two_grids_2.png', '5장 · 달러/원화 격자 + 뒤집힌 시작 달 0번'),
        ('c7_trap2', 14, 'motion_preview/st/trap2_2.png', '7장 · 줄 세운 371개 막대(8배 위 잘림)'),
        ('c_asks', 6, 'motion_preview/board_asks.png', '1~7장 · 장 카드 ChapterAsk')]
for r, n, path, lab in ROWS:
    tile, ct = comp_tile(n)
    out = Image.new('RGB', (1920, 600), (250, 249, 246)); d = ImageDraw.Draw(out)
    d.text((20, 18), ct, font=F, fill=(40, 40, 40)); d.text((980, 18), '우리 · ' + lab, font=F, fill=(40, 40, 40))
    out.paste(fit(tile), (10, 56)); out.paste(fit(ours(path)), (970, 56))
    out.save(os.path.join(EP, 'shotcmp', r + '_1208.jpg'), quality=88); print(r, ct)
