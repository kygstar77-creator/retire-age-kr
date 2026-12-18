# v4 12/18 진행 담당: 사장님 금지 말('전부 세어 봤어요'·'따로 골랐어요'·'하나하나 다 셈')·어림 말('열 번 중 두 번이 안'·'쉰 번에 한 번꼴') 뺌 — 새 줄 N2·N18·N20·N21(rec.py), 칸은 78번 중 12번·154번 중 3번 · v3.1은 sn1sclip_v1.py
# sn1s_peak c1clip (PD 2026-12-18 13시) — sn1s_half/sn1sclip.py 틀 · 12/22 19:20 쇼츠(지수 축) · SN-1 클립 #5
#   py -3.12 work/research/cardshorts/sn1s_peak/sn1sclip.py   → work/video/sn1s_peak.json
# 재료: SN-1 롱폼(D28H1ooOl6w) 3장 3:18~3:22·3:24·3:25 + 새 줄 3(NEW·NEW2·NEW3) — 같은 tts.json(Chirp 3 HD Charon 1.1)으로 받음(rec.py → lines.json)
# 숫자: SN-1 research.md 질문 Q2·대조 87행(고점 78번 중 12 · −30% 넘게 154번 중 3 · 2001-01 −41.0% 0.88 vs 0.94) · calc_out_1203.txt [10년] 깊이별
import os, re, json, sys, subprocess, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
VID = os.path.join(WORK, 'video')
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'SN-1')
LN = json.load(open(os.path.join(HERE, 'lines.json'), encoding='utf-8'))
SRC = ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in ('research.md', 'script.md', 'calc_out_1203.txt'))
TAIL = 36
n = 0


def L(key):
    global n
    n += 1
    l = LN[key]
    assert os.path.exists(os.path.join(VID, 'public', l['audio'])), key
    return {'n': n, 'text': l['text'], 'audio': l['audio'], 'frames': l['frames']}


def sc(kind, label, lines, data):
    ls = [L(t) for t in lines]
    spoken = ' '.join(l['text'] for l in ls)
    strs = []
    walk = lambda x: [walk(y) for y in x] if isinstance(x, list) else ([walk(y) for y in x.values()] if isinstance(x, dict) else (strs.append(x) if isinstance(x, str) else None))
    walk(data)
    for d in re.findall(r'\d[\d,.]*', ' '.join(strs)):
        d = d.rstrip('.,')
        assert d in spoken or d in SRC, f'숫자 {d} — 말 줄·SN-1 원문에 없음'
    return {'kind': kind, 'label': label, 'source': None, 'data': data, 'lines': ls, 'frames': sum(l['frames'] for l in ls)}


scenes = [   # v5 12/18 편집 반려: 고점 장면 칸 순서(fixAt·HOLD)·40%→41% · v4는 sn1sclip_v2.py
# v3.1 12/18 렌더 눈 검사: '1억이 10년 뒤' 칸 값 첫 숫자 100(나스닥100)이 말 3:24 '나스닥100'에 맞춰져 40% 칸보다 먼저 1초 떴다 사라짐(beatsOf 말 맞춤) → 정리 장면 '2001년처럼 둘 다 원금 아래로' 자리로 옮기고 값을 0.88부터 시작
#   v3 12/18 이해 2차(47·58): 뜻 2/2 · 78·154 다른 묶음 2/2 · 끝 줄 꼬임·앞과 부딪힘 2/2 → NEW4 다시 녹음 · 0.88배가 원금 대비인지 화면에 없음 2/2 → '1억이 10년 뒤 0.88억' · 첫 줄 35자(꼴 ⓐ)
#   v2 12/18 이해 1차(43·52·63): 뜻 3/3 · 끝 줄 3:25 반대로 들림 3/3 → NEW4 새 녹음 · 0.88배가 손해인지 2/3 · 2001이 S&P500 이긴 예인지 칸에 없음 1/3 · 40%↔−41.0% 섞임 2/3 · 78번·154번 묶음 관계 2/3 · '고점' 뜻 1/3 → 칸 고침
    sc('vs', '질문', ['NEW', 'N2'],
       {'tiles': [['고점 =', '나스닥100이 그때까지 가장 비쌀 때', '', 0, 'ink'], ['시작 달 371번', '1986~2016 매달 시작', '', 0, 'ink'], ['같은 달 S&P500과', '10년 뒤 어느 쪽이 더 남았나', '', 0, 'accent']]}),
    sc('vs', '고점', ['N18', '3:19', 'N20'],
       {'tiles': [['고점에서 시작한 달', '78번', '', 0, 'ink'], ['S&P500이 이긴 건', '78번 중 12번', '', 0, 'accent'], ['나머지는', '나스닥100이 더 남김', '', 0, 'ink']], 'fixAt': True}),
    sc('vs', '빠진 뒤', ['N21'],
       {'tiles': [['따로, 크게 빠진 뒤', '고점서 30%↓ 시작 154번', '', 0, 'ink'], ['S&P500이 이긴 건', '154번 중 3번', '', 0, 'accent']], 'fixAt': True}),
    sc('vs', '예외', ['3:22', 'NEW3', '3:24'],
       {'tiles': [['그래도 예외는', '빠진 뒤 S&P500이 이긴 달', '', 0, 'ink'], ['2001년 1월 시작', '이미 고점에서 41% 빠진 달', '', 0, 'ink']]}),
    sc('vs', '정리', ['NEW4'],
       {'tiles': [['고점이든 빠진 뒤든', '대개 나스닥100이 더 남음', '', 0, 'ink'], ['2001년 시작 1억이', '나스닥 0.88억 · S&P500 0.94억', '', 0, 'accent'], ['지난 371번 값', '앞으로 같다는 뜻 아님', '', 0, 'ink']]}),
]
AT = {0: [(0, 0.3), (1, 0.3), (0, 0.7)], 1: [(0, 0.5), (2, 0.2), (2, 0.7)], 2: [(0, 0.3), (0, 0.7)], 3: [(0, 0.3), (1, 0.2)], 4: [(0, 0.25), (0, 0.6), (0, 0.9)]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    for t, (li, f) in zip(tiles, at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles)
    assert all(len(t[0]) <= 12 for t in tiles), [t[0] for t in tiles]
# v5 12/18 편집 반려 1 + tilesync: 고점 장면 칸이 말과 어긋남('78번'·'78번 중 12번' 둘 다 말 78에 맞춰져 첫 칸 안 보임·답 칸이 12번보다 먼저,
#   '나머지는 나스닥100이 더 남김'은 지수 이름 100에 맞춰져 맨 먼저) → 그 장면은 fixAt(beatsOf 말 맞춤 건너뜀)으로 칸 시각을 여기서 숫자 말 자리로 잰다.
#   78번 → (답 앞 '?' 24프레임) 12번 → 나머지. 12번 말 뒤 장면이 34프레임뿐이라 답·나머지가 각각 20프레임 넘게 보이도록 장면 끝을 HOLD만큼 늘림(자막은 마지막 조각 유지).
HOLD = {1: 40}


def num_at(s_, li, needle):
    """칸 시각 = beatsOf 말 맞춤과 같은 셈(줄 안 글자 자리 비율 · 4프레임 먼저)."""
    t = s_['lines'][li]['text']; off = sum(l['frames'] for l in s_['lines'][:li])
    return max(0, round(off + (s_['lines'][li]['frames'] - 8) * (t.index(needle) / len(t))) - 4)


s_ = scenes[1]; tl = s_['data']['tiles']
tl[0][3] = num_at(s_, 1, '78번'); tl[1][3] = num_at(s_, 2, '12번'); tl[2][3] = tl[1][3] + 30
s_ = scenes[2]; tl = s_['data']['tiles']
tl[0][3] = num_at(s_, 0, '154번'); tl[1][3] = num_at(s_, 0, '3번')
for i, h in HOLD.items(): scenes[i]['frames'] += h
HOLD_N = {scenes[i]['lines'][-1]['n']: h for i, h in HOLD.items()}   # 배경 컷도 그 줄 컷을 늘린다
for s_ in scenes: assert all(0 <= t[3] < s_['frames'] for t in s_['data']['tiles']), s_['label']
for x in ('고점(0%): 78번 중 S&P500 이김 12', '-30% 넘게: 154번 중 S&P500 이김 3', '예 (2001, 1) 시작 때 깊이 -41.0% · N x0.88 S x0.94', '371'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
BG = [('8431825', 0), ('6326847', 0),                  # 질문: 저울(둘 중 고르기)·세는 손
      ('15671645', 18), ('34263260', 0), ('8431825', 4), # 고점: 창가(18초~ 밝은 구간)·동전 병·저울
      ('36657225', 0),                                  # 빠진 뒤: 겨울 숲길
      ('5197762', 0), ('6326847', 8), ('36657225', 5),  # 예외: 비 오는 창·적는 손·숲길
      ('8890683', 3)]                                   # 정리: 창가
CR = {str(c['id']): c for c in json.load(open(os.path.join(VID, 'public', 'bg', 'sn1', 'stock', 'credits.json'), encoding='utf-8'))}
allines = [l for s in scenes for l in s['lines']]
assert len(allines) == len(BG), (len(allines), len(BG))
bg = []; at = 0
for k, ((cid, st), l) in enumerate(zip(BG, allines), 1):
    fr = l['frames'] + (TAIL if k == len(BG) else 0) + HOLD_N.get(l['n'], 0)
    src = os.path.join(VID, 'public', 'bg', 'sn1', 'stock', cid + '.mp4'); assert os.path.exists(src), cid
    assert CR[cid].get('used'), cid
    assert CR[cid]['sec'] - st >= fr / 30 + 0.3, (cid, CR[cid]['sec'], fr / 30)
    cut = f'bg/sn1/cut/peak_{cid}_{st}_r{fr}.mp4'; cp = os.path.join(VID, 'public', cut)
    if not os.path.exists(cp):
        os.makedirs(os.path.dirname(cp), exist_ok=True)
        subprocess.run([FF, '-y', '-v', 'error', '-ss', str(st), '-i', src, '-t', f'{fr / 30 + 0.5:.2f}', '-an', '-r', '30', '-c:v', 'libx264', '-g', '10', '-bf', '0', '-crf', '18', '-pix_fmt', 'yuv420p', cp], check=True)
    bg.append({'src': cut, 'from': at, 'frames': fr, 'start': 0}); at += fr
credits = ' · '.join(sorted({CR[c]['author'] for c, _ in BG})) + ' (Pexels License)'
p = {'fps': 30, 'name': 'sn1s_peak', 'v': 2, 'look': 'live', 'question': ['나스닥100 가장 비쌀 때 샀다면?', '그런 달 78번 중 S&P500 12번'], 'hot': '12번',
     'answer': {'label': 'S&P500 vs 나스닥100 · 10년 들고 있던 시작 달 371번(1986-01~2016-11)', 'items': ['나스닥100이 그때까지 가장 비쌀 때 시작 78번 — S&P500이 이긴 건 12번', '따로, 고점에서 30% 넘게 빠진 뒤 시작 154번 — S&P500 3번 · 2001년 1월(고점에서 41% 빠진 달)이 그중 하나'], 'arrow': False},
     'base': 'FRED NASDAQ100(1986-01~) · Yahoo ^GSPC · 월말 값, 배당 뺀 가격지수 · 한 번에 넣고 10년 그대로 · 파이어맵 계산', 'long': 'D28H1ooOl6w',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'sn1s_peak.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'sn1s_peak: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷')
print('credits:', credits)
