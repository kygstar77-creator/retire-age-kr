# ndg1pair1202 그림(h6pair1128 틀) — 00 표지(차트: 460곳을 2021 최고 대비 세 칸으로), 01 동별 가운데 가로 막대, 02 구별 표. 숫자는 calc_out_1201.txt에서 읽는다(손으로 옮기지 않음)
import os, json, re, glob
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
F = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\video\public\fonts'
fm.fontManager.addfont(F + r'\pd500.ttf'); fm.fontManager.addfont(F + r'\pd700.ttf')
plt.rcParams['font.family'] = fm.FontProperties(fname=F + r'\pd500.ttf').get_name()
def Bs(n): return fm.FontProperties(fname=F + r'\pd700.ttf', size=n)
INK, SUBC, ORG = '#111827', '#6B7280', '#EA580C'
SRC = '국토교통부 아파트 매매 실거래 · 서울 노원·도봉·강북구 · 2021년 1월~2026년 11월 계약(12/1 받음, 해제·공공기관 매수 뺌) · 파이어맵 계산'
TOPIC_PX, NUM_PX = 54, 40
txt = open('calc_out_1201.txt', encoding='utf-8').read()
m = re.search(r'묶음 (\d+)개 · 가운데 ([\d.]+)% · 넘은 (\d+) · 80~100% (\d+) · 80% 밑 (\d+)', txt)
N, MED, OVER, MID, U80 = int(m[1]), float(m[2]), int(m[3]), int(m[4]), int(m[5])
assert (N, MED, OVER, MID, U80) == (460, 90.0, 85, 304, 71), m.groups()
GU = [(g, int(n), float(md), int(o), int(u)) for g, n, md, o, u in re.findall(r'  (\S+구): 묶음 (\d+) · 가운데 ([\d.]+)% · 넘은 (\d+) · 80% 밑 (\d+)', txt)]
assert [x[2] for x in GU] == [91.7, 85.5, 92.1], GU
DONG = [(g, d, int(n), float(md), int(o)) for g, d, n, md, o in re.findall(r'  (\S+구) (\S+) · 묶음 (\d+) · 가운데 ([\d.]+)% · 넘은 (\d+)', txt)]
assert len(DONG) == 12 and DONG[0][1] == '미아동' and DONG[-1][1] == '방학동', DONG
BG = '#1E3A3A'
fig = plt.figure(figsize=(9, 9), dpi=100); fig.patch.set_facecolor(BG)
fig.text(0.07, 0.86, '노도강 아파트 460곳', fontproperties=Bs(TOPIC_PX), color='white')
fig.text(0.07, 0.775, '2021년 최고가 대비 지금 가운데 값', fontproperties=Bs(30), color='#CFE3DF')
ax = fig.add_axes([0.07, 0.30, 0.86, 0.40]); ax.set_facecolor(BG)
labs = ['이상', '80~100%', '80% 밑']; v = [OVER, MID, U80]
ax.barh([2, 1, 0], v, color=['#FB923C', '#6B8F88', '#6B8F88'], height=0.6)
for y, (l, x) in zip([2, 1, 0], zip(labs, v)):
    ax.text(-6, y, l, ha='right', va='center', fontproperties=Bs(26), color='#CFE3DF')
    ax.text(x + 6, y, f'{x}곳', va='center', fontproperties=Bs(28), color='white')
ax.set_xlim(-95, 380); ax.set_ylim(-0.6, 2.6); ax.axis('off')
fig.text(0.07, 0.19, f'최고가 이상인 곳 {OVER}곳', fontproperties=Bs(NUM_PX), color='white')
fig.text(0.07, 0.125, '460곳 전체 표는 글 아래에', fontproperties=Bs(28), color='#FDBA74')
fig.text(0.07, 0.05, '국토부 실거래(12/1 조회) · 같은 단지·같은 면적 · 파이어맵 계산', fontsize=17, color='#CFE3DF')
fig.savefig('pkg/img/00.png', dpi=100, facecolor=fig.get_facecolor()); plt.close(fig)
json.dump({'type': 'chart', 'source': '국토교통부 아파트 매매 실거래 API(서울 노원 11350·도봉 11320·강북 11305) 2021-01~2026-11 계약, 해제·공공기관 매수 뺌, 같은 단지·같은 면적 460묶음의 2026-07~11 가운데 값 ÷ 2021 최고가 — calc_out_1201.txt 요약, 파이어맵 직접 계산(NDG-1 calc.py ③과 같은 정의)',
           'made_at': '2026-12-01', 'by': 'research/ndg1pair1202/mkimg.py', 'out': 'img/00.png', 'topic': '노도강 아파트 460곳', 'num': f'최고가 이상인 곳 {OVER}곳',
           'topic_px': TOPIC_PX, 'num_px': NUM_PX, 'follows': '경쟁 1 ck_pro/224483040443(2021 고점 대비 구별 숫자 표지)·2 naburang22/224487706727(지수 차트 그림)'},
          open('pkg/cover_meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def frame(fig, title, sub):
    fig.text(0.04, 0.93, title, fontproperties=Bs(22), color=INK)
    fig.text(0.04, 0.88, sub, fontsize=13.5, color=SUBC)
    fig.text(0.04, 0.025, SRC, fontsize=7.6, color=SUBC)
# 01 동별 가로 막대(묶음 5곳 이상 동 12곳)
fig = plt.figure(figsize=(9, 8.2), dpi=100)
frame(fig, '동별로 보면 — 2021년 최고가 대비 지금', '같은 단지·같은 면적 묶음의 가운데 값 · 괄호는 묶음 수(5곳 이상인 동만)')
ax = fig.add_axes([0.30, 0.08, 0.62, 0.76])
D = DONG[::-1]
cols = [ORG if x[3] >= 97 else ('#64748B' if x[3] < 85 else '#94A3B8') for x in D]
ax.barh(range(len(D)), [x[3] for x in D], color=cols, height=0.62)
for i, x in enumerate(D):
    ax.text(x[3] + 0.6, i, f'{x[3]:.1f}%', va='center', fontproperties=Bs(15), color=ORG if cols[i] == ORG else INK)
    fig_y = i
ax.set_yticks(range(len(D))); ax.set_yticklabels([f'{x[0][:2]} {x[1]} ({x[2]})' for x in D], fontsize=13.5, color=INK)
ax.axvline(100, color='#CBD5E1', lw=1.2, ls='--'); ax.text(100, len(D) - 0.3, '2021 최고', ha='center', fontsize=10.5, color=SUBC)
ax.set_xlim(70, 106); ax.set_xticks([])
for s in ('top', 'right', 'bottom'): ax.spines[s].set_visible(False)
fig.savefig('pkg/img/01.png', dpi=100); plt.close(fig)
# 02 구별 표
rows = [(g, f'{n}곳', f'{md:.1f}%', f'{o}곳 / {u}곳') for g, n, md, o, u in GU]
fig = plt.figure(figsize=(9, 2.3 + 0.62 * 4), dpi=100)
frame(fig, '구별로 보면', '가운데 = 묶음을 줄 세웠을 때 한가운데(평균 아님) · 넘은 곳 = 2021 최고가 이상')
h = fig.get_figheight(); step = 0.62 / h; y = 1 - 1.55 / h; xs = (0.05, 0.25, 0.47, 0.68)
for x, t in zip(xs, ('구', '묶음', '가운데', '넘은 곳 / 80% 밑')): fig.text(x, y, t, fontproperties=Bs(17), color=SUBC)
fig.add_artist(plt.Line2D([0.04, 0.96], [y - 0.18 / h, y - 0.18 / h], color='#CBD5E1', lw=1.5))
for i, r in enumerate(rows):
    for x, t in zip(xs, r): fig.text(x, y - step * (i + 1), t, fontproperties=Bs(20), color=ORG if r[0] == '도봉구' else INK)
fig.text(0.05, y - step * 4, f'노도강 전체 {N}곳 · 가운데 {MED:.1f}% · 넘은 곳 {OVER} / 80% 밑 {U80}', fontproperties=Bs(16), color=SUBC)
fig.savefig('pkg/img/02.png', dpi=100); plt.close(fig)
from PIL import Image
im = Image.open('pkg/img/00.png'); im.resize((100, 100)).save('pkg/cover_100.png')
recent = [p for p in sorted(glob.glob('../*/pkg/img/00.png'), key=os.path.getmtime, reverse=True) if 'ndg1pair1202' not in p][:10]
board = Image.new('RGB', (11 * 160, 160), 'white'); board.paste(im.convert('RGB').resize((160, 160)), (0, 0))
for i, p in enumerate(recent): board.paste(Image.open(p).convert('RGB').resize((160, 160)), ((i + 1) * 160, 0))
board.save('pkg/cover_board.png'); print('ok', [os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(p)))) for p in recent])
