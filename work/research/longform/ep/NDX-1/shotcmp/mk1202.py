# 12/2 PD 10:1x: NDX-1 장면 계획 13줄 비교 그림 — 왼쪽 = 경쟁 스토리보드 칸(raw/sb, 공개 미리보기 320x180), 오른쪽 = 우리 판·실사·motion 그림
import os, json, re, subprocess, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
EP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.normpath(os.path.join(EP, '..', '..', '..', '..', 'video', 'public'))
F = ImageFont.truetype('C:/Windows/Fonts/malgunbd.ttf', 22)
plan = open(os.path.join(EP, 'shot_plan.md'), encoding='utf-8').read()
COMP = {}
for m in re.finditer(r'^\| (\d+) \| https://www\.youtube\.com/watch\?v=([\w-]+)&t=(\d+) \| ([^|]+)\|', plan, re.M):
    COMP[int(m.group(1))] = (m.group(2), int(m.group(3)), m.group(4).strip())
def comp_tile(n):
    vid, t, ch = COMP[n]
    j = json.load(open(os.path.join(EP, 'raw', 'sb', vid + '.json'), encoding='utf-8'))
    fm = j['fmt']; per = j['frags'][0]['dur'] / (fm['rows'] * fm['columns'])
    fr = [f for f in j['frags'] if f['start'] <= t][-1]; k = min(int((t - fr['start']) / per), fm['rows'] * fm['columns'] - 1)
    sh = Image.open(os.path.join(EP, 'raw', 'sb', f"{vid}_{fr['i']:02d}.jpg")).convert('RGB')
    w, h = fm['width'], fm['height']; x, y = (k % fm['columns']) * w, (k // fm['columns']) * h
    return sh.crop((x, y, x + w, y + h)), f'경쟁 #{n} · {ch} ({t}초)'
def ours(path):
    full = os.path.join(EP, path) if os.path.exists(os.path.join(EP, path)) else os.path.join(PUB, path)
    if full.endswith('.mp4'):
        png = full + '.cmp.png'; subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-ss', '2', '-i', full, '-frames:v', '1', png])
        im = Image.open(png).convert('RGB'); os.remove(png); return im
    return Image.open(full).convert('RGB')
def fit(im, W=940, H=530):
    s = min(W / im.width, H / im.height); im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    c = Image.new('RGB', (W, H), (30, 30, 30)); c.paste(im, ((W - im.width) // 2, (H - im.height) // 2)); return c
ROWS = [('r01', 16, 'shotcmp/_dots_intro.png', '0장 · 고점 대비 20% 가까이 · 35번 — 점 그림'),
        ('r02', 3, 'bg/ndx1/board/now_line.png', '1장 · 최고 10/6·바닥 11/20·지금 — 선 그래프'),
        ('r03', 4, 'bg/ndx1/board/formula.png', '1장 · 고점 대비 % 세는 법 — 식 판'),
        ('r04', 12, 'bg/ndx1/board/bars_depth.png', '2장 · 깊이별 26·4·4 — 막대'),
        ('r05', 11, 'shotcmp/_dots_three.png', '2장 · 1987·2021·2000 — 점 그림 이름표'),
        ('r06', 11, 'bg/ndx1/board/dotcom.png', '3장 · 닷컴 15년 −82.9% — 골짜기 판'),
        ('r07', 13, 'bg/ndx1/board/table10_1.png', '4장 · 이번 하락은 표 어디에 — 표'),
        ('r08', 7, 'bg/ndx1/board/krw_line.png', '4장 · 원화로 세면 — 두 선'),
        ('r09', 7, 'bg/ndx1/board/two_books.png', '5장 · 매달 넣었다면 — 통장 두 장'),
        ('r10', 4, 'bg/ndx1/board/my_formula.png', '6장 · 내 경우 식 — 식 판'),
        ('r11', 16, 'bg/ndx1/board/twin_valley.png', '7장 · 붙은 골짜기 — 판'),
        ('r12', 9, 'bg/ndx1/board/summary_1.png', '8장 · 정리 표'),
        ('r13', 8, 'shotcmp/_ask.png', '1~7장 · 장 카드 ChapterAsk')]
if __name__ == '__main__':
    import sys
    for r, n, path, lab in [x for x in ROWS if len(sys.argv) < 2 or x[0] in sys.argv[1:]]:
        tile, ct = comp_tile(n)
        out = Image.new('RGB', (1920, 600), (250, 249, 246)); d = ImageDraw.Draw(out)
        d.text((20, 18), ct, font=F, fill=(40, 40, 40)); d.text((980, 18), '우리 · ' + lab, font=F, fill=(40, 40, 40))
        out.paste(fit(tile), (10, 56)); out.paste(fit(ours(path)), (970, 56))
        out.save(os.path.join(EP, 'shotcmp', r + '.jpg'), quality=88); print(r, ct)
