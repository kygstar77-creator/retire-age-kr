"""gfx 부품(work/video/src/parts/gfx) 견본 props — build_samples.py와 같은 값·같은 검사.
실행: py -3.10 work/research/design_1218/build_gfx_props.py → gfx_a.json·gfx_a_v.json·gfx_b.json·gfx_b_v.json
"""
import json, datetime as dt, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
SLOT = os.path.join(ROOT, 'work', 'research', 'longform', 'loop', 'slot1216')
EP = os.path.join(ROOT, 'work', 'research', 'longform', 'ep')
U = dt.timezone.utc

src = open(os.path.join(EP, 'BD-1', 'sample_1218', 'build_props.py'), encoding='utf-8').read()
for need in ("'big': '24.7%'", "'v': 24.7", "'v': 8.4", "'n': '12곳'", "'n': '120곳'"):
    if need not in src: raise SystemExit(f'BD-1 값 안 맞음: {need}')
barh = {'rows': [{'name': '선도지구 단지', 'sub': '12곳', 'v': 24.7, 'hl': True}, {'name': '선정되지 않은 단지', 'sub': '120곳', 'v': 8.4}],
        'max': 25, 'step': 5, 'unit': '%', 'note': '선도지구 선정 발표 2024.11 (국토교통부 2024-11-27)'}
A = {'title': '발표 뒤 첫해, 선도지구 단지는 24.7% 올랐다', 'sub': '단지별 ㎡당 실거래 가운데 값이 오른 폭(%), 2023.12~2024.11 → 2024.12~2025.11',
     'source': '국토교통부 아파트 매매 실거래, 단지별 ㎡당 가운데 값', 'chart': 'barh', 'barh': barh}
AV = dict(A, orient='v', title=['발표 뒤 첫해,', '선도지구 단지는', '24.7% 올랐다'],
          sub=['단지별 ㎡당 실거래 가운데 값이 오른 폭(%)', '2023.12~2024.11 → 2024.12~2025.11'],
          barh=dict(barh, note='선도지구 선정 발표 2024.11'))

def load(s, adj=True):
    r = json.load(open(os.path.join(SLOT, f'yh_{s}_1208.json'), encoding='utf-8'))['chart']['result'][0]
    a = r['indicators']['adjclose'][0]['adjclose'] if adj else r['indicators']['quote'][0]['close']
    return [(dt.datetime.fromtimestamp(t, U).date(), x) for t, x in zip(r['timestamp'], a) if x]
N = load('NDX', False); LAST = N[-1][0]
COST = {3: 0.0242, 2: 0.0122}
def simc(k, cost):
    v = [1.0]
    for i in range(1, len(N)): v.append(v[-1] * max(0.0, 1 + k * (N[i][1] / N[i - 1][1] - 1) - cost / 252))
    return list(zip([d for d, _ in N], v))
def from_(series, st):
    xs = [(d, v) for d, v in series if d >= st]; b = xs[0][1]; return [(d, v / b) for d, v in xs]
st0, t0 = dt.date(2000, 3, 10), dt.date(2010, 2, 11)
c1 = {k: from_(s, st0) for k, s in (('n', simc(1, 0)), ('q', simc(2, COST[2])), ('t', simc(3, COST[3])))}
for k, want in (('n', 5.83), ('q', 3.5), ('t', 0.29)):
    if round(c1[k][-1][1], 2) != want: raise SystemExit(f'LEV-1 숫자 안 맞음 {k}: {c1[k][-1][1]} ≠ {want}')
D = lambda day: (day - st0).days
def pts(k): xs = c1[k][::3] + [c1[k][-1]]; return [[D(d), round(v, 5)] for d, v in xs]
line = {'x': {'min': 0, 'max': D(LAST), 'ticks': [{'t': 0, 'label': '2000.03'}] + [{'t': D(dt.date(y, 1, 1)), 'label': str(y)} for y in (2005, 2010, 2015, 2020, 2025)]},
        'y': {'max': 7, 'step': 1, 'unit': '배', 'ref': {'v': 1, 'label': '원금 1'}},
        'shade': {'from': 0, 'to': D(t0), 'label': '2010년 2월 전은 계산값'},
        'series': [{'name': 'QLD', 'end': '3.5배', 'pts': pts('q'), 'tone': 'g2'},
                   {'name': '나스닥100 지수', 'end': '5.83배', 'pts': pts('n'), 'tone': 'g1'},
                   {'name': 'TQQQ', 'end': '0.29배', 'pts': pts('t'), 'tone': 'acc', 'dy': -18}],
        'annots': [{'t': 0, 'v': 1, 'text': '2000.03.10 나스닥100 고점', 'dx': 60, 'dy': -110}]}
B = {'title': '2000년 고점에 산 TQQQ, 원금의 29%가 남았다', 'sub': '2000.03.10에 넣은 1이 2026.11.27까지 몇 배가 됐나, 일별',
     'source': '나스닥100 지수 일봉 Yahoo ^NDX. 2010년 2월 전 QLD·TQQQ는 지수 하루 등락 2배·3배에서 연 비용 1.22%·2.42%를 뺀 계산값',
     'chart': 'line', 'line': line}
BV = dict(B, orient='v', title=['2000년 고점에 산 TQQQ,', '원금의 29%가 남았다'], sub=['2000.03.10에 넣은 1이', '2026.11.27까지 몇 배가 됐나, 일별'],
          line=dict(line, series=[dict(s, dy=0) for s in line['series']], annots=[dict(line['annots'][0], text='2000.03.10 고점', dx=40, dy=-90)]))
for name, obj in (('gfx_a', A), ('gfx_a_v', AV), ('gfx_b', B), ('gfx_b_v', BV)):
    json.dump(obj, open(os.path.join(HERE, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('저장', name)

# list·none·ask 견본(같은 BD-1 검증값만 씀)
LST = {'title': '선도지구 단지 오른 폭은 나머지의 세 배였다', 'sub': '단지 수와 ㎡당 실거래 가운데 값이 오른 폭, 2023.12~2024.11 → 2024.12~2025.11',
       'source': A['source'], 'chart': 'list',
       'list': {'head': ['단지 수', '오른 폭'], 'nameW': 620,
                'rows': [{'name': '선도지구 단지', 'value': ['12곳', '24.7%'], 'hl': True}, {'name': '선정되지 않은 단지', 'value': ['120곳', '8.4%']}]}}
NON = {'title': '선도지구는 2024년 11월에 정해졌다', 'sub': '1기 신도시 재건축 선도지구 선정 발표', 'source': '국토교통부 2024-11-27',
       'chart': 'none', 'none': {'value': '2024.11.27', 'label': '국토교통부 발표'}}
ASK = {'title': '선정되지 않은 단지는 왜 8.4%에 그쳤을까', 'chart': 'ask', 'ask': {'hint': '같은 기간, 같은 신도시 안의 단지들'}}
for name, obj in (('gfx_list', LST), ('gfx_none', NON), ('gfx_ask', ASK),
                  ('gfx_list_v', dict(LST, orient='v', title=['선도지구 단지 오른 폭은', '나머지의 세 배였다'], sub=['단지 수와 ㎡당 실거래 가운데 값', '2023.12~2024.11 → 2024.12~2025.11'])),
                  ('gfx_ask_v', dict(ASK, orient='v', title=['선정되지 않은 단지는', '왜 8.4%에 그쳤을까']))):
    json.dump(obj, open(os.path.join(HERE, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print('저장', name)
