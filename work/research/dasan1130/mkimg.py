# dasan1130 그림(gwacheon1125 틀) — 00 표지(차트: 갈래별 같은 집 1년), 01 2021년 하반기 대비 갈래별, 02 다산신도시 반기 매매 건수. 숫자는 calc_out 그대로
import os, json, glob
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image
F = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\video\public\fonts'
fm.fontManager.addfont(F + r'\pd500.ttf'); fm.fontManager.addfont(F + r'\pd700.ttf')
plt.rcParams['font.family'] = fm.FontProperties(fname=F + r'\pd500.ttf').get_name()
def Bs(n): return fm.FontProperties(fname=F + r'\pd700.ttf', size=n)
BLUE, INK, SUBC, ORG, GREY = '#1D4ED8', '#111827', '#6B7280', '#EA580C', '#94A3B8'
SRC = '국토교통부 아파트 매매 실거래 · 경기 남양주시(12/1 받음, 취소된 거래 뺌) · 파이어맵 계산'
TOPIC_PX, NUM_PX = 58, 44
BG = '#134E4A'
fig = plt.figure(figsize=(9, 9), dpi=100); fig.patch.set_facecolor(BG)
fig.text(0.07, 0.86, '다산 아파트 시세', fontproperties=Bs(TOPIC_PX), color='white')
fig.text(0.07, 0.76, '같은 집 1년, 남양주 안에서', fontproperties=Bs(38), color='#CCFBF1')
ax = fig.add_axes([0.06, 0.17, 0.88, 0.5]); ax.set_facecolor(BG)
vals = [16.6, 4.6, 2.3]; labs = ['다산신도시', '별내동', '남양주 나머지']; txt = ['+17%', '+5%', '+2%']
ax.bar(range(3), vals, color=['#FB923C', GREY, GREY], width=0.55)
for i in range(3):
    ax.text(i, vals[i] + 0.5, txt[i], ha='center', va='bottom', fontproperties=Bs(NUM_PX), color='white')
    ax.text(i, -1.0, labs[i], ha='center', va='top', fontproperties=Bs(26), color='white')
ax.axhline(0, color='#CCFBF1', lw=1.5)
ax.set_ylim(-5, 23); ax.set_xlim(-0.6, 2.6); ax.axis('off')
fig.text(0.07, 0.1, '같은 단지·같은 넓이 중간값 · 2025년 6~10월 → 2026년 6~10월', fontproperties=Bs(20), color='white')
fig.text(0.07, 0.045, '국토부 실거래 · 파이어맵 계산', fontsize=17, color='#CCFBF1')
fig.savefig('pkg/img/00.png', dpi=100, facecolor=fig.get_facecolor()); plt.close(fig)
json.dump({'type': 'chart', 'source': '국토교통부 아파트 매매 실거래 API(경기 남양주시 41360) 2025.6~10월 vs 2026.6~10월 계약 같은 집 중간값(calc_out_1201.txt, 12/1 다시 받음)',
           'made_at': '2026-11-30', 'by': 'research/dasan1130/mkimg.py', 'out': 'img/00.png', 'topic': '다산 아파트 시세', 'num': '+17% / +5% / +2%',
           'topic_px': TOPIC_PX, 'num_px': NUM_PX, 'follows': '경쟁 5 real_estate_story/224468221815 요약 상자 · 8 ost1334/224489762564 순위 카드 · 7 fra04/224489246554 표·그래프'},
          open('pkg/cover_meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def frame(fig, title, sub):
    fig.text(0.04, 0.93, title, fontproperties=Bs(22), color=INK)
    fig.text(0.04, 0.88, sub, fontsize=13.5, color=SUBC)
    fig.text(0.04, 0.025, SRC, fontsize=10, color=SUBC)
import numpy as np
# 01 2021년 하반기 대비 갈래별
fig, ax = plt.subplots(figsize=(9, 6.4), dpi=100)
labs = ['다산신도시 (평형 35개)', '다산동 오래된 단지 (평형 42개)', '별내동 (평형 41개)', '남양주 나머지 (평형 414개)']; v = [5.1, -3.0, -13.1, -19.6]
txt = ['약 +5%', '약 -3%', '약 -13%', '약 -20%']
y = list(range(4))[::-1]
ax.barh(y, v, color=['#FB923C', '#93C5FD', GREY, GREY], height=0.55)
for yy, xx, t in zip(y, v, txt): ax.text(xx + (0.5 if xx >= 0 else -0.5), yy, t, va='center', ha='left' if xx >= 0 else 'right', fontproperties=Bs(20), color=INK)
ax.set_yticks(y); ax.set_yticklabels(labs, fontproperties=Bs(15)); ax.tick_params(axis='y', length=0, pad=8)
ax.set_xticks([]); ax.set_xlim(-30, 12); ax.axvline(0, color=INK, lw=1)
for s_ in ('top', 'left', 'bottom', 'right'): ax.spines[s_].set_visible(False)
frame(fig, '2021년 하반기 값과 비교하면', '같은 단지·같은 넓이 매매 중간값 · 2021년 7~12월 → 2026년 6~10월')
fig.subplots_adjust(top=0.82, bottom=0.08, left=0.36, right=0.97); fig.savefig('pkg/img/01.png', dpi=100); plt.close(fig)
# 02 다산신도시 반기 매매 건수
fig, ax = plt.subplots(figsize=(9, 6.4), dpi=100)
hl = ['2024년 하반기', '2025년 상반기', '2025년 하반기', '2026년 상반기']; tot = [547, 578, 911, 1171]
x = np.arange(4)
ax.bar(x, tot, 0.55, color=['#CBD5E1', '#CBD5E1', '#FB923C', '#FB923C'])
for i in range(4):
    ax.text(x[i], tot[i] + 20, f'{tot[i]:,}건', ha='center', fontproperties=Bs(20), color=INK)
ax.set_xticks(x); ax.set_xticklabels(hl, fontproperties=Bs(15)); ax.set_yticks([]); ax.set_ylim(0, 1350)
for s_ in ('top', 'right', 'left'): ax.spines[s_].set_visible(False)
frame(fig, '다산신도시 아파트 매매, 반년마다 몇 건', '다산동 2016년 이후 준공 26개 단지 · 계약 기준 · 취소된 거래 뺌')
fig.subplots_adjust(top=0.82, bottom=0.16, left=0.06, right=0.97); fig.savefig('pkg/img/02.png', dpi=100); plt.close(fig)
im = Image.open('pkg/img/00.png'); im.resize((100, 100)).save('pkg/cover_100.png')
recent = sorted(glob.glob('../*/pkg/img/00.png'), key=os.path.getmtime, reverse=True)
recent = [p for p in recent if 'dasan1130' not in p][:10]
board = Image.new('RGB', (11 * 160, 160), 'white'); board.paste(im.resize((160, 160)), (0, 0))
for i, p in enumerate(recent): board.paste(Image.open(p).convert('RGB').resize((160, 160)), ((i + 1) * 160, 0))
board.save('pkg/cover_board.png'); print('ok', [os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(p)))) for p in recent])
