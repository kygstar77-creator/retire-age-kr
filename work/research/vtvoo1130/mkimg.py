# vtvoo1130 그림(ccetf1130 틀) — 00 표지(2008.6~ 1억 VT vs SPY), 01 18년 흐름, 02 해마다 수익률 VT vs SPY.
# 숫자는 calc.py와 같은 규칙(adjclose = 배당 다시 산 값) — assert로 calc_out.txt와 맞춤.
import os, json, glob, datetime as D
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib import font_manager as fm
F = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\video\public\fonts'
fm.fontManager.addfont(F + r'\pd500.ttf'); fm.fontManager.addfont(F + r'\pd700.ttf')
plt.rcParams['font.family'] = fm.FontProperties(fname=F + r'\pd500.ttf').get_name()
def Bs(n): return fm.FontProperties(fname=F + r'\pd700.ttf', size=n)
INK, SUBC, ORG, NAVY, GRY = '#111827', '#6B7280', '#EA580C', '#1E3A5F', '#94A3B8'
BG = '#4A1620'
ES = '2026.12.1'
SRC = f'야후 파이낸스 일별 종가(배당 다시 산 값, {ES}까지) · 뱅가드 상품 정보 · 파이어맵 계산 · 달러 기준·세전'


def load(t):
    r = json.load(open(f'raw/{t}.json'))['chart']['result'][0]
    return {D.datetime.utcfromtimestamp(ts).date(): a for ts, a in zip(r['timestamp'], r['indicators']['adjclose'][0]['adjclose']) if a}


vt, spy = load('VT'), load('SPY')
days = sorted(set(vt) & set(spy)); d0, d1 = days[0], days[-1]
V = [(d, vt[d] / vt[d0]) for d in days]; S = [(d, spy[d] / spy[d0]) for d in days]
assert abs(V[-1][1] - 4.5061) < 0.0006 and abs(S[-1][1] - 8.0316) < 0.0006, (V[-1], S[-1])


def won(v):
    m = round(v * 1e4)
    return f'{m//10000}억 {m%10000:,}만' if m % 10000 else f'{m//10000}억'


# 00 표지
fig = plt.figure(figsize=(9, 9), dpi=100); fig.patch.set_facecolor(BG)
fig.text(0.07, 0.86, 'VT vs S&P500, 18년 결과', fontproperties=Bs(48), color='white')
fig.text(0.07, 0.785, '2008년 6월에 1억원 넣었다면 (배당 다시 삼)', fontproperties=Bs(26), color='#FDE68A')
ax = fig.add_axes([0.08, 0.2, 0.84, 0.52]); ax.set_facecolor(BG)
R = [('VT (전 세계)', V[-1][1], ORG), ('SPY (S&P500)', S[-1][1], GRY)]
ax.bar(range(2), [v for _, v, _ in R], color=[c for _, _, c in R], width=0.55)
for i, (n, v, _) in enumerate(R):
    ax.text(i, v + 0.15, won(v) + '원', ha='center', va='bottom', fontproperties=Bs(34), color='white')
    ax.text(i, -0.2, n, ha='center', va='top', fontproperties=Bs(28), color='white')
ax.axhline(1.0, color='#FDE68A', lw=2, ls='--')
ax.text(1.52, 1.1, '넣은 돈 1억', ha='right', va='bottom', fontproperties=Bs(20), color='#FDE68A')
ax.set_ylim(-1.2, 9.6); ax.set_xlim(-0.55, 1.55); ax.axis('off')
fig.text(0.07, 0.085, '사는 날을 바꿔 5년씩 3,383번 비교해도 모두 S&P500', fontproperties=Bs(24), color='white')
fig.text(0.07, 0.035, f'{ES} 미국 종가 · 2008.6.26에 샀다고 침 · 달러 기준, 세금 떼기 전', fontsize=17, color='#FDE68A')
fig.savefig('pkg/img/00.png', dpi=100, facecolor=fig.get_facecolor()); plt.close(fig)
json.dump({'type': 'chart', 'source': '야후 파이낸스 chart API VT·SPY 일별 adjclose(12/2 다시 받음, 네이버페이 증권 12/1 종가와 대조, 같은 방법 10년 연평균이 뱅가드 공시와 같음 VT 11.91 vs 11.92·VOO 14.62 vs 14.64(11/30 기준))로 2008-06-26~2026-12-01 1억원 직접 계산, calc_out_1202.txt',
           'made_at': str(D.date.today()), 'by': 'research/vtvoo1130/mkimg.py', 'out': 'img/00.png', 'topic': 'VT vs S&P500, 18년 결과',
           'num': '4억 4,448만 · 7억 9,150만 (넣은 돈 1억)', 'topic_px': 48, 'num_px': 34,
           'follows': '경쟁 2 gogooma80- 첫 그림(두 상품 수익 비교 화면) + 경쟁 5 blackzaket 비교 카드 → 숫자 막대 두 개(ccetf1130 막대 틀), 바탕 짙은 초록'},
          open('pkg/cover_meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def frame(fig, title, sub):
    fig.text(0.04, 0.93, title, fontproperties=Bs(22), color=INK)
    fig.text(0.04, 0.88, sub, fontsize=13.5, color=SUBC)
    fig.text(0.04, 0.025, SRC, fontsize=10, color=SUBC)


# 01 18년 흐름
fig, ax = plt.subplots(figsize=(9, 6.6), dpi=100)
ax.plot([x[0] for x in S], [x[1] for x in S], color=NAVY, lw=2.4, label='SPY (S&P500)')
ax.plot([x[0] for x in V], [x[1] for x in V], color=ORG, lw=2.4, label='VT (전 세계)')
ax.axhline(1.0, color=GRY, lw=1.2, ls=':')
low = D.date(2009, 3, 9)
ax.annotate('2009.3.9 바닥\nVT -50.3% · SPY -47.2%', (low, dict(V)[low]), xytext=(D.date(2010, 6, 1), 2.6), fontproperties=Bs(13), color=INK, arrowprops=dict(arrowstyle='-', color=INK, lw=1))
ax.annotate(won(S[-1][1]), (d1, S[-1][1]), xytext=(D.date(2021, 6, 1), 8.4), fontproperties=Bs(15), color=NAVY, arrowprops=dict(arrowstyle='-', color=NAVY, lw=1))
ax.annotate(won(V[-1][1]), (d1, V[-1][1]), xytext=(D.date(2023, 1, 1), 1.3), fontproperties=Bs(15), color=ORG, arrowprops=dict(arrowstyle='-', color=ORG, lw=1))
ax.set_yticks(range(0, 10)); ax.set_yticklabels(['0'] + [f'{i}억' for i in range(1, 10)], fontsize=12)
ax.xaxis.set_major_locator(mdates.YearLocator(3)); ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
ax.tick_params(labelsize=12); ax.grid(axis='y', color='#E5E7EB'); ax.set_ylim(0, 9.2)
for s_ in ('top', 'right'): ax.spines[s_].set_visible(False)
ax.legend(loc='upper left', frameon=False, prop=Bs(13))
frame(fig, '1억원, 18년 동안 날마다 얼마였나', '2008년 6월 26일에 1억원어치 삼 · 배당은 받은 날 다시 삼 · 점선 1억 = 넣은 돈')
fig.subplots_adjust(top=0.84, bottom=0.1, left=0.08, right=0.97); fig.savefig('pkg/img/01.png', dpi=100); plt.close(fig)

# 02 해마다
Y = list(range(2009, 2026)); rv = []; rs = []
for y in Y:
    a = max(d for d in days if d.year < y); b = max(d for d in days if d.year == y)
    rv.append((vt[b] / vt[a] - 1) * 100); rs.append((spy[b] / spy[a] - 1) * 100)
win = [y for y, a, b in zip(Y, rv, rs) if a > b]
assert win == [2009, 2012, 2017, 2022, 2025], win
fig, ax = plt.subplots(figsize=(9, 6.2), dpi=100)
x = range(len(Y))
ax.bar([i - 0.2 for i in x], rv, width=0.4, color=ORG, label='VT')
ax.bar([i + 0.2 for i in x], rs, width=0.4, color=NAVY, label='SPY')
for i, y in enumerate(Y):
    if y in win: ax.text(i, max(rv[i], rs[i], 0) + 1.5, 'VT', ha='center', fontproperties=Bs(12), color=ORG)
ax.axhline(0, color=INK, lw=0.8)
ax.set_xticks(list(x)); ax.set_xticklabels([str(y)[2:] for y in Y], fontsize=12)
ax.set_yticks([-30, -15, 0, 15, 30]); ax.set_yticklabels(['-30%', '-15%', '0', '15%', '30%'], fontsize=12)
for s_ in ('top', 'right'): ax.spines[s_].set_visible(False)
ax.legend(loc='lower left', frameon=False, prop=Bs(13)); ax.set_ylim(-36, 40)
frame(fig, '해마다 수익률, VT가 앞선 해는 17년 중 5년', '배당 다시 산 1년 수익률 · 위에 VT라 적힌 해가 VT가 앞선 해 (09·12·17·22·25년)')
fig.subplots_adjust(top=0.8, bottom=0.1, left=0.08, right=0.97); fig.savefig('pkg/img/02.png', dpi=100); plt.close(fig)

from PIL import Image
im = Image.open('pkg/img/00.png'); im.resize((100, 100)).save('pkg/cover_100.png')
recent = [p for p in sorted(glob.glob('../*/pkg/img/00.png'), key=os.path.getmtime, reverse=True) if 'vtvoo1130' not in p][:10]
board = Image.new('RGB', (11 * 160, 160), 'white'); board.paste(im.convert('RGB').resize((160, 160)), (0, 0))
for i, p in enumerate(recent): board.paste(Image.open(p).convert('RGB').resize((160, 160)), ((i + 1) * 160, 0))
board.save('pkg/cover_board.png'); print('ok', won(V[-1][1]), won(S[-1][1]), win)
