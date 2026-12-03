# ndx1s_dca c1clip (firemap-video-producer 2026-12-04 01시) — ndx1s_3times/ndx1sclip.py 사본, 줄·장면·배경만 바꿈 (쇼츠 비축, 지수 축)
#   py -3.12 work/research/cardshorts/ndx1s_dca/ndx1sclip.py   → work/video/ndx1s_dca.json
# 재료: NDX-1 롱폼(7jpGepPUpEU) voice.json 5:2·5:4~5:7·5:14·5:8·5:9 그대로(새 녹음 0) — spec ndx1s_specs.md #3 (5:0·5:1·5:3은 롱폼 앞 말에 기대는 줄이라 뺌, 5:14 조건 줄 넣음)
# 숫자: research.md 대조 '2021-11 고점 한 번에 vs 매달'(756 vs 490일 · −35.6% vs −22.6%) · calc2_out_1127 30·32행
import os, re, json, sys, subprocess, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
VID = os.path.join(WORK, 'video')
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'NDX-1')
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
SRC = ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in ('research.md', 'script.md', 'calc2_out_1127.txt'))
TAIL = 36
n = 0


NEW = json.load(open(os.path.join(HERE, 'newline.json'), encoding='utf-8'))   # v4 12/4: 5:4(44자)가 꼴 관문 첫 줄 35자에 걸려 새로 받음(같은 tts.json, f0 129 — 5:4~5:9 97~147 안, 받아쓰기 3.5-flash-lite 맞음)


def L(key):
    global n
    if key == 'NEW':
        n += 1; return {'n': n, 'text': NEW['text'], 'audio': NEW['audio'], 'frames': NEW['frames']}
    si, li = map(int, key.split(':'))
    l = V['sections'][si]['lines'][li]
    assert l.get('audio') and os.path.exists(os.path.join(VID, 'public', l['audio'])), key
    n += 1
    return {'n': n, 'text': l['text'], 'audio': l['audio'], 'frames': l['frames']}


def sc(kind, label, lines, data):
    ls = [L(t) for t in lines]
    spoken = ' '.join(l['text'] for l in ls)
    strs = []
    walk = lambda x: [walk(y) for y in x] if isinstance(x, list) else ([walk(y) for y in x.values()] if isinstance(x, dict) else (strs.append(x) if isinstance(x, str) else None))
    walk(data)
    for d in re.findall(r'\d[\d,.]*', ' '.join(strs)):
        d = d.rstrip('.,')
        assert d in spoken or d in SRC, f'숫자 {d} — 말 줄·NDX-1 원문에 없음'
    return {'kind': kind, 'label': label, 'source': None, 'data': data, 'lines': ls, 'frames': sum(l['frames'] for l in ls)}


scenes = [   # v4 12/4: 첫 줄 5:4 → NEW(33자, 같은 뜻) · v3 12/4: 2차(47·57·65세) 뜻 3/3 · '넣은 돈 대비' 낯섦 3/3 → '가장 깊을 때'(말과 같은 말) · 권유로 기움 3/3(단서가 설명란에만) → 끝 출처 줄 앞에 '2021년 하락 한 번의 기록' · v2 12/4: 이해 1차(44·53세) 2/2 — 첫 줄 5:2 '누가 물었나' 모름 → 5:4로 열기 · 0초 490만 떠 비교 모름 → 756→490 두 박자 · 5:14 '첫 돈이 크면' 가장 헷갈림 2/2 → 뺌(조건은 설명란) · 제목 '며칠 차이'인데 266일 안 보임 → 5:7 칸 · 손실 기준 모름 → '넣은 돈 대비'
    sc('vs', '2021년 11월 고점부터', ['NEW'],
       {'tiles': [['한꺼번에 넣으면 본전', '756일', '', 0, 'ink'], ['매달 넣으면 본전', '490일', '', 0, 'accent']]}),
    sc('bars', '본전까지 며칠', ['5:5', '5:6'],
       {'head': '2021년 11월 고점부터 본전까지', 'bars': [['한꺼번에', 756, '756일', 0, 'ink'], ['매달 같은 돈', 490, '490일', 0, 'accent']]}),
    sc('vs', '먼저 온 날', ['5:7'],
       {'tiles': [['매달 쪽이 먼저', '266일', '', 0, 'accent']]}),
    sc('vs', '가장 깊이 빠졌을 때', ['5:8', '5:9'],
       {'tiles': [['가장 깊을 때 한꺼번에', '−35.6%', '', 0, 'ink'], ['매달 넣은 쪽', '−22.6%', '', 0, 'accent']]}),
]
AT = {0: [(0, 0.04), (0, 0.45)], 2: [(0, 0.1)], 3: [(0, 0.2), (0, 0.8)]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    for t, (li, f) in zip(tiles, at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles)
    assert all(len(t[0]) <= 12 for t in tiles), [t[0] for t in tiles]
for x in ('756일', '490일', '35.6%', '22.6%', '2021-11', '266일'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
# 배경: NDX-1 롱폼 Pexels 실사(credits.json eye 칸) — ndx1s_3times v8에서 안전 영역·디자인·눈 검사 통과한 구간만(글자·얼굴 없는 컷)
BG = [('6326847', 0),                        # 2021년 11월 고점 한꺼번에
      ('36657225', 0), ('13292544', 12),     # 본전까지 며칠
      ('34282980', 0),                       # 266일
      ('36657225', 5), ('13292544', 30)]     # 가장 깊이·이유
DUR = {'13292544': 43.96, '15671645': 27.56, '34282980': 9.17, '36657225': 11.43, '6326847': 12.52, '6975456': 18.45, '8134590': 31.2, '9902439': 25.0}
CR = {str(c['id']): c for c in json.load(open(os.path.join(VID, 'public', 'bg', 'ndx1', 'stock', 'credits.json'), encoding='utf-8'))}
allines = [l for s in scenes for l in s['lines']]
assert len(allines) == len(BG), (len(allines), len(BG))
bg = []; at = 0
for k, ((cid, st), l) in enumerate(zip(BG, allines), 1):
    fr = l['frames'] + (TAIL if k == len(BG) else 0)
    src = os.path.join(VID, 'public', 'bg', 'ndx1', 'stock', cid + '.mp4'); assert os.path.exists(src), cid
    assert 'eye' in CR[cid], cid
    assert DUR[cid] - st >= fr / 30 + 0.3, (cid, DUR[cid], fr / 30)
    cut = f'bg/ndx1/cut/{cid}_{st}_r{fr}.mp4'; cp = os.path.join(VID, 'public', cut)   # B프레임 없이 -g 10, 세로 1080×1920 채우기는 BgSeg가 함
    if not os.path.exists(cp):
        os.makedirs(os.path.dirname(cp), exist_ok=True)
        subprocess.run([FF, '-y', '-v', 'error', '-ss', str(st), '-i', src, '-t', f'{fr / 30 + 0.5:.2f}', '-an', '-r', '30', '-c:v', 'libx264', '-g', '10', '-bf', '0', '-crf', '18', '-pix_fmt', 'yuv420p', cp], check=True)
    bg.append({'src': cut, 'from': at, 'frames': fr, 'start': 0}); at += fr
credits = ' · '.join(sorted({CR[c]['author'] for c, _ in BG})) + ' (Pexels License)'
p = {'fps': 30, 'name': 'ndx1s_dca', 'v': 3, 'look': 'live', 'question': ['나스닥100 고점부터 매달', '넣었다면, 본전은?'], 'hot': '본전',
     'answer': {'label': '나스닥100 2021-11-19 고점부터 · 매달 19일 같은 돈', 'items': ['매달 넣으면 본전 490일 (한꺼번에 756일)'], 'arrow': False},
     'base': '2021년 하락 한 번의 기록(늘 그렇다는 뜻 아님) · FRED 나스닥100 종가 · 달러 기준 · 파이어맵 계산', 'long': '7jpGepPUpEU',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'ndx1s_dca.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'ndx1s_dca: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷(최장 {max(b["frames"] for b in bg) / 30:.1f}초)')
print('credits:', credits)
