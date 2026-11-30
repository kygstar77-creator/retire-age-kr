# ccetf1130 그림(plusdiv1128 틀) — 00 표지(1억 10년 꺼내 쓴 합 QYLD vs QQQ), 01 10년 흐름(주식+받은 분배 누적), 02 QYLD 1주 연간 분배금.
# 숫자는 calc.py와 같은 규칙(2016-11-28 종가 매수, 배당락일 기준, 달러·세전) — assert로 calc_out.txt와 맞춤.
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
BG = '#3B2412'
ES = '2026.11.27'
SRC = f'야후 파이낸스 일별 종가·분배({ES}까지) · 글로벌엑스 상품 정보 · 파이어맵 계산 · 달러 기준·세전'
START, END = D.date(2016, 11, 28), D.date(2026, 11, 27)


def load(t):
    r = json.load(open(f'raw/{t}.json'))['chart']['result'][0]; off = r['meta']['gmtoffset']
    ts = [D.datetime.utcfromtimestamp(x + off).date() for x in r['timestamp']]
    px = [(d, c) for d, c in zip(ts, r['indicators']['quote'][0]['close']) if c and START <= d <= END]
    dv = {D.datetime.utcfromtimestamp(v['date'] + off).date(): v['amount'] for v in r['events']['dividends'].values()}
    return px, dv


def series(t):
    px, dv = load(t); sh = 1e8 / px[0][1]; cash = 0; out = []
    for d, c in px:
        if d in dv and d > px[0][0]: cash += sh * dv[d]
        out.append((d, (sh * c + cash) / 1e8, sh * c / 1e8, cash / 1e8))
    return out


Q = series('QYLD'); N = series('QQQ')
assert abs(Q[-1][1] - 1.7489) < 0.0006 and abs(N[-1][1] - 5.6634) < 0.0006 and abs(Q[-1][3] - 1.0135) < 0.0006, (Q[-1], N[-1])


def won(v):
    m = round(v * 1e4)
    if m < 10000: return f'{m:,}만'
    return f'{m//10000}억 {m%10000:,}만' if m % 10000 else f'{m//10000}억'


# 00 표지
fig = plt.figure(figsize=(9, 9), dpi=100); fig.patch.set_facecolor(BG)
fig.text(0.07, 0.86, '커버드콜 ETF 10년 성적표', fontproperties=Bs(48), color='white')
fig.text(0.07, 0.785, '1억원 넣고 분배금은 꺼내 썼다면 (주식+받은 분배금)', fontproperties=Bs(26), color='#FDE68A')
ax = fig.add_axes([0.08, 0.2, 0.84, 0.52]); ax.set_facecolor(BG)
R = [('QYLD', Q[-1][1], ORG), ('QQQ', N[-1][1], GRY)]
ax.bar(range(2), [v for _, v, _ in R], color=[c for _, _, c in R], width=0.55)
for i, (n, v, _) in enumerate(R):
    ax.text(i, v + 0.12, won(v) + '원', ha='center', va='bottom', fontproperties=Bs(34), color='white')
    ax.text(i, -0.15, n, ha='center', va='top', fontproperties=Bs(32), color='white')
ax.axhline(1.0, color='#FDE68A', lw=2, ls='--')
ax.text(1.52, 1.08, '넣은 돈 1억', ha='right', va='bottom', fontproperties=Bs(20), color='#FDE68A')
ax.set_ylim(-0.9, 6.9); ax.set_xlim(-0.55, 1.55); ax.axis('off')
fig.text(0.07, 0.085, 'QYLD: 분배금 1억 135만원 받고 주식은 7,354만원어치', fontproperties=Bs(24), color='white')
fig.text(0.07, 0.035, f'{ES} 미국 종가 · 2016.11.28에 샀다고 침 · 달러 기준, 세금 떼기 전', fontsize=17, color='#FDE68A')
fig.savefig('pkg/img/00.png', dpi=100, facecolor=fig.get_facecolor()); plt.close(fig)
json.dump({'type': 'chart', 'source': '야후 파이낸스 chart API QYLD·QQQ 일별 종가·분배 events(11/30 받음, 네이버페이 증권 11/27 종가와 대조, 같은 방법 연평균이 글로벌엑스·SSGA 공시와 0.1%p 안)로 2016-11-28~2026-11-27 1억원 직접 계산, calc_out.txt',
           'made_at': str(D.date.today()), 'by': 'research/ccetf1130/mkimg.py', 'out': 'img/00.png', 'topic': '커버드콜 ETF 10년 성적표',
           'num': '1억 7,489만 · 5억 6,634만 (넣은 돈 1억)', 'topic_px': 48, 'num_px': 34,
           'follows': '경쟁 4 yunnai04 표지(나스닥100 vs 커버드콜 비교 + 아래 큰 글자) + 경쟁 8 invest_check 구조 카드 → 숫자 막대 두 개(plusdiv1128 막대 틀)'},
          open('pkg/cover_meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def frame(fig, title, sub):
    fig.text(0.04, 0.93, title, fontproperties=Bs(22), color=INK)
    fig.text(0.04, 0.88, sub, fontsize=13.5, color=SUBC)
    fig.text(0.04, 0.025, SRC, fontsize=10, color=SUBC)


# 01 10년 흐름
fig, ax = plt.subplots(figsize=(9, 6.6), dpi=100)
ax.plot([x[0] for x in N], [x[1] for x in N], color=NAVY, lw=2.4, label='QQQ (주식+받은 분배금)')
ax.plot([x[0] for x in Q], [x[1] for x in Q], color=ORG, lw=2.4, label='QYLD (주식+받은 분배금)')
ax.plot([x[0] for x in Q], [x[2] for x in Q], color=ORG, lw=1.6, ls='--', label='QYLD 남은 주식만')
ax.axhline(1.0, color=GRY, lw=1.2, ls=':')
ax.annotate(won(N[-1][1]), (END, N[-1][1]), xytext=(D.date(2022, 3, 1), 5.6), fontproperties=Bs(15), color=NAVY, arrowprops=dict(arrowstyle='-', color=NAVY, lw=1))
ax.annotate(won(Q[-1][1]), (END, Q[-1][1]), xytext=(D.date(2023, 9, 1), 1.12), fontproperties=Bs(15), color=ORG, arrowprops=dict(arrowstyle='-', color=ORG, lw=1))
ax.annotate('남은 주식 ' + won(Q[-1][2]), (END, Q[-1][2]), xytext=(D.date(2022, 1, 1), 0.25), fontproperties=Bs(14), color=ORG, arrowprops=dict(arrowstyle='-', color=ORG, lw=1))
ax.set_yticks(range(0, 7)); ax.set_yticklabels(['0', '1억', '2억', '3억', '4억', '5억', '6억'], fontsize=12)
ax.xaxis.set_major_locator(mdates.YearLocator(2)); ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
ax.tick_params(labelsize=12); ax.grid(axis='y', color='#E5E7EB'); ax.set_ylim(0, 7)
for s_ in ('top', 'right'): ax.spines[s_].set_visible(False)
ax.legend(loc='upper left', frameon=False, prop=Bs(13))
frame(fig, '1억원, 10년 동안 날마다 얼마였나', '2016년 11월 28일에 1억원어치 삼 · 분배금은 꺼내 쓴 것으로 셈 · 점선 1억 = 넣은 돈')
fig.subplots_adjust(top=0.84, bottom=0.1, left=0.08, right=0.97); fig.savefig('pkg/img/01.png', dpi=100); plt.close(fig)

# 02 QYLD 1주 연간 분배금
r = json.load(open('raw/QYLD.json'))['chart']['result'][0]; off = r['meta']['gmtoffset']
alld = {D.datetime.utcfromtimestamp(v['date'] + off).date(): v['amount'] for v in r['events']['dividends'].values()}
Y = list(range(2018, 2026)); V = [sum(a for d, a in alld.items() if d.year == y) for y in Y]
assert abs(V[0] - 2.650) < 0.001 and abs(V[-1] - 2.041) < 0.001, V
fig, ax = plt.subplots(figsize=(9, 6.0), dpi=100)
ax.bar(Y, V, color=[ORG if y in (2018, 2021, 2025) else '#FDBA74' for y in Y], width=0.62)
for y, v in zip(Y, V): ax.text(y, v + 0.04, f'{v:.2f}', ha='center', va='bottom', fontproperties=Bs(15), color=INK)
ax.set_ylim(0, 3.3); ax.set_xticks(Y); ax.tick_params(labelsize=13); ax.set_yticks([])
for s_ in ('top', 'right', 'left'): ax.spines[s_].set_visible(False)
frame(fig, 'QYLD 1주가 한 해에 준 분배금 (달러)', '매달 분배금을 해마다 더한 값 · 가장 많았던 해 2021년 2.85달러 · 2025년 2.04달러')
fig.subplots_adjust(top=0.8, bottom=0.1, left=0.05, right=0.97); fig.savefig('pkg/img/02.png', dpi=100); plt.close(fig)

from PIL import Image
im = Image.open('pkg/img/00.png'); im.resize((100, 100)).save('pkg/cover_100.png')
recent = [p for p in sorted(glob.glob('../*/pkg/img/00.png'), key=os.path.getmtime, reverse=True) if 'ccetf1130' not in p][:10]
board = Image.new('RGB', (11 * 160, 160), 'white'); board.paste(im.convert('RGB').resize((160, 160)), (0, 0))
for i, p in enumerate(recent): board.paste(Image.open(p).convert('RGB').resize((160, 160)), ((i + 1) * 160, 0))
board.save('pkg/cover_board.png'); print('ok', won(Q[-1][1]), won(N[-1][1]), [round(v, 3) for v in V])
