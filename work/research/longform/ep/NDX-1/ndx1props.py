# NDX-1 화면 재료 — script.md(v1.6) + voice.json(Chirp 3 HD Charon 1.1, 127줄) + shot_plan.md '# 장면 계획' → work/video/ndx1.json (Remotion 'NDX1' = CC1.tsx + Mo에 DealDots)
#   py -3.12 work/research/longform/ep/NDX-1/ndx1props.py          # 재료가 다 있으면 ndx1.json을 쓰고 Root.tsx에 NDX1을 붙인다
#   py -3.12 work/research/longform/ep/NDX-1/ndx1props.py --check  # 무엇이 아직 없는지·길이·8분 바닥만 본다(아무것도 안 씀)
# 12/1 22시 PD(정기 22:1x): cc1props.py 틀. 판 = visual 종이 판(bg/ndx1/board/<이름>.png — 이름은 아래 board() 호출이 정본)
#   ↔ Pexels 실사 8개(bg/ndx1/stock/credits.json, ROLE) ↔ 장 카드 ChapterAsk(motion ndx1_asks.json 1~7) ↔ 점 그림 DealDots(motion ndx1_dots.json, 쓰임 intro·three·now)
#   실사 say는 숫자 없는 말만(18자 이하). 가상 인물 없음. 12/3 올리기 전 확인에서 '지금' 숫자가 바뀌면 판(now_line·krw_line·summary_*·점 그림)이 먼저 바뀌고 이 파일은 다시 돌리기만.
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
SRCDOC = SCRIPT + ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in
                          ('calc_out_1125.txt', 'calc2_out_1127.txt', 'calc3_out_1127.txt', 'calc4_out_1127.txt', 'research.md'))
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
ALL = [l for s in V['sections'] for l in s['lines']]
assert len(ALL) == 127, len(ALL)
assert abs(V.get('speakingRate', 0) - 1.1) < 1e-9 and V['voice'] == 'ko-KR-Chirp3-HD-Charon'
SAY = [re.sub(r'^-\s*', '', s).strip() for s in SCRIPT.split('\n') if s.startswith('- ')]
assert len(SAY) == 127, len(SAY)
HEADS = [re.sub(r'^\[?\d+\.\s*|\]$', '', h).strip() for h in re.findall(r'^## (.+)$', SCRIPT, re.M)]
assert len(HEADS) == 9 and HEADS[8] == '끝', HEADS
HEADS[8] = '정리'
FIRST = [0] + [sum(len(s['lines']) for s in V['sections'][:k]) for k in range(1, len(V['sections']))]
assert FIRST == [0, 7, 14, 39, 54, 79, 95, 106, 117], FIRST

MISSING = []
stale = [i for i in range(len(ALL)) if ALL[i]['text'].strip() != SAY[i]]
if stale: MISSING.append(f'녹음이 script.md와 다른 줄 {len(stale)}개 — 재녹음 먼저: ' + ','.join(map(str, stale)))

CRF = os.path.join(PUB, 'bg', 'ndx1', 'stock', 'credits.json')
CR = {str(c['id']): c for c in json.load(open(CRF, encoding='utf-8'))} if os.path.exists(CRF) else {}
for c in CR.values():
    if not c['file'].startswith('bg/'): c['file'] = 'bg/ndx1/stock/' + c['file']
# shot_plan '장면 계획' 실사 구상 → Pexels id (12/1 22:2x PD가 24개 중 고름, 3프레임 눈 확인 — 얼굴·상표·번호판 없음)
ROLE = {
    'window': 9902439,     # 창가에서 휴대폰을 쥔 두 손, 바깥 흐림 (0장 첫 줄·1장·4장 '아무도 모릅니다'·끝 '다음에 볼 날짜') — shot_plan 1장 경쟁 1·3·15
    'calendar': 8134590,   # 탁상 달력을 한 장씩 넘기는 손 6월→10월 (2장 날수) — 경쟁 11·12 · CC-1 CALENDAR와 같은 클립(다른 구간)
    'paper': 6975456,      # 신문 위에 펜으로 적는 나이 든 손, 바랜 색 (3장 닷컴·7장) — 경쟁 3·11
    'rain': 13292544,      # 빗방울 맺힌 창, 사람 없음 (4장 원화·6장 환율) — 경쟁 7
    'coin': 34282980,      # 유리병에 동전이 떨어짐, 사람 없음 (5장 매달 넣기) — 경쟁 5·7
    'notebook': 6326847,   # 공책에 펜으로 적는 나이 든 손 (2장 '하나 먼저'·6장 내 경우·끝 댓글) — 경쟁 2·4
    'hill': 36657225,      # 겨울 숲길을 걷는 뒷모습 (2장 '며칠'·7장 '끝이 아니었어요'·8장) — 경쟁 15·16
    'sunset': 15671645,    # 커튼을 열고 창밖을 보는 실루엣, 얼굴 어둠 (끝 숨 쉴 3초·끝 그림) — 경쟁 9·14
}
HAVE = {}


def cid_of(role):
    c = ROLE[role]
    return str(c) if c else None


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


ASK = json.load(open(os.path.join(EP, 'motion_preview', 'ndx1_asks.json'), encoding='utf-8'))['asks']   # motion 12/1 11:46(askprops.py가 script.md와 assert) — 1~7장, 8장은 정리 판


def ask(ch, idx):
    s = S('ask', idx, **ASK[str(ch)]); s['data']['n'] = f'{ch}장'; s['data']['head'] = HEADS[ch]; s['data']['end'] = s['frames']
    return s


def board(f, idx, z=(1.0, 1.04)):
    if not os.path.exists(os.path.join(PUB, 'bg', 'ndx1', 'board', f + '.png')): MISSING.append(f'판 bg/ndx1/board/{f}.png (visual)')
    return S('pic', idx, pic=f'bg/ndx1/board/{f}.png', license='파이어맵 자체 제작 판(출처는 판 안)', baked=True, inset=0.80, dark=True, zoom=list(z), cx=50, cy=45)


# 점 그림(motion 요청 12/1 18:28, 시한 12/2 18:00): motion_preview/ndx1_dots.json = {'title','source','chapter','data': DealDots props, 'uses': {'intro','three','now': 덮어쓸 props}}
DOTSF = os.path.join(EP, 'motion_preview', 'ndx1_dots.json')
DOTS = json.load(open(DOTSF, encoding='utf-8')) if os.path.exists(DOTSF) else None


def dots(use, idx):
    if DOTS is None:
        MISSING.append('점 그림 motion_preview/ndx1_dots.json (motion, 12/2 18:00)')
        return S('mo', idx, part='deals', p={}, title='', sub=None, source='', chapter='')
    p = json.loads(json.dumps(DOTS['data'])); p.update(DOTS.get('uses', {}).get(use, {}))
    # 판 제목 쓰임마다(editor 12/2 15:12 반려: 같은 제목 3장 = aitell A47) — 말은 대본 68·108행 그대로
    t = {'three': '1년을 넘긴 세 번', 'now': '지금과 비슷한 깊이 열 번'}.get(use, DOTS['title'])
    s = S('mo', idx, part='deals', p=p, title=t, sub=None, source=DOTS['source'], chapter=DOTS['chapter'])
    p['end'] = s['frames']
    return s


USEDBG = {}


def broll(role, idx, say=None, frm=None, quiet=0):
    cid = cid_of(role)
    s = S('broll', idx, src=CR[cid]['file'] if cid in CR else f'bg/ndx1/stock/{role}.mp4',
          license=f"Pexels {cid} 무료({CR[cid]['author'].strip()})" if cid in CR else '', say=say, side='left', _role=role)
    if quiet: s['lines'].append(silent(quiet)); s['frames'] += quiet
    h = have(cid) if cid else None
    if h is None or cid not in CR: MISSING.append(f'실사 {role}(Pexels id·파일·credits)'); return s
    k = USEDBG.get(cid, 0); USEDBG[cid] = k + 1; h -= 0.5
    sec = s['frames'] / FPS
    if frm is None: frm = 0 if k == 0 else min(max(0, h - sec), k * 3)   # 같은 클립을 다시 쓰면 다른 구간
    s['data']['from_'] = int(frm * FPS); s['data']['_need'] = round(sec + frm, 1); s['data']['_have'] = h
    return s


scenes = []
# 0 여는 말 (0~6) — 첫 줄은 인사 없이 질문 숫자(C-37), 점 그림 34점 + 주황 '지금' 점
scenes += [broll('window', [0], '고점에서 한때 이만큼'), dots('intro', [1, 2, 3]), broll('calendar', [4, 5], '깊게 빠졌던 몇 번'), broll('rain', [6], '원화로 세면 왜')]
# 1 지금 어디쯤 (7~13)
scenes += [ask(1, [7, 8]), board('now_line', [9, 10]), broll('window', [11], '장이 끝났을 때의 값'), board('formula', [12]), board('valley', [13])]
# 2 지난 35번 전부 (14~38)
scenes += [ask(2, [14, 15]), broll('calendar', [16], '한 번씩 찾아온 하락'), broll('notebook', [17, 18, 19], '하나 먼저 짚을게요'),
           board('40y', [20]), board('bars_depth', [21, 22, 23]), broll('hill', [24, 25], '되찾는 데는 며칠'),
           board('bars_days', [26, 27, 28, 29]), broll('calendar', [30, 31, 32], '보통 넉 달 안쪽'), dots('three', [33, 34, 35, 36, 37]),
           broll('paper', [38], '깊었어도 빨랐던 해')]
# 3 닷컴 15년 (39~53)
scenes += [ask(3, [39, 40]), broll('paper', [41, 42], '세 가지가 보여요'), board('dotcom', [43, 44, 45, 46]), broll('rain', [47], '긴 오르막 중간'),
           board('dotcom', [48, 49, 50], z=(1.04, 1.10)), broll('notebook', [51, 52], '배당이 빠진 지수'), broll('hill', [53], '여기서는 다루지 않아요')]
# 4 이번 하락은 표 어디에 (54~78)
scenes += [ask(4, [54]), dots('now', [55, 56, 57]), board('table10_1', [58, 59]), broll('window', [60, 61], '아직 아무도 모릅니다'),
           board('table8_1', [62, 63]), board('table8_2', [64, 65]), broll('rain', [66, 67], '원화로 세 보겠습니다'), board('krw_line', [68, 69, 70]),
           broll('window', [71], '원화로는 다른 날'), board('fx_bars', [72, 73, 74]), broll('calendar', [75], '말씀이 맞습니다'), board('krw_line', [76, 77, 78], z=(1.04, 1.10))]
# 5 매달 넣었다면 (79~94)
scenes += [ask(5, [79]), broll('coin', [80, 81], '매달 나눠 사는 사람'), board('two_books', [82, 83, 84, 85, 86]), broll('coin', [87, 88], '더 많이 샀기 때문'),
           board('dca_lines', [89, 90, 91]), broll('notebook', [92], '본전이 먼저 왔어요'), board('dca_lines', [93, 94], z=(1.04, 1.10))]
# 6 그래서, 내 경우는 (95~105)
scenes += [ask(6, [95]), broll('notebook', [96, 97], '처음 산 날'), board('my_formula', [98]), board('need_up', [99, 100, 101]),
           broll('window', [102], '고점 근처에 넣었다면'), broll('rain', [103], '환율도 같이'), board('two_paths', [104, 105])]
# 7 놓치기 쉬운 것 (106~116)
scenes += [ask(7, [106]), broll('hill', [107], '끝이 아니었어요'), board('twin_valley', [108, 109]), broll('paper', [110], '내 계좌와 다른 점'),
           board('price_vs_etf', [111, 112]), broll('calendar', [113], '종가로만 셌습니다'), board('day1987', [114, 115, 116])]
# 8 정리 (117~126) — 장 카드 없음(motion asks 1~7), 정리 판이 8장 시작 · 댓글 줄 뒤 숨 쉴 실사 5.7초(말 없음) → 다음 편 안내 + 최종 화면 20초
scenes += [board('summary_1', [117, 118]), broll('hill', [119], '지난 날수가 말하지 않는 것'[:13]), board('summary_2', [120, 121]),
           broll('window', [122, 123], '다음에 볼 날짜'), broll('notebook', [124, 125], '댓글로 남겨 주세요'), broll('sunset', [], None, quiet=180)]   # 12/1 PD: 말 합 477.8초 → 8분 바닥(A-15 중간 광고) 2.2초 모자람, 대본을 늘리지 않고 끝 숨 쉴 실사(규칙 '3초 이상')를 5.7초로 · 12/3 PD: v1.7 녹음 뒤 480.0초(바닥에 딱 걸림) → 6.0초(quiet 180)
END_PIC = 'bg/ndx1/stock/hill_end.jpg'   # 12/3 PD: sunset 끝 프레임(밝기 20)은 U5 8초에 걸림 → sunset_open(16.5초)은 U5 6.0초로 통과했지만 bgcheck 평평도 0.547(≥0.45)이라 '판'으로 세어 같은 판 24초(≤20)에 걸림 → hill 클립 9초(숲길 뒷모습, 평평도 0.005·밝기 104), 확대 1.0→1.10 모의 U5 최장 2.0초
pc = cid_of('hill')
scenes += [S('pic', [126], pic=END_PIC, license=f"Pexels {pc} 무료({CR[pc]['author'].strip()})" if pc in CR else '', baked=True, zoom=[1.0, 1.10], cx=50, cy=50)]
if pc not in CR: MISSING.append('실사 hill(끝 그림)')
scenes[-1]['frames'] += END_PAD
scenes[-1]['lines'].append({'text': '', 'audio': None, 'frames': END_PAD, 'cap': None, 'i': None})

assert USED == set(range(len(ALL))), ('안 쓴 줄', [i for i in range(len(ALL)) if i not in USED])
order = [l['i'] for s in scenes for l in s['lines'] if l['i'] is not None]; assert order == sorted(order), '줄 순서'
for s in scenes: assert s['kind'] != 'broll' or not re.search(r'\d', s['data']['say'] or ''), ('실사 say 숫자', s['data']['say'])
for s in scenes: assert s['kind'] != 'broll' or len(s['data']['say'] or '') <= 18, ('say 18자 넘음', s['data']['say'])
for a, b in zip(scenes, scenes[1:]):
    assert a['data'].get('pic') is None or a['data'].get('pic') != b['data'].get('pic'), ('같은 그림 연달아', a['data']['pic'])
    ra, rb = a['data'].get('_role'), b['data'].get('_role')
    assert ra is None or ra != rb, ('같은 실사 연달아', ra)
short = []
for s in scenes:
    d = s['data']
    if '_need' in d and d['_need'] > d['_have'] + 0.5: short.append((d['src'], d['_need'], d['_have']))
long = [(s['data'].get('pic'), round(s['frames'] / FPS, 1)) for s in scenes[:-1] if s['kind'] == 'pic' and s['frames'] / FPS > 19.5]
runs, cur = [], 0
for s in scenes[:-1]:
    if s['kind'] == 'pic' and '/board/' in s['data']['pic']: cur += s['frames']
    else: runs.append(cur); cur = 0
runs.append(cur)
tot = sum(s['frames'] for s in scenes) + TAIL
live = sum(s['frames'] for s in scenes if s['kind'] == 'broll' or (s['kind'] == 'pic' and '/board/' not in s['data']['pic']))
stat = (f'{tot / FPS:.1f}초({tot / FPS / 60:.2f}분) · 장면 {len(scenes)} · 실사 {live / tot * 100:.1f}% · 판 최장 {max(s["frames"] for s in scenes[:-1] if s["kind"] == "pic") / FPS:.1f}초'
        f' · 판 묶음 최장 {max(runs) / FPS:.1f}초 · 실사 모자람 {short} · 20초 넘는 판 {long}')
if not CHECK: assert not short and not long and max(runs) / FPS <= 19.5, stat
if tot / FPS < 480: MISSING.append(f'롱폼 8분 바닥 미달 {tot / FPS:.1f}초 — 말 {480 - tot / FPS:.0f}초 넘게 더 필요(youtube-loop 대본, 채우려 늘리기 금지)')
if CHECK or MISSING:
    print('NDX-1 배치 점검:', stat)
    print('아직 없는 것' if MISSING else '재료 다 있음', *sorted(set(MISSING)), sep='\n  ')
    sys.exit(0 if CHECK else 1)

if not os.path.exists(os.path.join(PUB, END_PIC)):
    import imageio_ffmpeg
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-sseof', '-0.6', '-i', os.path.join(PUB, CR[pc]['file']),
                    '-frames:v', '1', '-q:v', '2', os.path.join(PUB, END_PIC)], check=True)
for s in scenes:
    d = s['data']; d.pop('_role', None)
    if 'from_' in d: d['from'] = d.pop('from_'); d.pop('_need'); d.pop('_have')
scenes[-1]['frames'] += TAIL
for s in scenes:
    for l in s['lines']: l.pop('i')

SKIP = {'audio', 'src', 'license', 'kind', 'from', 'side', 'pic', 'inset', 'zoom', 'cx', 'cy', 'baked', 'dark', 'badge', 'blur', 'x', 'part', 'seed'}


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

# 상시 장 띠(SQ-1과 같은 방식, 장 이름 = 장 카드 q와 같은 HEADS) — 시작 = 장 카드(ask) 장면 첫 프레임, 전 구간 dark
_st, _a = [], 0
for s in scenes:
    if s['kind'] == 'ask': _st.append(_a)
    _a += s['frames']
_dk = [[0, _a + 999]]
assert len(_st) == 7, _st
_st8 = sum(s['frames'] for s in scenes[:next(k for k, s in enumerate(scenes) if s['data'].get('pic') == 'bg/ndx1/board/summary_1.png')])   # 8장 정리는 장 카드 없이 정리 판에서 시작
_hd = [[a - 15, a + s['frames']] for a, s in zip(_st, [x for x in scenes if x['kind'] == 'ask'])]   # 11/28 PD: ChapterAsk 구간(띠링 먼저 뜨는 12프레임 포함) 띠 숨김
strip = {'chapters': [{'n': c, 'name': HEADS[c]} for c in range(1, 9)], 'starts': _st + [_st8], 'total': 8, 'topic': None, 'side': 'right', 'dark': _dk, 'hide': _hd, 'top': 3, 'fs': 20}
json.dump({'fps': FPS, 'scenes': scenes, 'badge': '', 'strip': strip}, open(os.path.join(VID, 'ndx1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump([{'id': n, 'file': CR[n]['file'], 'used': USEDBG[n], 'desc_line': CR[n].get('desc_line', '')} for n in sorted(USEDBG)],
          open(os.path.join(EP, 'bg_used.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
tsx = os.path.join(VID, 'src', 'NDX1.tsx')
if not os.path.exists(tsx):
    src = open(os.path.join(VID, 'src', 'CC1.tsx'), encoding='utf-8').read()
    src = src.replace("import {EndFlip} from './motion/EndFlip';", "import {EndFlip} from './motion/EndFlip';\nimport {DealDots} from './motion/DealDots';", 1)
    src = src.replace("{d.part === 'ends' ?", "{d.part === 'deals' ? <DealDots {...d.p} beats={B} /> : d.part === 'ends' ?", 1)
    assert 'DealDots {...d.p}' in src and "from './motion/DealDots'" in src, 'NDX1.tsx DealDots 붙이기 실패'
    src = src.replace('CC1Props', 'NDX1Props').replace('cc1Frames', 'ndx1Frames').replace('export const CC1', 'export const NDX1')
    open(tsx, 'w', encoding='utf-8').write('// NDX-1(나스닥100 고점 회복 날수) 롱폼 화면 — 12/1 PD: CC1.tsx 그대로 + Mo에 DealDots(deals). props work/video/ndx1.json ← ep/NDX-1/ndx1props.py\n' + src)
root = os.path.join(VID, 'src', 'Root.tsx'); r = open(root, encoding='utf-8').read()
if "from './NDX1'" not in r:
    r = r.replace("import cc1 from '../cc1.json';", "import cc1 from '../cc1.json';\nimport {NDX1, NDX1Props, ndx1Frames} from './NDX1';\nimport ndx1 from '../ndx1.json';", 1)
    r = r.replace('  const ccq = cc1 as unknown as CC1Props;', '  const ccq = cc1 as unknown as CC1Props;\n  const nx1 = ndx1 as unknown as NDX1Props;', 1)
    i = r.index('<Composition id="CC1"')
    r = r[:i] + ('<Composition id="NDX1" component={NDX1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={ndx1Frames(nx1)} fps={nx1.fps}\n'
                 '      width={1920} height={1080} defaultProps={nx1 as unknown as Record<string, unknown>}\n'
                 '      calculateMetadata={({props: pp}) => ({durationInFrames: ndx1Frames(pp as unknown as NDX1Props)})} />\n    ') + r[i:]
    assert "from './NDX1'" in r and 'const nx1' in r, 'Root.tsx 붙이기 실패'
    open(root, 'w', encoding='utf-8').write(r)
print(f'NDX-1 ndx1.json: {stat} · numcheck {nnum}덩이 불일치 0 · 다음: lfrender.py text → editor stamp → render')
