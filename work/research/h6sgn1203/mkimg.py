# h6sgn1203 그림 — 00 표지(차트: 1년 전 30억 이상/미만 단지별 내린 곳 수), 01 양쪽 2건 이상 10곳 변화율 막대, 02 26곳 1년 전 값 vs 변화율 점.
# 숫자는 calc_out_1201.txt에서 읽는다(손으로 옮기지 않음). 꼴은 h6spair1201/mkimg.py(같은 폰트·색)
import os, json, re, statistics as st
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
F = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\video\public\fonts'
fm.fontManager.addfont(F + r'\pd500.ttf'); fm.fontManager.addfont(F + r'\pd700.ttf')
plt.rcParams['font.family'] = fm.FontProperties(fname=F + r'\pd500.ttf').get_name()
def Bs(n): return fm.FontProperties(fname=F + r'\pd700.ttf', size=n)
INK, SUBC, ORG, BLU, GRY = '#111827', '#6B7280', '#EA580C', '#2563EB', '#94A3B8'
SRC = '국토교통부 아파트 매매 실거래 · 서울 강남구 전용 80~86㎡ · 2025년 10~12월 vs 2026년 10~11월 계약(12/1 받음, 해제·직거래 뺌) · 파이어맵 계산'
TOPIC_PX, NUM_PX = 50, 44
t = open('calc_out_1201.txt', encoding='utf-8').read()
R = [(m[0], int(m[1]), float(m[2]), int(m[3]), float(m[4]), float(m[5])) for m in re.findall(r'^(.+?) · (\d+)건 ([\d.]+)억 → (\d+)건 ([\d.]+)억 · ([+-][\d.]+)%$', t, re.M)]
assert len(R) == 26 and sum(r[5] < 0 for r in R) == 16, len(R)
hi = [r for r in R if r[2] >= 30]; lo = [r for r in R if r[2] < 30]
assert (len(hi), sum(r[5] < 0 for r in hi), len(lo), sum(r[5] < 0 for r in lo)) == (13, 12, 13, 4)
def short(n):
    n = n.split(' ', 1)[1]
    return re.sub(r'\(.*?\)', '', n).replace('동현아파트1~6', '동현').replace('현대그린1', '현대그린')
# 00 표지
BG = '#1F2A44'
fig = plt.figure(figsize=(9, 9), dpi=100); fig.patch.set_facecolor(BG)
fig.text(0.07, 0.86, '강남 34평, 은마만 내렸을까', fontproperties=Bs(TOPIC_PX), color='white')
fig.text(0.07, 0.785, '1년 전 가격대별로 나눠 본 단지 26곳', fontproperties=Bs(26), color='#CBD5E1')
ax = fig.add_axes([0.10, 0.30, 0.80, 0.42]); ax.set_facecolor(BG)
for i, (g, lab) in enumerate([(hi, '1년 전 30억 이상'), (lo, '1년 전 30억 미만')]):
    d = sum(r[5] < 0 for r in g); u = len(g) - d
    ax.barh(1 - i, d, color='#FB923C', height=0.5); ax.barh(1 - i, u, left=d, color='#64748B', height=0.5)
    ax.text(-0.3, 1 - i + 0.42, f'{lab} {len(g)}곳', fontproperties=Bs(24), color='white')
    ax.text(d / 2, 1 - i, f'내림 {d}', ha='center', va='center', fontproperties=Bs(24), color='white')
    if u > 1: ax.text(d + u / 2, 1 - i, f'오름 {u}', ha='center', va='center', fontproperties=Bs(22), color='white')
    elif u: ax.text(d + u + 0.15, 1 - i - 0.42, f'오름 {u}', ha='right', fontproperties=Bs(18), color='#CBD5E1')
ax.set_xlim(-0.4, 13.2); ax.set_ylim(-0.5, 1.8); ax.axis('off')
fig.text(0.07, 0.17, '비싼 13곳 중 12곳 내림', fontproperties=Bs(NUM_PX), color='#FDBA74')
fig.text(0.07, 0.05, '국토부 실거래(12/1 조회) · 전용 80~86㎡ · 파이어맵 계산', fontsize=17, color='#CBD5E1')
fig.savefig('pkg/img/00.png', dpi=100, facecolor=fig.get_facecolor()); plt.close(fig)
json.dump({'type': 'chart', 'source': '국토교통부 아파트 매매 실거래 API(서울 강남구 11680, 전용 80~86㎡) 2025-10~12 vs 2026-10~11 계약, 해제·공공기관·직거래 뺌, 단지별 가운데 값 변화 — calc_out_1201.txt, 파이어맵 직접 계산',
           'made_at': '2026-12-01', 'by': 'research/h6sgn1203/mkimg.py', 'out': 'img/00.png', 'topic': '강남 34평, 은마만 내렸을까', 'num': '비싼 13곳 중 12곳 내림',
           'topic_px': TOPIC_PX, 'num_px': NUM_PX, 'follows': '경쟁 글 표지(bench.md) 차트·표 꼴 — 우리 h6spair1201 차트 표지와 같은 바탕, 막대 방향·색을 바꿔 같은 주 은마 글과 구분'},
          open('pkg/cover_meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def frame(fig, title, sub):
    fig.text(0.04, 0.93, title, fontproperties=Bs(22), color=INK)
    fig.text(0.04, 0.88, sub, fontsize=13.5, color=SUBC)
    fig.text(0.04, 0.025, SRC, fontsize=9.5, color=SUBC)
# 01 양쪽 2건 이상 10곳
B = sorted([r for r in R if r[1] >= 2 and r[3] >= 2], key=lambda r: r[5])
assert len(B) == 10
fig = plt.figure(figsize=(9, 9), dpi=100); fig.patch.set_facecolor('white')
frame(fig, '두 기간 모두 2건 이상 팔린 10곳', '단지별 가운데 값 변화 · 괄호는 1년 전 → 요즘 건수')
ax = fig.add_axes([0.36, 0.09, 0.56, 0.76])
ys = list(range(len(B)))[::-1]
for y, r in zip(ys, B):
    c = ORG if '은마' in r[0] else (BLU if r[5] > 0 else GRY)
    ax.barh(y, r[5], color=c, height=0.62)
    ax.text(r[5] + (0.8 if r[5] > 0 else -0.8), y, f'{r[5]:+.1f}%', va='center', ha='left' if r[5] > 0 else 'right', fontsize=13, color=INK)
    fig.text(0.35, 0.09 + 0.76 * (y + 0.5) / len(B) - 0.012, f'{short(r[0])} ({r[1]}→{r[3]})', ha='right', fontsize=13.5, color=INK)
ax.axvline(0, color=INK, lw=1); ax.set_xlim(-28, 32); ax.set_ylim(-0.5, len(B) - 0.5)
ax.set_yticks([]); ax.set_xticks([]); [s.set_visible(False) for s in ax.spines.values()]
fig.savefig('pkg/img/01.png', dpi=100); plt.close(fig)
# 02 26곳 1년 전 값 vs 변화율
fig = plt.figure(figsize=(9, 9), dpi=100); fig.patch.set_facecolor('white')
frame(fig, '1년 전 가격과 1년 사이 변화', '점 하나 = 단지 하나(26곳) · 가로 1년 전 가운데 값 · 세로 1년 사이 변화')
ax = fig.add_axes([0.12, 0.10, 0.82, 0.74])
for r in R:
    c = ORG if '은마' in r[0] else (BLU if r[5] > 0 else GRY)
    ax.scatter(r[2], r[5], s=90, color=c, zorder=3)
e = [r for r in R if '은마' in r[0]][0]
ax.annotate(f'은마 {e[5]:+.1f}%', (e[2], e[5]), (e[2] + 2, e[5] - 3), fontproperties=Bs(14), color=ORG)
ax.axhline(0, color=INK, lw=1); ax.axvline(30, color=SUBC, lw=1, ls='--')
ax.text(30.4, -25, '30억', fontsize=12, color=SUBC)
ax.set_xlabel('1년 전 가운데 값(억원)', fontsize=12); ax.set_ylabel('변화(%)', fontsize=12)
ax.grid(alpha=0.25); [ax.spines[s].set_visible(False) for s in ('top', 'right')]
fig.savefig('pkg/img/02.png', dpi=100); plt.close(fig)
print('ok', len(R), [(short(r[0]), r[5]) for r in B])
import glob
from PIL import Image
im = Image.open('pkg/img/00.png'); im.resize((100, 100)).save('pkg/cover_100.png')
recent = [p for p in sorted(glob.glob('../*/pkg/img/00.png'), key=os.path.getmtime, reverse=True) if 'h6sgn1203' not in p][:10]
board = Image.new('RGB', (11 * 160, 160), 'white'); board.paste(im.convert('RGB').resize((160, 160)), (0, 0))
for i, p in enumerate(recent): board.paste(Image.open(p).convert('RGB').resize((160, 160)), ((i + 1) * 160, 0))
board.save('pkg/cover_board.png'); print('board', [os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(p)))) for p in recent])
