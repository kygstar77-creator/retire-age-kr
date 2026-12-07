# md1s_halfprice c1clip (PD 2026-12-07 16시) — ndx1s_dca/ndx1sclip.py 사본, 줄·장면·배경만 바꿈 (12/8 19:20 쇼츠, 부동산 축)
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
    if key == 'NEW':
        return {'n': n, 'text': NEW['text'], 'audio': NEW['audio'], 'frames': NEW['frames']}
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
    sc('bars', '1년 거래 건수', ['NEW', '2:1', '2:2', '2:3'],
       {'head': '목동 14개 단지 거래 · 2024-12 ~ 2026-11', 'bars': [['~25년 11월', 805, '805건', 0, 'ink'], ['~26년 11월', 415, '415건', 0, 'accent']]}),
    sc('vs', '맞춰 본 값', ['3:1', '3:2'],
       {'tiles': [['비교한 값', '㎡당 가운데 값', '', 0, 'ink']]}),
    sc('vs', '결과', ['3:3', '3:4'],
       {'tiles': [['값이 오른 단지', '14곳 중 14곳', '', 0, 'accent']]}),
    sc('vs', '오른 폭', ['3:5'],
       {'tiles': [['14곳 중 가운데 단지', '+17.8%', '', 0, 'accent']]}),
    sc('vs', '정리', ['3:15'],
       {'tiles': [['1년 거래', '805 → 415건', '', 0, 'ink'], ['㎡당 값', '14곳 모두 올랐다', '', 0, 'accent']]}),
]
AT = {1: [(0, 0.1)], 2: [(0, 0.3)], 3: [(0, 0.3)], 4: [(0, 0.1), (0, 0.5)]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    for t, (li, f) in zip(tiles, at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles)
    assert all(len(t[0]) <= 12 for t in tiles), [t[0] for t in tiles]
for x in ('805건', '415건', '17.8%', '14/14'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
# 배경: MD-1 롱폼에서 쓴(used) Pexels 실사 — 롱폼 눈 검사 통과분, 사람 얼굴 없는 컷
BG = [('38259259', 0),                       # 새 첫 줄
      ('37873585', 0), ('37873585', 5), ('38259259', 10),   # 거래 건수
      ('39969575', 0), ('7710596', 0),       # ㎡당 가운데 값 (v3: 계산기 상표 글자 CITIZEN·안전 영역 걸림 → 빈 의자)
      ('38259259', 16), ('38259259', 20),    # 모두 올랐다
      ('34465237', 0),                       # 한가운데 18%
      ('37873585', 12)]                      # 정리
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
p = {'fps': 30, 'name': 'md1s_halfprice', 'v': 4, 'look': 'live', 'question': ['목동 재건축, 거래 반으로', '값은 14곳 모두 올랐다'], 'hot': '14곳 모두 올랐다',
     'answer': {'label': '목동 14개 단지 · ㎡당 가운데 값 · 최근 1년 vs 그 전 1년', 'items': ['14곳 모두 올랐다 · 가운데 단지 +17.8%'], 'arrow': False},
     'base': '이유는 자료에 없음 · 국토교통부 실거래가(2024-12~2026-11, 12/1 신고분) · 파이어맵 계산', 'long': '0cvGtrfgQbw',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'md1s_halfprice.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'md1s_halfprice: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷')
print('credits:', credits)
