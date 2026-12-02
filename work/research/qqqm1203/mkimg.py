# qqqm1203 그림 — 01 해마다 1억 차이(만원), 02 보수만으로 기대 vs 실제. 숫자는 calc.py·calc2.py 그대로(야후 일별 종가·분배금 재투자)
import os, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
F = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\video\public\fonts'
fm.fontManager.addfont(F + r'\pd500.ttf'); fm.fontManager.addfont(F + r'\pd700.ttf')
plt.rcParams['font.family'] = fm.FontProperties(fname=F + r'\pd500.ttf').get_name()
def Bs(n): return fm.FontProperties(fname=F + r'\pd700.ttf', size=n)
INK, SUBC, ORG, GREY, BLUE = '#111827', '#6B7280', '#EA580C', '#CBD5E1', '#2563EB'
SRC = '야후 파이낸스 QQQ·QQQM 일별 종가·분배금(받은 날 종가로 재투자) · 달러 수익률×1억 · 환율·세금·수수료 뺌 · 파이어맵 계산'
out = open('calc_out_1202.txt', encoding='utf-8').read()
yr = [(int(m.group(1)), int(m.group(2))) for m in re.finditer(r'^(\d{4}) .*1억 (-?\d+)$', out, re.M)]
assert len(yr) == 7 and sum(v > 0 for _, v in yr) == 6
def frame(fig, title, sub):
    fig.text(0.04, 0.93, title, fontproperties=Bs(22), color=INK)
    fig.text(0.04, 0.88, sub, fontsize=13.5, color=SUBC)
    fig.text(0.04, 0.025, SRC, fontsize=9.5, color=SUBC)
fig, ax = plt.subplots(figsize=(9, 6.4), dpi=100)
lab = ['2020\n(10월~)', '2021', '2022', '2023', '2024', '2025', '2026\n(~12/1)']
v = [x / 1e4 for _, x in yr]
ax.bar(range(7), v, color=[ORG if x == max(v) else (BLUE if x < 0 else GREY) for x in v], width=0.6)
for i, x in enumerate(v):
    ax.text(i, x + (0.5 if x >= 0 else -1.6), f'{x:+.1f}만', ha='center', fontproperties=Bs(15), color=ORG if x == max(v) else INK)
ax.axhline(0, color=INK, lw=1)
ax.set_xticks(range(7)); ax.set_xticklabels(lab, fontproperties=Bs(13)); ax.set_yticks([]); ax.set_ylim(-8, 19)
[ax.spines[s].set_visible(False) for s in ('top', 'right', 'left', 'bottom')]
frame(fig, '해마다 1억 넣었다면 QQQM이 더 남은 돈', '연초 1억 → 연말, QQQM에서 QQQ를 뺀 값(만원) · 7번 중 6번 QQQM이 앞섬')
fig.subplots_adjust(top=0.82, bottom=0.13, left=0.04, right=0.97); fig.savefig('pkg/img/01.png', dpi=100); plt.close(fig)
o2 = open('calc2_out_1202.txt', encoding='utf-8').read()
m = re.search(r'기대 QQQM 더 남음 (\d+) 실제 (\d+)', o2); exp, act = int(m.group(1)) / 1e4, int(m.group(2)) / 1e4
assert round(exp) == 68 and round(act) == 77 or round(act) == 76
fig, ax = plt.subplots(figsize=(9, 6.4), dpi=100)
ax.barh([1, 0], [exp, act], color=[GREY, ORG], height=0.5)
ax.text(exp + 1, 1, f'약 {exp:.0f}만원', va='center', fontproperties=Bs(20), color=INK)
ax.text(act + 1, 0, f'약 {act:.0f}만원', va='center', fontproperties=Bs(20), color=ORG)
ax.set_yticks([1, 0]); ax.set_yticklabels(['보수 차이만 뺐을 때', '실제 차이'], fontproperties=Bs(16)); ax.set_xticks([]); ax.set_xlim(0, 100)
[ax.spines[s].set_visible(False) for s in ('top', 'right', 'bottom')]
frame(fig, '1억, 6년 동안 QQQM이 더 남은 돈', '2020.10.13 → 2026.12.1 · 보수 차이 연 0.05%p(2025.12.22부터 0.03%p)')
fig.subplots_adjust(top=0.82, bottom=0.12, left=0.3, right=0.96); fig.savefig('pkg/img/02.png', dpi=100); plt.close(fig)
print('ok', yr, exp, act)
