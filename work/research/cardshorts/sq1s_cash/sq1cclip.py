# sq1s_cash c1clip (firemap-video-producer 2026-12-01 10:5x) — sq1s_5yr/sq1bclip.py 사본, 줄·장면·배경만 바꿈 (12/4 19:20 쇼츠 칸, 배당 축)
#   py -3.12 work/research/cardshorts/sq1s_cash/sq1cclip.py   → work/video/sq1s_cash.json
# 재료: SQ-1 롱폼(qXwnz1RbLRk, 11/28 11:30 공개) 5:4~5:8 그대로 + 첫 줄 1줄만 새로(newline.json, 꼴 관문 ⓐ 35자 — 5:2 39자·5:3 38자) (sq1s_specs.md #3)
# 숫자: calc_cash_out_1201.txt(SCHD·QQQ 최근 4회 분배 / 11/30 종가) — 말 '300만원 가까이'·'50만원이 안'·'170만원 정도'와 맞음
import os, re, json, sys, subprocess, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
VID = os.path.join(WORK, 'video')
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'SQ-1')
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
BYTEXT = {l['text']: l for s in V['sections'] for l in s['lines']}
NEW = json.load(open(os.path.join(HERE, 'newline.json'), encoding='utf-8'))   # v5: 첫 줄 새로(5:3 38자 > 꼴 관문 35자)
SRC = ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in ('research.md', 'script.md')) + open(os.path.join(HERE, 'calc_cash_out_1201.txt'), encoding='utf-8').read()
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
    sc('1억이면 한 해', ['NEW', 'QQQ는 50만원', '반반이면 그 중간'],
       {'tiles': [['1억 한 해 · 세전', 'SCHD 298만 · QQQ 47만', '', 0, 'ink'], ['SCHD · QQQ', '미국 배당 ETF · 나스닥100 ETF', '', 0, 'ink'],
                  ['QQQ만 · 한 해', '47만원(세전)', '', 0, 'ink'], ['반반 · 한 해', '172만원(세전)', '', 0, 'ink']]}),
    sc('달러로 들어온다', ['직접 산 미국 상품은', '국내에 상장된 같은'],
       {'tiles': [['SCHD 직접 사면', '15% 떼고 약 253만', '', 0, 'ink'], ['달러로 받음', '원화는 받는 날 환율 따라', '', 0, 'ink'], ['한국 증시 상장', '같은 지수 ETF · 매달·석 달마다도', '', 0, 'ink']]}),
    sc('먼저 정할 일', ['생활비로 쓰실 거라면'],
       {'tiles': [['생활비라면', '나눠 받는 돈으로?', '', 0, 'ink'], ['아니면', '조금씩 팔아서?', '', 0, 'ink']]}),
]
AT = [[(0, 0.05), (0, 0.55), (1, 0.2), (2, 0.2)],   # v4 12/1: 첫 줄 5:2(39자, 꼴 관문 ⓐ 35자)를 빼고 답 줄 5:3으로 시작   # 0.2초 칸 = 답 숫자 셋(A-49b)
      [(0, 0.15), (0, 0.6), (1, 0.3)], [(0, 0.35), (0, 0.7)]]
assert [len(s_['data']['tiles']) for s_ in scenes] == [len(a_) for a_ in AT]
for s_, at_ in zip(scenes, AT):
    off = [sum(l['frames'] for l in s_['lines'][:i]) for i in range(len(s_['lines']))]
    for t, (li, f) in zip(s_['data']['tiles'], at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
for s_ in scenes:
    assert len({t[3] for t in s_['data']['tiles']}) == len(s_['data']['tiles'])
    assert all(0 <= t[3] < s_['frames'] for t in s_['data']['tiles'])
    assert all(len(t[0]) <= 12 for t in s_['data']['tiles']), [t[0] for t in s_['data']['tiles']]
for x in ('SCHD 100% 298만원', '50% 172만원', 'QQQ 100% 47만원', '35.44$', '658.15$'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
# 배경: SQ-1 롱폼 Pexels 실사만 — 지폐 얼굴 보이는 12245077·7710769·5466772(v4 0초·끝 프랭클린 얼굴 또렷, v5에서 뺌)는 뺌(CC-1 PASSBOOK2 '지폐 얼굴' 못함 판정과 같은 이유) · 11/30 PD 눈 확인(scratchpad sq_montage.jpg)
BG = [(1, 'sq1/stock/8135727', 4), (2, 'sq1/stock/40806780', 7), (3, 'sq1/stock/8135727', 12),
      (4, 'sq1/stock/40806780', 0), (5, 'sq1/stock/8135727', 20), (6, 'sq1/stock/8135727', 28)]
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
p = {'fps': 30, 'name': 'sq1s_cash', 'v': 6, 'look': 'live', 'question': ['1억이면', '한 해 분배금은?'], 'hot': '분배금',
     'answer': {'label': '1억 · 한 해 분배금(세금 떼기 전) · SCHD(미국 배당 ETF) · QQQ(나스닥100 ETF)', 'items': ['SCHD 298만 · 반반 172만 · QQQ 47만'], 'arrow': False},
     'base': 'SCHD·QQQ 최근 4회 분배 / 11월 30일 종가 · 세전 · 환율 고정 · 파이어맵 계산', 'long': 'qXwnz1RbLRk',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'sq1s_cash.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'sq1s_cash: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷(최장 {max(b["frames"] for b in bg) / 30:.1f}초)')
print('credits:', credits)
