# bd1s_size c1clip (PD 2026-12-18 04시) — bd1s_flip/bd1sclip.py 사본 · 12/21 19:20 쇼츠 · 숫자 BD-1 research.md '# 대조' S6 면적대(106~108행)·가운데 44.6%·146곳
#   py -3.12 work/research/cardshorts/bd1s_size/bd1sclip.py → work/video/bd1s_size.json
# 재료: BD-1 롱폼(umqAgDs7dFQ, 12/20 11:30 공개) voice.json 1:0·1:2·6:0~6:8 + 새 첫 줄(newline.json, 같은 tts.json)
import os, re, json, sys, subprocess, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
VID = os.path.join(WORK, 'video')
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'BD-1')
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
        assert d in spoken or d in SRC, f'숫자 {d} — 말 줄·BD-1 원문에 없음'
    return {'kind': kind, 'label': label, 'source': None, 'data': data, 'lines': ls, 'frames': sum(l['frames'] for l in ls)}


scenes = [   # v2 12/18 04:4x 이해 시험 1차(40·53·62) — '첫 발표' 뜻 없음 3/3 → 1:0을 날짜·평당 새 줄(newline_period)로 · 45% 쓸모 3/3 → 1:2 뺌 · 중간 크기 없음 3/3 → 60~85㎡ 46.0% 칸(BD-1 판 size_a.png) · 96년 칸 늦음 → 줄 0에 · v2.1 2차(46·59) 뜻 2/2, '중간 46%' 칸 말 없이 0.3초 2/2 → 칸 뺌(설명란에) · 96년·33% 칸 앞당김
    sc('vs', '비교 기간', ['NEW', 'NEWperiod'],
       {'tiles': [['분당 146곳', '실거래 신고', '', 0, 'ink'], ['비교 기간', '24년 11월까지 1년 → 최근 1년', '', 0, 'ink']]}),
    sc('vs', '집 크기', ['6:0', '6:1', '6:2'],
       {'tiles': [['60㎡ 이하', '작은 집 60%', '', 0, 'accent'], ['85㎡ 넘음', '큰 집 30%', '', 0, 'ink']]}),
    sc('vs', '오래된 단지만', ['6:3', '6:4'],
       {'tiles': [['1996년 이전 단지만', '다시 보면?', '', 0, 'ink'], ['작은 집', '62%', '', 0, 'accent'], ['큰 집', '33%', '', 0, 'ink']]}),
    sc('vs', '한 단지 안', ['6:5', '6:6'],
       {'tiles': [['둘 다 있는 단지', '8곳', '', 0, 'ink'], ['작은 집이 더', '8곳 모두', '', 0, 'accent']]}),
    sc('vs', '비교할 때', ['6:7', '6:8'],
       {'tiles': [['왜 그런지', '자료에 없음', '', 0, 'ink'], ['내 집 비교는', '같은 크기끼리', '', 0, 'accent']]}),
]
AT = {0: [(0, 0.1), (1, 0.1)], 1: [(1, 0.1), (2, 0.1)], 2: [(0, 0.4), (1, 0.05), (1, 0.42)], 3: [(0, 0.3), (1, 0.15)], 4: [(0, 0.2), (1, 0.3)]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    for t, (li, f) in zip(tiles, at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles)
    assert all(len(t[0]) <= 12 for t in tiles), [t[0] for t in tiles]
for x in ('60~85㎡ 66칸 +46.0%', '+60.2% / +29.8%', '+62.0% / +33.5%', '8곳 · 작은 쪽 +68.5%', '146'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
BG = [('30975009', 58), ('30975009', 2),   # 첫 줄·기간 = 한국 아파트 원경
      ('38259256', 11), ('30975009', 10), ('38259259', 26),   # 집 크기
      ('30975009', 18), ('28587785', 0),                      # 1996 이전
      ('30975009', 26), ('38259259', 32),                     # 한 단지 안
      ('28587785', 7), ('30975009', 34)]                      # 이유 없음·같은 크기끼리
CR = {str(c['id']): c for c in json.load(open(os.path.join(VID, 'public', 'bg', 'bd1', 'stock', 'credits.json'), encoding='utf-8'))}
allines = [l for s in scenes for l in s['lines']]
assert len(allines) == len(BG), (len(allines), len(BG))
bg = []; at = 0
for k, ((cid, st), l) in enumerate(zip(BG, allines), 1):
    fr = l['frames'] + (TAIL if k == len(BG) else 0)
    src = os.path.join(VID, 'public', 'bg', 'bd1', 'stock', cid + '.mp4'); assert os.path.exists(src), cid
    assert CR[cid].get('used'), cid
    assert CR[cid]['sec'] - st >= fr / 30 + 0.3, (cid, CR[cid]['sec'], fr / 30)
    cut = f'bg/bd1/cut/{cid}_{st}_r{fr}.mp4'; cp = os.path.join(VID, 'public', cut)
    if not os.path.exists(cp):
        os.makedirs(os.path.dirname(cp), exist_ok=True)
        subprocess.run([FF, '-y', '-v', 'error', '-ss', str(st), '-i', src, '-t', f'{fr / 30 + 0.5:.2f}', '-an', '-r', '30', '-c:v', 'libx264', '-g', '10', '-bf', '0', '-crf', '18', '-pix_fmt', 'yuv420p', cp], check=True)
    bg.append({'src': cut, 'from': at, 'frames': fr, 'start': 0}); at += fr
credits = ' · '.join(sorted({CR[c]['author'] for c, _ in BG})) + ' (Pexels License)'
p = {'fps': 30, 'name': 'bd1s_size', 'v': 1, 'look': 'live', 'question': ['분당 작은 집 vs 큰 집, 더 오른 쪽은?', '60㎡ 이하 60% 대 85㎡ 넘음 30%'], 'hot': '60%',
     'answer': {'label': '분당 146곳 실거래 · 24년 11월까지 1년 → 최근 1년', 'items': ['1996년 이전 단지끼리도 62% 대 33%'], 'arrow': False},
     'base': '국토교통부 아파트 매매 실거래(2022-12~2026-11 계약, 2026-12-16 신고분) · 파이어맵 계산(BD-1)', 'long': 'umqAgDs7dFQ',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'bd1s_size.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'bd1s_size: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷')
print('credits:', credits)
