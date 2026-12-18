# jdrate1218 v2 사진 01·02 — work/research/design_1218/tokens.md(흰 바탕·왼쪽 정렬·제목=결론·부제=정의·주황 하나·막대 0 시작·범례 없음).
#   값: raw/ecos.json(한국은행 ECOS 121Y006) · 3억원 30년 원리금균등 식(금리는 ECOS·금감원 비교공시 원값). 렌더는 work/renderlock.py로 잡고 돌린다.
import json, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, 'pkg_v2', 'img')
FD = os.path.join(os.environ['LOCALAPPDATA'], 'Microsoft', 'Windows', 'Fonts')
for w in ('Regular', 'Medium', 'Bold', 'ExtraBold'): fm.fontManager.addfont(os.path.join(FD, f'Pretendard-{w}.otf'))
plt.rcParams['font.family'] = 'Pretendard'
INK, TX2, TX3, GRID, ACC, G1, G2 = '#1a1a1a', '#5c5c5c', '#8c8c8c', '#e1e1e1', '#ff5a00', '#4d4d4d', '#b4b4b4'
S = 1080; X0 = 80 / S

def frame(title, sub, src):
    fig = plt.figure(figsize=(10.8, 10.8), dpi=100, facecolor='white')
    fig.patches.append(plt.Rectangle((X0, 1 - 70 / S), 64 / S, 9 / S, transform=fig.transFigure, color=ACC))
    fig.text(X0, 1 - 150 / S, title, fontsize=46, weight='bold', color=INK, va='baseline')
    fig.text(X0, 1 - 205 / S, sub, fontsize=24, color=TX2, va='baseline')
    fig.text(X0, 40 / S, src, fontsize=19, color=TX3, va='baseline')
    return fig

e = json.load(open(os.path.join(D, 'raw', 'ecos.json'), encoding='utf-8'))
sel = lambda k: [(t, float(v)) for t, v, *_ in e[k] if '202510' <= t <= '202610']
fx, vr = sel('BECBLA030201'), sel('BECBLA030202')
assert (fx[0][1], fx[-1][1], vr[0][1], vr[-1][1]) == (3.97, 5.13, 4.11, 4.90)

# 01 고정형(주황)·변동형(진회색) 13개월
fig = frame('고정형이 4월부터 더 비싸졌어요', '은행 신규 주택담보대출 평균 금리(연%), 2025년 10월~2026년 10월',
            '출처 한국은행 금융기관 가중평균금리(신규취급액)')
ax = fig.add_axes([0.16, 0.16, 0.57, 0.6]); x = list(range(len(fx)))
ax.set_ylim(3.5, 5.5); ax.set_xlim(-0.3, 12.3)
for y in (3.5, 4.0, 4.5, 5.0, 5.5): ax.axhline(y, color=GRID, lw=1.5, zorder=0)
ax.set_yticks([3.5, 4.0, 4.5, 5.0, 5.5]); ax.set_yticklabels(['3.5', '4.0', '4.5', '5.0', '5.5%'], fontsize=22, color=TX2)
ax.plot(x, [v for _, v in vr], color=G1, lw=3, solid_capstyle='butt')
ax.plot(x, [v for _, v in fx], color=ACC, lw=5, solid_capstyle='butt')
ax.text(12.5, fx[-1][1] + 0.05, f'고정형 {fx[-1][1]:.2f}%', fontsize=30, weight='bold', color=ACC, va='center')
ax.text(12.5, vr[-1][1] - 0.07, f'변동형 {vr[-1][1]:.2f}%', fontsize=28, weight='bold', color=G1, va='center')
ax.set_xticks([0, 6, 12]); lb = ax.set_xticklabels(['2025년 10월', '2026년 4월', '2026년 10월'], fontsize=22, color=TX2)
lb[0].set_ha('left'); lb[2].set_ha('right')
ax.tick_params(length=0, pad=10)
for s in ax.spines.values(): s.set_visible(False)
fig.savefig(os.path.join(P, '01.png'), facecolor='white'); plt.close(fig)

# 02 3억원 30년 한 달 상환액 차이 (가로 막대, 0 시작)
def pm(r, P_=3e8, n=360):
    r = r / 1200; return P_ * r / (1 - (1 + r) ** -n)
def kr(v):
    v = int(round(v / 1000) * 1000); m, c = divmod(v, 10000)
    return f'{m}만 {c // 1000}천원' if c else f'{m}만원'
rows = [('고정형과 변동형 평균 금리 차이', pm(5.13) - pm(4.90), G2),
        ('1년 새 금리 1.00%p 오른 만큼', pm(4.98) - pm(3.98), G2),
        ('금리가 1%p 더 오르면', pm(5.98) - pm(4.98), G2),
        ('같은 달 상품 최저와 최고 차이', pm(5.83) - pm(4.70), ACC)]
assert [kr(v) for _, v, _ in rows] == ['4만 2천원', '17만 8천원', '18만 8천원', '21만원'], [kr(v) for _, v, _ in rows]
fig = frame('3억 빌리면 상품 차이가 한 달 21만원', '3억원을 30년 원리금균등으로 갚을 때 한 달 상환액 차이',
            '출처 한국은행 가중평균금리, 금융감독원 금융상품통합비교공시(2026년 10월 취급)')
ax = fig.add_axes([X0, 0.12, 0.84, 0.64]); ax.set_xlim(0, 260000); ax.set_ylim(-0.6, len(rows) - 0.4); ax.axis('off')
for i, (nm, v, c) in enumerate(rows[::-1]):
    y = i * 1.0
    ax.barh(y - 0.12, v, height=0.36, color=c, edgecolor='none')
    ax.text(9000, y + 0.22, nm, fontsize=26, color=INK if c == ACC else TX2, va='bottom', weight='bold' if c == ACC else 'normal')
    ax.text(v + 5000, y - 0.12, kr(v), fontsize=34 if c == ACC else 28, weight='bold', color=ACC if c == ACC else INK, va='center')
ax.axvline(0, color=INK, lw=2)
fig.savefig(os.path.join(P, '02.png'), facecolor='white'); plt.close(fig)
print('ok', [kr(v) for _, v, _ in rows])
