# bd1s_flip c1clip (PD 2026-12-18 01시) — md1s_levy/md1sclip.py 사본 · 12/20 19:20 쇼츠 · 숫자 BD-1 research.md '# 대조' S6(97·98행)·146곳
#   py -3.12 work/research/cardshorts/bd1s_flip/bd1sclip.py → work/video/bd1s_flip.json
# 재료: BD-1 롱폼(umqAgDs7dFQ, 12/20 11:30 공개) voice.json 2:10·2:0~2:2·2:10·3:1~3:9·3:19·3:20 + 새 첫 줄(newline.json, 같은 tts.json)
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


scenes = [   # v2.1 12/18: 2차 '14곳 빼고' 헷갈림 2/2 → '아직 선도지구 아님'(14곳은 설명란) · v2 12/18: 이해 시험 1차 — 선도지구 뜻 없음 3/3 → 2:0~2:2 넣음 · '석 달 선' 그래프 없음 3/3·2026 전망처럼 1/3 → 3:10·3:11 뺌 · 기간·146≠12+120 헷갈림 → 칸에 기간·14곳 · 칸이 말보다 늦음 → 앞당김
    sc('vs', '선도지구', ['NEW', '2:0', '2:1', '2:2', '2:10'],
       {'tiles': [['선도지구', '재건축 먼저 할 구역', '', 0, 'ink'], ['먼저 뽑힌 12곳', '2024년 11월 발표', '', 0, 'accent'], ['안 뽑힌 120곳', '아직 선도지구 아님', '', 0, 'ink']]}),
    sc('vs', '발표 전 해', ['3:1', '3:2', '3:3'],
       {'tiles': [['발표 전 해', '먼저 뽑힌 9.6%', '', 0, 'ink'], ['24년 11월까지 1년', '안 뽑힌 5.9%', '', 0, 'ink']]}),
    sc('vs', '첫해', ['3:4', '3:5', '3:6', '3:7'],
       {'tiles': [['발표 뒤 첫해', '먼저 뽑힌 24.7%', '', 0, 'accent'], ['25년 11월까지 1년', '안 뽑힌 8.4%', '', 0, 'ink']]}),
    sc('vs', '그다음 해', ['3:8', '3:9'],
       {'tiles': [['그다음 해', '먼저 뽑힌 20.8%', '', 0, 'ink'], ['26년 11월까지 1년', '안 뽑힌 29.0%', '', 0, 'accent']]}),
    sc('vs', '근거', ['3:19', '3:20'],
       {'tiles': [['이건 기록', '발표 뒤 값의 움직임', '', 0, 'ink'], ['발표 때문?', '근거 없음', '', 0, 'accent']]}),
]
# v2.2 12/18 눈 검사: 둘째 칸 '?' 예고(24프레임 앞)가 '25% 정도'와 겹쳐 첫 숫자가 말보다 먼저 사라짐 → 둘째 칸을 '안 뽑힌' 말하는 0.7 지점으로
AT = {0: [(3, 0.1), (4, 0.15), (4, 0.55)], 1: [(1, 0.05), (1, 0.7)], 2: [(1, 0.05), (1, 0.7)], 3: [(1, 0.05), (1, 0.7)], 4: [(0, 0.3), (1, 0.3)]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    for t, (li, f) in zip(tiles, at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles)
    assert all(len(t[0]) <= 12 for t in tiles), [t[0] for t in tiles]
for x in ('+9.6% / +24.7% / +20.8%', '+5.9% / +8.4% / +29.0%', '146'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
BG = [('30975009', 0), ('30975009', 40), ('30975009', 50), ('38259256', 8), ('30975009', 6),   # 첫 줄·선도지구 뜻·12곳 = 한국 아파트 원경
      ('38259256', 0), ('38259256', 3), ('28587785', 0),   # 발표 전 해
      ('28587785', 4), ('30975009', 14), ('30975009', 22), ('30975009', 30),   # 첫해
      ('38259259', 0), ('38259259', 5),          # 그다음 해
      ('41093332', 0), ('38259259', 14)]         # 기록·근거 없음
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
p = {'fps': 30, 'name': 'bd1s_flip', 'v': 2, 'look': 'live', 'question': ['선도지구 뽑힌 단지, 더 올랐을까?', '첫해 24.7% 대 8.4% → 다음 해 뒤집힘'], 'hot': '뒤집힘',
     'answer': {'label': '분당 146곳 실거래 · 먼저 뽑힌 12곳 vs 안 뽑힌 120곳', 'items': ['그다음 해 20.8% 대 29.0%'], 'arrow': False},
     'base': '국토교통부 아파트 매매 실거래(2022-12~2026-11 계약, 2026-12-16 신고분) · 성남시 선도지구 발표 · 파이어맵 계산(BD-1)', 'long': 'umqAgDs7dFQ',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'bd1s_flip.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'bd1s_flip: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷')
print('credits:', credits)
