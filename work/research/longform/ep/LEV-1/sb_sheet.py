# 스토리보드 칸에 시각 붙여 6x6 장으로 — raw/sb/*_sheetN.jpg(커밋 안 함)
import json, os, sys
from PIL import Image, ImageDraw, ImageFont
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw', 'sb')
F = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 22)
for vid in sys.argv[1:]:
    step = 1
    if ':' in vid: vid, step = vid.split(':'); step = int(step)
    m = json.load(open(os.path.join(D, vid + '.json'), encoding='utf-8'))
    r, c = m['fmt']['rows'], m['fmt']['columns']; tiles = []
    for fr in m['frags']:
        im = Image.open(os.path.join(D, f"{vid}_{fr['i']:02d}.jpg")); w, h = m['fmt']['width'], m['fmt']['height']
        for k in range(r * c):
            t = fr['start'] + k * (fr['dur'] or 0) / (r * c)
            tiles.append((t, im.crop(((k % c) * w, (k // c) * h, (k % c + 1) * w, (k // c + 1) * h))))
    tiles = tiles[::step]
    for s in range(0, len(tiles), 36):
        sh = Image.new('RGB', (6 * w, 6 * h), 'black'); dr = ImageDraw.Draw(sh)
        for j, (t, tl) in enumerate(tiles[s:s + 36]):
            x, y = (j % 6) * w, (j // 6) * h; sh.paste(tl, (x, y))
            dr.rectangle((x, y, x + 70, y + 26), fill='black'); dr.text((x + 3, y + 1), f'{int(t)}', fill='yellow', font=F)
        sh.save(os.path.join(D, f'{vid}_sheet{s // 36}.jpg'), quality=85)
    print(vid, len(tiles), w, h)
