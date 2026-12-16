# BD-1 motion M1~M6 재료(2026-12-09 motion) — 자체 동 지도(DongMap) 넷 + 분기 흐름선(Flow3) 둘
#   py -3.12 work/research/longform/ep/BD-1/motion_preview/bd1motion.py
# 출력: bd1_motion.json {"uses": {쓰임: {part, data, title, source, lines_from}}} (PD bd1props.py mo()가 읽음)
#      + _bd1_<쓰임>.json(미리보기 BD1Part, 말 줄 길이 = voice.json)
# 숫자는 전부 youtube-loop calc_1207e(145곳 표본·분기 가운데)·calc_1207k(빠진 49곳)에서 다시 계산하고 script.md·calc_out_1207m_*와 assert.
# 지도: 실제 지형·남의 지도를 베끼지 않는다 — 동 이름만 있는 손그림 칸, 놓는 자리만 대략 남북·동서 순서를 따름.
import sys, os, io, json, re, contextlib, importlib.util, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); E = os.path.dirname(H)
LOOP = os.path.normpath(os.path.join(E, '..', '..', 'loop', 'slot1214b'))
S = open(os.path.join(E, 'script.md'), encoding='utf-8').read()
SAY = [re.sub(r'^-\s*', '', l).strip() for l in S.split('\n') if l.startswith('- ')]
assert len(SAY) == 129, len(SAY)
V = json.load(open(os.path.join(E, 'voice.json'), encoding='utf-8'))
VL = {l['text'].strip(): l for s in V['sections'] for l in s['lines']}
OUT = {k: open(os.path.join(LOOP, f'calc_out_1216_{k}.txt'), encoding='utf-8').read() for k in 'efk'}

cwd = os.getcwd()
spec = importlib.util.spec_from_file_location('e', os.path.join(LOOP, 'calc_1207e.py')); e = importlib.util.module_from_spec(spec)
_o = sys.stdout; sys.stdout = open(os.devnull, 'w', encoding='utf-8'); spec.loader.exec_module(e); sys.stdout = _o
os.chdir(cwd)
out = e.out; g = e.g
assert len(out) == 146
grp = lambda nm, umd: '1차' if e.c.sd(nm, umd) else ('2차' if nm in e.S2 else '그밖')
ch3 = lambda o: o['m'][3] / o['m'][1] - 1      # 발표 전 1년(Y1) → 최근 1년(Y3)
# ① 146곳: 모두 오름 · 가운데 +44.6%
c145 = [ch3(o) for o in out]
assert min(c145) > 0 and f'{st.median(c145) * 100:+.1f}' == '+44.6' and '145곳 가운데 3년(Y1→Y3) +44.6%' in OUT['f'] and '3년 오른 곳 146곳' in OUT['f']
assert '그사이 가격이 내린 단지는 한 곳도 없었어요.' in SAY and '딱 한가운데 단지가 45% 정도 올랐습니다.' in SAY[9]
cnt = {k: sum(1 for o in out if o['grp'] == k) for k in ('1차', '2차', '그밖')}
assert cnt == {'1차': 12, '2차': 14, '그밖': 120}, cnt
assert '그 밖 120곳' in S and '나머지는 안 뽑힌 단지예요' in SAY[32]
assert SAY[31] == '146곳 중에 먼저 뽑힌 단지는 12곳입니다.' and SAY[32].startswith('나중에 뽑힌 단지는 14곳')
# ② 빠진 48곳 — 각 3건 이상 36곳 · 내린 곳 1(-1.2%) · 1차 1
keep = {(o['nm'], o['umd'], o['by']) for o in out}
drop = [k for k in g if k not in keep]
assert len(drop) == 48 and '거래가 드물어서 빠진 단지가 48곳 더 있었습니다.' == SAY[12]
d3 = [k for k in drop if len(g[k][1]) >= 3 and len(g[k][3]) >= 3]
dch = {k: st.median(g[k][3]) / st.median(g[k][1]) - 1 for k in d3}
fell = [k for k in d3 if dch[k] < 0]; d1 = [k for k in d3 if grp(k[0], k[1]) == '1차']
assert len(d3) == 36 and len(fell) == 1 and f'{dch[fell[0]] * 100:+.1f}' == '-1.2' and len(d1) == 1
assert '빠진 단지 중 발표 전 1년·최근 1년 각 3건 이상 36곳 · 가운데 +34.0% · 내린 곳 1곳 · 최저 -1.2%' in OUT['k']
assert SAY[14] == '그런 단지들도 대부분 올랐고, 값이 내린 곳은 한 곳이었어요.' and SAY[15] == '빠진 곳 중 먼저 뽑힌 단지는 한 곳뿐이에요.'
# ③ 동별(3곳 이상) 가운데 — 대본 말: 구미 59 · 대장 14 · 정자 46
dong = {}
for o in out: dong.setdefault(o['umd'], []).append(ch3(o))
dmed = {d: st.median(v) * 100 for d, v in dong.items() if len(v) >= 3}
for d, n, v in [('구미동', 14, '+59.1'), ('금곡동', 10, '+58.2'), ('정자동', 26, '+45.4'), ('판교동', 9, '+21.9'), ('대장동', 4, '+14.1')]:
    assert len(dong[d]) == n and f'{dmed[d]:+.1f}' == v and f'{d} {n}곳 {v}%' in OUT['f'], (d, len(dong[d]), dmed[d])
assert max(dmed, key=dmed.get) == '구미동' and min(dmed, key=dmed.get) == '대장동'
assert '구미동은 59% 정도' in SAY[17] and '대장동은 14% 정도' in SAY[18] and '정자동은 45% 정도' in SAY[19]
# ④ 분기 흐름선 — calc_1207e 분기 가운데(2023Q1~2026Q4, 2022Q4는 4건이라 뺌)와 calc_out 글자 맞대기
from collections import defaultdict
qm = defaultdict(lambda: defaultdict(list)); keys = {(o['nm'], o['umd'], o['by']): o['grp'] for o in out}
for r in e.rows:
    k = keys.get((r['nm'], r['umd'], r['by']))
    if k: qm[(r['ym'] // 100, (r['ym'] % 100 - 1) // 3 + 1)][k].append(r['ppm'])
Q = [q for q in sorted(qm) if q >= (2023, 1)]
series = {k: [round(st.median(qm[q][k])) for q in Q] for k in ('1차', '2차', '그밖')}
for i, q in enumerate(Q):
    line = f'  {q[0]}Q{q[1]} ' + ' / '.join(f"{round(st.median(qm[q][k])):.0f}({len(qm[q][k])})" for k in ('1차', '2차', '그밖'))
    assert line in OUT['e'], line
assert len(Q) == 16
# ⑤ 창 두 개 — 최근 1년(Y2→Y3) 1차 +20.8 · 그 밖 +28.6 / 발표 전 1년→최근 1년(Y1→Y3) 1차 +54.9 · 그 밖 +42.7
def gm(k, i, j): return st.median([o['m'][j] / o['m'][i] - 1 for o in out if o['grp'] == k]) * 100
W = {'y23': (gm('1차', 2, 3), gm('그밖', 2, 3)), 'y13': (gm('1차', 1, 3), gm('그밖', 1, 3))}
assert [f'{x:+.1f}' for x in W['y23'] + W['y13']] == ['+20.8', '+29.0', '+54.9', '+43.4'], W
assert '최근 1년 1차 +20.8% vs 그 밖 +29.0% · 발표 전 1년→최근 1년 1차 +54.9% vs 그 밖 +43.4%' in S
assert '먼저 뽑힌 단지는 21% 정도, 안 뽑힌 단지는 29% 정도' in SAY[42] and '먼저 뽑힌 단지는 55% 정도, 안 뽑힌 단지는 43% 정도' in S

# 동 칸 자리(열 c·행 r·폭 w·높이 h, 칸 단위) — 북쪽 위. 단지 없는 동은 그리지 않는다.
LAYOUT = {
    '삼평동': (1, 0, 1, 1), '판교동': (0, 0, 1, 1), '이매동': (2.15, 0, 1, 1), '야탑동': (3.2, 0, 1.2, 0.95),
    '운중동': (0, 1, 1, 1), '백현동': (1, 1, 1.15, 1), '서현동': (2.25, 1, 1.1, 1), '율동': (4.1, 1.1, 0.9, 0.9),
    '대장동': (0, 2, 1, 1), '정자동': (1, 2, 1.5, 1.1), '수내동': (2.6, 2, 0.9, 1), '분당동': (3.5, 2, 1, 1),
    '궁내동': (0.3, 3, 0.9, 0.9), '금곡동': (1.2, 3.1, 1.2, 0.9), '동원동': (3.6, 3.0, 0.9, 0.9), '구미동': (2.4, 3.1, 1.2, 1.0),
}
alld = sorted({k[1] for k in g})
miss = [d for d in alld if d not in LAYOUT]
assert not miss, ('지도에 자리 없는 동', miss)
dongs = [{'name': d, 'c': LAYOUT[d][0], 'r': LAYOUT[d][1], 'w': LAYOUT[d][2], 'h': LAYOUT[d][3]} for d in alld]
NAMEIDX = {d['name']: i for i, d in enumerate(dongs)}
# 점: 146곳(오른 폭 순서로 켜짐 — 낮은 것부터) + 빠진 49곳
o145 = sorted(out, key=ch3)
dots = [{'d': NAMEIDX[o['umd']], 'g': {'1차': 1, '2차': 2, '그밖': 0}[o['grp']], 'k': 0} for o in o145]
dots += [{'d': NAMEIDX[k[1]], 'g': {'1차': 1, '2차': 2, '그밖': 0}[grp(k[0], k[1])], 'k': 2 if k in fell else (1 if k in d3 else 3)} for k in sorted(drop, key=lambda k: (k[1], k[0]))]
# k: 0 표본 · 1 빠진 중 비교 됨(36 중 오름) · 2 빠진 중 내린 1곳 · 3 빠진 중 비교 안 됨(12)
assert sum(1 for d in dots if d['k'] in (1, 2)) == 36 and sum(1 for d in dots if d['k'] == 2) == 1
heat = {NAMEIDX[d]: round(v, 1) for d, v in dmed.items()}
base = {'dongs': dongs, 'dots': dots, 'heat': heat}
SRC = '국토교통부 아파트 매매 실거래가(성남시 분당구) · 2022-12~2026-11 · 해제 거래 뺌 · 자체 계산'

_fpc = sum(l['frames'] for l in VL.values()) / sum(len(re.sub(r'\s', '', t)) for t in VL)
STALE = sorted(i for i, t in enumerate(SAY) if t not in VL)
def FR(i): l = VL.get(SAY[i]); return l['frames'] if l else int(len(re.sub(r'\s', '', SAY[i])) * _fpc)
def L(i): l = VL.get(SAY[i]); return {'text': SAY[i], 'audio': l.get('audio') if l else None, 'frames': FR(i)}
uses = {
    # M1 7~9: 칸 그려짐 → 145 점 하나씩(낮은 오름부터) → '146곳 모두 ↑' → '+45%'
    'dongmap_on': ('분당 146개 단지 · 발표 전 1년 → 최근 1년 ㎡당 값', [7, 8, 9], {
        'seed': 'bd1a', 'drawAt': -0.0, 'steps': [{'at': 0.15, 'show': 'k0', 'seq': 0.9}],
        'big': [{'at': 1, 'pre': '내린 곳 0', 'text': '146곳 모두 ↑'}, {'at': 2, 'pre': '한가운데 단지', 'text': '+45%', 'accent': True}]}),
    # M2 12~15: 145 흐려짐 · 49 빈 점 → (14) 36 칠·하나 아래 → (15) 1차 하나 주황
    'dongmap_49': ('거래가 드물어 빠진 48개 단지', [12, 13, 14, 15], {
        'seed': 'bd1b', 'drawAt': -1, 'steps': [{'at': -1, 'show': 'k0', 'dim': True}, {'at': 0, 'show': 'drop', 'seq': 1.2}, {'at': 2, 'fill': 'cmp'}, {'at': 3, 'mark1': True}],
        'big': [{'at': 0, 'pre': '빠진 단지', 'text': '48곳'}, {'at': 1, 'pre': '한 해라도', 'text': '5건 미만'}, {'at': 2, 'pre': '그중 내린 곳', 'text': '1곳'}, {'at': 3, 'pre': '그중 먼저 뽑힌 곳', 'text': '1곳', 'accent': True}]}),
    # M3 16~20: 점 지움 · 동 색칠(오른 폭 진하기) → 구미 · 대장 · 정자 숫자 열림
    'dongmap_color': ('동마다 가운데 값 · 발표 전 1년 → 최근 1년', [16, 17, 18, 19, 20], {
        'seed': 'bd1c', 'drawAt': -1, 'steps': [{'at': -1, 'show': 'k0', 'dim': True}, {'at': 0, 'heat': True, 'hide': True}],
        'open': [{'at': 1, 'dong': NAMEIDX['구미동'], 'text': '59%'}, {'at': 2, 'dong': NAMEIDX['대장동'], 'text': '14%'}, {'at': 3, 'dong': NAMEIDX['정자동'], 'text': '45%'}],
        'big': [{'at': 4, 'pre': '같은 분당 안', 'text': '14% ~ 59%', 'accent': True}]}),
    # M4 31~32: 145 점 세 색 — 1차 12 주황 → 2차 14 청록
    'dongmap_3color': ('146개 단지 중 먼저·나중에 뽑힌 단지', [31, 32], {
        'seed': 'bd1d', 'drawAt': -1, 'steps': [{'at': -1, 'show': 'k0', 'gray': True}, {'at': 0, 'grp': 1, 'seq': 2.5}, {'at': 1, 'grp': 2, 'seq': 2.0}, {'at': 1.55, 'grp': 0, 'seq': 0.3}],
        'big': [{'at': 0, 'pre': '먼저 뽑힌 단지', 'text': '12곳', 'accent': True}, {'at': 1, 'pre': '나중에 뽑힌 단지', 'text': '14곳', 'color': 'teal'}, {'at': 1.55, 'pre': '안 뽑힌 단지', 'text': f"{cnt['그밖']}곳"}]}),
}
flow = {'q': [f'{y}Q{q}' for y, q in Q], 'series': [series['1차'], series['2차'], series['그밖']], 'names': ['먼저 뽑힌', '나중에 뽑힌', '안 뽑힌'],
        'marks': [{'x': 7 + 27 / 30 / 3 + 1 / 3, 'label': '1차 발표 2024-11'}, {'x': 14 + 2 / 3 + 29 / 30 / 3, 'label': '2차 선정 2026-09'}]}
# 12/9 심사 C: '최근 1년' 창이 2년을 덮음 → 2025-12(11.67)부터. x는 분기 칸 번호(2023Q1=0, 한 칸 = 석 달): 2024-11-27 ≈ 7.63 · 2026-09-29 ≈ 14.99 · 창: 2024-12-01 = 7.67 · 2023-12-01 = 3.67 · 2026-11-30 끝 = 15.67
fuses = {
    # M5 43~44: 세 줄이 2025Q4까지 그려지며 1차만 먼저 벌어짐 → 2026년 구간 그 밖 가파름
    'flow3': ('석 달마다 ㎡당 가운데 값(만원)', [43, 44], {**flow, 'seed': 'bd1e', 'steps': [{'at': 0, 'upto': 11, 'hi': 0}, {'at': 1, 'upto': 15, 'hi': 2, 'from': 12}]}),
    # M6 112~115: 창 '최근 1년' → 막대 1차 21 < 그 밖 29 / 창을 발표 전 1년부터로 늘림 → 55 > 43
    'flow3_window': ('같은 자료, 다른 창', [112, 113, 114, 115], {**flow, 'seed': 'bd1f', 'steps': [{'at': -1, 'upto': 15, 'hi': -1}],
        'windows': [{'at': 0, 'x0': 11 + 2 / 3, 'x1': 15 + 2 / 3, 'label': '최근 1년', 'v': [round(W['y23'][0]), round(W['y23'][1])]},
                    {'at': 1, 'x0': 3 + 2 / 3, 'x1': 15 + 2 / 3, 'label': '발표 전 1년부터', 'v': [round(W['y13'][0]), round(W['y13'][1])]}]}),
}
assert [round(x) for x in W['y23'] + W['y13']] == [21, 29, 55, 43]
res = {'uses': {}}
for k, (title, idx, d) in list(uses.items()) + list(fuses.items()):
    part = 'flow3' if k.startswith('flow3') else 'dongmap'
    data = ({**base, **d} if part == 'dongmap' else d)
    res['uses'][k] = {'part': part, 'data': data, 'title': title, 'source': SRC, 'lines_from': SAY[idx[0]]}
    lines = [L(i) for i in idx]; fr = sum(l['frames'] for l in lines) + 12
    s = {'key': k, 'kind': 'mo', 'title': title, 'sub': None, 'chapter': '', 'source': SRC, 'data': {**data, 'part': part}, 'lines': lines, 'frames': fr}
    json.dump({'s': s}, open(os.path.join(H, f'_bd1_{k}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(res, open(os.path.join(H, 'bd1_motion.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('동', len(dongs), '점', len(dots), '분기', len(Q), 'heat', {dongs[i]['name']: v for i, v in heat.items()})
print('녹음 다시 필요한 줄', STALE); print({k: sum(FR(i) for i in v[1]) for k, v in list(uses.items()) + list(fuses.items())})
