# sq5pair1202 그림 — 00 표지(차트: 5년 월말 길 두 줄), 01 달마다 차이(반반−QQQ만), 02 가장 낮았던 월말·1억 밑 달 수
# 숫자는 calc_out_1201.txt에서 읽는다(손으로 옮기지 않음). 폰트·색은 sq1cash1204/mkimg.py와 같음
import os, json, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
F = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\video\public\fonts'
fm.fontManager.addfont(F + r'\pd500.ttf'); fm.fontManager.addfont(F + r'\pd700.ttf')
plt.rcParams['font.family'] = fm.FontProperties(fname=F + r'\pd500.ttf').get_name()
plt.rcParams['axes.unicode_minus'] = False
def Bs(n): return fm.FontProperties(fname=F + r'\pd700.ttf', size=n)
INK, SUBC, ORG, BLU = '#111827', '#6B7280', '#EA580C', '#2563EB'
t = open('calc_out_1201.txt', encoding='utf-8').read()
rows = re.findall(r'^(\d{4}-\d\d-\d\d) 반반 ([\d,]+)만 QQQ만 ([\d,]+)만 (반반|QQQ) 앞', t, re.M)
D = [r[0] for r in rows]; H = [int(r[1].replace(',', '')) for r in rows]; Q = [int(r[2].replace(',', '')) for r in rows]
assert len(D) == 61 and sum(1 for r in rows if r[3] == '반반') == 31
assert (H[-1], Q[-1]) == (17651, 17563)
# 00 표지
TOPIC_PX, NUM_PX = 44, 40
BG = '#14324A'
fig = plt.figure(figsize=(9, 9), dpi=100); fig.patch.set_facecolor(BG)
fig.text(0.07, 0.87, 'SCHD QQQ 반반 vs QQQ만', fontproperties=Bs(TOPIC_PX), color='white')
fig.text(0.07, 0.80, '5년 전 1억, 월말 61번 · 11/30 종가까지', fontproperties=Bs(25), color='#CBD5E1')
ax = fig.add_axes([0.07, 0.25, 0.70, 0.50]); ax.set_facecolor(BG)
x = range(len(D))
ax.plot(x, [v / 1e4 for v in Q], color='#93C5FD', lw=3.2)
ax.plot(x, [v / 1e4 for v in H], color='#FBBF24', lw=3.2)
ax.axhline(1.0, color='#64748B', lw=1, ls='--')
ax.text(0, 1.03, '1억', color='#CBD5E1', fontproperties=Bs(16))
ax.text(len(D) + 0.8, H[-1] / 1e4 + 0.05, '반반\n' + f'{H[-1]/1e4:.2f}억', va='bottom', color='#FBBF24', fontproperties=Bs(20), clip_on=False)
ax.text(len(D) + 0.8, Q[-1] / 1e4 - 0.05, 'QQQ만\n' + f'{Q[-1]/1e4:.2f}억', va='top', color='#93C5FD', fontproperties=Bs(20), clip_on=False)
for i, d in enumerate(D):
    if d[5:7] == '01': ax.text(i, 0.58, d[:4], color='#94A3B8', fontsize=13, ha='center')
ax.set_xlim(-1, len(D)); ax.set_ylim(0.55, 2.1); ax.axis('off')
fig.text(0.07, 0.14, '반반이 앞선 달 31번, QQQ만 30번', fontproperties=Bs(NUM_PX), color='#FDE68A')
fig.text(0.07, 0.05, '야후 수정 종가(분배 재투자) · 해마다 10월 말 반반 맞춤 · 환율 고정·세전 · 파이어맵 계산', fontsize=15, color='#CBD5E1')
fig.savefig('pkg/img/00.png', dpi=100, facecolor=fig.get_facecolor()); plt.close(fig)
json.dump({'type': 'chart', 'source': '야후 파이낸스 QQQ·SCHD 수정 종가 월말 61번 — calc_out_1201.txt, 파이어맵 직접 계산',
           'made_at': '2026-12-01', 'by': 'research/sq5pair1202/mkimg.py', 'out': 'img/00.png', 'topic': 'SCHD QQQ 반반 vs QQQ만', 'num': '반반이 앞선 달 31번, QQQ만 30번',
           'topic_px': TOPIC_PX, 'num_px': NUM_PX, 'follows': '경쟁 1위 표지(bench.md) 계산 차트 꼴 → 두 줄 선 그래프, 짝 쇼츠와 같은 질문'},
          open('pkg/cover_meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# 01 달마다 차이
diff = [h - q for h, q in zip(H, Q)]
fig = plt.figure(figsize=(9, 6.0), dpi=100); fig.patch.set_facecolor('white')
fig.text(0.05, 0.91, '달마다 반반이 얼마나 앞섰나(뒤졌나)', fontproperties=Bs(24), color=INK)
fig.text(0.05, 0.85, '월말 값 차이 = 반반 − QQQ만 · 위(주황)는 반반 앞, 아래(파랑)는 QQQ만 앞', fontsize=13, color=SUBC)
ax = fig.add_axes([0.08, 0.16, 0.88, 0.62])
ax.bar(range(len(D)), diff, color=[ORG if v > 0 else BLU for v in diff], width=0.8)
ax.axhline(0, color=INK, lw=0.8)
ax.annotate('26달 내리 반반', (12, max(diff[:26])), xytext=(12, max(diff) * 1.12), ha='center', fontproperties=Bs(16), color=ORG)
ax.annotate('19달 내리 QQQ만', (50, min(diff)), xytext=(50, min(diff) * 1.18), ha='center', fontproperties=Bs(16), color=BLU)
ax.text(60, diff[-1] + 120, '11월\n반반', ha='center', fontproperties=Bs(13), color=ORG)
for i, d in enumerate(D):
    if d[5:7] == '01': ax.text(i, min(diff) * 1.45, d[:4], ha='center', fontsize=12, color=SUBC)
ax.set_ylim(min(diff) * 1.55, max(diff) * 1.3); ax.set_yticks([]); ax.set_xticks([])
[ax.spines[s].set_visible(False) for s in ('top', 'right', 'left', 'bottom')]
fig.text(0.05, 0.04, f'가장 크게 앞선 달: 반반 +{max(diff):,}만원 · QQQ만 +{-min(diff):,}만원 · 야후 수정 종가 · 파이어맵 계산', fontsize=12, color=SUBC)
fig.savefig('pkg/img/01.png', dpi=100); plt.close(fig)
# 02 가장 낮았던 월말
low = {k: (re.search(rf'^{k}:.*?가장 낮은 월말 (\S+) ([\d,]+)원', t, re.M)) for k in ('반반', 'QQQ만')}
und = {k: int(re.search(rf'^{k}:.*?1억 밑 월말 (\d+)번', t, re.M).group(1)) for k in ('반반', 'QQQ만')}
fig = plt.figure(figsize=(9, 5.4), dpi=100); fig.patch.set_facecolor('white')
fig.text(0.05, 0.90, '1억이 가장 작아졌던 월말', fontproperties=Bs(24), color=INK)
fig.text(0.05, 0.83, '2022년 · 월말 값 · 1억 밑이었던 월말 수', fontsize=13, color=SUBC)
ax = fig.add_axes([0.17, 0.14, 0.78, 0.60])
for i, (k, c) in enumerate((('반반', '#D97706'), ('QQQ만', BLU))):
    v = int(low[k].group(2).replace(',', '')) / 1e4; d = low[k].group(1)
    ax.barh(1 - i, v, color=c, height=0.55)
    ax.text(v + 150, 1 - i + 0.1, f'{v:,.0f}만원', va='center', fontproperties=Bs(22), color=INK)
    ax.text(v + 150, 1 - i - 0.17, f'{d[:4]}년 {int(d[5:7])}월 · 1억 밑 월말 {und[k]}번', va='center', fontproperties=Bs(15), color=SUBC)
ax.set_yticks([1, 0]); ax.set_yticklabels(['반반', 'QQQ만'], fontproperties=Bs(20))
ax.set_xlim(0, 13000); ax.set_xticks([]); [ax.spines[s].set_visible(False) for s in ('top', 'right', 'bottom')]
fig.text(0.05, 0.04, '1억 넣은 뒤 월말 값 · 야후 수정 종가 · 파이어맵 계산', fontsize=12, color=SUBC)
fig.savefig('pkg/img/02.png', dpi=100); plt.close(fig)
print('ok', max(diff), min(diff))
