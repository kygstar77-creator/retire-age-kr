# 12/19 LEV-1 제작 담당: 장면 계획 비교 그림 — BD-1 shotcmp/mk1209.py 틀. 장마다 한 장(경쟁 | 우리 짝 2~3줄 세로로)
# 왼쪽 = 경쟁 스토리보드 칸(raw/sb, 공개 미리보기), 오른쪽 = 완성 렌더(work/video/out/lev1_ds.mp4)에서 그 장면 70% 자리 한 장(shotcmp/ours/sNN.jpg)
import os, json, re, subprocess, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
EP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.normpath(os.path.join(EP, '..', '..', '..', '..'))
VID = os.path.join(WORK, 'video', 'out', 'lev1_ds.mp4')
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
# 장면 번호 → 시작 프레임·길이(work/video/lev1.json 순서대로 더함)
P = json.load(open(os.path.join(WORK, 'video', 'lev1.json'), encoding='utf-8')); ST = []; f0 = 0
for s in P['scenes']: ST.append((f0, s['frames'])); f0 += s['frames']
def ours(i):
    out = os.path.join(EP, 'shotcmp', 'ours', f's{i:02d}.jpg'); os.makedirs(os.path.dirname(out), exist_ok=True)
    if not os.path.exists(out):
        a, n = ST[i]; t = (a + 0.7 * n) / P['fps']
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-ss', f'{t:.2f}', '-i', VID, '-frames:v', '1', '-q:v', '3', out], check=True)
    return Image.open(out).convert('RGB')
def fit(im, W=940, H=530):
    s = min(W / im.width, H / im.height); im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    c = Image.new('RGB', (W, H), (30, 30, 30)); c.paste(im, ((W - im.width) // 2, (H - im.height) // 2)); return c
ROWS = {   # 12/19 최종 렌더 번호(49장면: 장면 11 판을 대사 박자대로 둘로 나눔, 12부터 +1)
 'cmp_lev1_ch0': [(9, 0, '0장 · 책상 노트북 실사'), (8, 1, '0장 · ETF 셋 목록'), (11, 2, '0장 · 238.1배 막대')],
 'cmp_lev1_ch1': [(4, 5, '1장 · +10%, -10% 표'), (12, 7, '1장 · 동전 모으는 손 실사'), (11, 8, '1장 · 357배 vs 238.1배 막대')],
 'cmp_lev1_ch2': [(8, 11, '2장 · 지수, QQQ, QLD 막대 셋'), (11, 12, '2장 · QQQ와 TQQQ 막대 둘(13.8배)'), (6, 13, '2장 · TQQQ 16년 흐름선·낙폭 띠')],
 'cmp_lev1_ch3': [(3, 15, '3장 · 1990년대 브라운관 모니터 실사'), (1, 16, '3장 · 2000년 고점 흐름선 셋'), (6, 20, '3장 · 2021년 고점 표')],
 'cmp_lev1_ch4': [(10, 26, '4장 · 기간별 막대 73.6%'), (13, 27, '4장 · 20년 안의 붕괴 흐름선'), (8, 29, '4장 · 1985년부터 vs 2010년 뒤')],
 'cmp_lev1_ch5': [(15, 31, '5장 · 가장 크게 빠진 폭 표'), (14, 32, '5장 · 20년 원금 밑 23.9%'), (5, 34, '5장 · QLD vs TQQQ 78.9%')],
 'cmp_lev1_ch6': [(12, 37, '6장 · 휴대폰 강의 실사'), (16, 38, '6장 · 사기 전 정해진 것 표')],
 'cmp_lev1_ch7': [(8, 43, '7장 · 목돈 한 번에 표'), (12, 44, '7장 · TQQQ 선이 끝나고 오른쪽은 빈 판')],
 'cmp_lev1_ch8': [(8, 46, '8장 · 세 줄 정리'), (3, 47, '8장 · 새벽 창밖 실사')],
}
if __name__ == '__main__':
    import sys
    for name, pairs in ROWS.items():
        if len(sys.argv) > 1 and name not in sys.argv[1:]: continue
        out = Image.new('RGB', (1920, 600 * len(pairs)), (250, 249, 246)); d = ImageDraw.Draw(out)
        for i, (n, s, lab) in enumerate(pairs):
            tile, ct = comp_tile(n); y = 600 * i
            d.text((20, y + 18), ct, font=F, fill=(40, 40, 40)); d.text((980, y + 18), '우리 · ' + lab, font=F, fill=(40, 40, 40))
            out.paste(fit(tile), (10, y + 56)); out.paste(fit(ours(s)), (970, y + 56))
        out.save(os.path.join(EP, 'shotcmp', name + '.png')); print(name, len(pairs))
