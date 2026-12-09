# ndg1s_peak90 c1clip (PD 2026-12-09 10시 · r2 11시: 이해 1차 — 제목 둘째 줄 '90%·넘은 85' 모순처럼 2/3, 나머지 304곳 3/3, 460 단위, 내 단지 어디서 2/3) — ndg1s_2022/ndg1sclip.py 사본, 줄·장면·배경만 바꿈 · 12/15 19:20 쇼츠(부동산 축, NDG-1 롱폼 CYkdTnSjvFA)
#   py -3.12 work/research/cardshorts/ndg1s_peak90/ndg1sclip.py   → work/video/ndg1s_peak90.json
# 재료: NDG-1 voice.json 3:2·3:4·3:6·3:7·3:13·3:14·3:15·3:22·3:23 그대로(3:0·3:1 '그럼 값은…'은 앞 맥락이 필요해 새 첫 줄이 대신) + 새 첫 줄(newline.json) — spec ndg1s_specs.md #3
# 숫자: NDG-1 calc_out_1201.txt ③ 78행(묶음 460·가운데 90.0%·넘은 85·80% 밑 71)
import os, re, json, sys, subprocess, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
VID = os.path.join(WORK, 'video')
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'NDG-1')
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
SRC = ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in ('research.md', 'script.md', 'calc_out_1201.txt', 'calc3_out_1201.txt'))
NEW = json.load(open(os.path.join(HERE, 'newline.json'), encoding='utf-8'))
NEW2 = NEW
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
        assert d in spoken or d in SRC or d.replace(',', '') in SRC, f'숫자 {d} — 말 줄·NDG-1 원문에 없음'
    return {'kind': kind, 'label': label, 'source': None, 'data': data, 'lines': ls, 'frames': sum(l['frames'] for l in ls)}


scenes = [
    sc('vs', '기준', ['NEW', '3:2', '3:4'],
       {'tiles': [['같은 단지·같은 면적', '한 묶음', '', 0, 'ink'], ['2021년 최고가 한 건', '꼭대기', '', 0, 'ink'], ['2026년 7~11월 거래', '가운데 값', '', 0, 'accent']]}),
    sc('vs', '90%', ['3:6', '3:7'],
       {'tiles': [['460묶음 가운데쯤', '꼭대기의 90%', '', 0, 'accent'], ['꼭대기에서', '열에 하나 내려옴', '', 0, 'ink']]}),
    sc('vs', '갈림', ['3:13', '3:14', '3:15'],
       {'tiles': [['꼭대기와 같거나 넘음', '85곳', '', 0, 'ink'], ['꼭대기의 80% 밑', '71곳', '', 0, 'accent'], ['나머지 묶음은', '80~100% 사이', '', 0, 'ink']]}),
    sc('vs', '끝', ['3:22', '3:23'],
       {'tiles': [['노도강 전체 한 숫자로는', '다 맞지 않음', '', 0, 'ink'], ['내 단지·내 면적으로', '국토부 실거래가 조회', '', 0, 'accent']]}),
]
AT = {0: [(1, 0.3), (2, 0.1), (2, 0.55)], 1: [(0, 0.5), (1, 0.2)], 2: [(1, 0.2), (2, 0.3), (2, 0.75)], 3: [(0, 0.3), (1, 0.3)]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    for t, (li, f) in zip(tiles, at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles)
    assert all(len(t[0]) <= 14 for t in tiles), [t[0] for t in tiles]
for x in ('묶음 460개 · 지금/2021최고 가운데 90.0% · 넘은 묶음 85개 · 80% 밑 71개', '2026-07~11 거래 3건 이상인 묶음'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
# 배경: ndg1s_2022 눈 검사 통과 컷만(NDG-1 shot_plan에서 뺀 35286690·14134326, 글자 든 35186773·28803181·40294066·31801685·17860854 제외)
OK = {'30975009', '38259256', '39618230', '5611884'}
BG = [('30975009', 0),                                     # 새 첫 줄 — bgocr_1209.txt: 안전 영역 밖 글자 상자 0인 초 위주(30975009 24초~·39618230 3초~·5611884 0~4초는 상자 2~6개라 안 씀)
      ('5611884', 5), ('38259256', 0),                     # 한 묶음 · 최고가 한 건 vs 가운데 값(38259256은 대부분 상자 1개 — ndg1s_2022 같은 자리 safezone 통과)
      ('30975009', 6), ('30975009', 16),                   # 90% · 열에 하나(2.5초) — r2: 39618230 0초는 safezone 19.0초 왼쪽 48px 상자(산비탈 건물)로 걸림 → 30975009 16~18초(상자 0)
      ('5611884', 9), ('38259256', 8), ('30975009', 14),   # 갈림 · 85 · 71
      ('5611884', 5), ('5611884', 11)]                     # 한 숫자로 안 맞음 · 내 단지(같은 낙엽 컷 이어짐)
CR = {str(c['id']): c for c in json.load(open(os.path.join(VID, 'public', 'bg', 'ndg1', 'stock', 'credits.json'), encoding='utf-8'))}
allines = [l for s in scenes for l in s['lines']]
assert len(allines) == len(BG), (len(allines), len(BG))
bg = []; at = 0
for k, ((cid, st), l) in enumerate(zip(BG, allines), 1):
    fr = l['frames'] + (TAIL if k == len(BG) else 0)
    src = os.path.join(VID, 'public', 'bg', 'ndg1', 'stock', cid + '.mp4'); assert os.path.exists(src), cid
    assert cid in OK, cid
    assert CR[cid]['sec'] - st >= fr / 30 + 0.3, (cid, CR[cid]['sec'], fr / 30)
    cut = f'bg/ndg1/cut/{cid}_{st}_r{fr}.mp4'; cp = os.path.join(VID, 'public', cut)
    if not os.path.exists(cp):
        os.makedirs(os.path.dirname(cp), exist_ok=True)
        subprocess.run([FF, '-y', '-v', 'error', '-ss', str(st), '-i', src, '-t', f'{fr / 30 + 0.5:.2f}', '-an', '-r', '30', '-c:v', 'libx264', '-g', '10', '-bf', '0', '-crf', '18', '-pix_fmt', 'yuv420p', cp], check=True)
    bg.append({'src': cut, 'from': at, 'frames': fr, 'start': 0}); at += fr
credits = ' · '.join(sorted({CR[c]['author'] for c, _ in BG})) + ' (Pexels License)'
p = {'fps': 30, 'name': 'ndg1s_peak90', 'v': 1, 'look': 'live', 'question': ['노도강 아파트값, 2021년 꼭대기의 몇 %?', '요즘 가운데 값, 꼭대기의 90%쯤'], 'hot': '90%',
     'answer': {'label': '노원·도봉·강북 같은 단지·같은 면적 460곳', 'items': ['요즘 가운데 값 = 2021년 최고가의 90%쯤'], 'arrow': False},
     'base': '국토교통부 실거래가(아파트 매매, 2021-01~2026-11 신고분, 12/1 받음) · 파이어맵 계산(2026년 7~11월 거래 3건 이상 묶음)', 'long': 'CYkdTnSjvFA',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'ndg1s_peak90.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'ndg1s_peak90: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷')
print('credits:', credits)
