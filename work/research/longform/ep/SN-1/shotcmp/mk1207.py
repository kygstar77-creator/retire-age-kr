# 12/7 PD 13:1x: SN-1 장면 계획 비교 그림 — NDX-1 shotcmp/mk1202.py 틀
# 왼쪽 = 경쟁 스토리보드 칸(raw/sb, 공개 미리보기), 오른쪽 = 우리 판·실사·motion 미리보기 그림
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
ROWS = [('c0_open', 20, 'motion_preview/board_open.png', '0장 · 371칸 격자 + 질문 큰 글'),
        ('c0_stock', 21, 'bg/sn1/stock/27956814.mp4', '0장 · 식탁 신문 실사'),
        ('c1_boxes', 9, 'bg/sn1/board/boxes500.png', '1장 · 500 vs 100 상자'),
        ('c1_lines', 8, 'bg/sn1/board/lines86.png', '1장 · 1986→2026 두 선'),
        ('c2_fill', 4, 'motion_preview/board_fill.png', '2장 · 371칸 채우기(시작 달 전부)'),
        ('c2_mult', 3, 'bg/sn1/board/mult_open.png', '2장 · 3.78배 vs 2.40배'),
        ('c3_s27', 7, 'motion_preview/board_s27.png', '3장 · S&P500이 이긴 27칸'),
        ('c3_valley', 15, 'bg/sn1/board/valley9812.png', '3장 · 하락 막대 -81.1% vs -46.3%'),
        ('c3_table', 2, 'bg/sn1/board/table4.png', '3장 · 시작 위치별 4줄 표'),
        ('c4_hold', 11, 'bg/sn1/board/hold_5.png', '4장 · 들고 있는 길이 막대'),
        ('c4_loss', 17, 'bg/sn1/board/loss_table.png', '4장 · 손해 칸 표'),
        ('c5_formula', 16, 'bg/sn1/board/fx_formula.png', '5장 · 원화 배수 식'),
        ('c5_bars', 12, 'bg/sn1/board/fx_bars.png', '5장 · 1억 막대 둘 5.63억·3.34억'),
        ('c5_grids', 17, 'motion_preview/board_two_grids.png', '5장 · 달러/원화 격자 두 장'),
        ('c6_three', 3, 'bg/sn1/board/three_open.png', '6장 · 세 칸 3.78·3.07·2.40'),
        ('c6_period', 6, 'bg/sn1/board/my_period.png', '6장 · 장 머리 큰 글'),
        ('c7_trap1', 18, 'bg/sn1/board/trap1.png', '7장 · 함정 1 두 줄'),
        ('c7_trap2', 14, 'motion_preview/board_trap2.png', '7장 · 줄 세운 371개 막대'),
        ('c8_summary', 19, 'bg/sn1/board/summary.png', '8장 · 정리 표'),
        ('c8_stock', 21, 'bg/sn1/stock/8890683.mp4', '8장 · 해 질 녘 창가 실사'),
        ('c_asks', 6, 'motion_preview/board_asks.png', '1~7장 · 장 카드 ChapterAsk')]
if __name__ == '__main__':
    import sys
    for r, n, path, lab in [x for x in ROWS if len(sys.argv) < 2 or x[0] in sys.argv[1:]]:
        tile, ct = comp_tile(n)
        out = Image.new('RGB', (1920, 600), (250, 249, 246)); d = ImageDraw.Draw(out)
        d.text((20, 18), ct, font=F, fill=(40, 40, 40)); d.text((980, 18), '우리 · ' + lab, font=F, fill=(40, 40, 40))
        out.paste(fit(tile), (10, 56)); out.paste(fit(ours(path)), (970, 56))
        out.save(os.path.join(EP, 'shotcmp', r + '.jpg'), quality=88); print(r, ct)
