# ndg1s_2022 c1clip (PD 2026-12-08 07시) — ndg1s_wolgye/ndg1sclip.py 사본, 줄·장면·배경만 바꿈 · 12/12 19:20 쇼츠(부동산 축, NDG-1 롱폼 CYkdTnSjvFA)
#   py -3.12 work/research/cardshorts/ndg1s_2022/ndg1sclip.py   → work/video/ndg1s_2022.json
# 재료: NDG-1 voice.json 2:7~2:15(2:5 '그런데…'·2:6 '1만 건'은 새 첫 줄이 대신) 그대로 + 새 첫 줄(newline.json, NDG-1 tts.json 그대로) — spec ndg1s_specs.md #2
# 숫자: NDG-1 calc_out_1201.txt 4·15·72·75행(월·연도 합)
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
NEW2 = json.load(open(os.path.join(HERE, 'newline2.json'), encoding='utf-8'))   # v2: 이해 1차 '무엇보다 줄었나' 2/3 → 끝 줄 새로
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
    sc('vs', '1만 건', ['NEW', '2:7'],
       {'tiles': [['2026년 1~11월', '1만 건 넘음', '', 0, 'accent'], ['2021년 열두 달', '6,588건', '', 0, 'ink']]}),
    sc('bars', '해마다', ['2:8'],
       {'head': '노도강 아파트 매매 건수 · 해마다 합계', 'bars': [
           # 12/8 PD: look live의 LiveBars(safeframe.tsx barsOf)는 앞 4줄만 그리고 괄호 안 글자를 지움 → 6줄이면 2025·2026(1만 건, 첫 줄 답)이 화면에서 빠졌다. 4줄로: 전·절벽·작년·올해(2023·2024는 설명란 표에)
           ['2021', 6588, '6,588건', 0, 'ink'], ['2022', 1469, '1,469건', 0, 'accent'],
           ['2025', 8355, '8,355건', 0, 'ink'], ['2026 1~11월', 10975, '10,975건', 0, 'ink']]}),
    sc('vs', '2021', ['2:9', '2:10', '2:11', '2:12'],
       {'tiles': [['2021년 합계는 많아도', '연말엔 뚝', '', 0, 'ink'], ['2021년 1월', '969건', '', 0, 'ink'], ['2021년 12월', '107건', '', 0, 'accent']]}),
    sc('vs', '2022', ['2:13'],
       {'tiles': [['2022년 열두 달 합계', '1,469건', '', 0, 'accent']]}),
    sc('vs', '끝', ['2:20'],   # v3: 이해 2차 '4월에 비하면' 몇 년 4월인지·다시 줄어드나 경고로 들림 2/2 → 롱폼 끝 줄(녹음 그대로)
       {'tiles': [['거래 끊겼다는 뉴스엔', '어느 달과 비교했나', '', 0, 'accent']]}),
]
AT = {0: [(0, 0.3), (1, 0.3)], 2: [(0, 0.3), (1, 0.4), (2, 0.4)], 3: [(0, 0.45)], 4: [(0, 0.3)]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    for t, (li, f) in zip(tiles, at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles)
    assert all(len(t[0]) <= 14 for t in tiles), [t[0] for t in tiles]
b = scenes[1]['data']['bars']; assert len(b) <= 4 and all('(' not in x[0] and len(x[0]) <= 12 for x in b), b   # LiveBars 4줄·shortKick 한계
for k, bb in enumerate(b): bb[3] = 6 + k * 8
for x in ("연도 합 {'2021': 6588, '2022': 1469, '2023': 4467, '2024': 6348, '2025': 8355, '2026': 10975}", '202101 노원구 589 · 도봉구 268 · 강북구 112 · 합 969',
          '202112 노원구 58 · 도봉구 37 · 강북구 12 · 합 107', '202609 노원구 417 · 도봉구 214 · 강북구 78 · 합 709', '202604 노원구 1019 · 도봉구 391 · 강북구 202 · 합 1612', '202611 노원구 219'):
    assert x in SRC, f'원문에 없음 {x}'
# 9월이 2026년 다 찬 달(1~10월) 가운데 가장 적은 달인지 · 1~10월 합이 1만 넘는지
mon = {m: int(v) for m, v in re.findall(r'^(2026\d\d) .*?합 (\d+)$', SRC, re.M)}
full = {m: v for m, v in mon.items() if m <= '202610'}
assert min(full, key=full.get) == '202609' and sum(full.values()) > 10000, (full, sum(full.values()))
assert max(full, key=full.get) == '202604'   # 4월이 2026년 가장 많은 달
scenes[-1]['frames'] += TAIL
# 배경: NDG-1 stock 실사(eye/bgsheet.jpg로 PD 눈 검사 — 얼굴·번호판·글자 간판 없는 컷만, 버스 컷 31801685·간판 컷 17860854 뺌)
OK = {'30975009', '38259256', '39618230', '5611884'}   # 12/8 PD: 35286690(런던 전철)·14134326(외국 공사장)은 NDG-1 새 심사관 12/1이 뺀 컷 → 39618230(산 아래 서울 동네)로, 35186773(전철)은 벽 큰 글자·영문 간판이 내내 보여 뺌 · 그 밖 ndg1s_wolgye 눈 검사 통과 컷만(28803181 현수막·40294066 상표·31801685 버스·17860854 간판 뺌)
BG = [('30975009', 20), ('38259256', 0),                  # 첫 줄·2021보다 많음
      ('5611884', 8),                                      # 진짜 끊긴 해 2022
      ('30975009', 30), ('39618230', 0), ('5611884', 0), ('39618230', 8),   # 조짐·1월·12월·열 건→한 건
      ('38259256', 8),                                     # 2022 한 해
      ('30975009', 55)]                                     # 어느 달과 비교했나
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
p = {'fps': 30, 'name': 'ndg1s_2022', 'v': 1, 'look': 'live', 'question': ['노도강 거래, 정말 끊겼나?', '2026년 벌써 1만 건 넘음'], 'hot': '1만 건',
     'answer': {'label': '노원·도봉·강북 아파트 매매 · 해마다 합계', 'items': ['진짜 끊겼던 해는 2022년 · 1,469건'], 'arrow': False},
     'base': '국토교통부 실거래가(아파트 매매, 2021-01~2026-11 신고분, 12/1 받음) · 파이어맵 계산', 'long': 'CYkdTnSjvFA',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'ndg1s_2022.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'ndg1s_2022: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷')
print('credits:', credits)
