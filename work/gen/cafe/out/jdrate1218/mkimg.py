# jdrate1218 사진 01·02 — 값은 raw/ecos.json(한국은행 ECOS 121Y006)과 3억·30년·원리금균등 식에서 직접.
import json, os, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
D = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(D, 'pkg', 'img')
for f in (r'C:\Windows\Fonts\malgun.ttf', r'C:\Windows\Fonts\malgunbd.ttf'): fm.fontManager.addfont(f)
plt.rcParams['font.family'] = 'Malgun Gothic'
TXT, TXT2, B, O = '#191919', '#666666', '#257de0', '#f47230'
e = json.load(open(os.path.join(D, 'raw', 'ecos.json'), encoding='utf-8'))
sel = lambda k: [(t, float(v)) for t, v, *_ in e[k] if '202510' <= t <= '202610']
fx, vr = sel('BECBLA030201'), sel('BECBLA030202')

# 01: 고정형·변동형 13개월 선
fig = plt.figure(figsize=(10.8, 10.8), dpi=100); ax = fig.add_axes([0.04, 0.16, 0.62, 0.58])
x = range(len(fx))
ax.plot(x, [v for _, v in fx], color=B, lw=4); ax.plot(x, [v for _, v in vr], color=O, lw=4)
for s, c in ((fx, B), (vr, O)):
    ax.plot([0, len(s) - 1], [s[0][1], s[-1][1]], 'o', color=c, ms=12, mec='white', mew=2)
ax.text(-0.35, fx[0][1], f'{fx[0][1]:.2f}%', ha='right', va='center', fontsize=26, color=TXT)
ax.text(-0.35, vr[0][1], f'{vr[0][1]:.2f}%', ha='right', va='center', fontsize=26, color=TXT)
ax.text(len(fx) - 0.6, fx[-1][1], f'고정형 {fx[-1][1]:.2f}%', ha='left', va='center', fontsize=30, color=TXT, weight='bold')
ax.text(len(vr) - 0.6, vr[-1][1] - 0.05, f'변동형 {vr[-1][1]:.2f}%', ha='left', va='center', fontsize=30, color=TXT, weight='bold')
ax.set_xticks([0, 6, 12]); ax.set_xticklabels(['2025년 10월', '2026년 4월', '2026년 10월'], fontsize=24, color=TXT2)
ax.set_yticks([]); ax.set_ylim(3.7, 5.35); ax.set_xlim(-2.6, 12.3)
for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
ax.spines['bottom'].set_color('#cccccc'); ax.tick_params(axis='x', length=0, pad=12)
ax.axvline(6, color='#dddddd', lw=2, zorder=0)
fig.text(0.08, 0.92, '주담대 고정형이 더 비싸졌어요', fontsize=44, weight='bold', color=TXT)
fig.text(0.08, 0.855, '은행 신규 주택담보대출 평균 금리 · 2026년 4월부터 역전', fontsize=25, color=TXT2)
fig.text(0.08, 0.05, '한국은행 금융기관 가중평균금리(신규취급액)', fontsize=20, color=TXT2)
fig.savefig(os.path.join(P, '01.png'), facecolor='white'); plt.close(fig)

# 02: 3억·30년 원리금균등 한 달 상환액
def pm(P_, r, n=360):
    r = r / 1200; return P_ * r / (1 - (1 + r) ** -n)
a, b = pm(3e8, 3.98), pm(3e8, 4.98)
man = lambda v: f'{int(round(v / 1e4)) // 1}'  # 만원 단위 보조
def kr(v):
    v = round(v / 1000) * 1000; m, c = divmod(int(v), 10000)
    return f'{m:,}만 {c // 1000}천원' if c else f'{m:,}만원'
fig = plt.figure(figsize=(10.8, 10.8), dpi=100); ax = fig.add_axes([0.08, 0.12, 0.84, 0.6])
ax.bar([0, 1], [a, b], width=0.56, color=[B, O], edgecolor='white', linewidth=2)
for i, (v, r) in enumerate(((a, 3.98), (b, 4.98))):
    ax.text(i, v + 2.5e4, kr(v), ha='center', va='bottom', fontsize=40, weight='bold', color=TXT)
    ax.text(i, -6e4, f'금리 {r:.2f}%', ha='center', va='top', fontsize=30, color=TXT)
ax.set_ylim(0, b * 1.22); ax.set_xlim(-0.6, 1.6); ax.axis('off')
ax.axhline(0, color='#cccccc', lw=2)
fig.text(0.08, 0.92, '3억 빌리면 한 달 ' + kr(b - a) + ' 더', fontsize=44, weight='bold', color=TXT)
fig.text(0.08, 0.855, '3억원 · 30년 · 원리금균등 상환 기준 한 달 상환액', fontsize=26, color=TXT2)
fig.savefig(os.path.join(P, '02.png'), facecolor='white'); plt.close(fig)
print(kr(a), kr(b), kr(b - a))
