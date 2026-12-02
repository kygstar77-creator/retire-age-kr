# kospidec1203 그림(helio1203 틀) — 00 표지(차트: 28해 12월 막대), 01 달마다 오른 해 비율, 02 11월에 내린 해의 12월. 숫자는 ECOS 802Y001(calc2·calc3) 그대로
import os, json, glob
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image
import numpy as np
F = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\video\public\fonts'
fm.fontManager.addfont(F + r'\pd500.ttf'); fm.fontManager.addfont(F + r'\pd700.ttf')
plt.rcParams['font.family'] = fm.FontProperties(fname=F + r'\pd500.ttf').get_name()
def Bs(n): return fm.FontProperties(fname=F + r'\pd700.ttf', size=n)
RED, BLUE, INK, SUBC, ORG, GREY = '#DC2626', '#2563EB', '#111827', '#6B7280', '#EA580C', '#CBD5E1'
SRC = '한국은행 경제통계(ECOS) 코스피 일별 종가(원자료 한국거래소) · 11월 마지막 거래일 → 12월 마지막 거래일 · 파이어맵 계산'
rows = json.load(open('raw/ecos_802Y001_kospi.json', encoding='utf-8'))
last = {}
for t, v, _ in rows: last[(int(t[:4]), int(t[4:6]))] = float(v)
Y = list(range(1998, 2026))
def ret(y, m): return (last[(y, m)] / last[(y - 1, 12) if m == 1 else (y, m - 1)] - 1) * 100
dec = [ret(y, 12) for y in Y]; nov = [ret(y, 11) for y in Y]
assert sum(d > 0 for d in dec) == 17 and len(dec) == 28
TOPIC_PX, NUM_PX = 60, 64
BG = '#4A2E1A'
fig = plt.figure(figsize=(9, 9), dpi=100); fig.patch.set_facecolor(BG)
fig.text(0.07, 0.86, '코스피 12월', fontproperties=Bs(TOPIC_PX), color='white')
fig.text(0.07, 0.74, '28번 중 17번 올랐다', fontproperties=Bs(NUM_PX * 0.72), color='#FED7AA')
ax = fig.add_axes([0.06, 0.2, 0.88, 0.46]); ax.set_facecolor(BG)
ax.bar(range(28), dec, color=['#F87171' if d > 0 else '#93C5FD' for d in dec], width=0.7)
ax.axhline(0, color='#FED7AA', lw=1.5); ax.set_ylim(-15, 26); ax.axis('off')
for i, y in [(0, '1998'), (27, '2025')]:
    ax.text(i, -14.5, y, ha='center', fontproperties=Bs(22), color='white')
fig.text(0.07, 0.11, '빨강 = 오른 해 · 파랑 = 내린 해 (1998~2025년 12월)', fontproperties=Bs(20), color='white')
fig.text(0.07, 0.05, '한국은행 경제통계 코스피 종가 · 파이어맵 계산', fontsize=17, color='#FED7AA')
fig.savefig('pkg/img/00.png', dpi=100, facecolor=fig.get_facecolor()); plt.close(fig)
json.dump({'type': 'chart', 'source': '한국은행 경제통계(ECOS) 802Y001 코스피 일별 종가(원자료 한국거래소), 1998~2025년 12월 수익률(11월 마지막 거래일 → 12월 마지막 거래일), 12/2 받음(calc2_out_1202.txt)',
           'made_at': '2026-12-02', 'by': 'research/kospidec1203/mkimg.py', 'out': 'img/00.png', 'topic': '코스피 12월', 'num': '28번 중 17번',
           'topic_px': TOPIC_PX, 'num_px': int(NUM_PX * 0.72), 'follows': '경쟁 1 gr9gpvz69/224499676340 차트 캡처 · 7 juni_money/224499216348 지수 카드 · 3 brfmxrt/224500184878 차트'},
          open('pkg/cover_meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def frame(fig, title, sub):
    fig.text(0.04, 0.93, title, fontproperties=Bs(22), color=INK)
    fig.text(0.04, 0.88, sub, fontsize=13.5, color=SUBC)
    fig.text(0.04, 0.025, SRC, fontsize=9.5, color=SUBC)
# 01 달마다 오른 해 비율
up = [sum(ret(y, m) > 0 for y in Y) for m in range(1, 13)]
fig, ax = plt.subplots(figsize=(9, 6.4), dpi=100)
ax.bar(range(12), up, color=[ORG if m == 11 else GREY for m in range(12)], width=0.62)
for m in range(12):
    ax.text(m, up[m] + 0.3, f'{up[m]}', ha='center', fontproperties=Bs(16), color=ORG if m == 11 else INK)
ax.axhline(14, color=SUBC, lw=1, ls='--'); ax.text(-0.45, 13.3, '절반(14번)', ha='left', va='top', fontsize=11, color=SUBC)
ax.set_xticks(range(12)); ax.set_xticklabels([f'{m}월' for m in range(1, 13)], fontproperties=Bs(13)); ax.set_yticks([]); ax.set_ylim(0, 21.5)
[ax.spines[s].set_visible(False) for s in ('top', 'right', 'left')]
frame(fig, '28년 동안 달마다 몇 번 올랐나', '코스피 한 달 수익률이 플러스였던 해(1998~2025년, 28번 중)')
fig.subplots_adjust(top=0.82, bottom=0.1, left=0.04, right=0.97); fig.savefig('pkg/img/01.png', dpi=100); plt.close(fig)
# 02 11월에 내린 해 11번의 그해 12월
yy = [y for y, n in zip(Y, nov) if n < 0]; dd = [ret(y, 12) for y in yy]; nn = [ret(y, 11) for y in yy]
assert len(yy) == 11 and sum(d > 0 for d in dd) == 5
fig, ax = plt.subplots(figsize=(9, 6.4), dpi=100)
x = np.arange(len(yy))
ax.bar(x, dd, color=[RED if d > 0 else BLUE for d in dd], width=0.6)
for i in range(len(yy)):
    ax.text(x[i], dd[i] + (0.35 if dd[i] > 0 else -0.35), f'{dd[i]:+.1f}%', ha='center', va='bottom' if dd[i] > 0 else 'top', fontproperties=Bs(13), color=INK)
ax.axhline(0, color=INK, lw=1)
ax.set_xticks(x); ax.set_xticklabels([str(y) for y in yy], fontproperties=Bs(12.5)); ax.set_yticks([]); ax.set_ylim(-4.5, 10)
[ax.spines[s].set_visible(False) for s in ('top', 'right', 'left')]
frame(fig, '11월에 내린 해, 그해 12월은', '11월 코스피가 내린 11번 — 12월에 오른 해 5번, 내린 해 6번')
fig.subplots_adjust(top=0.82, bottom=0.1, left=0.03, right=0.97); fig.savefig('pkg/img/02.png', dpi=100); plt.close(fig)
im = Image.open('pkg/img/00.png'); im.resize((100, 100)).save('pkg/cover_100.png')
recent = sorted(glob.glob('../*/pkg/img/00.png'), key=os.path.getmtime, reverse=True)
recent = [p for p in recent if 'kospidec1203' not in p][:10]
board = Image.new('RGB', (11 * 160, 160), 'white'); board.paste(im.resize((160, 160)), (0, 0))
for i, p in enumerate(recent): board.paste(Image.open(p).convert('RGB').resize((160, 160)), ((i + 1) * 160, 0))
board.save('pkg/cover_board.png'); print('ok', [p.replace(os.sep, '/').split('/')[1] for p in recent])
