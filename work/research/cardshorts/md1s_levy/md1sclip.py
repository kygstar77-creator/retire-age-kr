# md1s_levy c1clip (PD 2026-12-17 22시) — md1s_34py/md1sclip.py 사본 · 12/19 19:20 쇼츠 · 숫자 MD-1 research.md S11(72조 90일)·대조 68·69·98행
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


scenes = [   # v2 12/17: 이해 시험 1차 — 정해짐/통지 헷갈림 2/3·31.6초 전망처럼 2/3·남은 1곳 3/3·'계단'·'연장' 칸 낯섦 → 칸 고침, 1:14 뺌
    sc('vs', '분담금', ['NEW', '6:2'],
       {'tiles': [['처음 알리는 숫자', '추산액 · 확정은 더 뒤', '', 0, 'accent'], ['목동 14곳', '모두 아직 그 전', '', 0, 'ink']]}),
    sc('vs', '90일', ['6:3', '6:4'],
       {'tiles': [['사업시행인가 고시 뒤', '90일 안에 통지', '', 0, 'accent'], ['근거', '도시정비법 72조', '', 0, 'ink']]}),
    sc('vs', '목동 단계', ['1:11', '1:12'],
       {'tiles': [['지금 단계', '조합설립인가 13곳', '', 0, 'ink'], ['남은 1곳 3단지', '추진위원회 단계', '', 0, 'ink'], ['사업시행인가', '아직 0곳', '', 0, 'accent']]}),
    sc('vs', '6단지', ['1:13'],
       {'tiles': [['가장 앞선 곳', '6단지', '', 0, 'accent'], ['신청·공람까지', '인가는 아직', '', 0, 'ink']]}),
    sc('vs', '이주', ['6:12', '6:13', '6:14'],
       {'tiles': [['이주 날짜', '관리처분인가 뒤', '', 0, 'accent'], ['이주까지 남은 단계', '사업시행 → 관리처분', '', 0, 'ink']]}),
]
AT = {0: [(1, 0.25), (1, 0.75)], 1: [(0, 0.35), (1, 0.3)], 2: [(0, 0.3), (0, 0.75), (1, 0.3)], 3: [(0, 0.15), (0, 0.6)], 4: [(1, 0.3), (2, 0.4)]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    for t, (li, f) in zip(tiles, at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles)
    assert all(len(t[0]) <= 12 for t in tiles), [t[0] for t in tiles]
for x in ('90일', '1회 30일 연장', '제72조', '사업시행인가 이상 | 0곳', '6단지 인가 신청·공람', '13곳'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
BG = [('38259259', 30),                       # 새 첫 줄
      ('7710596', 0),                        # 분담금 = 서류 넘기는 손 (계산기 6185254는 CITIZEN 상표가 안전 영역 관문에 걸려 12/17 교체)
      ('6787193', 0), ('6787193', 7),       # 90일 통지 = 봉투 여는 손
      ('37873585', 24), ('38259259', 2),    # 조합설립인가 계단·0곳
      ('34836711', 1),                       # 6단지 신청·공람 (v2: 1:14 뺌)
      ('34465237', 0), ('39969575', 0), ('38259259', 10)]   # 전세·이주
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
p = {'fps': 30, 'name': 'md1s_levy', 'v': 2, 'look': 'live', 'question': ['목동 재건축 분담금, 언제 알까?', '사업시행인가 고시 뒤 90일 안'], 'hot': '90일 안',
     'answer': {'label': '도시정비법 72조 · 분담금 추산액 통지 · 1회 30일 연장 가능', 'items': ['목동 14곳 모두 사업시행인가 전 · 6단지 신청·공람'], 'arrow': False},
     'base': '도시정비법 72조(시행 2026-07-01) · 서울시 정비몽땅(12/2 확인) · 양천구 공고 2026-11-19(보도) · 파이어맵 정리', 'long': '0cvGtrfgQbw',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'md1s_levy.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'md1s_levy: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷')
print('credits:', credits)
