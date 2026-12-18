# ndg1s_oct — v2 12/18: 사장님 금지 말(정도·쯤·가까이·나눠 보면) 뺀 새 줄 N7~N12(newline.py, Charon), 숫자는 calc_out_1217 값 그대로 · v1은 build_1217.py
# ndg1s_peak90/ndg1sclip.py를 읽어 줄·장면·배경·문구만 바꿔 실행 (PD 2026-12-17)
import os, sys, re
H = os.path.dirname(os.path.abspath(__file__))
s = open(os.path.join(H, '..', 'ndg1s_peak90', 'ndg1sclip.py'), encoding='utf-8').read()
def cut(a, b, new):
    global s
    i = s.index(a); j = s.index(b); s = s[:i] + new + s[j:]
cut("NEW = json.load", "TAIL = 36", '''LINES = json.load(open(os.path.join(HERE, 'lines.json'), encoding='utf-8'))
NEWS = {f'N{i}': json.load(open(os.path.join(HERE, f'new{i}.json'), encoding='utf-8')) for i in (1, 7, 8, 9, 10, 11, 12)}
SRC += open(os.path.join(HERE, 'calc_out_1217.txt'), encoding='utf-8').read()
''')
cut("    if key in ('NEW', 'NEW2'):", "def sc(kind", '''    X = NEWS[key] if key in NEWS else LINES[key]
    assert os.path.exists(os.path.join(VID, 'public', X['audio'])), key
    return {'n': n, 'text': X['text'], 'audio': X['audio'], 'frames': X['frames']}


''')
cut("scenes = [", "for x in ('묶음 460개", '''scenes = [
    sc('vs', '거래', ['N1', '2:1', 'N7', 'N8'],
       {'tiles': [['거래가 가장 많던 달', '4월 1,614건', '', 0, 'ink'], ['10월 거래', '846건', '', 0, 'accent']]}),
    sc('vs', '신고가', ['4:2', 'N9'],
       {'tiles': [['지난 5년 최고 넘으면', '신고가', '', 0, 'ink'], ['올해 노원·도봉·강북', '369곳', '', 0, 'accent']]}),
    sc('vs', '10월', ['N10', 'N11'],
       {'tiles': [['처음 신고가 나온 달', '10월이 최다', '', 0, 'ink'], ['10월 한 달에만', '53곳', '', 0, 'accent']]}),
    sc('vs', '끝', ['N12'],
       {'tiles': [['10월 거래', '846건', '', 0, 'ink'], ['새로 신고가 나온 곳', '10월이 최다', '', 0, 'accent']]}),
]
AT = {0: [(1, 0.1), (3, 0.4)], 1: [(0, 0.55), (1, 0.2)], 2: [(0, 0.6), (1, 0.3)], 3: [(0, 0.05), (0, 0.55)]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    for t, (li, f) in zip(tiles, at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles)
    assert all(len(t[0]) <= 14 for t in tiles), [t[0] for t in tiles]
''')
cut("for x in ('묶음 460개", "scenes[-1]['frames'] += TAIL", '''for x in ("'202610': 53", "'202602': 42", '신고가 묶음 369개', '202604 노원구 1021 · 도봉구 391 · 강북구 202 · 합 1614', '202610 노원구 506 · 도봉구 227 · 강북구 113 · 합 846'):
    assert x in SRC, f'원문에 없음 {x}'
''')
cut("BG = [('30975009', 0),", "CR = {str", '''BG = [('30975009', 0), ('38259256', 0), ('38259256', 8), ('5611884', 5), ('30975009', 6),
      ('5611884', 11), ('30975009', 16), ('5611884', 9), ('30975009', 14)]
''')
cut("p = {'fps': 30", "json.dump(p, open", '''p = {'fps': 30, 'name': 'ndg1s_oct', 'v': 2, 'look': 'live', 'question': ['노도강 첫 신고가, 언제 가장 많았나?', '답은 10월, 53곳'], 'hot': '10월',
     'answer': {'label': '노원·도봉·강북 같은 단지·같은 면적', 'items': ['처음 신고가가 나온 곳, 10월이 최다'], 'arrow': False},
     'base': '국토교통부 실거래가(아파트 매매, 2021-01~2026-12 계약, 2026년분 12/17 받음) · 파이어맵 계산', 'long': 'CYkdTnSjvFA',
     'scenes': scenes, 'bg': bg, 'credits': credits}
''')
s = s.replace("'ndg1s_peak90.json'", "'ndg1s_oct.json'").replace("print(f'ndg1s_peak90:", "print(f'ndg1s_oct:")
exec(compile(s, 'clip', 'exec'), {'__file__': os.path.join(H, 'clip.py'), '__name__': '__main__'})
