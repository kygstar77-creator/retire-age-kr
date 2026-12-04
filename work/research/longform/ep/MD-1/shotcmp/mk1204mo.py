# MD-1 판 부품 비교 그림(경쟁 스토리보드 칸 | 우리 스틸) — 2026-12-04 motion. 경쟁 칸은 raw/sb(커밋 안 함)에서 그 초 칸을 잘라 씀
import json, os, sys
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); E = os.path.dirname(H); SB = os.path.join(E, 'raw', 'sb'); ST = os.path.join(E, 'motion_preview', 'st')
def cell(vid, t):
    d = json.load(open(os.path.join(SB, vid + '.json'), encoding='utf-8')); fm = d['fmt']; step = 1 / fm['fps']
    fr = next(x for x in d['frags'] if x['start'] <= t < x['start'] + x['dur']); k = int((t - fr['start']) // step)
    im = Image.open(os.path.join(SB, f"{vid}_{fr['i']:02d}.jpg")); w, h = fm['width'], fm['height']
    return im.crop(((k % fm['columns']) * w, (k // fm['columns']) * h, (k % fm['columns'] + 1) * w, (k // fm['columns'] + 1) * h)).resize((960, 540))
pairs = {'tiles_lit': [('c4W4O5SoEyk', 380, 'tiles_lit_2'), ('4O6trzyjalI', 9, 'tiles_q_0')], 'tiles_stage': [('c4W4O5SoEyk', 380, 'tiles_stage_2')],
         'ladder': [('c4W4O5SoEyk', 242, 'ladder_intro_3'), ('c4W4O5SoEyk', 242, 'ladder_move_1')], 'rise': [('c4W4O5SoEyk', 307, 'rise_over_3'), ('cl2jJIOdcuI', 809, 'rise_over_2')]}
for name, ps in pairs.items():
    out = Image.new('RGB', (1926, 546 * len(ps)), 'black')
    for j, (v, t, st) in enumerate(ps):
        out.paste(cell(v, t), (0, j * 546)); out.paste(Image.open(os.path.join(ST, st + '.png')).convert('RGB').resize((960, 540)), (966, j * 546))
    out.save(os.path.join(H, f'cmp_md1_{name}.png')); print(name, len(ps))
