# sq1cash1204 그림 — 00 표지(차트: 1억 1년 분배금 SCHD·반반·QQQ), 01 5년 새 1주 분배금·주가 증가, 02 한 달 100만원(세전)에 드는 돈
# 숫자는 calc2_out_1201.txt에서 읽는다(손으로 옮기지 않음). 꼴은 h6sgn1203/mkimg.py(같은 폰트)
import os, json, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
F = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\video\public\fonts'
fm.fontManager.addfont(F + r'\pd500.ttf'); fm.fontManager.addfont(F + r'\pd700.ttf')
plt.rcParams['font.family'] = fm.FontProperties(fname=F + r'\pd500.ttf').get_name()
def Bs(n): return fm.FontProperties(fname=F + r'\pd700.ttf', size=n)
INK, SUBC, ORG, BLU, GRY = '#111827', '#6B7280', '#EA580C', '#2563EB', '#94A3B8'
t = open('calc2_out_1201.txt', encoding='utf-8').read()
g = lambda p: float(re.search(p, t).group(1))
S, Q, H = g(r'SCHD 4회.*?1억 (\d+)만원'), g(r'QQQ 4회.*?1억 (\d+)만원'), g(r'반반 (\d+)만원')
assert (S, H, Q) == (297, 172, 47)
TOPIC_PX, NUM_PX = 50, 44
BG = '#14324A'
fig = plt.figure(figsize=(9, 9), dpi=100); fig.patch.set_facecolor(BG)
fig.text(0.07, 0.86, 'SCHD QQQ 반반, 1억이면', fontproperties=Bs(TOPIC_PX), color='white')
fig.text(0.07, 0.785, '1년 분배금(세금 떼기 전) · 11/30 종가', fontproperties=Bs(26), color='#CBD5E1')
ax = fig.add_axes([0.10, 0.27, 0.80, 0.46]); ax.set_facecolor(BG)
for i, (lab, v, c) in enumerate([('SCHD만', S, '#34D399'), ('반반', H, '#FBBF24'), ('QQQ만', Q, '#93C5FD')]):
    y = 2 - i
    ax.barh(y, v, color=c, height=0.55)
    ax.text(-4, y, lab, ha='right', va='center', fontproperties=Bs(26), color='white')
    ax.text(v + 6, y, f'약 {v:.0f}만원', va='center', fontproperties=Bs(28), color='white')
ax.set_xlim(-75, 400); ax.set_ylim(-0.6, 2.6); ax.axis('off')
fig.text(0.07, 0.15, f'반반이면 약 {H:.0f}만원', fontproperties=Bs(NUM_PX), color='#FDE68A')
fig.text(0.07, 0.05, '최근 1년(4회) 분배금 ÷ 11/30 미국 종가 · 환율은 그대로 둠 · 파이어맵 계산', fontsize=17, color='#CBD5E1')
fig.savefig('pkg/img/00.png', dpi=100, facecolor=fig.get_facecolor()); plt.close(fig)
json.dump({'type': 'chart', 'source': 'QQQ 나스닥 배당 API·SCHD 분배 집계 2곳(최근 4회) ÷ Yahoo 11/30 종가 × 1억 — calc2_out_1201.txt, 파이어맵 직접 계산',
           'made_at': '2026-12-01', 'by': 'research/sq1cash1204/mkimg.py', 'out': 'img/00.png', 'topic': 'SCHD QQQ 반반, 1억이면', 'num': f'반반이면 약 {H:.0f}만원',
           'topic_px': TOPIC_PX, 'num_px': NUM_PX, 'follows': '경쟁 글 표지(bench.md) 숫자 카드·표 꼴 → 세 막대 차트, 짝 쇼츠와 같은 질문'},
          open('pkg/cover_meta.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# 01 같은 날(11/30) 5년 간격 1주 분배금 vs 주가 — calc3_out_1201.txt (2차 이해 시험: 기간 맞춤)
t3 = open('calc3_out_1201.txt', encoding='utf-8').read()
g3 = lambda p: float(re.search(p, t3).group(1))
sd, sp = g3(r'SCHD .*?분배금 [\d.]+→[\d.]+ \+([\d.]+)%'), g3(r'SCHD .*?종가 [\d.]+→[\d.]+ \+([\d.]+)%')
qd, qp = g3(r'QQQ .*?분배금 [\d.]+→[\d.]+ \+([\d.]+)%'), g3(r'QQQ .*?종가 [\d.]+→[\d.]+ \+([\d.]+)%')
fig = plt.figure(figsize=(9, 6.4), dpi=100); fig.patch.set_facecolor('white')
fig.text(0.05, 0.91, '5년 새 1주 분배금도, 주가도 늘었어요', fontproperties=Bs(24), color=INK)
fig.text(0.05, 0.85, '2021.11.30 → 2026.11.30 · 분배금은 그날까지 최근 1년 1주 합계, 주가는 그날 종가', fontsize=13, color=SUBC)
ax = fig.add_axes([0.10, 0.16, 0.85, 0.62])
x = [0, 1]; w = 0.36
for k, (vals, c, lab) in enumerate([((sd, qd), ORG, '1주 분배금'), ((sp, qp), GRY, '주가')]):
    b = ax.bar([i + (k - 0.5) * w for i in x], vals, w, color=c, label=lab)
    for r, v in zip(b, vals): ax.text(r.get_x() + w / 2, v + 1.5, f'+{v:.0f}%', ha='center', fontproperties=Bs(20), color=INK)
ax.set_xticks(x); ax.set_xticklabels(['SCHD', 'QQQ'], fontproperties=Bs(20))
ax.set_ylim(0, 85); ax.set_yticks([]); [ax.spines[s].set_visible(False) for s in ('top', 'right', 'left')]
ax.legend(prop=Bs(15), frameon=False, loc='upper left')
fig.text(0.05, 0.04, '분배금 QQQ 나스닥 배당 자료 · SCHD 야후 파이낸스(2024년 10월 1주→3주 쪼갬 반영) · 종가 야후 파이낸스', fontsize=12, color=SUBC)
fig.savefig('pkg/img/01.png', dpi=100); plt.close(fig)
# 02 한 달 100만원(세전)에 드는 돈
need = [('SCHD만', g(r'SCHD ([\d.]+)억 ·'), '#059669'), ('반반', g(r'반반 ([\d.]+)억'), '#D97706'), ('QQQ만', g(r'QQQ ([\d.]+)억$'), '#2563EB')]
fig = plt.figure(figsize=(9, 5.6), dpi=100); fig.patch.set_facecolor('white')
fig.text(0.05, 0.90, '한 달 100만원(세금 떼기 전)을 받으려면', fontproperties=Bs(24), color=INK)
fig.text(0.05, 0.83, '지금 분배율(11/30 종가)로 거꾸로 셈 · 미국 세금 15%를 떼면 85만원 정도', fontsize=13, color=SUBC)
ax = fig.add_axes([0.17, 0.14, 0.78, 0.62])
for i, (lab, v, c) in enumerate(need):
    ax.barh(2 - i, v, color=c, height=0.55)
    ax.text(v + 0.4, 2 - i, f'{int(v)}억 넘음' if v >= 10 else f'약 {v:.0f}억', va='center', fontproperties=Bs(22), color=INK)
ax.set_yticks([2, 1, 0]); ax.set_yticklabels([n[0] for n in need], fontproperties=Bs(20))
ax.set_xlim(0, 30); ax.set_xticks([]); [ax.spines[s].set_visible(False) for s in ('top', 'right', 'bottom')]
fig.text(0.05, 0.04, '최근 1년(4회) 분배금 ÷ 11/30 미국 종가 · 파이어맵 계산', fontsize=12, color=SUBC)
fig.savefig('pkg/img/02.png', dpi=100); plt.close(fig)
print('ok')
