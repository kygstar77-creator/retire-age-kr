# 스토리보드 칸 묶어 보기(시각 표시) — raw/sb, 커밋 안 함
import json, os, sys
from PIL import Image, ImageDraw
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw', 'sb')
for vid in sys.argv[1:]:
    m = json.load(open(os.path.join(D, vid + '.json'), encoding='utf-8'))
    tiles = []
    for fr in m['frags']:
        im = Image.open(os.path.join(D, f"{vid}_{fr['i']:02d}.jpg")); n = 9; per = (fr['dur'] or 0) / n
        for k in range(n):
            x, y = (k % 3) * 320, (k // 3) * 180
            if x + 320 > im.width or y + 180 > im.height: continue
            tiles.append((fr['start'] + k * per, im.crop((x, y, x + 320, y + 180))))
    # 6열 시트, 시트당 36칸
    for s in range(0, len(tiles), 36):
        chunk = tiles[s:s + 36]; W = Image.new('RGB', (6 * 320, ((len(chunk) + 5) // 6) * 180)); d = ImageDraw.Draw(W)
        for j, (t, im) in enumerate(chunk):
            X, Y = (j % 6) * 320, (j // 6) * 180; W.paste(im, (X, Y)); d.rectangle((X, Y, X + 58, Y + 16), fill='black'); d.text((X + 2, Y + 2), f'{int(t)//60}:{int(t)%60:02d}', fill='yellow')
        W.save(os.path.join(D, f'{vid}_sheet{s//36}.jpg'), quality=80)
    print(vid, len(tiles), '칸', m['title'][:40])
