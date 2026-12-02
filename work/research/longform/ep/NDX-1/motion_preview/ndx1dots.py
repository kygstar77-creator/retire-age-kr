# NDX-1 점 그림 재료 — calc 출력 → motion_preview/ndx1_dots.json (DealDots kind 'draw' = DrawDots) + 미리보기 props 셋(2026-12-02 motion)
# 요청: PD 12/1 18:28·22:26 — {"title","source","chapter","data","uses":{intro,three,now}}, ndx1props.py가 uses[쓰임]으로 data를 덮어씀.
# 숫자는 전부 calc 출력에서 읽고 서로 맞대 assert한다(새 숫자 0).
#   끝난 34점 = calc_out_1125.txt 목록(고점·바닥%·고점에서 날수) — calc2_out_1127.txt의 '끝난 구간 34'·[4장] 10줄·-20% 8줄과 맞댐
#   지금 = calc2_out_1127.txt [지금](바닥 지금까지 −19.8%, 고점에서 50일째) · 1년 안 31 = calc4_out_1127.txt
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(H)
rd = lambda n: open(os.path.join(EP, n), encoding='utf-8').read()
c1, c2, c4 = rd('calc_out_1125.txt'), rd('calc2_out_1127.txt'), rd('calc4_out_1127.txt')

pts = [{'pk': m[0], 'dd': float(m[1]), 'days': int(m[3])}
       for m in re.findall(r'^(\d{4}-\d\d-\d\d) [\d,]+ → 바닥 \S+ [\d,]+ \(-([\d.]+)%\) → 회복 (\d{4}-\d\d-\d\d) · 고점에서 (\d+)일$', c1, re.M)]
assert len(pts) == 34 and '끝난 구간 34' in c2, len(pts)
# [4장] 바닥 -15~-25% 10줄(1127판)과 맞댐
grp = re.findall(r'^  (\d{4}-\d\d-\d\d) → 바닥 \S+ \(-([\d.]+)%, .*?· (\d+)일 · 바닥에서', c2, re.M)
assert len(grp) == 10 and '구간 10' in c2
P = {q['pk']: k for k, q in enumerate(pts)}
for pk, dd, days in grp: assert pts[P[pk]]['dd'] == float(dd) and pts[P[pk]]['days'] == int(days), pk
deep = re.findall(r'^  (\d{4}-\d\d-\d\d) 고점 · -20% 첫날 .*? -([\d.]+)% \(', c2, re.M)
assert len(deep) == 8
for pk, dd in deep: assert pts[P[pk]]['dd'] == float(dd), pk
assert sorted(q['pk'] for q in pts if q['dd'] > 20) == sorted(pk for pk, _ in deep)
m = re.search(r'가장 짧음 (\d+) 가장 김 (\d+) 가운데 ([\d.]+)', c2); lo, hi, mid = int(m[1]), int(m[2]), float(m[3])
assert (lo, hi) == (min(pts[P[g[0]]]['days'] for g in grp), max(pts[P[g[0]]]['days'] for g in grp))
m = re.search(r'\[지금\] 고점 2026-10-06 .*?\(-([\d.]+)%\) · 마지막 .*? · 고점에서 (\d+)일째', c2); now_dd, now_days = float(m[1]), int(m[2])
m = re.search(r'끝난 (\d+) · 1년\(365일\) 안 회복 (\d+)', c4); assert int(m[1]) == 34
in1y = int(m[2]); assert in1y == sum(q['days'] <= 365 for q in pts) == 31
assert len(pts) + 1 == 35 and '고점 대비 -10% 넘게 빠진 구간 35' in c1   # 2장 말 '서른다섯 번' = 끝난 34 + 지금
y87, y21, y00 = P['1987-10-02'], P['2021-11-19'], P['2000-03-27']
assert (pts[y87]['days'], pts[y21]['days'], pts[y00]['days']) == (602, 756, 5699) and pts[y00]['dd'] == 82.9
assert all(pts[i]['dd'] > 30 for i in (y87, y21, y00))   # 3장 37행 '셋 다 바닥이 30%보다 깊었다'
assert sum(q['dd'] > 30 for q in pts) == 4 and '-30% 넘은 구간 4' in c1   # 넷째 1990(−32.9%·205일)도 선 오른쪽 — 옅게 남는다(깊어도 짧았던 한 번, 말은 셋만)

V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
L = [l for sec in V['sections'] for l in sec['lines']]
def lines(a, b): return [{'text': L[i]['text'], 'audio': None, 'frames': L[i]['frames']} for i in range(a, b + 1)]
# 쓰임마다 말 줄이 그 내용인지 확인(줄 번호가 밀리면 여기서 멈춘다)
assert '며칠' in L[1]['text'] and '서른다섯' in L[2]['text'] and '1년 안' in L[3]['text']
assert '1987' in L[33]['text'] and '2021' in L[34]['text'] and '15년' in L[35]['text'] and '30%보다 깊' in L[37]['text']
assert '열 번' in L[55]['text'] and '석 달' in L[56]['text'] and '열 달' in L[56]['text'] and '한가운데' in L[57]['text']

data = {'kind': 'draw', 'seed': 'ndx1', 'pts': pts,
        'now': {'dd': now_dd, 'days': now_days, 'text': '지금', 'q': '?'},
        'xmin': 8, 'xmax': 46, 'xticks': [10, 20, 30, 40], 'xunit': '%', 'xname': '얼마나 빠졌나',
        'ymax': 800, 'yticks': [0, 200, 400, 600, 800], 'yunit': '일', 'yname': '되찾기까지 며칠',
        'dropAt': -1, 'nowAt': -1}
fmt = lambda n: f'{n:,}'
uses = {
    # 12/2 심사 3/3 못함 고침: intro 큰 숫자 — 2줄 '서른다섯 번'=35(끝난 34+지금) · 3줄 '열 번 중 아홉 번 1년 안'=끝난 34 중 31(calc4)
    'intro': {'dropAt': 0, 'nowAt': 1, 'upAt': 0, 'hline': {'v': 365, 'text': '1년', 'at': 2},
              'big': [{'at': 1, 'pre': f'{len(pts)}번 + 지금', 'text': f'{len(pts) + 1}번'}, {'at': 2, 'pre': f'{len(pts)}번 중', 'text': f'{in1y}번', 'accent': True}]},
    'three': {'upAt': 2, 'dimAt': 3,
              # 12/2 심사: 2021 이름표가 2000(−82.9%)과 붙음·위 오른쪽 몰림 → 1987 오른쪽, 2021 점 위, 2000 오른쪽 · 글자 48→56 · −30% 글자는 아래로(2021 이름표 자리)
              'marks': [{'i': y87, 'text': f"1987 · {fmt(pts[y87]['days'])}일", 'at': 0, 'pos': 'down'},
                        {'i': y21, 'text': f"2021 · {fmt(pts[y21]['days'])}일", 'at': 1, 'pos': 'up', 'dx': -40, 'dy': -16},
                        {'i': y00, 'text': f"2000 · {fmt(pts[y00]['days'])}일 · −{pts[y00]['dd']}%", 'at': 2, 'pos': 'right'}],
              'vline': {'v': 30, 'text': '−30%', 'at': 4, 'side': 'right', 'textPos': 'bottom'}},
    'now': {'upAt': -1, 'vline': {'v': now_dd, 'text': f'지금 −{now_dd}%', 'at': 0, 'side': 'line'},
            'group': {'idx': sorted(P[g[0]] for g in grp), 'at': 0.35},
            'range': {'lo': lo, 'hi': hi, 'mid': mid, 'loText': f'{lo}일', 'hiText': f'{hi}일', 'midText': f'{mid:g}일', 'at': 1, 'midAt': 2}},
}
out = {'title': '나스닥100 끝난 하락 34번', 'chapter': '',
       'source': 'FRED NASDAQ100 종가 1986-01-02~2026-11-25 · 고점 대비 −10% 넘게 빠졌다 되찾은 구간',
       'data': data, 'uses': uses,
       '_note': '2026-12-02 motion ndx1dots.py — calc_out_1125·calc2_out_1127·calc4_out_1127 assert. ndx1props dots(use)가 data에 uses[use]를 덮어씀(p.end=장면 프레임)'}
json.dump(out, open(os.path.join(H, 'ndx1_dots.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# 미리보기(H6Deals 합성 재사용 — DealDots가 kind 'draw'를 DrawDots로 넘김)
SPAN = {'intro': (1, 3), 'three': (33, 37), 'now': (55, 57)}
for u, (a, b) in SPAN.items():
    d = json.loads(json.dumps(data)); d.update(uses[u]); ln = lines(a, b)
    json.dump({'deals': {'key': u, 'kind': 'deals', 'title': out['title'], 'sub': None, 'chapter': out['chapter'], 'source': out['source'],
                         'data': d, 'lines': ln, 'frames': sum(l['frames'] for l in ln)}},
              open(os.path.join(H, f'_dots_{u}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(u, f'{a}~{b}행', round(sum(l['frames'] for l in ln) / 30, 1), '초')
print('점', len(pts), '· 지금', now_dd, now_days, '· 1년 안', in1y, '· 묶음 10', lo, hi, mid)
