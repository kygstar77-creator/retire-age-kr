# ndx1s_krw c1clip (firemap-video-producer 2026-12-09 19시) — ndx1s_dca/ndx1sclip.py 사본, 줄·장면·배경만 바꿈 (쇼츠 12/17 19:20 칸, 지수 축)
#   py -3.12 work/research/cardshorts/ndx1s_krw/ndx1sclip.py   → work/video/ndx1s_krw.json
# 재료: NDX-1 롱폼(7jpGepPUpEU) voice.json 4:15~4:24 그대로 + 첫 줄 NEW(4:13·4:14를 한 줄로, 35자, 같은 tts.json f0 130, 받아쓰기 3모델 맞음) — spec ndx1s_specs.md #2
# 숫자: research.md 대조 '원화 고점·낙폭'(ECOS 6/30 → 11/20 −28.6%, 1,541.5 → 1,330.8원) · '달러 고점 날부터 원화'(−21.5%, calc3_out_1127)
# 12/9 FRED 다시 봄: 10/6 고점 뒤 가장 낮은 종가 여전히 11/20(25,028.98) — '지난 바닥' 그대로 · 공개 전날 다시 확인
import os, re, json, sys, subprocess, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
VID = os.path.join(WORK, 'video')
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'NDX-1')
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
SRC = ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in ('research.md', 'script.md', 'calc3_out_1127.txt'))
TAIL = 36
n = 0
NEW = json.load(open(os.path.join(HERE, 'newline.json'), encoding='utf-8'))
NEW0 = json.load(open(os.path.join(HERE, 'newline0.json'), encoding='utf-8'))   # v5 12/9: A-49(답 ≤5초) — 답 줄을 맨 앞에(받아쓰기 3모델 숫자 맞음, stt0_1209.txt)


def L(key):
    global n
    if key == 'NEW0':
        n += 1; return {'n': n, 'text': NEW0['text'], 'audio': NEW0['audio'], 'frames': NEW0['frames']}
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


scenes = [   # v6 12/9: 이해 3차(52·61세) 0초 '원화 고점'이 무엇의 고점인지 2/2 → 칸 '나스닥100 원화 고점' · v5 12/9: A-49 답 첫 등장 12.2초 → 답 줄 NEW0 맨 앞(0초 '6월 30일') · v4 12/9: ink로도 동그라미가 남음(safeframe beatsOf가 마지막 박자를 자동 주황) → 장면 플래그 nohot · v3 12/9: 눈 검사 — 댓글 숫자 −30%에 주황 손 동그라미(우리 답처럼 보임) → ink · v2 12/9: 이해 1차(44·55·63세) 뜻 3/3·권유 0/3 · 0초 −30%와 18초 −28.6% 같은 숫자인지 멈칫 3/3 → 첫 칸 '댓글:'(남이 말한 어림) · '지난 바닥' 언제인지 끝 출처까지 모름 1/3 → 칸 '11월 20일 바닥까지'
    sc('vs', '답 먼저', ['NEW0'],
       {'tiles': [['나스닥100 원화 고점', '6월 30일', '', 0, 'accent']]}),
    sc('vs', '댓글 질문', ['NEW', '4:15'],
       {'tiles': [['댓글: 달러로', '−20%', '', 0, 'ink'], ['댓글: 원화로', '−30%', '', 0, 'ink']], 'nohot': True}),
    sc('vs', '다시 센 방법', ['4:16'],
       {'tiles': [['지수 × 그날 환율', '원화 값', '', 0, 'ink']]}),
    sc('vs', '원화 고점', ['4:17'],
       {'tiles': [['달러 고점', '10월 6일', '', 0, 'ink'], ['원화 고점', '6월 30일', '', 0, 'accent']]}),
    sc('vs', '원화 낙폭', ['4:18'],
       {'tiles': [['11월 20일 바닥까지', '−28.6%', '', 0, 'accent']]}),
    sc('bars', '환율', ['4:19', '4:20'],
       {'head': '원/달러 환율(매매기준율)', 'bars': [['6월 30일', 1541.5, '1,541.5원', 0, 'ink'], ['11월 20일', 1330.8, '1,330.8원', 0, 'accent']]}),
    sc('vs', '언제 넣었나', ['4:21', '4:22', '4:23'],
       {'tiles': [['6월 30일에 넣었다면', '−28.6%', '', 0, 'ink'], ['10월 6일에 넣었다면', '−21.5%', '', 0, 'accent']]}),
    sc('vs', '끝', ['4:24'],
       {'tiles': [['원화로 세면', '고점 날부터 다름', '', 0, 'accent']]}),
]
AT = {0: [(0, 0.1)], 1: [(0, 0.15), (0, 0.55)], 2: [(0, 0.3)], 3: [(0, 0.25), (0, 0.6)], 4: [(0, 0.3)], 6: [(1, 0.2), (2, 0.25)], 7: [(0, 0.2)]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    for t, (li, f) in zip(tiles, at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles)
    assert all(len(t[0]) <= 12 for t in tiles), [t[0] for t in tiles]
for x in ('28.6%', '21.5%', '1,541.5', '1,330.8', '6/30', '10/6'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
# 배경: NDX-1 Pexels 실사 — ndx1s_3times v8·ndx1s_dca v4에서 안전 영역·디자인·눈 검사 통과한 컷·구간만(비 창·공책·숲길·동전 병), shot_plan 바꿈 칸에 없음
BG = [('36657225', 6),                            # 답 먼저(원화 고점과 같은 컷 뒤쪽)
      ('13292544', 0), ('6326847', 0),            # 댓글 질문
      ('6326847', 5),                             # 다시 센 방법
      ('36657225', 0),                            # 원화 고점
      ('13292544', 12),                           # 원화 낙폭
      ('34282980', 0), ('34282980', 4),           # 환율
      ('13292544', 18), ('36657225', 5), ('13292544', 23),   # 언제 넣었나
      ('13292544', 30)]                           # 끝
DUR = {'13292544': 43.96, '34282980': 9.17, '36657225': 11.43, '6326847': 12.52}
CR = {str(c['id']): c for c in json.load(open(os.path.join(VID, 'public', 'bg', 'ndx1', 'stock', 'credits.json'), encoding='utf-8'))}
allines = [l for s in scenes for l in s['lines']]
assert len(allines) == len(BG), (len(allines), len(BG))
bg = []; at = 0
for k, ((cid, st), l) in enumerate(zip(BG, allines), 1):
    fr = l['frames'] + (TAIL if k == len(BG) else 0)
    src = os.path.join(VID, 'public', 'bg', 'ndx1', 'stock', cid + '.mp4'); assert os.path.exists(src), cid
    assert 'eye' in CR[cid], cid
    assert DUR[cid] - st >= fr / 30 + 0.3, (cid, DUR[cid], fr / 30)
    cut = f'bg/ndx1/cut/{cid}_{st}_r{fr}.mp4'; cp = os.path.join(VID, 'public', cut)
    if not os.path.exists(cp):
        os.makedirs(os.path.dirname(cp), exist_ok=True)
        subprocess.run([FF, '-y', '-v', 'error', '-ss', str(st), '-i', src, '-t', f'{fr / 30 + 0.5:.2f}', '-an', '-r', '30', '-c:v', 'libx264', '-g', '10', '-bf', '0', '-crf', '18', '-pix_fmt', 'yuv420p', cp], check=True)
    bg.append({'src': cut, 'from': at, 'frames': fr, 'start': 0}); at += fr
credits = ' · '.join(sorted({CR[c]['author'] for c, _ in BG})) + ' (Pexels License)'
p = {'fps': 30, 'name': 'ndx1s_krw', 'v': 1, 'look': 'live', 'question': ['나스닥100 달러로 −20%', '원화로는 왜 −30%?'], 'hot': '원화',
     'answer': {'label': '나스닥100 · 원화 = 지수 × 그날 원/달러 매매기준율', 'items': ['원화 고점은 6월 30일 · 그날부터 −28.6%'], 'arrow': False},
     'base': '2026-11-20 바닥까지 · FRED 나스닥100 종가 × 한국은행 ECOS 원/달러 매매기준율 · 환율 앞날 아님 · 파이어맵 계산', 'long': '7jpGepPUpEU',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'ndx1s_krw.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'ndx1s_krw: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷(최장 {max(b["frames"] for b in bg) / 30:.1f}초)')
print('credits:', credits)
