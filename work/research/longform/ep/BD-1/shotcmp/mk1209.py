# 12/9 PD 13:1x: BD-1 장면 계획 비교 그림 — SN-1 shotcmp/mk1207.py 틀, 장마다 한 장(경쟁 | 우리 짝 2~3줄 세로로)
# 왼쪽 = 경쟁 스토리보드 칸(raw/sb, 공개 미리보기), 오른쪽 = 우리 판·실사·motion 미리보기(motion은 끝 1초 전 프레임)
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
        png = full + '.cmp.png'
        ss = ['-sseof', '-1'] if 'motion_preview' in full else ['-ss', '2']
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', *ss, '-i', full, '-frames:v', '1', png])
        im = Image.open(png).convert('RGB'); os.remove(png); return im
    return Image.open(full).convert('RGB')
def fit(im, W=940, H=530):
    s = min(W / im.width, H / im.height); im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    c = Image.new('RGB', (W, H), (30, 30, 30)); c.paste(im, ((W - im.width) // 2, (H - im.height) // 2)); return c
M = 'motion_preview/'
ROWS = {
 'cmp_bd1_open': [(16, 'bg/bd1/stock/30975009.mp4', '0장 · 겨울 오후 중층 단지 원경'), (1, 'bg/bd1/board/myth_q.png', '0장 · 통념 질문 판'), (2, 'bg/bd1/board/deals18k.png', '0장 · 큰 숫자 1만 8천 건')],
 'cmp_bd1_ch1': [(19, M + 'bd1_dongmap_on.mp4', '1장 · 동 칸에 145곳 점 켜짐'), (3, M + 'bd1_dongmap_49.mp4', '1장 · 빠진 49곳·36곳 칠'), (25, M + 'bd1_dongmap_color.mp4', '1장 · 동별 진하기 14%~59%')],
 'cmp_bd1_ch2': [(24, 'bg/bd1/board/law_line.png', '2장 · 법 한 줄'), (23, 'bg/bd1/board/zone1_cards.png', '2장 · 1차 구역 카드'), (3, M + 'bd1_dongmap_3color.mp4', '2장 · 145곳 세 색')],
 'cmp_bd1_ch3': [(9, M + 'bd1_flow3.mp4', '3장 · 분기 흐름선 세 줄'), (6, 'bg/bd1/board/first_a.png', '3장 · 발표 뒤 첫해 막대 열림'), (10, 'bg/bd1/board/sameage_a.png', '3장 · 같은 나이끼리')],
 'cmp_bd1_ch31': [(12, 'bg/bd1/board/p1_dots.png', '3-1장 · 1차 12곳 점'), (6, 'bg/bd1/board/p1_low_a.png', '3-1장 · 25% vs 6%'), (20, 'bg/bd1/board/won84_a.png', '3-1장 · 84㎡ 식')],
 'cmp_bd1_ch4': [(8, 'bg/bd1/board/p2_bars_a.png', '4장 · 2차 막대'), (18, 'bg/bd1/board/parktown_a.png', '4장 · 파크타운 펼침'), (27, 'bg/bd1/board/hansol456.png', '4장 · 한솔 주공 4·5·6')],
 'cmp_bd1_ch41': [(21, 'bg/bd1/board/size_a.png', '4-1장 · 집 크기 세 칸'), (12, 'bg/bd1/board/size8.png', '4-1장 · 단지 여덟 줄'), (16, 'bg/bd1/stock/41093332.mp4', '4-1장 · 창가 화분 실사')],
 'cmp_bd1_ch5': [(6, 'bg/bd1/board/deals_a.png', '5장 · 거래 건수 막대'), (22, 'bg/bd1/board/ask_vs_real.png', '5장 · 부르는 값 vs 팔린 값'), (16, 'bg/bd1/stock/853985.mp4', '5장 · 휴대폰 넘기는 손')],
 'cmp_bd1_ch6': [(14, 'bg/bd1/board/three_roads.png', '6장 · 세 갈래'), (11, 'bg/bd1/board/cal2027.png', '6장 · 달력 점'), (16, 'bg/bd1/stock/38259256.mp4', '6장 · 지도 펼치는 손')],
 'cmp_bd1_ch7': [(9, M + 'bd1_flow3_window.mp4', '7장 · 기간 창 둘'), (14, 'bg/bd1/board/two_traps_age.png', '7장 · 나이·크기 두 칸'), (24, 'bg/bd1/board/unfold_names.png', '7장 · 구역 이름→단지 이름')],
 'cmp_bd1_end': [(13, 'bg/bd1/board/summary.png', '8장 · 정리 표'), (16, 'bg/bd1/stock/38259259.mp4', '8장 · 해 질 녘 단지 길')],
}
if __name__ == '__main__':
    import sys
    for name, pairs in ROWS.items():
        if len(sys.argv) > 1 and name not in sys.argv[1:]: continue
        out = Image.new('RGB', (1920, 600 * len(pairs)), (250, 249, 246)); d = ImageDraw.Draw(out)
        for i, (n, path, lab) in enumerate(pairs):
            tile, ct = comp_tile(n); y = 600 * i
            d.text((20, y + 18), ct, font=F, fill=(40, 40, 40)); d.text((980, y + 18), '우리 · ' + lab, font=F, fill=(40, 40, 40))
            out.paste(fit(tile), (10, y + 56)); out.paste(fit(ours(path)), (970, y + 56))
        out.save(os.path.join(EP, 'shotcmp', name + '.png')); print(name, len(pairs))
