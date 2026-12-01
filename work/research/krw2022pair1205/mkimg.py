# krw2022pair1205 그림 — 00 표지(2022년 네 갈래 하락), 01 해마다 달러 vs 원화(2012~2026.11), 02 2021년 말=100 회복 선
# 숫자는 calc_1202.json에서 읽는다(손으로 옮기지 않음). 꼴은 sq1cash1204/mkimg.py(같은 폰트)
import os, json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
F = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\video\public\fonts'
fm.fontManager.addfont(F + r'\pd500.ttf'); fm.fontManager.addfont(F + r'\pd700.ttf')
plt.rcParams['font.family'] = fm.FontProperties(fname=F + r'\pd500.ttf').get_name()
plt.rcParams['axes.unicode_minus'] = False
def Bs(n): return fm.FontProperties(fname=F + r'\pd700.ttf', size=n)
d = json.load(open('calc_1202.json', encoding='utf-8'))
y = d['y2022']
assert (y['QQQ 달러'], y['QQQ 원화'], y['TIGER 환노출'], y['KODEX (H)']) == (-32.6, -27.9, -30.5, -36.4)
BG = '#14324A'; TOPIC_PX, NUM_PX = 46, 40
fig = plt.figure(figsize=(9, 9), dpi=100); fig.patch.set_facecolor(BG)
fig.text(0.07, 0.86, '2022년 나스닥100, 원화로는', fontproperties=Bs(TOPIC_PX), color='white')
fig.text(0.07, 0.79, '2021년 12월 말 → 2022년 12월 말 · 분배 포함', fontproperties=Bs(24), color='#CBD5E1')
ax = fig.add_axes([0.30, 0.27, 0.62, 0.46]); ax.set_facecolor(BG)
rows = [('QQQ 달러로', y['QQQ 달러'], '#94A3B8'), ('QQQ 원화로', y['QQQ 원화'], '#93C5FD'),
        ('국내 환노출형', y['TIGER 환노출'], '#34D399'), ('국내 환헤지형(H)', y['KODEX (H)'], '#FB923C')]
for i, (lab, v, c) in enumerate(rows):
    yy = 3 - i
    ax.barh(yy, -v, color=c, height=0.55)
    fig.text(0.29, 0.27 + 0.46 * (yy + 0.6) / 4.2, lab, ha='right', va='center', fontproperties=Bs(24), color='white')
    ax.text(-v + 0.6, yy, f'{v:.1f}%', va='center', fontproperties=Bs(28), color='white')
ax.set_xlim(0, 46); ax.set_ylim(-0.6, 3.6); ax.axis('off')
fig.text(0.07, 0.15, '환헤지형이 가장 많이 빠졌어요', fontproperties=Bs(NUM_PX), color='#FDE68A')
fig.text(0.07, 0.05, '야후 파이낸스·네이버 증권 종가 · 한국은행 원·달러 월말 · 파이어맵 계산', fontsize=17, color='#CBD5E1')
fig.savefig('pkg/img/00.png', dpi=100, facecolor=fig.get_facecolor()); plt.close(fig)
json.dump({'type': 'chart', 'source': '야후 파이낸스 QQQ·133690.KS·304940.KS 월말 수정종가(네이버 증권 월봉 대조) × 한국은행 ECOS 731Y001 월말 매매기준율 — calc_out_1202.txt, 파이어맵 직접 계산',
           'made_at': '2026-12-02', 'by': 'research/krw2022pair1205/mkimg.py', 'out': 'img/00.png', 'topic': '2022년 나스닥100, 원화로는',
           'num': '환헤지형이 가장 많이 빠졌어요', 'topic_px': TOPIC_PX, 'num_px': NUM_PX,
           'follows': '경쟁 글 표지(bench.md) 비교 표·막대 꼴 → 네 막대 차트, 짝 쇼츠와 같은 2022년 질문'},
          open('pkg/cover_meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# 01 해마다
W = '#FFFFFF'
fig, ax = plt.subplots(figsize=(9, 6.4), dpi=100); fig.patch.set_facecolor(W)
ys = d['years']; xs = range(len(ys))
ax.bar([x - 0.2 for x in xs], [r[1] for r in ys], 0.4, color='#94A3B8', label='달러로')
ax.bar([x + 0.2 for x in xs], [r[3] for r in ys], 0.4, color='#2563EB', label='원화로')
for x, r in zip(xs, ys):
    if r[2] < 0: ax.text(x, -44, '환율↓', ha='center', fontsize=12, color='#EA580C')
ax.axhline(0, color='#111827', lw=0.8)
ax.set_xticks(list(xs)); ax.set_xticklabels([("'" + str(r[0])[2:]) + ('*' if r[0] == 2026 else '') for r in ys], fontsize=13)
ax.set_ylim(-48, 62); ax.set_ylabel('%', fontsize=13)
for s in ['top', 'right']: ax.spines[s].set_visible(False)
ax.legend(frameon=False, fontsize=14, loc='upper left', ncol=2)
ax.set_title('QQQ 해마다 수익률, 달러 vs 원화', fontproperties=Bs(24), loc='left', pad=14)
fig.text(0.01, 0.01, "전년 12월 말 → 그해 12월 말 · *2026년은 11월 말까지 · 한국은행 월말 매매기준율 · 파이어맵 계산", fontsize=11, color='#6B7280')
fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig('pkg/img/01.png', facecolor=W); plt.close(fig)
# 02 회복
fig, ax = plt.subplots(figsize=(9, 6.4), dpi=100); fig.patch.set_facecolor(W)
col = {'QQQ 원화': '#2563EB', 'QQQ 달러': '#94A3B8', 'TIGER 환노출': '#059669', 'KODEX (H)': '#EA580C'}
lab = {'QQQ 원화': 'QQQ 원화로', 'QQQ 달러': 'QQQ 달러로', 'TIGER 환노출': '국내 환노출형', 'KODEX (H)': '국내 환헤지형(H)'}
for k, s in d['idx'].items():
    ax.plot(range(len(s)), [v for _, v in s], color=col[k], lw=2.4, label=lab[k])
    ax.text(len(s) - 0.5, s[-1][1] - (7 if k == 'TIGER 환노출' else 0), f' {s[-1][1]:.0f}', va='center', fontsize=13, color=col[k])
n = len(next(iter(d['idx'].values())))
ticks = [i for i in range(n) if d['idx']['QQQ 달러'][i][0].endswith('-12')]
ax.set_xticks(ticks); ax.set_xticklabels([d['idx']['QQQ 달러'][i][0][:4] + '.12' for i in ticks], fontsize=12)
ax.axhline(100, color='#111827', lw=0.8, ls='--')
for s in ['top', 'right']: ax.spines[s].set_visible(False)
ax.legend(frameon=False, fontsize=13, loc='upper left')
ax.set_title('2021년 12월 말 = 100으로 놓고 본 회복', fontproperties=Bs(24), loc='left', pad=14)
fig.text(0.01, 0.01, f"월말 값 · 분배 포함 · {d['last']}까지 · 야후 파이낸스 · 한국은행 · 파이어맵 계산", fontsize=11, color='#6B7280')
fig.tight_layout(rect=(0, 0.03, 0.97, 1)); fig.savefig('pkg/img/02.png', facecolor=W); plt.close(fig)
print('ok')
