# NDG-1 화면 재료 — script.md + voice.json(Chirp 3 HD Charon 1.1, 127줄) + shot_plan.md 장면 계획 → work/video/ndg1.json (Remotion 'NDG1' = H6.tsx + BundleDots·GuBars)
#   py -3.12 work/research/longform/ep/NDG-1/ndg1props.py          # 재료가 다 있으면 ndg1.json을 쓰고 Root.tsx에 NDG1을 붙인다
#   py -3.12 work/research/longform/ep/NDG-1/ndg1props.py --check  # 무엇이 아직 없는지만 본다(아무것도 안 씀)
# 11/30 16:3x PD(정기 15:5x): h6props.py 틀. 판 = visual 종이 판(bg/ndg1/board, 숫자 박힘) ↔ Pexels 실사(shot_plan) ↔ 움직이는 판 둘
#   BundleDots(3장 441묶음 점 — 두 토막: 줄 서기·가운데 90% / 80% 선·넘은 곳·못 미친 곳, 재료 motion_preview/ndg1_dots.json)
#   GuBars(3장 서울 25개 구 막대 — PD 11/30 새 부품, 숫자는 calc_seoul_out_1124.txt에서 읽고 assert).
#   실사 say는 숫자 없는 말만(18자 이하). 가상 인물 없음. 판이 이어진 합은 19.5초 이하가 되게 실사를 끼움.
#   12/1 올리기 전 확인에서 숫자가 바뀌면 calc·판·대본이 먼저 바뀌고, 이 파일은 다시 돌리기만 하면 된다(줄 수 127 assert).
import json, os, re, sys, subprocess
sys.stdout.reconfigure(encoding='utf-8')
CHECK = '--check' in sys.argv
EP = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(EP, '..', '..', '..', '..'))
VID = os.path.join(WORK, 'video')
PUB = os.path.join(VID, 'public')
FPS, TAIL = 30, 75
GAP_TRIM = 3
END_PAD = 20 * 30 - TAIL
SCRIPT = open(os.path.join(EP, 'script.md'), encoding='utf-8').read()
SRCDOC = SCRIPT + ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in (
    'calc_out_1201.txt', 'calc3_out_1201.txt', 'calc_seoul_out_1201.txt', 'calc_age_price_out_1201.txt', 'research.md'))
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
ALL = [l for s in V['sections'] for l in s['lines']]
assert len(ALL) == 127, len(ALL)
assert abs(V.get('speakingRate', 0) - 1.1) < 1e-9 and V['voice'] == 'ko-KR-Chirp3-HD-Charon'
HEADS = [re.sub(r'^\[?\d+\.\s*|\]$', '', h).strip() for h in re.findall(r'^## (.+)$', SCRIPT, re.M)]
assert len(HEADS) == 9 and HEADS[1].startswith('노도강은') and HEADS[8] == '끝', HEADS
FIRST = [0] + [sum(len(s['lines']) for s in V['sections'][:k]) for k in range(1, len(V['sections']))]
assert FIRST == [0, 7, 17, 38, 62, 84, 96, 108, 121], FIRST

MISSING = []
CR = {}
for sub in ('h4', 'h6', 'ndg1'):
    for c in json.load(open(os.path.join(PUB, 'bg', sub, 'stock', 'credits.json'), encoding='utf-8')):
        CR[str(c['id'])] = dict(c, file=f"bg/{sub}/stock/{c['file']}")
for k, c in CR.items():
    c.setdefault('desc_line', f"영상 일부: {c['author'].strip()} / Pexels ({c.get('page') or c.get('url')})")
HAVE = {}
END_CLIP = '29303349'   # 12/1 17:31 PD: 9431584 밤 창(평평 54% → bgcheck가 판으로 셈, 끝 28초 같은 판 걸림) → 심사 통과한 낮 노도강 같은 산 아래 단지(평평 12%)
END_PIC = 'bg/ndg1/stock/29303349_last.jpg'
SIGN2 = [{'x': 0, 'y': 200, 'w': 1920, 'h': 300}, {'x': 1380, 'y': 480, 'w': 540, 'h': 240}, {'x': 0, 'y': 480, 'w': 700, 'h': 330}]   # 12/1 PD 37600923 상호·전화번호·상표(LG·SONY 등) 줄 — 눈 확인 4초 장면
SIGN = [{'x': 20, 'y': 560, 'w': 210, 'h': 110}, {'x': 340, 'y': 800, 'w': 150, 'h': 90}]   # 30975009 상호·유리 건물 글자(H-6 11/22 눈 확인 그대로)


def have(cid):
    if cid in HAVE: return HAVE[cid]
    p = os.path.join(PUB, CR[cid]['file']) if cid in CR else None
    if not p or not os.path.exists(p): return None
    import cv2
    v = cv2.VideoCapture(p); HAVE[cid] = round(v.get(7) / v.get(5), 1); return HAVE[cid]


USED = set()


def L(i):
    assert i not in USED, ('두 번 씀', i); USED.add(i)
    l = ALL[i]
    if not (l.get('audio') and os.path.exists(os.path.join(PUB, l['audio']))): MISSING.append(f'소리 파일 없음 {i}')
    fr = l['frames'] - GAP_TRIM; assert fr >= int(l['sec'] * FPS + 0.999), ('소리가 잘림', i)
    return {'text': l['text'], 'audio': l['audio'], 'frames': fr, 'cap': None, 'i': i}


def silent(fr): return {'text': '', 'audio': None, 'frames': fr, 'cap': None, 'i': None}


def S(kind, idx, **data):
    ls = [L(i) for i in idx]
    return {'kind': kind, 'lines': ls, 'frames': sum(l['frames'] for l in ls), 'data': data}


def silent_ask(ch, fr=36):
    return {'kind': 'ask', 'lines': [silent(fr)], 'frames': fr, 'data': {'n': f'{ch}장', 'q': HEADS[ch]}}


def board(f, idx, z=(1.0, 1.04)):
    if not os.path.exists(os.path.join(PUB, 'bg', 'ndg1', 'board', f + '.png')): MISSING.append(f'판 bg/ndg1/board/{f}.png')
    return S('pic', idx, pic=f'bg/ndg1/board/{f}.png', license='파이어맵 자체 제작 판(출처는 판 안)', baked=True, inset=0.80, dark=True, zoom=list(z), cx=50, cy=45)


USEDBG = {}


def broll(cid, idx, say=None, frm=None, blur=None, quiet=0):
    s = S('broll', idx, src=CR[cid]['file'] if cid in CR else f'bg/ndg1/stock/{cid}.mp4', license=f"Pexels {cid} 무료({CR[cid]['author'].strip()})" if cid in CR else '',
          say=say, side='left', **({'blur': blur} if blur else {}))
    if quiet: s['lines'].append(silent(quiet)); s['frames'] += quiet
    h = have(cid)
    if h is None or cid not in CR: MISSING.append(f'실사 {cid}(파일·credits)'); return s
    k = USEDBG.get(cid, 0); USEDBG[cid] = k + 1; h -= 0.5
    sec = s['frames'] / FPS
    lo = 0   # 12/1 PD: 3150371(영국 간판) 뺌 — 새 심사관 '외국 거리' 못함
    if frm is None: frm = lo if k == 0 else max(lo, min(max(0, h - sec), lo + k * 4))   # 같은 클립을 다시 쓰면 다른 구간
    s['data']['from_'] = int(frm * FPS); s['data']['_need'] = round(sec + frm, 1); s['data']['_have'] = h
    return s


# ── 움직이는 판 재료 ──
DOTS = json.load(open(os.path.join(EP, 'motion_preview', 'ndg1_dots.json'), encoding='utf-8'))['dots']
NEVER, DONE = 99, -1
# 11/30 PD: 점 그림 숫자(calc_dots_out — 다시 세면 443·80·68)와 말 숫자(대본 441·78·68)가 다르면 렌더 재료를 쓰지 않는다
SAY = ' '.join(l['text'] for l in ALL)
for _t in (f"{len(DOTS['data']['r'])}곳", DOTS['data']['over']['text'], DOTS['data']['under']['text']):
    if _t not in SAY: MISSING.append(f'점 그림 숫자 {_t}가 말에 없음 — 12/1 올리기 전 확인에서 대본·calc 숫자 맞춘 뒤 다시 돌림')


def dots(idx, **at):
    p = json.loads(json.dumps(DOTS['data']))
    for name, v in at.items():
        if '.' in name: a, b = name.split('.'); p[a][b] = v
        else: p[name] = v
    return S('mo', idx, part='bundle', p=p, title=at.get('title') or DOTS['title'], sub=None, source=DOTS['source'], chapter=DOTS['chapter'])


SEOUL = open(os.path.join(EP, 'calc_seoul_out_1201.txt'), encoding='utf-8').read()
GU = [(m.group(1), float(m.group(2))) for m in re.finditer(r'^\s*\d+\.\s+(\S+구)\s+([\d.]+)%', SEOUL, re.M)]
assert len(GU) == 25 and [v for _, v in GU] == sorted(v for _, v in GU), GU
ALLV = float(re.search(r'서울 전체: 꼭대기 대비 가운데 ([\d.]+)%', SEOUL).group(1)); assert round(ALLV) == 104   # 대본 '꼭대기를 조금 넘었어요'
HIS = [i for i, (n, _) in enumerate(GU) if n in ('노원구', '도봉구', '강북구')]; assert len(HIS) == 3 and max(HIS) <= 3, HIS   # '가장 덜 돌아온 쪽에 몰려'
GUP = {'seed': 'ndg1gu', 'rows': [{'name': n, 'v': v} for n, v in GU], 'min': 70, 'max': 135, 'ticks': [80, 100, 120],
       'base': {'v': 100, 'text': '2021년 꼭대기 = 100%'}, 'all': {'v': ALLV, 'text': f'서울 전체 {ALLV:.0f}%', 'at': 0.55},
       'his': HIS, 'hiAt': 1.0, 'hiText': '도봉·노원·강북', 'growAt': 0.02}


def gu(idx):
    return S('mo', idx, part='gu', p=GUP, title='서울 25개 구 · 2021년 꼭대기 대비 요즘 가운데 값', sub=None,
             source='국토교통부 실거래 · 구마다 같은 단지·같은 면적 묶음 · 2026-07~11 가운데 값 ÷ 2021년 최고가 · 자체 계산', chapter='3. 2021년 꼭대기의 몇 %')


scenes = []
# 0 여는 질문 (0~6)
scenes += [broll('30975009', [0], '같은 주, 정반대 두 이야기', blur=SIGN), board('claims', [1, 2, 3]), board('question', [4, 5]), broll('29303349', [6], '내 단지 값 보는 법')]
# 1 노도강은 어떤 곳 (7~16)
# 11/30 PD A117(benchmark-loop·youtube-loop 16:46 지시, quality-gap-1130 ②1): 23·24·26행(voice 7·8·9 — 노도강 정의·동네 소개·㎡당 낮은 쪽) wav 뺌, 다시 녹음 없음.
#   정의는 지도 판 위 말 없는 자막 한 줄, ㎡당 자막(script 27행 [자막])은 그 판 아래 작은 줄(cap)로 남김 · 말은 29행(voice 10)부터 · 실사 30975009 한 컷도 같이 빠짐
A117_DEF = {'text': '노도강 = 노원·도봉·강북 · 서울 북동쪽 세 구', 'audio': None, 'frames': 105, 'i': None,
            'cap': '2026년 아파트 매매 ㎡당 가운데 값 · 서울 1,311만원 · 낮은 순 1 도봉 788만 · 3 강북 935만 · 6 노원 1,065만'}
_seoul3 = board('seoul3', []); _seoul3['lines'] = [A117_DEF]; _seoul3['frames'] = A117_DEF['frames']
USED.update({7, 8, 9})   # 뺀 줄 — '안 쓴 줄' 검사에 걸리지 않게
scenes += [silent_ask(1), _seoul3, board('count', [10, 11, 12]),
           broll('5611884', [13], '근거도 달랐다'), board('claims2', [14, 15, 16])]
# 2 거래는 정말 끊겼나 (17~37)
scenes += [silent_ask(2), broll('37600923', [17], '거래가 끊겼다?', blur=SIGN2), board('m2026', [18, 19, 20]), broll('37600923', [21], '여기까지만 보면', blur=SIGN2),
           board('years', [22, 23, 24]), broll('30975009', [25], '진짜 끊겼던 해', blur=SIGN), board('y2021', [26, 27, 28, 29, 30]),
           broll('12079562', [31], '가장 적던 달도'), board('vs', [32]), board('peaks', [33, 34]), broll('37600923', [35], '신고까지 시간이 걸린다', blur=SIGN2), board('lag', [36]),
           broll('7651886', [37], '어느 달과 비교했나')]
# 3 2021년 꼭대기의 몇 % (38~61)
scenes += [silent_ask(3), broll('5611884', [38], '정말 뚝뚝 떨어졌을까'), board('method', [39, 40, 41]), broll('9431584', [42], '꼭대기 한 건과 요즘 가운데'),
           dots([43, 44, 45, 46], dropAt=0.02, sortAt=0.5, **{'mid.at': 1.3, 'lowLine.at': NEVER, 'over.at': NEVER, 'under.at': NEVER}),
           broll('7651886', [47], '가장 깐깐하게 잰 숫자'), gu([48, 49]), broll('30975009', [50], '회복이 늦은 쪽', blur=SIGN),
           dots([51, 52, 53], dropAt=DONE, sortAt=DONE, **{'mid.at': DONE, 'lowLine.at': 0.4, 'over.at': 1.1, 'under.at': 2.15}),
           broll('29303349', [54], '같은 노원구 안에서도'), board('cards_a', [55, 56]), broll('5611884', [], None, quiet=30), board('cards_b', [57, 58]),
           broll('5611884', [59], '한두 건 우연이 아니다'), broll('12079562', [60, 61], '내 단지, 내 면적으로')]
# 4 신고가 350곳은 어디 (62~83)
scenes += [silent_ask(4), broll('35186773', [62, 63], '이제 신고가 이야기'), board('def', [64]), board('n350', [65, 66, 67]),
           broll('30975009', [68], '노원에서만', blur=SIGN), board('dong', [69, 70]), board('wolgye', [71]), broll('39618230', [72], '훨씬 높은 편'),
           board('top9', [73, 74, 75]), broll('9431584', [76], '한 건짜리가 아니다'), broll('7651886', [77, 78], '한 번만 넘어도'), broll('35186773', [79], '몇 건이 팔렸는지'), board('firstmonth', [80, 81, 82, 83])]
# 5 월계동에서 무슨 일이 (84~95)
scenes += [silent_ask(5), broll('39618230', [84, 85, 86], '왜 월계동일까'), board('seoulpr', [87, 88]), board('target', [89, 90, 91]),
           broll('37600923', [92], '집값 이유라고는 못 한다', blur=SIGN2), board('max3', [93, 94, 95])]
# 6 누구라면 (96~107)
scenes += [silent_ask(6), broll('7651886', [96], '집을 갖고 계시다면'), board('who2', [97]), board('cards_a', [98]), board('calc', [99, 100, 101, 102, 103]),
           broll('39618230', [104, 105], '사려고 보신다면'), board('target', [106]), broll('5611884', [107], '이번 자료 밖')]
# 7 함정과 직접 확인 (108~120)
scenes += [silent_ask(7), broll('30975009', [108], '걸리기 쉬운 함정', blur=SIGN), board('traps_1', [109]), board('traps_2', [110]), board('traps_3', [111]), board('traps_4', [112]), board('traps_5', [113]),
           broll('39618230', [114, 115], '한가운데를 보세요'), broll('5611884', [116], '직접 보는 법'), board('rt4', [117, 118]),
           broll('7651886', [119], '해제 거래는 빼고'), board('rt4', [120])]
# 8 끝 (121~126) — 끝 문장 뒤 숨 쉴 실사 3초(말 없음) → 다음 편 안내 + 최종 화면 20초
scenes += [silent_ask(8), board('summary', [121, 122]), broll('39618230', [123, 124], '지난 숫자로는 답 못 함'), board('summary', [125]),
           broll(END_CLIP, [], None, quiet=96),
           S('pic', [126], pic=END_PIC, license=f"Pexels {END_CLIP} 무료({CR[END_CLIP]['author'].strip()})" if END_CLIP in CR else '', baked=True, zoom=[1.0, 1.10], cx=30, cy=50)]   # 12/1 심사관 r40: 오른쪽 고층 동 덜고 하늘 넓게
scenes[-1]['frames'] += END_PAD
scenes[-1]['lines'].append(silent(END_PAD))

assert len(USED) == len(ALL), ('안 쓴 줄', [i for i in range(len(ALL)) if i not in USED])
order = [l['i'] for s in scenes for l in s['lines'] if l['i'] is not None]; assert order == sorted(order), '줄 순서'
# 움직이는 판 말 줄이 motion 재료의 줄과 같은지(점 그림 박자가 엉뚱한 말에 붙지 않게)
for t in [l['text'] for l in DOTS['lines']]: assert any(a['text'] == t for a in ALL[43:54]), ('점 그림 줄', t)
for s in scenes: assert s['kind'] != 'broll' or not re.search(r'\d', s['data']['say'] or ''), ('실사 say 숫자', s['data']['say'])
for s in scenes: assert s['kind'] != 'broll' or len(s['data']['say'] or '') <= 18, ('say 18자 넘음', s['data']['say'])
for a, b in zip(scenes, scenes[1:]):
    assert a['data'].get('pic') is None or a['data'].get('pic') != b['data'].get('pic'), ('같은 그림 연달아', a['data']['pic'])
    assert a['data'].get('src') is None or a['data'].get('src') != b['data'].get('src'), ('같은 클립 연달아', a['data']['src'])
    assert not (a['kind'] == b['kind'] == 'mo'), '움직이는 판 연달아'
short = []
for s in scenes:
    d = s['data']
    if '_need' in d:
        if d['_need'] > d['_have'] + 0.5: short.append((d['src'], d['_need'], d['_have']))
isboard = lambda s: (s['kind'] == 'pic' and '/board/' in s['data']['pic']) or s['kind'] in ('mo', 'ask')
long = [(s['data'].get('pic') or s['data'].get('part'), round(s['frames'] / FPS, 1)) for s in scenes[:-1] if isboard(s) and s['frames'] / FPS > 19.5]
runs, cur, rn = [], 0, []
for s in scenes[:-1]:
    if isboard(s): cur += s['frames']; rn.append(s['data'].get('pic') or s['data'].get('part') or s['kind'])
    else: runs.append((cur, rn)); cur, rn = 0, []
runs.append((cur, rn))
over = [(round(c / FPS, 1), r) for c, r in runs if c / FPS > 19.5]
tot = sum(s['frames'] for s in scenes) + TAIL
live = sum(s['frames'] for s in scenes if s['kind'] == 'broll' or (s['kind'] == 'pic' and '/board/' not in s['data']['pic']))
stat = (f'{tot / FPS:.1f}초 · 장면 {len(scenes)} · 실사 {live / tot * 100:.1f}% · 판 최장 {max(s["frames"] for s in scenes[:-1] if isboard(s)) / FPS:.1f}초'
        f' · 판 묶음 최장 {max(c for c, _ in runs) / FPS:.1f}초 · 실사 모자람 {short} · 20초 넘는 판 {long} · 19.5초 넘는 판 묶음 {over}')
if not os.path.exists(os.path.join(PUB, END_PIC)) and END_CLIP in CR and not CHECK:
    import imageio_ffmpeg
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-sseof', '-0.6', '-i', os.path.join(PUB, CR[END_CLIP]['file']),
                    '-frames:v', '1', '-q:v', '2', os.path.join(PUB, END_PIC)], check=True)
if CHECK or MISSING or short or long or over:
    print('NDG-1 배치 점검:', stat)
    print('아직 없는 것' if MISSING else '재료 다 있음', *sorted(set(MISSING)), sep='\n  ')
    sys.exit(0 if CHECK else 1)

for s in scenes:
    d = s['data']
    if 'from_' in d: d['from'] = d.pop('from_'); d.pop('_need'); d.pop('_have')
scenes[-1]['frames'] += TAIL
for s in scenes:
    for l in s['lines']: l.pop('i')

SKIP = {'audio', 'src', 'license', 'kind', 'from', 'side', 'pic', 'inset', 'zoom', 'cx', 'cy', 'baked', 'dark', 'badge', 'blur', 'x', 'part', 'seed', 'r', 'v', 'min', 'max', 'his'}


def strings(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if k in SKIP: continue
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            if not isinstance(v, (int, float)): yield from strings(v)
    elif isinstance(x, str): yield x


bad = []; nnum = 0
for s in scenes:
    for st in strings(s['data']):
        for d in re.findall(r'\d[\d,.]*', st):
            d = d.rstrip('.,'); nnum += 1
            if d not in SRCDOC: bad.append((st[:40], d))
assert not bad, bad

json.dump({'fps': FPS, 'scenes': scenes, 'badge': ''}, open(os.path.join(VID, 'ndg1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump([{'id': n, 'file': CR[n]['file'], 'used': USEDBG[n], 'desc_line': CR[n]['desc_line']} for n in sorted(USEDBG)],
          open(os.path.join(EP, 'bg_used.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# NDG1.tsx(H6.tsx 복사 + Mo에 bundle·gu) + Root.tsx 등록 — 처음 한 번만
tsx = os.path.join(VID, 'src', 'NDG1.tsx')
if not os.path.exists(tsx):
    src = open(os.path.join(VID, 'src', 'H6.tsx'), encoding='utf-8').read()
    src = src.replace('H6Props', 'NDG1Props').replace('h6Frames', 'ndg1Frames').replace('export const H6', 'export const NDG1')
    src = src.replace("import {GapBars} from './motion/GapBars';", "import {GapBars} from './motion/GapBars';\nimport {BundleDots} from './motion/BundleDots';\nimport {GuBars} from './motion/GuBars';", 1)
    src = src.replace("{d.part === 'deals' ?", "{d.part === 'bundle' ? <BundleDots {...d.p} beats={B} /> : d.part === 'gu' ? <GuBars {...d.p} beats={B} /> : d.part === 'deals' ?", 1)
    assert 'BundleDots {...d.p}' in src and "from './motion/GuBars'" in src
    open(tsx, 'w', encoding='utf-8').write('// NDG-1(노도강 실거래) 롱폼 화면 — 11/30 PD: H6.tsx 그대로 + Mo에 BundleDots(bundle)·GuBars(gu). props work/video/ndg1.json ← ep/NDG-1/ndg1props.py\n' + src)
root = os.path.join(VID, 'src', 'Root.tsx'); r = open(root, encoding='utf-8').read()
if "from './NDG1'" not in r:
    r = r.replace("import h6 from '../h6.json';", "import h6 from '../h6.json';\nimport {NDG1, NDG1Props, ndg1Frames} from './NDG1';\nimport ndg1 from '../ndg1.json';", 1)
    r = r.replace('  const hh6 = h6 as unknown as H6Props;', '  const hh6 = h6 as unknown as H6Props;\n  const nd1 = ndg1 as unknown as NDG1Props;', 1)
    i = r.index('<Composition id="H6"')
    r = r[:i] + ('<Composition id="NDG1" component={NDG1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={ndg1Frames(nd1)} fps={nd1.fps}\n'
                 '      width={1920} height={1080} defaultProps={nd1 as unknown as Record<string, unknown>}\n'
                 '      calculateMetadata={({props: pp}) => ({durationInFrames: ndg1Frames(pp as unknown as NDG1Props)})} />\n    ') + r[i:]
    assert "from './NDG1'" in r and 'const nd1' in r
    open(root, 'w', encoding='utf-8').write(r)
print(f'NDG-1 ndg1.json: {stat} · numcheck {nnum}덩이 불일치 0 · 다음: lfrender.py text → editor stamp → render')
