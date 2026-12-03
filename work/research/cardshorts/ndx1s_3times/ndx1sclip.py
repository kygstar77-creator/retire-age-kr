# ndx1s_3times c1clip (firemap-video-producer 2026-12-03 22시) — sq1s_krw2022/sq1kclip.py 사본, 줄·장면·배경만 바꿈 (12/6 19:20 쇼츠 칸, 지수 축)
#   py -3.12 work/research/cardshorts/ndx1s_3times/ndx1sclip.py   → work/video/ndx1s_3times.json
# 재료: NDX-1 롱폼(7jpGepPUpEU) voice.json 새 첫 줄(newline.json)·0:2 + 2:12~2:24 그대로(새 녹음 0) — spec ndx1s_specs.md #1을 앞(질문·35번·깊이별 날수)으로 늘림
# 숫자: calc_out_1125(35구간·602·5,699·756·205일) · script.md 2장 자막(98.5·118.5·679·112·13일) · research.md 대조
import os, re, json, sys, subprocess, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
VID = os.path.join(WORK, 'video')
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'NDX-1')
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
SRC = ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in ('research.md', 'script.md', 'calc_out_1125.txt'))
TAIL = 36
n = 0


NEW = json.load(open(os.path.join(HERE, 'newline.json'), encoding='utf-8'))   # v2 12/3: 0:1(40자)이 꼴 관문 첫 줄 35자에 걸려 새로 받음(같은 tts.json, f0 클립 중앙 대비 1.13, 받아쓰기 3.8-flash 맞음)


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


scenes = [   # v5 12/3: 2차 2/2 '가운데 값' 뜻 모름 → 머리에서 뺌(설명란에 '가운데 값') · v4 12/3: 이해 2차(57세) '지금 하락 빼고'가 뜻 모호·경고처럼 → '고점 되찾은 34번' · v3 12/3: 이해 1차(44·53세) 2/2 '35번↔끝난 34번' 차이·'가운데 날수' 뜻 → 칸 '지금 하락 빼고 34번'·'보통 며칠(가운데 값)', 말 '가을에 시작한 하락'↔칸 '고점' → '하락', 5,699일 옆 15년
    sc('vs', '1986년부터', ['NEW', '0:2'],
       {'tiles': [['1년 넘긴 3번 바닥', '−30%보다 깊음', '', 0, 'ink'], ['고점서 10% 넘게', '35번', '', 0, 'ink']]}),   # v8 12/4: live 꼴은 answer 칸을 안 그림(sq1s_krw2022처럼 첫 칸=답, 4프레임) — 눈 검사 0~1.5초 답 없음
    sc('bars', '깊이마다 날수', ['2:12', '2:13', '2:14', '2:15'],
       {'head': '되찾기까지 보통 며칠', 'bars': [['−10~−20%', 98.5, '98.5일', 0, 'ink'], ['−20~−30%', 118.5, '118.5일', 0, 'ink'], ['−30% 넘음', 679, '679일', 0, 'accent']]}),
    sc('vs', '끝난 34번', ['2:16', '2:17'],
       {'tiles': [['고점 되찾은 34번', '보통 112일', '', 0, 'ink'], ['가장 짧았던 때', '13일', '', 0, 'ink']]}),
    sc('vs', '1년 넘긴 3번', ['2:18', '2:19', '2:20', '2:21'],
       {'tiles': [['1987년 하락', '602일', '', 0, 'ink'], ['2021년 하락', '756일', '', 0, 'ink'], ['2000년 하락', '5,699일(15년)', '', 0, 'ink']]}),
    sc('vs', '공통점', ['2:22', '2:23', '2:24'],
       {'tiles': [['세 번 다 바닥이', '−30%보다 깊음', '', 0, 'ink'], ['1990년 −32.9%', '205일', '', 0, 'ink']]}),
]
# 칸 시각 = (장면 안 줄 번호, 그 줄 안 비율) — bars 장면은 LiveBars가 장면 처음부터 쌓음
AT = {0: [(0, 0.04), (1, 0.4)], 2: [(0, 0.5), (1, 0.4)], 3: [(1, 0.6), (2, 0.4), (3, 0.6)], 4: [(1, 0.3), (2, 0.5)]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    for t, (li, f) in zip(tiles, at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles)
    assert all(len(t[0]) <= 12 for t in tiles), [t[0] for t in tiles]
for x in ('98.5일', '118.5일', '679일', '112일', '13일', '602일', '756일', '5,699일', '205일', '(-32.9%)', '고점 대비 -10% 넘게 빠진 구간 35'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
# 배경: NDX-1 롱폼 Pexels 실사(credits.json eye 칸 — 12/1 PD 눈 확인, 얼굴·상표·번호판 없음) · 줄마다 한 컷
BG = [('13292544', 0), ('13292544', 5),                                    # v6 12/3: 렌더 눈 검사·safezone — 달력 숫자(8134590)·휴대폰 영어 자판(9902439)·스도쿠 종이(6975456)가 글자 상자로 잡힘 → 글자 없는 컷만(비 창·공책·숲길·커튼 창)
      ('6326847', 0), ('6326847', 5), ('13292544', 12), ('36657225', 0),   # 깊이마다 날수
      ('13292544', 32), ('13292544', 18),                                  # 끝난 34번  · v7 12/3: bgcheck 15671645 0~15초 어두운 커튼이 '배경 없음'(21~24·37~40·42~43초) → 비 창 32·37.5초·동전 병 34282980
      ('36657225', 3), ('13292544', 23), ('36657225', 6), ('34282980', 0), # 1년 넘긴 3번
      ('13292544', 30), ('13292544', 37.5), ('34282980', 2.6)]   # v8 12/4: 15671645 16~22초 옆얼굴 보임(눈 검사 50.5초) → 동전 병                # 공통점·반례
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
p = {'fps': 30, 'name': 'ndx1s_3times', 'v': 8, 'look': 'live', 'question': ['나스닥100 1년 넘게 걸린', '3번, 공통점은?'], 'hot': '공통점',
     'answer': {'label': '나스닥100 고점 → 다시 그 값 · 1986~2026, 고점 되찾은 34번', 'items': ['셋 다 바닥 −30%보다 깊었다'], 'arrow': False},
     'base': 'FRED NASDAQ100(나스닥 OMX) 일별 종가 1986~2026 · 파이어맵 계산', 'long': '7jpGepPUpEU',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'ndx1s_3times.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'ndx1s_3times: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷(최장 {max(b["frames"] for b in bg) / 30:.1f}초)')
print('credits:', credits)
