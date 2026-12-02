# mapo1204 그림(helio1203 틀) — 00 표지(차트: 최고가 대비 요즘), 01 월별 거래 건수, 02 59㎡·84㎡ 연도별 중간값과 2021 최고. 숫자는 calc_out_1202.txt 그대로
import os, json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
import numpy as np
F = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\video\public\fonts'
fm.fontManager.addfont(F + r'\pd500.ttf'); fm.fontManager.addfont(F + r'\pd700.ttf')
plt.rcParams['font.family'] = fm.FontProperties(fname=F + r'\pd500.ttf').get_name()
def Bs(n): return fm.FontProperties(fname=F + r'\pd700.ttf', size=n)
BLUE, INK, SUBC, ORG, GREY = '#1D4ED8', '#111827', '#6B7280', '#EA580C', '#94A3B8'
SRC = '국토교통부 아파트 매매 실거래 · 서울 마포구 마포래미안푸르지오 1~4단지(12/2 받음, 취소 뺌) · 파이어맵 계산'
TOPIC_PX, NUM_PX = 54, 44
BG = '#1E3A5F'
# 00 표지: 최고 거래 vs 요즘 중간값(억)
fig = plt.figure(figsize=(9, 9), dpi=100); fig.patch.set_facecolor(BG)
fig.text(0.07, 0.86, '마포래미안푸르지오', fontproperties=Bs(TOPIC_PX), color='white')
fig.text(0.07, 0.77, '최고 거래 vs 요즘 중간값', fontproperties=Bs(36), color='#BFDBFE')
ax = fig.add_axes([0.06, 0.17, 0.88, 0.5]); ax.set_facecolor(BG)
pk = [23.5, 27.0]; now = [21.3, 25.65]; labs = ['59㎡(24평)', '84㎡(34평)']; dd = ['-9%', '-5%']
for i in range(2):
    ax.bar(i * 1.2 - 0.2, pk[i], width=0.36, color=GREY)
    ax.bar(i * 1.2 + 0.2, now[i], width=0.36, color='#FB923C')
    ax.text(i * 1.2 - 0.2, pk[i] + 0.4, f'{pk[i]:g}억', ha='center', fontproperties=Bs(24), color='white')
    ax.text(i * 1.2 + 0.2, now[i] + 0.4, dd[i], ha='center', fontproperties=Bs(NUM_PX), color='white')
    ax.text(i * 1.2, -1.2, labs[i], ha='center', va='top', fontproperties=Bs(28), color='white')
ax.set_ylim(-4, 34); ax.set_xlim(-0.7, 1.9); ax.axis('off')
fig.text(0.07, 0.1, '회색 최고 거래 · 주황 2026년 7~11월 중간값', fontproperties=Bs(20), color='white')
fig.text(0.07, 0.045, '국토부 실거래 · 파이어맵 계산', fontsize=17, color='#BFDBFE')
fig.savefig('pkg/img/00.png', dpi=100, facecolor=fig.get_facecolor()); plt.close(fig)
json.dump({'type': 'chart', 'source': '국토교통부 아파트 매매 실거래 API(서울 마포구 11440, 마포래미안푸르지오 1~4단지) 2021.1~2026.11 계약 — 평형별 최고 거래와 2026.7~11월 중간값(calc_out_1202.txt, 12/2 받음)',
           'made_at': '2026-12-02', 'by': 'research/mapo1204/mkimg.py', 'out': 'img/00.png', 'topic': '마포래미안푸르지오', 'num': '-9% / -5%',
           'topic_px': TOPIC_PX, 'num_px': NUM_PX, 'follows': '경쟁 3 dodo_now/224484361019 표·차트 · 4 hs_95/224482280221 표 이미지 · 1 mochi_995/224500589592 시세 차트 캡처'},
          open('pkg/cover_meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def frame(fig, title, sub):
    fig.text(0.04, 0.93, title, fontproperties=Bs(22), color=INK)
    fig.text(0.04, 0.88, sub, fontsize=13.5, color=SUBC)
    fig.text(0.04, 0.025, SRC, fontsize=9.5, color=SUBC)
# 01 월별 거래 건수 2025-01~2026-11
mc = {'2025-01':8,'2025-02':28,'2025-03':45,'2025-04':29,'2025-05':42,'2025-06':39,'2025-07':2,'2025-08':5,'2025-09':39,'2025-10':12,
      '2026-01':1,'2026-02':1,'2026-03':3,'2026-04':20,'2026-05':8,'2026-06':7,'2026-07':5,'2026-08':4,'2026-09':5,'2026-10':1,'2026-11':1}
ks = [f'2025-{m:02d}' for m in range(1, 13)] + [f'2026-{m:02d}' for m in range(1, 12)]
v = [mc.get(k, 0) for k in ks]
fig, ax = plt.subplots(figsize=(9, 6.4), dpi=100); fig.subplots_adjust(top=0.82, bottom=0.14, left=0.08, right=0.97)
ax.bar(range(len(ks)), v, color=[BLUE if k < '2025-11' else ORG for k in ks])
ax.axvline(9.6, color=INK, lw=1.5, ls='--'); ax.text(9.8, 44, '10월 20일\n토지거래허가구역', fontproperties=Bs(13), color=INK, va='top')
ax.text(11.5, 2, '0건', ha='center', fontproperties=Bs(14), color=ORG)
ax.set_xticks([0, 6, 12, 18]); ax.set_xticklabels(['2025.1', '2025.7', '2026.1', '2026.7'], fontproperties=Bs(13))
ax.set_yticks([0, 10, 20, 30, 40]); ax.tick_params(axis='y', labelsize=12, colors=SUBC)
for s in ('top', 'right'): ax.spines[s].set_visible(False)
frame(fig, '마포래미안푸르지오 월별 매매 거래 건수', '2025년 1~10월 249건 · 2026년 1~11월 56건 (1~4단지 전 평형)')
fig.savefig('pkg/img/01.png', dpi=100); plt.close(fig)
# 02 연도별 중간값과 2021년 최고
yrs = ['2021', '2022', '2023', '2024', '2025', '2026']
m59 = [15.5, 14.75, 13.5, 14.9, 18.15, 21.25]; m84 = [18.5, 18.325, 16.35, 18.5, 21.3, 24.8]
fig, ax = plt.subplots(figsize=(9, 6.4), dpi=100); fig.subplots_adjust(top=0.82, bottom=0.12, left=0.1, right=0.97)
x = np.arange(6)
ax.plot(x, m84, color=BLUE, lw=3, marker='o'); ax.plot(x, m59, color=ORG, lw=3, marker='o')
ax.axhline(19.45, color=BLUE, lw=1.2, ls=':'); ax.axhline(17.0, color=ORG, lw=1.2, ls=':')
ax.text(0.05, 19.65, '84㎡ 2021년 최고 19.45억', fontsize=12, color=BLUE); ax.text(0.05, 16.4, '59㎡ 2021년 최고 17억', fontsize=12, color=ORG)
ax.text(5.05, 24.8, '84㎡\n24.8억', fontproperties=Bs(14), color=BLUE, va='center'); ax.text(5.05, 21.25, '59㎡\n21.25억', fontproperties=Bs(14), color=ORG, va='center')
ax.set_xticks(x); ax.set_xticklabels(yrs, fontproperties=Bs(14)); ax.set_xlim(-0.3, 5.8); ax.set_ylim(12, 27)
ax.set_yticks([12, 15, 18, 21, 24, 27]); ax.set_yticklabels(['12억', '15억', '18억', '21억', '24억', '27억'], fontsize=12, color=SUBC)
for s in ('top', 'right'): ax.spines[s].set_visible(False)
frame(fig, '평형별 연도 매매 중간값', '점선은 2021년 한 해 가장 비쌌던 거래 · 2026년은 11월까지')
fig.savefig('pkg/img/02.png', dpi=100); plt.close(fig)
print('ok')
