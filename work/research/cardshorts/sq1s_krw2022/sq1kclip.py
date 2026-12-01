# sq1s_krw2022 c1clip (firemap-video-producer 2026-12-02 02시) — sq1s_cash/sq1cclip.py 사본, 줄·장면·배경만 바꿈 (12/5 19:20 쇼츠 칸, 지수 축)
#   py -3.12 work/research/cardshorts/sq1s_krw2022/sq1kclip.py   → work/video/sq1s_krw2022.json
# 재료: SQ-1 롱폼(qXwnz1RbLRk) 3:6·4:11~4:15 그대로 + 첫 줄 1줄만 새로(newline.json 질문) (sq1s_specs.md #2 — 반반 2020년 줄 4:9·4:10은 2022 질문과 해가 달라 뺌)
# 숫자: calc_mix_out_1112 2022년 QQQ −32.6%·SCHD −3.3% · calc_krw_out_1120 QQQ만 원화 −27.9%(2021-12→2022-12) · ECOS 731Y001 월말 2021-12 1,185.5원·2022-09 1,434.8원(raw/ecos_usdkrw_daily_1116.json 12/2 PD 대조)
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
NEW3 = json.load(open(os.path.join(HERE, 'newline3.json'), encoding='utf-8'))   # v3b 12/2: 이해 3차(65세) '1,435 왜'·'계산 끝'·'산 달러=사라?' → 칸 글자만 · v3 12/2: 이해 2차(48·59세) 2/2 '1,435원으로 계산한 줄' — 끝 환율을 2장면에서 말로
NEW4 = json.load(open(os.path.join(HERE, 'newline4.json'), encoding='utf-8'))   # v3: 'QQQ만은'(2/2 헷갈림)·'지난 환율이 그렇게'(2/2 애매) 두 줄 대신 끝 줄 하나
NEW2 = json.load(open(os.path.join(HERE, 'newline2.json'), encoding='utf-8'))   # v2 12/2: 3:6(SCHD 섞인 줄) 대신 — 이해 1차 3/3 'SCHD 왜 나오나·사라는 말 같음'   # v5: 첫 줄 새로(5:3 38자 > 꼴 관문 35자)
SRC = ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in ('research.md', 'script.md')) + ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in ('calc_mix_out_1112.txt', 'calc_krw_out_1120.txt'))
SRC += json.dumps(json.load(open(os.path.join(VID, 'sq1.json'), encoding='utf-8'))['scenes'], ensure_ascii=False)
_E = json.load(open(os.path.join(EP, 'raw', 'ecos_usdkrw_daily_1116.json'), encoding='utf-8'))
_E = _E['StatisticSearch']['row'] if isinstance(_E, dict) else _E
_D12 = [r for r in _E if r['TIME'].startswith('202212')][-1]; assert _D12['TIME'] == '20221230' and float(_D12['DATA_VALUE']) == 1267.3
SRC += ' ECOS 2022-12 월말 1,267원(1267.3) '
TAIL = 36
n = 0


def L(t):
    global n
    if t in ('NEW', 'NEW2', 'NEW3', 'NEW4'):
        x = {'NEW': NEW, 'NEW2': NEW2, 'NEW3': NEW3, 'NEW4': NEW4}[t]
        n += 1; return {'n': n, 'text': x['text'], 'audio': x['audio'], 'frames': x['frames']}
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
scenes = [   # v3f: 화면이 머리 괄호를 지움('9월 최고'만 나옴) → '계산엔 안 씀 / 9월 최고 1,435원' · v3e 12/2: 이해 5차(57세) 'QQQ=나스닥100 화면에 없음'·'1,435 계산값처럼'·'바꾼 달러 되바꾸면 뜻' → 칸 3개 · v3d 12/2 03시: 눈 검사 — live 꼴은 긴 값이 작아지고 주황 동그라미가 글자를 가로지름 → 값 짧게, 끝 칸 '달러로 셌다면 −32.6%'(4차 '단위 섞임') · v3b 12/2: 이해 3차(65세) '1,435 왜'·'계산 끝'·'산 달러=사라?' → 칸 글자만 · v3 12/2: 이해 2차 2/2 — 끝 환율 1,267원을 9월 말 바로 뒤에·'바꿀 때 더 받음'을 산 값/판 값으로·'만은'·'지난 환율' 줄 뺌
    sc('2022년 한 해', ['NEW', 'NEW2'],
       {'tiles': [['QQQ=나스닥100', '원화 −27.9%', '', 0, 'ink'], ['QQQ · 달러로', '한 해 −32.6%', '', 0, 'ink']]}),
    sc('그사이 환율', ['2022년엔 달러로', 'NEW3', '그래서 원화로 보면'],
       {'tiles': [['2021년 12월 말', '1달러 1,185원', '', 0, 'ink'], ['계산엔 안 씀', '9월 최고 1,435원', '', 0, 'ink'], ['계산은 12월 말', '1달러 1,267원', '', 0, 'ink'], ['환율이 오른 만큼', '원화 손실 줄어듦', '', 0, 'ink']]}),
    sc('QQQ 원화로', ['NEW4'],
       {'tiles': [['QQQ · 원화', '−27.9%', '', 0, 'ink'], ['달러로 셌다면', '−32.6%', '', 0, 'ink']]}),
]
AT = [[(0, 0.05), (1, 0.4)],   # 0.2초 칸 = 답 숫자(A-49b)
      [(0, 0.25), (0, 0.7), (1, 0.2), (2, 0.15)], [(0, 0.3), (0, 0.75)]]
assert [len(s_['data']['tiles']) for s_ in scenes] == [len(a_) for a_ in AT]
for s_, at_ in zip(scenes, AT):
    off = [sum(l['frames'] for l in s_['lines'][:i]) for i in range(len(s_['lines']))]
    for t, (li, f) in zip(s_['data']['tiles'], at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
for s_ in scenes:
    assert len({t[3] for t in s_['data']['tiles']}) == len(s_['data']['tiles'])
    assert all(0 <= t[3] < s_['frames'] for t in s_['data']['tiles'])
    assert all(len(t[0]) <= 12 for t in s_['data']['tiles']), [t[0] for t in s_['data']['tiles']]
for x in ('-32.6%   -32.6%', '-3.3%', '원화 최대낙폭 -27.9% (고점 2021-12 → 바닥 2022-12)', '1,185원', '1,435원'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
# 배경: SQ-1 롱폼 Pexels 실사 — 얼굴·읽히는 글자·숫자판 없는 것만(12/2 02시 PD 눈 확인 scratchpad cand.jpg: 9421909 시세판 숫자·6851679 영어 쪽지·7821605 영어 서류·5849608 CREDIT 글자는 뺌)
BG = [(1, 'sq1/stock/8135727', 20),   # v3c: 9921281 0초 컷은 0.0초 불 켜진 창이 안전 영역 아래에 글자 상자로 잡힘(safezone 12/2)
      (2, 'sq1/stock/8135727', 2), (3, 'sq1/stock/5466766', 2),
      (4, 'sq1/stock/40806780', 0), (5, 'sq1/stock/5466766', 12), (6, 'sq1/stock/9921281', 4)]   # v3 6줄
DUR = {'sq1/stock/40806780': 13.01, 'sq1/stock/8135727': 37.64, 'sq1/stock/5466766': 25.5, 'sq1/stock/9921281': 11.5}
LIC = {str(c['id']): f"Pexels {c['id']} 무료({c['author']})" for c in json.load(open(os.path.join(VID, 'public', 'bg', 'sq1', 'stock', 'credits.json'), encoding='utf-8'))}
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
p = {'fps': 30, 'name': 'sq1s_krw2022', 'v': 6, 'look': 'live', 'question': ['2022년 나스닥100', '원화로 세면?'], 'hot': '원화',
     'answer': {'label': 'QQQ(나스닥100 ETF) · 2021년 12월 말 → 2022년 12월 말', 'items': ['달러 −32.6% · 원화 −27.9%'], 'arrow': False},
     'base': '야후 파이낸스 QQQ 월말 값 · 한국은행 ECOS 원/달러 월말 매매기준율 · 파이어맵 계산', 'long': 'qXwnz1RbLRk',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'sq1s_krw2022.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'sq1s_krw2022: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷(최장 {max(b["frames"] for b in bg) / 30:.1f}초)')
print('credits:', credits)
