"""B-58a 쇼츠 표지 7장 — 위 0~33%에서 글자 줄(가로 경계 밀도 높은 행 묶음)을 픽셀로 잰다. 값은 화면 높이 % (visual 2026-12-02)"""
import numpy as np
from PIL import Image, ImageFilter
ids = ['VCOVO7ZSnMw', '_vxpi4wTGl8', 'MgF0kj6aD8g', '9GamGGUL5OU', 'yE-Zi3b5E90', 'FmPf9TuhCIk', 'IXJrvRpTlrc']
for i in ids:
    im = Image.open(f'raw/oar2_{i}.jpg').convert('L').resize((1080, 1920))
    e = np.asarray(im.filter(ImageFilter.FIND_EDGES), dtype=float)[:, 80:1000]
    top = e[:int(1920 * .33)]
    den = (top > 60).mean(1)                       # 행마다 강한 경계 비율
    on = den > 0.04
    runs, s = [], None
    for y, v in enumerate(on):
        if v and s is None: s = y
        if not v and s is not None:
            if y - s >= 18: runs.append((s, y))
            s = None
    # 4px 안 끊김은 붙임
    m = []
    for a, b in runs:
        if m and a - m[-1][1] <= 6: m[-1] = (m[-1][0], b)
        else: m.append((a, b))
    print(i, ' · '.join(f'{a/19.2:.1f}~{b/19.2:.1f}%(높이 {(b-a)/19.2:.1f})' for a, b in m))
