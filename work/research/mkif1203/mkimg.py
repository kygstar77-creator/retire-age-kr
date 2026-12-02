# mkif1203 그림 — 00 표지(1주 연간 분배금 2016~2025 + 2026 상반기), 01 2016년 1억원어치가 해마다 받은 분배금, 02 10년 합(받은 분배+남은 주식)
# 숫자 원본: mkif.com 분배 내역(raw/668b9e.html) · 종가 야후(원주가)·네이버 12/2 종가 — calc.py와 같은 값(assert)
import os, json, glob, datetime as D
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
F = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\video\public\fonts'
fm.fontManager.addfont(F + r'\pd500.ttf'); fm.fontManager.addfont(F + r'\pd700.ttf')
plt.rcParams['font.family'] = fm.FontProperties(fname=F + r'\pd500.ttf').get_name()
def Bs(n): return fm.FontProperties(fname=F + r'\pd700.ttf', size=n)
INK, SUBC, ACC, LIGHT, GRY = '#111827', '#6B7280', '#0F766E', '#99F6E4', '#94A3B8'
BG = '#0B3B36'
SRC = '맥쿼리인프라 분배 내역(mkif.com)·2026 상반기 IR 자료 · 종가 야후 파이낸스·네이버페이 증권(2026.12.02) · 파이어맵 계산 · 세전'
DPS = {2016: 400, 2017: 540, 2018: 622, 2019: 700, 2020: 720, 2021: 750, 2022: 770, 2023: 775, 2024: 760, 2025: 760}
P0, P_END = 8400, 9690; SH = 1e8 / P0
REC_Y = {2016: 200, 2017: 540, 2018: 622, 2019: 700, 2020: 720, 2021: 750, 2022: 770, 2023: 775, 2024: 760, 2025: 760, 2026: 350}
TOT = sum(REC_Y.values()); assert TOT == 6947
def man(v): return round(v / 1e4)
assert man(SH * TOT) == 8270 and man(SH * P_END) == 11536
def won(m):
    return f'{m//10000}억 {m%10000:,}만' if m >= 10000 else f'{m:,}만'

# 00 표지
fig = plt.figure(figsize=(9, 9), dpi=100); fig.patch.set_facecolor(BG)
fig.text(0.07, 0.86, '맥쿼리인프라 배당금 10년', fontproperties=Bs(46), color='white')
fig.text(0.07, 0.79, '1주에 1년 동안 준 분배금 (원)', fontproperties=Bs(26), color=LIGHT)
ax = fig.add_axes([0.06, 0.17, 0.9, 0.56]); ax.set_facecolor(BG)
Y = list(DPS); V = [DPS[y] for y in Y]
ax.bar(Y, V, color=['#FDE68A' if y in (2016, 2025) else '#5EEAD4' for y in Y], width=0.66)
for y in (2016, 2019, 2023, 2025):
    ax.text(y, DPS[y] + 18, f'{DPS[y]}', ha='center', va='bottom', fontproperties=Bs(26 if y in (2016, 2025) else 19), color='white')
ax.bar([2026.0], [350], color='#F87171', width=0.66)
ax.text(2026, 368, '350', ha='center', va='bottom', fontproperties=Bs(19), color='#FCA5A5')
ax.set_xticks(Y + [2026]); ax.set_xticklabels([f"'{str(y)[2:]}" for y in Y] + ["'26\n상반기"], fontsize=15, color='white')
ax.set_ylim(0, 900); ax.set_yticks([])
for s_ in ('top', 'right', 'left'): ax.spines[s_].set_visible(False)
ax.spines['bottom'].set_color('#5EEAD4'); ax.tick_params(colors='white', length=0)
fig.text(0.07, 0.075, '400원 → 760원, 올해 상반기는 350원', fontproperties=Bs(26), color='white')
fig.text(0.07, 0.03, '맥쿼리인프라 분배 내역(mkif.com) · 기준일 6월 30일·12월 31일 두 번 합 · 세전', fontsize=15, color=LIGHT)
fig.savefig('pkg/img/00.png', dpi=100, facecolor=fig.get_facecolor()); plt.close(fig)
json.dump({'type': 'chart', 'source': '맥쿼리인프라 공식 분배 내역 https://www.mkif.com/en/investor-centre/distributions.html (12/2 받음, raw/668b9e.html) — 1주 연간 분배금 2016~2025, 2026 상반기 350원',
           'made_at': str(D.date.today()), 'by': 'research/mkif1203/mkimg.py', 'out': 'img/00.png', 'topic': '맥쿼리인프라 배당금 10년',
           'num': '400원 → 760원, 올해 상반기는 350원', 'topic_px': 46, 'num_px': 26,
           'follows': '경쟁 1 ac9832·6 hisbid 표지(분배금 숫자 카드·최근 분배 막대) → 10년 막대 + 아래 큰 글자(ccetf1130 막대 틀)'},
          open('pkg/cover_meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def frame(fig, title, sub):
    fig.text(0.04, 0.93, title, fontproperties=Bs(22), color=INK)
    fig.text(0.04, 0.88, sub, fontsize=13.5, color=SUBC)
    fig.text(0.04, 0.025, SRC, fontsize=9.5, color=SUBC)

# 01 해마다 받은 돈
fig, ax = plt.subplots(figsize=(9, 6.2), dpi=100)
YY = list(range(2017, 2026)); M = [man(SH * REC_Y[y]) for y in YY]
assert M[0] == 643 and M[3] == 857 and M[6] == 923 and M[-1] == 905
ax.bar(YY, M, color=[ACC if y in (2017, 2023, 2025) else '#5EEAD4' for y in YY], width=0.62)
for y, m in zip(YY, M): ax.text(y, m + 12, f'{m}', ha='center', va='bottom', fontproperties=Bs(15), color=INK)
ax.set_ylim(0, 1080); ax.set_xticks(YY); ax.tick_params(labelsize=13, length=0); ax.set_yticks([])
for s_ in ('top', 'right', 'left'): ax.spines[s_].set_visible(False)
frame(fig, '2016년에 산 1억원어치가 해마다 받은 분배금 (만원)', '2016.12.01 종가 8,400원에 11,904주 · 주식 수 그대로 · 세금 떼기 전')
fig.subplots_adjust(top=0.82, bottom=0.1, left=0.05, right=0.97); fig.savefig('pkg/img/01.png', dpi=100); plt.close(fig)

# 02 10년 합
fig, ax = plt.subplots(figsize=(9, 5.6), dpi=100)
a, b = man(SH * TOT), man(SH * P_END)
ax.barh([1], [10000], color=GRY, height=0.5); ax.text(10000 + 250, 1, '넣은 돈 1억', va='center', fontproperties=Bs(17), color=INK)
ax.barh([0], [a], color=ACC, height=0.5); ax.barh([0], [b], left=[a], color='#5EEAD4', height=0.5)
ax.text(a / 2, 0, f'받은 분배금\n{won(a)}', ha='center', va='center', fontproperties=Bs(16), color='white')
ax.text(a + b / 2, 0, f'남은 주식\n{won(b)}', ha='center', va='center', fontproperties=Bs(16), color=INK)
ax.text(a + b + 250, 0, f'합 {won(a + b)}', va='center', fontproperties=Bs(17), color=INK)
ax.set_xlim(0, 24500); ax.set_ylim(-0.6, 1.6); ax.axis('off')
frame(fig, '1억원, 10년 뒤 (2016.12.01 → 2026.12.02)', '분배금 20번(2016년 12월 말 ~ 2026년 6월 말 기준일)을 꺼내 쓴 것으로 셈 · 유상증자 참여 안 함')
fig.subplots_adjust(top=0.8, bottom=0.08, left=0.03, right=0.97); fig.savefig('pkg/img/02.png', dpi=100); plt.close(fig)

from PIL import Image
im = Image.open('pkg/img/00.png'); im.resize((100, 100)).save('pkg/cover_100.png')
recent = [p for p in sorted(glob.glob('../*/pkg/img/00.png'), key=os.path.getmtime, reverse=True) if 'mkif1203' not in p][:10]
board = Image.new('RGB', (11 * 160, 160), 'white'); board.paste(im.convert('RGB').resize((160, 160)), (0, 0))
for i, p in enumerate(recent): board.paste(Image.open(p).convert('RGB').resize((160, 160)), ((i + 1) * 160, 0))
board.save('pkg/cover_board.png'); print('ok', a, b, a + b, M)
