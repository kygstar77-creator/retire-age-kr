# 12/19 PD: JS-1 판 비교 그림(BD-1 mk1209 틀) — 실사 9자리는 motion 납품 뒤 더함
# (옛) BD-1 장면 계획 비교 그림 — SN-1 shotcmp/mk1207.py 틀, 장마다 한 장(경쟁 | 우리 짝 2~3줄 세로로)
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
B = 'bg/js1/board/'
ROWS = {
 'cmp_js1_ch0': [(5, B + 'b00_half_a.png', '0장 · 절반 넘음 열림'), (8, B + 'b01_updown.png', '0장 · 올랐다?|내렸다?'), (11, B + 'b02_dots.png', '0장 · 짝 3,649개 점')],
 'cmp_js1_ch1': [(2, B + 'b10_count.png', '1장 · 달마다 계약 수'), (17, B + 'b11_30days.png', '1장 · 신고 30일 조문'), (5, B + 'b12_circles.png', '1장 · 월세 낀 몫 원'), (5, B + 'b13_84.png', '1장 · 84㎡ 두 해')],
 'cmp_js1_ch2': [(1, B + 'b20_map.png', '2장 · 25개 구 지도'), (1, B + 'b21_map_two.png', '2장 · 거꾸로 간 두 구')],
 'cmp_js1_ch3': [(11, B + 'b30_pair.png', '3장 · 같은 단지 짝'), (11, B + 'b31_85_a.png', '3장 · 100개 중 85'), (2, B + 'b32_1e2e.png', '3장 · 1억·2억 넘게'), (2, B + 'b33_gu.png', '3장 · 구별 짝 막대')],
 'cmp_js1_ch4': [(5, B + 'b40_flip.png', '4장 · 구 값 vs 짝 값'), (2, B + 'b41_seocho.png', '4장 · 서초 두 단지'), (11, B + 'b42_dobong_ep.png', '4장 · 도봉·은평 한 단지'), (10, B + 'b43_ne.png', '4장 · 구 전체 ≠ 우리 단지')],
 'cmp_js1_ch5': [(5, B + 'b50_ten.png', '5장 · 열 건 중 갱신'), (17, B + 'b51_once.png', '5장 · 1회 조문'), (16, B + 'b52_window.png', '5장 · 6개월~2개월 달력'), (12, B + 'b53_5pct_a.png', '5장 · 5% 식'), (15, B + 'b54_implied.png', '5장 · 요구권 vs 묵시적')],
 'cmp_js1_ch6': [(13, B + 'b60_cap.png', '6장 · 상한 낮은 쪽'), (14, B + 'b61_437_a.png', '6장 · 43만 7,500원 식'), (15, B + 'b62_howto.png', '6장 · 보는 순서')],
 'cmp_js1_ch7': [(15, B + 'b70_summary.png', '7장 · 정리'), (13, B + 'b71_check.png', '7장 · 확인 세 가지'), (13, B + 'b72_limits.png', '7장 · 한계')],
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
