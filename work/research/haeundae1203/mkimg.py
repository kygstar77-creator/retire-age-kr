# haeundae1203 그림(sanbon1123 틀) — 00 표지(차트: 동별 1년 같은 평형), 01 2021년 하반기 대비 동별, 02 지은 해별 1년. 숫자는 calc_out 그대로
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
INK, SUBC, GREY = '#111827', '#6B7280', '#94A3B8'
SRC = '국토교통부 아파트 매매 실거래 · 부산 해운대구(12/1 받음, 취소된 거래 뺌) · 파이어맵 계산'
TOPIC_PX, NUM_PX = 58, 34
BG = '#0C4A6E'
fig = plt.figure(figsize=(9, 9), dpi=100); fig.patch.set_facecolor(BG)
fig.text(0.07, 0.86, '해운대 아파트 시세', fontproperties=Bs(TOPIC_PX), color='white')
fig.text(0.07, 0.76, '1년 새 동네별 같은 평형 오른 폭', fontproperties=Bs(34), color='#E0F2FE')
ax = fig.add_axes([0.06, 0.2, 0.88, 0.47]); ax.set_facecolor(BG)
labs = ['좌동', '우동', '재송동', '중동', '반여동']; vals = [7.5, 5.3, 1.3, 1.0, -0.6]; txt = ['+7.5%', '+5.3%', '+1.3%', '+1.0%', '-0.6%']
cols = ['#FB923C', '#FDBA74', GREY, GREY, GREY]
ax.bar(range(5), vals, color=cols, width=0.6)
for i in range(5):
    if i in (0, 4): ax.text(i, max(vals[i], 0) + 0.35, txt[i], ha='center', va='bottom', fontproperties=Bs(NUM_PX + 8), color='white')
    ax.text(i, -1.0, labs[i], ha='center', va='top', fontproperties=Bs(28), color='white')
ax.set_ylim(-3.2, 10.5); ax.set_xlim(-0.6, 4.6); ax.axis('off')
fig.text(0.07, 0.1, '같은 단지·같은 넓이 · 작년 6~10월 → 올해 6~10월 중간값', fontproperties=Bs(22), color='white')
fig.text(0.07, 0.045, '국토부 실거래 · 파이어맵 계산', fontsize=17, color='#E0F2FE')
fig.savefig('pkg/img/00.png', dpi=100, facecolor=fig.get_facecolor()); plt.close(fig)
json.dump({'type': 'chart', 'source': '국토교통부 아파트 매매 실거래 API(부산 해운대구 26350) 2025.6~10월 vs 2026.6~10월 계약, calc_out.txt — 파이어맵 직접 계산',
           'made_at': '2026-12-01', 'by': 'research/haeundae1203/mkimg.py', 'out': 'img/00.png', 'topic': '해운대 아파트 시세', 'num': '+7.5% / -0.6%',
           'topic_px': TOPIC_PX, 'num_px': NUM_PX, 'follows': '경쟁 7 krsongc1/224496182545 구별 변동률 막대 · 3 shoien629/224497364609 순위 표'},
          open('pkg/cover_meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def frame(fig, title, sub):
    fig.text(0.04, 0.93, title, fontproperties=Bs(22), color=INK)
    fig.text(0.04, 0.88, sub, fontsize=13.5, color=SUBC)
    fig.text(0.04, 0.025, SRC, fontsize=10, color=SUBC)
# 01 2021년 하반기 대비 동별
fig, ax = plt.subplots(figsize=(9, 6.4), dpi=100)
labs = ['재송동 (60개 중 3개 넘음)', '우동 (59개 중 7개)', '중동 (38개 중 6개)', '좌동 (76개 중 1개)', '반여동 (58개 중 0개)']; v = [-16.7, -17.5, -17.8, -23.4, -26.5]
y = list(range(5))[::-1]
ax.barh(y, v, color=[GREY, '#FDBA74', GREY, '#FB923C', GREY], height=0.55)
for yy, xx in zip(y, v): ax.text(xx - 0.4, yy, f'약 {int(-xx+0.5)}% 아래', va='center', ha='right', fontproperties=Bs(19), color=INK)
ax.set_yticks(y); ax.set_yticklabels(labs, fontproperties=Bs(15)); ax.yaxis.tick_right(); ax.tick_params(axis='y', length=0, pad=8)
ax.set_xticks([]); ax.set_xlim(-38, 0.5); ax.axvline(0, color=INK, lw=1)
for s in ('top', 'left', 'bottom', 'right'): ax.spines[s].set_visible(False)
frame(fig, '2021년 하반기 값보다는 동네마다 17~27% 아래', '같은 단지·같은 넓이 매매 중간값 · 2021년 7~12월 → 2026년 6~10월 · 괄호는 그때 값을 넘은 평형 수')
fig.subplots_adjust(top=0.82, bottom=0.08, left=0.04, right=0.64); fig.savefig('pkg/img/01.png', dpi=100); plt.close(fig)
# 02 지은 해별 1년
fig, ax = plt.subplots(figsize=(9, 6.4), dpi=100)
labs = ['1999년까지 지은 단지\n(평형 185개)', '2000~2014년\n(평형 117개)', '2015년 이후\n(평형 56개)']; v = [5.7, 1.7, 1.9]
ax.bar(range(3), v, color=['#FB923C', GREY, '#93C5FD'], width=0.5)
for i in range(3): ax.text(i, v[i] + 0.15, f'약 {v[i]:.1f}%', ha='center', fontproperties=Bs(22), color=INK)
ax.set_xticks(range(3)); ax.set_xticklabels(labs, fontproperties=Bs(16)); ax.set_yticks([]); ax.set_ylim(0, 7.5)
for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
frame(fig, '1년 동안은 오래된 단지가 더 올랐다', '해운대구 같은 단지·같은 넓이 매매 중간값 · 작년 6~10월 → 올해 6~10월')
fig.subplots_adjust(top=0.82, bottom=0.16, left=0.06, right=0.97); fig.savefig('pkg/img/02.png', dpi=100); plt.close(fig)
im = Image.open('pkg/img/00.png'); im.resize((100, 100)).save('pkg/cover_100.png')
recent = sorted(glob.glob('../*/pkg/img/00.png'), key=os.path.getmtime, reverse=True)
recent = [p for p in recent if 'haeundae1203' not in p][:10]
board = Image.new('RGB', (11 * 160, 160), 'white'); board.paste(im.resize((160, 160)), (0, 0))
for i, p in enumerate(recent): board.paste(Image.open(p).convert('RGB').resize((160, 160)), ((i + 1) * 160, 0))
board.save('pkg/cover_board.png'); print('ok', [os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(p)))) for p in recent])
