# h6spair1201 그림(h6pair1128 틀) — 00 표지(차트: 1년 전 묶음 vs 요즘 묶음 두 막대, 아침 h6pair 표지와 색·꼴 다르게), 01 계약 시기 4묶음 표, 02 대치동 같은 단지·같은 넓이 10묶음 변화율 막대. 숫자는 calc_out_1201.txt·calc2_out_1201.txt(12/1 국토부, 11/30판은 _1130)에서 읽는다(손으로 옮기지 않음)
import os, json, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
F = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\video\public\fonts'
fm.fontManager.addfont(F + r'\pd500.ttf'); fm.fontManager.addfont(F + r'\pd700.ttf')
plt.rcParams['font.family'] = fm.FontProperties(fname=F + r'\pd500.ttf').get_name()
def Bs(n): return fm.FontProperties(fname=F + r'\pd700.ttf', size=n)
INK, SUBC, ORG = '#111827', '#6B7280', '#EA580C'
SRC = '국토교통부 아파트 매매 실거래 · 서울 강남구 · 2025년 10월~2026년 11월 계약(12/1 받음, 해제 뺌) · 파이어맵 계산'
TOPIC_PX, NUM_PX = 54, 44
t1 = open('calc_out_1201.txt', encoding='utf-8').read(); t2 = open('calc2_out_1201.txt', encoding='utf-8').read()
B = [(m[0], int(m[1]), float(m[2]), float(m[3]), float(m[4])) for m in re.findall(r'  (\S+): (\d+)건 가운데 ([\d.]+)억 최저 ([\d.]+) 최고 ([\d.]+)', t1)]
assert [(b[1], b[2]) for b in B] == [(3, 42.80), (8, 38.83), (6, 37.08), (12, 34.50)], B
D = [(m[0], int(m[1]), int(m[2]), float(m[3]), int(m[4]), float(m[5]), float(m[6])) for m in re.findall(r'  (.+?) (\d+)㎡: 1년 전 (\d+)건 ([\d.]+)억 → 요즘 (\d+)건 ([\d.]+)억 \(([+-][\d.]+)%\)', t2)]
assert len(D) == 10 and sum(d[6] < 0 for d in D) == 9, D
# 00 표지
BG = '#1F2A44'
fig = plt.figure(figsize=(9, 9), dpi=100); fig.patch.set_facecolor(BG)
fig.text(0.07, 0.86, '은마 34평 1년 사이', fontproperties=Bs(TOPIC_PX), color='white')
fig.text(0.07, 0.785, '실거래 가운데 값, 1년 전 석 달 vs 요즘 두 달', fontproperties=Bs(26), color='#CBD5E1')
ax = fig.add_axes([0.14, 0.30, 0.72, 0.42]); ax.set_facecolor(BG)
v = [B[0][2], B[3][2]]
ax.bar([0, 1], v, color=['#94A3B8', '#FB923C'], width=0.56)
for i, (y, lab) in enumerate(zip(v, ['25년 10~12월 (3건)', '26년 10~11월 (12건)'])):
    ax.text(i, y + 0.6, f'{y:.2f}억', ha='center', fontproperties=Bs(30), color='white')
    ax.text(i, 23.2, lab, ha='center', fontproperties=Bs(19), color='#CBD5E1', clip_on=False)
ax.set_ylim(25, 46); ax.set_xlim(-0.6, 1.6); ax.axis('off')
fig.text(0.07, 0.17, '8억 3천만원 내림', fontproperties=Bs(NUM_PX), color='#FDBA74')
fig.text(0.07, 0.05, '국토부 실거래(12/1 조회) · 전용 84㎡ · 파이어맵 계산', fontsize=17, color='#CBD5E1')
fig.savefig('pkg/img/00.png', dpi=100, facecolor=fig.get_facecolor()); plt.close(fig)
json.dump({'type': 'chart', 'source': '국토교통부 아파트 매매 실거래 API(서울 강남구 11680, 대치동 은마 전용 84.43㎡) 2025-10~2026-11 계약, 해제 뺌, 계약 시기 묶음 가운데 값 — calc_out_1201.txt, 파이어맵 직접 계산',
           'made_at': '2026-12-01', 'by': 'research/h6spair1201/mkimg.py', 'out': 'img/00.png', 'topic': '은마 34평 1년 사이', 'num': '8억 3천만원 내림',
           'topic_px': TOPIC_PX, 'num_px': NUM_PX, 'follows': '경쟁 1 ya6_6/224487114010(숫자 세 개를 맨 앞에 크게)·2 coll1001/224480449432(실거래 확인 글) — 그림 꼴은 우리 h6pair1128 차트 표지, 같은 날 아침 글과 색·막대 수를 다르게'},
          open('pkg/cover_meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def frame(fig, title, sub):
    fig.text(0.04, 0.93, title, fontproperties=Bs(22), color=INK)
    fig.text(0.04, 0.88, sub, fontsize=13.5, color=SUBC)
    fig.text(0.04, 0.025, SRC, fontsize=8.0, color=SUBC)
# 01 묶음 표(3칸)
rows = [(b[0], f'{b[2]:.2f}억', f'{b[3]:.2f}~{b[4]:.2f}억 ({b[1]}건)') for b in B]
fig = plt.figure(figsize=(9, 2.3 + 0.62 * len(rows)), dpi=100)
frame(fig, '은마 84㎡(34평), 계약 시기별 가운데 값', '가운데 값 = 작은 것부터 줄 세웠을 때 한가운데(평균 아님)')
h = fig.get_figheight(); step = 0.62 / h; y = 1 - 1.55 / h; xs = (0.05, 0.36, 0.60)
for x, tt in zip(xs, ('계약 시기', '가운데 값', '거래 범위(건수)')): fig.text(x, y, tt, fontproperties=Bs(17), color=SUBC)
fig.add_artist(plt.Line2D([0.04, 0.96], [y - 0.18 / h, y - 0.18 / h], color='#CBD5E1', lw=1.5))
for i, r in enumerate(rows):
    for x, tt in zip(xs, r): fig.text(x, y - step * (i + 1), tt, fontproperties=Bs(20), color=ORG if i in (0, 3) else INK)
fig.savefig('pkg/img/01.png', dpi=100); plt.close(fig)
# 02 대치동 10묶음
D2 = sorted(D, key=lambda d: d[6])
fig = plt.figure(figsize=(9, 7.2), dpi=100)
frame(fig, '대치동, 같은 단지·같은 넓이끼리 1년 비교', '25년 10~12월 ↔ 26년 10~11월 가운데 값 · 괄호는 두 기간 건수 · 10묶음 중 9개 내림')
ax = fig.add_axes([0.40, 0.08, 0.52, 0.76])
labs = [f'{d[0]} {d[1]}㎡ ({d[2]}·{d[4]}건)' for d in D2]
ax.barh(range(10), [d[6] for d in D2], color=[ORG if d[0] == '은마' else '#94A3B8' for d in D2], height=0.62)
ax.set_yticks(range(10)); ax.set_yticklabels(labs, fontsize=11.5, color=INK); ax.invert_yaxis()
for i, d in enumerate(D2): ax.text(d[6] - 0.4 if d[6] < 0 else 0.4, i, f'{d[6]:+.1f}%', va='center', ha='right' if d[6] < 0 else 'left', fontproperties=Bs(12), color=INK)
ax.axvline(0, color='#64748B', lw=1); ax.set_xlim(-31, 5); ax.set_xticks([])
for s in ('top', 'right', 'bottom'): ax.spines[s].set_visible(False)
fig.savefig('pkg/img/02.png', dpi=100); plt.close(fig)
print('ok')
import glob
from PIL import Image
im = Image.open('pkg/img/00.png'); im.resize((100, 100)).save('pkg/cover_100.png')
recent = [p for p in sorted(glob.glob('../*/pkg/img/00.png'), key=os.path.getmtime, reverse=True) if 'h6spair1201' not in p][:10]
board = Image.new('RGB', (11 * 160, 160), 'white'); board.paste(im.convert('RGB').resize((160, 160)), (0, 0))
for i, p in enumerate(recent): board.paste(Image.open(p).convert('RGB').resize((160, 160)), ((i + 1) * 160, 0))
board.save('pkg/cover_board.png'); print('board', [os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(p)))) for p in recent])
