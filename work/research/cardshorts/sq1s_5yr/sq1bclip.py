# sq1s_5yr c1clip (firemap-video-producer 2026-11-30 22:2x) — h6s_before/h6bclip.py 사본, 줄·장면·배경만 바꿈 (12/2 19:20 쇼츠 칸, 지수 축)
#   py -3.12 work/research/cardshorts/sq1s_5yr/sq1bclip.py   → work/video/sq1s_5yr.json
# 재료: SQ-1 롱폼(qXwnz1RbLRk, 11/28 11:30 공개) 3:8~3:15 그대로 + 첫 줄 1줄만 새로(newline.json — 롱폼 3:7 '이번엔 같은 돈을'은 앞 장을 받아 쇼츠에서 뜻이 안 섬, SQ-1 tts.json Charon 1.1)
# 숫자: SQ-1 calc_mix_out_1112.txt '최근 5년' 줄(2021-10말→2026-10말, 1억 달러 기준·분배 재투자·해마다 비율 맞춤) · script.md
import os, re, json, sys, subprocess, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
VID = os.path.join(WORK, 'video')
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'SQ-1')
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
BYTEXT = {l['text']: l for s in V['sections'] for l in s['lines']}
NEW = json.load(open(os.path.join(HERE, 'newline.json'), encoding='utf-8'))
SRC = ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in ('research.md', 'calc_mix_out_1112.txt', 'calc_mix5_diff_out_1130.txt', 'script.md'))
SRC += json.dumps(json.load(open(os.path.join(VID, 'sq1.json'), encoding='utf-8'))['scenes'], ensure_ascii=False)
TAIL = 36
n = 0


def L(t):
    global n
    if t == 'NEW':
        n += 1; return {'n': n, 'text': NEW['text'], 'audio': NEW['audio'], 'frames': NEW['frames']}
    hit = [k for k in BYTEXT if k.startswith(t)]; assert len(hit) == 1, (t, hit)
    l = BYTEXT[hit[0]]; assert l.get('audio') and os.path.exists(os.path.join(VID, 'public', l['audio'])), t
    n += 1
    return {'n': n, 'text': l['text'], 'audio': l['audio'], 'frames': l['frames']}


def sc(label, lines, data):
    ls = [L(t) for t in lines]
    spoken = ' '.join(l['text'] for l in ls)
    strs = []
    walk = lambda x: [walk(y) for y in x] if isinstance(x, list) else ([walk(y) for y in x.values()] if isinstance(x, dict) else (strs.append(x) if isinstance(x, str) else None))
    walk(data)
    for d in re.findall(r'\d[\d,.]*', ' '.join(strs)):
        d = d.rstrip('.,')
        assert d in spoken or d in SRC, f'숫자 {d} — 말 줄·SQ-1 원문에 없음'
    return {'kind': 'vs', 'label': label, 'source': None, 'data': data, 'lines': ls, 'frames': sum(l['frames'] for l in ls)}


# 칸 = [머리(12자 이하), 값, '', 나올 프레임, 색] · 칸마다 (장면 안 줄 번호, 그 줄 안 비율)
scenes = [
    sc('5년 전 1억', ['NEW', '반반도 QQQ만도', '둘의 차이는', '거의 같죠'],
       {'tiles': [['5년 뒤 둘의 차이', '263만원', '', 0, 'ink'], ['QQQ · SCHD', '나스닥100 ETF · 미국 배당 ETF', '', 0, 'ink'], ['반반 · 해마다 반반', '1억 8,162만원', '', 0, 'ink'], ['QQQ만 · 5년 뒤', '1억 8,426만원', '', 0, 'ink'], ['둘의 차이', '263만원', '', 0, 'ink']]}),
    sc('가장 깊이 빠진 폭', ['그런데 가장 크게', '이 5년 안에'],
       {'tiles': [['반반 · 고점 대비', '−24.0%', '', 0, 'ink'], ['QQQ만 · 고점 대비', '−32.6%', '', 0, 'ink'], ['그 5년 안에', '2022년 하락', '', 0, 'ink']]}),
    sc('자르는 기간', ["'SCHD는 수익이", '최근 5년만 보면', '어디서 자르느냐'],
       {'tiles': [['15년 전 1억이면', 'SCHD만 6.77억', '', 0, 'ink'], ['같은 15년', '반반 10.10억 · QQQ 13.56억', '', 0, 'ink'], ['최근 5년', '수익 비슷 · 덜 흔들림', '', 0, 'ink'], ['어디서 자르느냐가', '답을 바꾼다', '', 0, 'ink']]}),
]
AT = [[(0, 0.05), (0, 0.35), (1, 0.3), (1, 0.6), (2, 0.4)],   # 12/1 PD benchmark ②1: 0.2초 칸 = 답 숫자(차이 263만원, A-49b)
       [(0, 0.5), (0, 0.8), (1, 0.4)], [(0, 0.3), (0, 0.65), (1, 0.15), (2, 0.1)]]
for s_, at_ in zip(scenes, AT):
    off = [sum(l['frames'] for l in s_['lines'][:i]) for i in range(len(s_['lines']))]
    for t, (li, f) in zip(s_['data']['tiles'], at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
for s_ in scenes:
    assert len({t[3] for t in s_['data']['tiles']}) == len(s_['data']['tiles'])
    assert all(0 <= t[3] < s_['frames'] for t in s_['data']['tiles'])
    assert all(len(t[0]) <= 12 for t in s_['data']['tiles']), [t[0] for t in s_['data']['tiles']]
for x in ('SCHD 50%: 1억→1.82억', 'SCHD 0%: 1억→1.84억', '-24.0%', '-32.6%', '13.56억', '10.10억'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
# 배경: SQ-1 롱폼 Pexels 실사만 — 지폐 얼굴 보이는 12245077·7710769·5466772(v4 0초·끝 프랭클린 얼굴 또렷, v5에서 뺌)는 뺌(CC-1 PASSBOOK2 '지폐 얼굴' 못함 판정과 같은 이유) · 11/30 PD 눈 확인(scratchpad sq_montage.jpg)
BG = [(1, 'sq1/stock/8135727', 24), (2, 'sq1/stock/6851679', 17), (3, 'sq1/stock/40806780', 1), (4, 'sq1/stock/40806780', 5),
      (5, 'sq1/stock/8135727', 2), (6, 'sq1/stock/8135727', 8), (7, 'sq1/stock/6851679', 1), (8, 'sq1/stock/8135727', 16), (9, 'sq1/stock/6851679', 10)]
DUR = {'sq1/stock/40806780': 13.01, 'sq1/stock/8135727': 37.64, 'sq1/stock/6851679': 24.49}
LIC = {}
def _w(x):
    if isinstance(x, dict):
        if 'src' in x and 'license' in x: LIC[x['src'].split('/')[-1][:-4]] = x['license']
        [_w(v) for v in x.values()]
    elif isinstance(x, list): [_w(v) for v in x]
_w(json.load(open(os.path.join(VID, 'sq1.json'), encoding='utf-8')))
allines = [l for s in scenes for l in s['lines']]
assert len(allines) == len(BG), (len(allines), len(BG))
bg = []; at = 0
for (k, cp_, st), l in zip(BG, allines):
    fr = l['frames'] + (TAIL if k == len(BG) else 0)
    cid = cp_.split('/')[-1]
    src = os.path.join(VID, 'public', 'bg', cp_ + '.mp4')
    assert os.path.exists(src), cp_
    assert DUR[cp_] - st >= fr / 30 + 0.3, (cp_, DUR[cp_], fr / 30)
    cut = f'bg/sq1/cut/{cid}_{st}_r{fr}.mp4'; cp = os.path.join(VID, 'public', cut)   # B프레임 없이 -g 10으로 잘라 'No frame found' 피함
    if not os.path.exists(cp):
        os.makedirs(os.path.dirname(cp), exist_ok=True)
        subprocess.run([FF, '-y', '-v', 'error', '-ss', str(st), '-i', src, '-t', f'{fr / 30 + 0.5:.2f}', '-an', '-r', '30', '-c:v', 'libx264', '-g', '10', '-bf', '0', '-crf', '18', '-pix_fmt', 'yuv420p', cp], check=True)
    bg.append({'src': cut, 'from': at, 'frames': fr, 'start': 0}); at += fr
credits = ' · '.join(sorted({re.search(r'[(](.*)[)]', LIC[c.split('/')[-1]]).group(1).strip() for _, c, _ in BG})) + ' (Pexels License)'
p = {'fps': 30, 'name': 'sq1s_5yr', 'v': 6, 'look': 'live', 'question': ['5년 전 1억', '반반 vs QQQ만?'], 'hot': '반반',
     'answer': {'label': '5년 전 1억 · QQQ(나스닥100)와 SCHD(미국 배당 ETF) 반반 vs QQQ만', 'items': ['5년 뒤 반반 1억 8,162만 · QQQ만 1억 8,426만'], 'arrow': False},
     'base': '야후 파이낸스 수정 종가(배당 다시 넣음) 2021-10말 → 2026-10말 · 해마다 반반으로 맞춤 · 달러 기준(환율 고정) · 세전 · 파이어맵 계산', 'long': 'qXwnz1RbLRk',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'sq1s_5yr.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'sq1s_5yr: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷(최장 {max(b["frames"] for b in bg) / 30:.1f}초)')
print('credits:', credits)
