# md1s_member c1clip (PD 2026-12-07 19시) — md1s_halfprice/md1sclip.py 사본 · 12/9 19:20 쇼츠 · 숫자 MD-1 research.md 대조 65·67·82·85·89·91·92행 — ndx1s_dca/ndx1sclip.py 사본, 줄·장면·배경만 바꿈 (12/8 19:20 쇼츠, 부동산 축)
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
NEW2 = json.load(open(os.path.join(HERE, 'newline2.json'), encoding='utf-8'))
TAIL = 36
n = 0


def L(key):
    global n
    n += 1
    if key in ('NEW', 'NEW2'):
        X = NEW if key == 'NEW' else NEW2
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
    sc('vs', '조합원 될까', ['NEW', '4:8', '4:9'],
       {'tiles': [['인가 뒤 산 사람은', '원칙적으로 못 됨', '', 0, 'accent'], ['조합원 못 되면', '돈으로 보상', '', 0, 'ink']]}),
    sc('vs', '어디서 걸리나', ['4:12'],
       {'tiles': [['이 조항이 걸리는 곳', '투기과열지구', '', 0, 'ink'], ['지금 서울은', '25개 구 전부', '', 0, 'accent']]}),
    sc('vs', '목동 14곳', ['4:13', '4:14', 'NEW2'],
       {'tiles': [['조합설립인가 뒤', '14곳 중 13곳', '', 0, 'accent'], ['아직 그 전', '3단지 한 곳', '', 0, 'ink'], ['3단지도 인가 나면', '같은 조항', '', 0, 'ink']]}),
    sc('bars', '3단지 거래', ['4:15'],
       {'head': '목동 3단지 1년 거래 · 2024-12 ~ 2026-11', 'bars': [['~25년 11월', 23, '23건', 0, 'ink'], ['~26년 11월', 57, '57건', 0, 'accent']]}),
    sc('vs', '이유는', ['4:16', '4:17', '4:18'],
       {'tiles': [['거래 늘어난 이유', '적힌 자료 없음', '', 0, 'accent'], ['7단지 · 같은 두 해', '75 → 78건', '', 0, 'ink']]}),
    sc('vs', '예외', ['6:9', '6:10'],
       {'tiles': [['파는 쪽 예외', '법에 7가지', '', 0, 'accent'], ['예를 들면', '1주택 오래 산 집 · 상속', '', 0, 'ink']]}),
]
AT = {0: [(1, 0.3), (2, 0.2)], 1: [(0, 0.05), (0, 0.5)], 2: [(0, 0.3), (1, 0.2), (2, 0.3)], 4: [(0, 0.3), (1, 0.3)], 5: [(0, 0.3), (1, 0.3)]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    for t, (li, f) in zip(tiles, at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles)
    assert all(len(t[0]) <= 12 for t in tiles), [t[0] for t in tiles]
for x in ('23 → 57건', '13/14', '25개 구', '75 → 78건', '39조', '손실보상', '7', '상속'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
# 배경: MD-1 롱폼에서 쓴(used) Pexels 실사 — 롱폼 눈 검사 통과분, 사람 얼굴 없는 컷
BG = [('38259259', 0),                       # 새 첫 줄
      ('7710596', 0), ('39969575', 0),      # 조항·보상
      ('38259259', 8),                       # 투기과열지구·25개 구 (v3: 4:10 뺌)
      ('37873585', 5), ('34836711', 0), ('34465237', 5),   # 13곳·3단지·3단지도 인가 나면
      ('38259259', 16),                      # 3단지 거래 두 배
      ('39969575', 4), ('37873585', 12), ('34465237', 12),  # 이유 없음·7단지·원인 결과 (v2: 서류 7초 컷 표 글자 → 의자)
      ('37873585', 0), ('38259259', 22)]     # 예외 7가지 (v3: 6:9 머리 줄 더함)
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
p = {'fps': 30, 'name': 'md1s_member', 'v': 3, 'look': 'live', 'question': ['목동 재건축, 지금 사면 조합원?', '13개 단지는 원칙상 못 됨'], 'hot': '원칙적으로 못 됨',
     'answer': {'label': '투기과열지구 재건축 · 조합설립인가 뒤 산 집', 'items': ['원칙적으로 조합원 못 됨 · 목동 13곳이 인가 뒤'], 'arrow': False},
     'base': '예외 7가지는 도시정비법 39조 · 서울시 정비몽땅(12/1) · 국토교통부 실거래가(12/1 신고분)', 'long': '0cvGtrfgQbw',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'md1s_member.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'md1s_member: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷')
print('credits:', credits)
