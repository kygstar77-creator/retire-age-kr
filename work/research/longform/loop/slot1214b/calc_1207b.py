# calc_1207.py에 2차 구역(성남시 2026-09-29 발표, 2차 출처 경기일보·경인일보 — 성남시 원문 확인 전) 묶음을 더해 세 묶음 비교. youtube-loop 12/7 05시
import sys, os, statistics as st, importlib.util, io, contextlib
sys.stdout.reconfigure(encoding='utf-8')
H=os.path.dirname(os.path.abspath(__file__))
spec=importlib.util.spec_from_file_location('c',os.path.join(H,'calc_1207.py')); c=importlib.util.module_from_spec(spec)
_o=sys.stdout; sys.stdout=open(os.devnull,"w",encoding="utf-8"); spec.loader.exec_module(c); sys.stdout=_o
S2={'시범삼성','시범한신','시범한양','파크타운(대림)','파크타운(롯데)','푸른마을(쌍용)','푸른마을(신성)','한솔마을(1단지)(청구)','한솔마을(2단지)(LG)','이매촌(삼성)','이매촌(삼환)'}
grp=lambda o:'1차' if o[8] else ('2차' if o[1] in S2 else '그밖')
G={}
for o in c.out: G.setdefault(grp(o),[]).append(o)
for k in ['1차','2차','그밖']:
    L=G.get(k,[]); print(f'{k}: {len(L)}곳 오른 폭 가운데 {st.median([o[0] for o in L])*100:+.1f}%')
    if k=='2차':
        for o in L: print(f'   {o[1]} {o[0]*100:+.1f}% ({o[4]}/{o[5]}건)')
old=[o[0] for o in G['그밖'] if o[3] and o[3]<=1996]
print(f'그밖 1996년 이전 {len(old)}곳 가운데 {st.median(old)*100:+.1f}%')
# 2차 발표(2026-09-29) 전후: 2025-12~2026-08 vs 2026-10~11, 2차 단지만 거래 수
from collections import defaultdict
pre=defaultdict(list); post=defaultdict(list)
for r in c.rows:
    if r['nm'] in S2:
        if 202512<=r['ym']<=202608: pre[r['nm']].append(r['ppm'])
        elif r['ym']>=202610: post[r['nm']].append(r['ppm'])
print('2차 단지 발표 전(25.12~26.08)→뒤(26.10~11) ㎡당 가운데, 뒤 거래 수')
for n in sorted(S2):
    if pre[n] and post[n]: print(f'   {n} {st.median(pre[n]):.0f}→{st.median(post[n]):.0f}만 ({len(pre[n])}/{len(post[n])}건)')
