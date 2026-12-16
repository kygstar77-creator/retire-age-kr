# BD-1 영상이 약속한 '146곳 단지별 표'를 ep/BD-1/cafe.md로 쓴다. 표본·값은 calc_1207e와 같은 식(그 파일을 그대로 실행해 out을 씀).
import os, io, sys, runpy, statistics as st
H = os.path.dirname(os.path.abspath(__file__))
_o = sys.stdout; sys.stdout = open(os.devnull, 'w', encoding='utf-8')
g = runpy.run_path(os.path.join(H, 'calc_1207e.py')); sys.stdout = _o
out = g['out']; chg = lambda o: (o['m'][3] / o['m'][1] - 1) * 100
med = st.median([chg(o) for o in out]); cnt = {k: sum(o['grp'] == k for o in out) for k in ('1차', '2차', '그밖')}
assert len(out) == 146 and round(med, 1) == 44.6 and cnt == {'1차': 12, '2차': 14, '그밖': 120}, (len(out), med, cnt)
L = ['# BD-1 카페 짝 글 재료 (youtube-loop 2026-12-17 — 글은 firemap-write)', '',
     '- 영상: BD-1 12/18(금) 11:30 예약 예정(밀리면 12/20). **대본 8장에 "146곳 단지별 표는 설명란 카페 글에 올려 뒀습니다"가 있다** → 공개 전에 글이 있어야 하고, 글 주소를 설명란에 넣는다.',
     '- 숫자 출처: 국토교통부 아파트 매매 실거래(성남시 분당구, 2022-12~2026-11 계약, 해제 뺌, 2026-12-16 신고분). 계산 loop/slot1214b/table_1217.py. 대본 ep/BD-1/script.md·research.md와 같은 값.',
     '- 2차 단지 구성은 언론 보도 기준(성남시 공고에는 구역 이름·호수만). 네 해 모두 5건 이상 거래된 단지만. ㎡당 가운데 값이라 평형 구성 차이는 남는다. 선도지구 때문에 올랐다는 뜻이 아니다. 매수·매도 권유 아님.',
     '- 첫 줄 재료: 분당 146곳, 발표 전 1년(2023-12~2024-11)과 최근 1년(2025-12~2026-11)의 ㎡당 가운데 값을 견주면 146곳 모두 올랐고 가운데 단지가 44.6% 올랐다. (표본 밖 48곳 중 1곳은 조금 내림)', '',
     '## 단지별 표 (동별, 오른 폭 큰 순 · ㎡당 만원)', '| 동 | 단지 | 준공 | 묶음 | 발표 전 1년 | 최근 1년 | 오른 폭 | 거래(그 두 해) |', '|---|---|---|---|---|---|---|---|']
name = {'1차': '1차', '2차': '2차', '그밖': '그 밖'}
for o in sorted(out, key=lambda o: (o['umd'], -chg(o))):
    L.append(f"| {o['umd']} | {o['nm']} | {o['by']} | {name[o['grp']]} | {o['m'][1]:,.0f} | {o['m'][3]:,.0f} | {chg(o):+.1f}% | {o['n'][1]}·{o['n'][3]}건 |")
assert all(chg(o) > 0 for o in out)
io.open(os.path.join(H, '../../ep/BD-1/cafe.md'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')
print(len(out), round(med, 1), cnt)
