# v3 12/18 tilesync(칸·말 맞춤 관문): N5가 짧아져 답 칸 '반반 3.07배'가 17프레임만 보임(마지막 칸이 자동 답이라 24프레임 '?'가 먹음) → 장면 2 nohot(답은 3.07배 칸, 동그라미 없음)
# v3 12/18 편집 반려 2: 칸 '시작 달 하나하나'(세는 과정 말) → '1986~2016 매달 시작'(sn1s_peak v2와 같게) · N5 말에서 금액 뺌 · v2는 sn1sclip_v2.py
# v2 12/18 진행 담당: 사장님 금지 말('셌습니다'·'세 배 조금 넘게'·'3억 남짓'·'6천만원쯤') 뺌 — 새 줄 N4·N5(rec.py), 칸 금액은 calc_half_1218.txt(30,666만원·6,173만원) · v1은 sn1sclip_v1.py
# sn1s_half c1clip (PD 2026-12-18 10시) — md1s_count/md1sclip.py 틀 · 12/21 19:20 쇼츠(지수 축, 12/18~20 부동산 셋 뒤) · SN-1 클립 #4
#   py -3.12 work/research/cardshorts/sn1s_half/sn1sclip.py   → work/video/sn1s_half.json
# 재료: SN-1 롱폼(D28H1ooOl6w) 6장 6:3~6:10·6:13 + 새 첫 줄 — 롱폼 녹음은 vidclean으로 지워져 같은 줄을 같은 tts.json(Chirp 3 HD Charon 1.1)으로 다시 받음(rec.py → lines.json)
# 숫자: SN-1 research.md 대조 80·90행(3.78·2.40·반반 3.07·28번), 질문 Q3(2000-02 0.43·0.81) · calc_out_1203.txt [10년]·[10년 반반 그대로]
import os, re, json, sys, subprocess, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
VID = os.path.join(WORK, 'video')
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'SN-1')
LN = json.load(open(os.path.join(HERE, 'lines.json'), encoding='utf-8'))
SRC = ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in ('research.md', 'script.md', 'calc_out_1203.txt')) + open(os.path.join(HERE, 'calc_half_1218.txt'), encoding='utf-8').read()   # calc_half: 2000-02 반반 x0.617·손해 7.5%
TAIL = 36
n = 0


def L(key):
    global n
    n += 1
    l = LN[key]
    assert os.path.exists(os.path.join(VID, 'public', l['audio'])), key
    return {'n': n, 'text': l['text'], 'audio': l['audio'], 'frames': l['frames']}


def sc(kind, label, lines, data):
    ls = [L(t) for t in lines]
    spoken = ' '.join(l['text'] for l in ls)
    strs = []
    walk = lambda x: [walk(y) for y in x] if isinstance(x, list) else ([walk(y) for y in x.values()] if isinstance(x, dict) else (strs.append(x) if isinstance(x, str) else None))
    walk(data)
    for d in re.findall(r'\d[\d,.]*', ' '.join(strs)):
        d = d.rstrip('.,')
        assert d in spoken or d in SRC, f'숫자 {d} — 말 줄·SN-1 원문에 없음'
    return {'kind': kind, 'label': label, 'source': None, 'data': data, 'lines': ls, 'frames': sum(l['frames'] for l in ls)}


scenes = [   # v2 12/18 이해 1차(43·52·63): 371번 뜻 2/3 · 28번이 몇 번 중인지 3/3 · 2000-02 반반 값 없음 3/3 · 3.07배를 돈으로 2/3 · '깊이' 2/3 · 지수 뜻 2/3 → 칸만 고침(말은 녹음 그대로)
    sc('vs', '질문', ['NEW', '6:3'],
       {'tiles': [['미국 대표 지수 둘', 'S&P500 · 나스닥100', '', 0, 'ink'], ['아니면', '반씩 나눠서', '', 0, 'accent'], ['371번 =', '1986~2016 매달 시작', '', 0, 'ink']]}),
    sc('vs', '반반', ['N4', 'N5', '6:6'],
       {'tiles': [['처음 1억을', '반씩 넣고 그대로 10년', '', 0, 'ink'], ['371번 가운데', '반반 3.07배 · 1억이 3억 666만원', '', 0, 'accent'], ['하나만 들면', '나스닥100 3.78배 · S&P500 2.40배', '', 0, 'ink']], 'nohot': True}),
    sc('vs', '원금 아래', ['6:7', '6:8'],
       {'tiles': [['원금보다 줄어든 때', '반반 28번 · 371번 중 7.5%', '', 0, 'accent'], ['하나만 들어도', '나스닥100 28번 · S&P500 28번', '', 0, 'ink']]}),
    sc('vs', '깊이', ['6:9', '6:10'],
       {'tiles': [['얼마나 줄었나', '셋이 달랐음', '', 0, 'ink'], ['2000년 2월 시작', '나스닥100 0.43배 · S&P500 0.81배', '', 0, 'ink'], ['반반은', '0.62배 · 1억이 6,173만원', '', 0, 'accent']]}),
    sc('vs', '정리', ['6:13'],
       {'tiles': [['반반은', '가장 나쁜 끝도 · 가장 좋은 끝도 아님', '', 0, 'accent'], ['지난 371번 값', '앞으로 같다는 뜻 아님', '', 0, 'ink']]}),
]
AT = {0: [(0, 0.3), (0, 0.65), (1, 0.3)], 1: [(0, 0.4), (1, 0.6), (2, 0.3)], 2: [(0, 0.5), (1, 0.5)], 3: [(0, 0.3), (1, 0.4), (1, 0.75)], 4: [(0, 0.3), (0, 0.8)]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    for t, (li, f) in zip(tiles, at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles)
    assert all(len(t[0]) <= 12 for t in tiles), [t[0] for t in tiles]
for x in ('x3.07', '손해 28번', '반반 x0.617', '(2000, 2) x0.43 (그때 S&P500 x0.81)', '나스닥100 3.78 · S&P500 2.40'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
BG = [('8431825', 0), ('6326847', 4),                  # 질문: 저울 위 체스(둘 사이 고르기)·적는 손
      ('34263260', 0), ('8431825', 3), ('6975456', 5),  # 반반 1억·가운데 값·사이
      ('5197762', 0), ('6326847', 8),                   # 원금 아래(비 오는 창)·셈
      ('36657225', 0), ('36657225', 4),                 # 깊이(겨울 숲길)
      ('15671645', 12)]                                 # 정리(커튼 여는 창)
CR = {str(c['id']): c for c in json.load(open(os.path.join(VID, 'public', 'bg', 'sn1', 'stock', 'credits.json'), encoding='utf-8'))}
allines = [l for s in scenes for l in s['lines']]
assert len(allines) == len(BG), (len(allines), len(BG))
bg = []; at = 0
for k, ((cid, st), l) in enumerate(zip(BG, allines), 1):
    fr = l['frames'] + (TAIL if k == len(BG) else 0)
    src = os.path.join(VID, 'public', 'bg', 'sn1', 'stock', cid + '.mp4'); assert os.path.exists(src), cid
    assert CR[cid].get('used'), cid
    assert CR[cid]['sec'] - st >= fr / 30 + 0.3, (cid, CR[cid]['sec'], fr / 30)
    cut = f'bg/sn1/cut/half_{cid}_{st}_r{fr}.mp4'; cp = os.path.join(VID, 'public', cut)
    if not os.path.exists(cp):
        os.makedirs(os.path.dirname(cp), exist_ok=True)
        subprocess.run([FF, '-y', '-v', 'error', '-ss', str(st), '-i', src, '-t', f'{fr / 30 + 0.5:.2f}', '-an', '-r', '30', '-c:v', 'libx264', '-g', '10', '-bf', '0', '-crf', '18', '-pix_fmt', 'yuv420p', cp], check=True)
    bg.append({'src': cut, 'from': at, 'frames': fr, 'start': 0}); at += fr
credits = ' · '.join(sorted({CR[c]['author'] for c, _ in BG})) + ' (Pexels License)'
p = {'fps': 30, 'name': 'sn1s_half', 'v': 2, 'look': 'live', 'question': ['반씩 나누면 10년 뒤?', '가운데 3.07배 · 원금 아래 28번'], 'hot': '28번',
     'answer': {'label': 'S&P500·나스닥100 반반 · 10년 들고 있던 시작 달 371번(1986-01~2016-11)', 'items': ['반반 가운데 3.07배 — 나스닥100 3.78배 · S&P500 2.40배 사이', '원금보다 줄어든 때(371번 중): 반반 · 나스닥100 · S&P500 모두 28번'], 'arrow': False},
     'base': 'FRED NASDAQ100(1986-01~) · Yahoo ^GSPC · 월말 값, 배당 뺀 가격지수 · 처음에 반씩 넣고 그대로 · 파이어맵 계산', 'long': 'D28H1ooOl6w',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'sn1s_half.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'sn1s_half: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷')
print('credits:', credits)
