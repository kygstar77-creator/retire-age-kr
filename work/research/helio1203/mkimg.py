# helio1203 그림(dasan1130 틀) — 00 표지(차트: 평형별 1년 변화), 01 84㎡ 분기별 가운데 값, 02 84㎡와 39㎡ 값 차이. 숫자는 calc_out_1202.txt 그대로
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
BLUE, INK, SUBC, ORG, GREY = '#1D4ED8', '#111827', '#6B7280', '#EA580C', '#94A3B8'
SRC = '국토교통부 아파트 매매 실거래 · 서울 송파구 헬리오시티(12/2 받음, 취소·직거래 뺌) · 파이어맵 계산'
TOPIC_PX, NUM_PX = 58, 44
BG = '#3B2F63'
fig = plt.figure(figsize=(9, 9), dpi=100); fig.patch.set_facecolor(BG)
fig.text(0.07, 0.86, '헬리오시티 실거래가', fontproperties=Bs(TOPIC_PX), color='white')
fig.text(0.07, 0.76, '평형별 1년, 같은 달끼리', fontproperties=Bs(38), color='#E9D5FF')
ax = fig.add_axes([0.06, 0.17, 0.88, 0.5]); ax.set_facecolor(BG)
vals = [16.1, 3.0, 1.2]; labs = ['39㎡', '59㎡', '84㎡']; txt = ['+16%', '+3%', '+1%']
ax.bar(range(3), vals, color=['#FB923C', GREY, GREY], width=0.55)
for i in range(3):
    ax.text(i, vals[i] + 0.5, txt[i], ha='center', va='bottom', fontproperties=Bs(NUM_PX), color='white')
    ax.text(i, -1.0, labs[i], ha='center', va='top', fontproperties=Bs(30), color='white')
ax.axhline(0, color='#E9D5FF', lw=1.5)
ax.set_ylim(-5, 22); ax.set_xlim(-0.6, 2.6); ax.axis('off')
fig.text(0.07, 0.1, '평형별 매매 중간값 · 2025년 7~11월 → 2026년 7~11월', fontproperties=Bs(20), color='white')
fig.text(0.07, 0.045, '국토부 실거래 · 파이어맵 계산', fontsize=17, color='#E9D5FF')
fig.savefig('pkg/img/00.png', dpi=100, facecolor=fig.get_facecolor()); plt.close(fig)
json.dump({'type': 'chart', 'source': '국토교통부 아파트 매매 실거래 API(서울 송파구 11710, 헬리오시티 aptSeq 11710-8865) 2025.7~11월 vs 2026.7~11월 계약 평형별 중간값(calc_out_1202.txt, 12/2 받음)',
           'made_at': '2026-12-02', 'by': 'research/helio1203/mkimg.py', 'out': 'img/00.png', 'topic': '헬리오시티 실거래가', 'num': '+16% / +3% / +1%',
           'topic_px': TOPIC_PX, 'num_px': NUM_PX, 'follows': '경쟁 5 ilovelsj_/224495551972 표·차트 · 3 wutjsdkenl/224499053044 표 이미지 · 2 money_download/224497213460 차트'},
          open('pkg/cover_meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def frame(fig, title, sub):
    fig.text(0.04, 0.93, title, fontproperties=Bs(22), color=INK)
    fig.text(0.04, 0.88, sub, fontsize=13.5, color=SUBC)
    fig.text(0.04, 0.025, SRC, fontsize=10, color=SUBC)
# 01 84㎡ 반기별 가운데 값(분기 표를 반기로 묶지 않고 calc 분기 값 중 해마다 상·하 대표 대신 분기 그대로 선)
q = [('21.1', 20.95), ('21.2', 20.90), ('21.3', 22.30), ('21.4', 22.55), ('22.1', 22.00), ('22.2', 21.55), ('22.3', 21.00), ('22.4', 17.50),
     ('23.1', 18.00), ('23.2', 18.93), ('23.3', 19.80), ('23.4', 20.00), ('24.1', 20.00), ('24.2', 20.80), ('24.3', 22.70), ('24.4', 23.10),
     ('25.1', 24.00), ('25.2', 26.60), ('25.3', 28.40), ('25.4', 29.50), ('26.1', 30.00), ('26.2', 28.00), ('26.3', 30.00), ('26.4', 29.20)]
fig, ax = plt.subplots(figsize=(9, 6.4), dpi=100)
x = np.arange(len(q)); v = [b for _, b in q]
ax.plot(x, v, color=BLUE, lw=3); ax.scatter(x, v, color=BLUE, s=22, zorder=3)
for i, t in [(3, '2021년 4분기\n22.6억'), (7, '2022년 4분기\n17.5억'), (20, '2026년 1분기\n30.0억')]:
    ax.annotate(t, (x[i], v[i]), xytext=(0, 14 if i != 7 else -44), textcoords='offset points', ha='center', fontproperties=Bs(14), color=ORG if i == 20 else INK)
ax.scatter([x[-1]], [v[-1]], color=ORG, s=60, zorder=4); ax.annotate('10~11월\n29.2억', (x[-1], v[-1]), xytext=(-8, -46), textcoords='offset points', ha='center', fontproperties=Bs(14), color=ORG)
ax.set_xticks([0, 4, 8, 12, 16, 20]); ax.set_xticklabels(['2021', '2022', '2023', '2024', '2025', '2026'], fontproperties=Bs(14))
ax.set_yticks([16, 20, 24, 28, 32]); ax.set_yticklabels(['16억', '20억', '24억', '28억', '32억'], fontsize=12, color=SUBC); ax.set_ylim(14, 33)
ax.grid(axis='y', color='#E5E7EB'); [ax.spines[s].set_visible(False) for s in ('top', 'right', 'left')]
frame(fig, '헬리오시티 84㎡, 분기마다 매매 중간값', '전용 84㎡ 계약 기준 · 2026년 4분기는 10~11월 7건(신고 덜 들어옴)')
fig.subplots_adjust(top=0.82, bottom=0.1, left=0.08, right=0.97); fig.savefig('pkg/img/01.png', dpi=100); plt.close(fig)
# 02 84㎡와 39㎡ 값 차이
fig, ax = plt.subplots(figsize=(9, 6.4), dpi=100)
lab = ['1년 전\n(2025년 7~11월)', '요즘\n(2026년 7~11월)']; m39 = [17.10, 19.85]; m84 = [29.00, 29.35]
xx = np.arange(2); w = 0.32
ax.bar(xx - w / 2, m39, w, color='#FB923C', label='39㎡'); ax.bar(xx + w / 2, m84, w, color='#CBD5E1', label='84㎡')
for i in range(2):
    ax.text(xx[i] - w / 2, m39[i] + 0.4, f'{m39[i]:.2f}억', ha='center', fontproperties=Bs(16), color=INK)
    ax.text(xx[i] + w / 2, m84[i] + 0.4, f'{m84[i]:.2f}억', ha='center', fontproperties=Bs(16), color=INK)
ax.text(0, 33.5, '차이 11.9억', ha='center', fontproperties=Bs(20), color=INK); ax.text(1, 33.5, '차이 9.5억', ha='center', fontproperties=Bs(20), color=ORG)
ax.set_xticks(xx); ax.set_xticklabels(lab, fontproperties=Bs(15)); ax.set_yticks([]); ax.set_ylim(0, 37)
ax.legend(prop=Bs(14), frameon=False, loc='upper left', bbox_to_anchor=(0.0, 0.9))
[ax.spines[s].set_visible(False) for s in ('top', 'right', 'left')]
frame(fig, '39㎡와 84㎡, 값 차이가 줄었어요', '평형별 매매 중간값 · 같은 달(7~11월)끼리 비교')
fig.subplots_adjust(top=0.82, bottom=0.16, left=0.06, right=0.97); fig.savefig('pkg/img/02.png', dpi=100); plt.close(fig)
im = Image.open('pkg/img/00.png'); im.resize((100, 100)).save('pkg/cover_100.png')
recent = sorted(glob.glob('../*/pkg/img/00.png'), key=os.path.getmtime, reverse=True)
recent = [p for p in recent if 'helio1203' not in p][:10]
board = Image.new('RGB', (11 * 160, 160), 'white'); board.paste(im.resize((160, 160)), (0, 0))
for i, p in enumerate(recent): board.paste(Image.open(p).convert('RGB').resize((160, 160)), ((i + 1) * 160, 0))
board.save('pkg/cover_board.png'); print('ok', [p.split(os.sep)[-4] if os.sep in p else p for p in recent])
