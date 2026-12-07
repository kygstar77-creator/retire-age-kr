# md1s_34py c1clip (PD 2026-12-08 01시) — md1s_member/md1sclip.py 사본 · 12/11 19:20 쇼츠 · 숫자 MD-1 research.md 대조 66·74·84·90행, 54행(1~3건)
# (옛 머리) — md1s_halfprice/md1sclip.py 사본 · 12/9 19:20 쇼츠 · 숫자 MD-1 research.md 대조 65·67·82·85·89·91·92행 — ndx1s_dca/ndx1sclip.py 사본, 줄·장면·배경만 바꿈 (12/8 19:20 쇼츠, 부동산 축)
#   py -3.12 work/research/cardshorts/md1s_halfprice/md1sclip.py   → work/video/md1s_halfprice.json
# 재료: MD-1 롱폼(0cvGtrfgQbw) voice.json 2:1~2:3·3:1~3:5·3:15 그대로 + 새 첫 줄(newline.json, 같은 tts.json) — spec md1s_specs.md #1
# 숫자: MD-1 research.md '# 대조' 60~63행(805·415·14/14·+17.8%)
import os, re, json, sys, subprocess, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
VID = os.path.join(WORK, 'video')
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'MD-1')
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
SRC = ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in ('research.md', 'script.md'))
NEW = json.load(open(os.path.join(HERE, 'newline.json'), encoding='utf-8'))
TAIL = 36
n = 0


def L(key):
    global n
    n += 1
    if key.startswith('NEW'):
        X = NEW if key == 'NEW' else json.load(open(os.path.join(HERE, 'newline_' + key[3:] + '.json'), encoding='utf-8'))   # 12/8 이해 시험: '올해·그 전 해' → '최근 1년·그 전 1년' 새로 받은 줄
        return {'n': n, 'text': X['text'], 'audio': X['audio'], 'frames': X['frames']}
    si, li = map(int, key.split(':'))
    l = V['sections'][si]['lines'][li]
    assert l.get('audio') and os.path.exists(os.path.join(VID, 'public', l['audio'])), key
    return {'n': n, 'text': l['text'], 'audio': l['audio'], 'frames': l['frames']}


def sc(kind, label, lines, data):
    ls = [L(t) for t in lines]
    spoken = ' '.join(l['text'] for l in ls)
    strs = []
    walk = lambda x: [walk(y) for y in x] if isinstance(x, list) else ([walk(y) for y in x.values()] if isinstance(x, dict) else (strs.append(x) if isinstance(x, str) else None))
    walk(data)
    for d in re.findall(r'\d[\d,.]*', ' '.join(strs)):
        d = d.rstrip('.,')
        assert d in spoken or d in SRC, f'숫자 {d} — 말 줄·MD-1 원문에 없음'
    return {'kind': kind, 'label': label, 'source': None, 'data': data, 'lines': ls, 'frames': sum(l['frames'] for l in ls)}


scenes = [
    sc('vs', '34평', ['NEW', '5:1'],
       {'tiles': [['흔히 34평', '84㎡대 거래만', '', 0, 'ink']]}),
    sc('vs', '네 곳', ['NEWa', '5:3'],
       {'tiles': [['최근 1년 · 이 크기', '4개 단지뿐', '', 0, 'accent'], ['어디', '1·2·7·14단지', '', 0, 'ink']]}),
    sc('bars', '단지별', ['5:4', '5:5'],
       {'head': '84㎡대 · 최근 1년 · 값 순서로 세운 한가운데', 'bars': [['1단지', 26.10, '26.10억', 0, 'ink'], ['2단지', 25.50, '25.50억', 0, 'ink'], ['7단지', 29.00, '29.00억', 0, 'accent'], ['14단지', 24.80, '24.80억', 0, 'ink']]}),
    sc('vs', '비교', ['NEWb'],
       {'tiles': [['그 전 1년과 비교', '14단지 하나뿐', '', 0, 'accent']]}),
    sc('bars', '14단지', ['NEWc', '5:8', 'NEWd', '5:10'],
       {'head': '14단지 84㎡대 · 값 순서로 세운 한가운데', 'bars': [['그 전 1년 · 11건', 20.45, '20.45억', 0, 'ink'], ['최근 1년 · 3건', 24.80, '24.80억', 0, 'accent']]}),
    sc('vs', '4억', ['5:11', '5:12'],
       {'tiles': [['팔린 값', '4억 원 넘게 높음', '', 0, 'accent'], ['다만 거래는', '단지마다 1~3건', '', 0, 'ink']]}),
]
AT = {0: [(1, 0.2)], 1: [(0, 0.3), (1, 0.1)], 3: [(0, 0.3)], 5: [(0, 0.2), (1, 0.2)]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    for t, (li, f) in zip(tiles, at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles)
    assert all(len(t[0]) <= 12 for t in tiles), [t[0] for t in tiles]
for x in ('26.10억', '25.50억', '29.00억', '24.80억', '20.45억', '11건', '3건', '1~3건', '1·2·7·14단지'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
BG = [('38259259', 0), ('37873585', 0),      # 첫 줄·34평
      ('34465237', 0), ('38259259', 8),      # 네 곳·1·2·7·14
      ('37873585', 5), ('38259259', 16),     # 29억·25억 안팎
      ('34836711', 0),                       # 14단지 하나
      ('39969575', 0), ('7710596', 0), ('34465237', 8), ('37873585', 12),   # 11건·20억·3건·25억
      ('38259259', 22), ('37873585', 20)]    # 4억·1~3건
CR = {str(c['id']): c for c in json.load(open(os.path.join(VID, 'public', 'bg', 'md1', 'stock', 'credits.json'), encoding='utf-8'))}
allines = [l for s in scenes for l in s['lines']]
assert len(allines) == len(BG), (len(allines), len(BG))
bg = []; at = 0
for k, ((cid, st), l) in enumerate(zip(BG, allines), 1):
    fr = l['frames'] + (TAIL if k == len(BG) else 0)
    src = os.path.join(VID, 'public', 'bg', 'md1', 'stock', cid + '.mp4'); assert os.path.exists(src), cid
    assert CR[cid].get('used'), cid
    assert CR[cid]['sec'] - st >= fr / 30 + 0.3, (cid, CR[cid]['sec'], fr / 30)
    cut = f'bg/md1/cut/{cid}_{st}_r{fr}.mp4'; cp = os.path.join(VID, 'public', cut)
    if not os.path.exists(cp):
        os.makedirs(os.path.dirname(cp), exist_ok=True)
        subprocess.run([FF, '-y', '-v', 'error', '-ss', str(st), '-i', src, '-t', f'{fr / 30 + 0.5:.2f}', '-an', '-r', '30', '-c:v', 'libx264', '-g', '10', '-bf', '0', '-crf', '18', '-pix_fmt', 'yuv420p', cp], check=True)
    bg.append({'src': cut, 'from': at, 'frames': fr, 'start': 0}); at += fr
credits = ' · '.join(sorted({CR[c]['author'] for c, _ in BG})) + ' (Pexels License)'
p = {'fps': 30, 'name': 'md1s_34py', 'v': 1, 'look': 'live', 'question': ['목동 34평, 1년 사이 얼마 더?', '14단지 4억 넘게 높게 팔림'], 'hot': '4억 넘게',
     'answer': {'label': '목동 14단지 84㎡대 · 값 순서 한가운데 · 그 전 1년 11건 vs 최근 1년 3건', 'items': ['20.45억 → 24.80억 · 거래는 3건뿐'], 'arrow': False},
     'base': '국토교통부 실거래가(84㎡대, 2024-12~2026-11 계약, 12/1 신고분) · 파이어맵 계산', 'long': '0cvGtrfgQbw',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'md1s_34py.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'md1s_34py: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷')
print('credits:', credits)
