# MD-1 화면 재료 — script.md(v1.7, 129줄) + voice.json(Chirp 3 HD Charon 1.1) + shot_plan.md → work/video/md1.json (Remotion 'MD1' = NDX1.tsx + Mo에 TileMap·StageLadder·RiseOver)
#   py -3.12 work/research/longform/ep/MD-1/md1props.py          # 재료가 다 있으면 md1.json을 쓰고 Root.tsx에 MD1을 붙인다
#   py -3.12 work/research/longform/ep/MD-1/md1props.py --check  # 무엇이 아직 없는지·길이(녹음 안 된 줄은 글자 수로 어림)·8분 바닥만 본다(아무것도 안 씀)
# 12/4 13시 PD(정기 13:1x): ndx1props.py 틀. 판 = visual 종이 판(bg/md1/board/<이름>.png — 이름은 아래 board() 호출이 정본, 목록은 board_list.md)
#   ↔ Pexels 실사 9개(bg/md1/stock/credits.json used, shot_plan '# 실사 확정') ↔ 장 카드 ChapterAsk(motion md1_asks.json 1~7)
#   ↔ motion 판 부품(md1_motion.json uses 7: tiles_q·tiles_lit·ladder_intro·tiles_up·rise_over·tiles_stage·ladder_move — 줄 묶음은 motion.md 표 그대로)
#   실사 say는 숫자 없는 말만(18자 이하). 가상 인물 없음. 장 카드 첫 줄이 다른 그림 몫이면 카드는 말 없이 2.5초(띠링).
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
ASK_SILENT = 75
N = 129
SCRIPT = open(os.path.join(EP, 'script.md'), encoding='utf-8').read()
SRCDOC = SCRIPT + ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in
                          ('calc_out_1201.txt', 'calc_out_1202.txt', 'gosi_1201.md', 'research.md'))
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
assert abs(V.get('speakingRate', 0) - 1.1) < 1e-9 and V['voice'] == 'ko-KR-Chirp3-HD-Charon'
VL = [l for s in V['sections'] for l in s['lines']]
SAY = [re.sub(r'^-\s*', '', s).strip() for s in SCRIPT.split('\n') if s.startswith('- ')]
assert len(SAY) == N, len(SAY)
HEADS = [re.sub(r'^\[?\d+\.\s*|\]$', '', h).strip() for h in re.findall(r'^## (.+)$', SCRIPT, re.M)]
assert len(HEADS) == 9 and HEADS[8] == '끝', HEADS
HEADS[8] = '정리'

MISSING = []
# 녹음: 줄 글자가 script.md와 같은 녹음만 쓴다. 없으면 --check에서 글자 수로 어림(지난 녹음 초/글자 평균)
BYTXT = {}
for l in VL:
    if l.get('audio') and os.path.exists(os.path.join(PUB, l['audio'])): BYTXT.setdefault(l['text'].strip(), l)
_rate = sum(l['sec'] for l in VL) / max(1, sum(len(re.sub(r'\s', '', l['text'])) for l in VL))
ALL, stale = [], []
for i, t in enumerate(SAY):
    l = BYTXT.get(t)
    if l is None:
        stale.append(i); sec = len(re.sub(r'\s', '', t)) * _rate
        l = {'text': t, 'audio': None, 'sec': sec, 'frames': int(sec * FPS) + 12}
    ALL.append(l)
if stale: MISSING.append(f'녹음 없는 줄 {len(stale)}개(script v1.7 기준, editor 서명 뒤 lfvoice make) — ' + ','.join(map(str, stale)))
if len(V['sections']) != 9 or len(VL) != N: MISSING.append(f'voice.json 줄 수 {len(VL)} ≠ {N} — 서명 뒤 다시 녹음')

CRF = os.path.join(PUB, 'bg', 'md1', 'stock', 'credits.json')
CR = {str(c['id']): c for c in json.load(open(CRF, encoding='utf-8')) if c.get('used')} if os.path.exists(CRF) else {}
for c in CR.values():
    if not c['file'].startswith('bg/'): c['file'] = 'bg/md1/stock/' + c['file']
# shot_plan '# 실사 확정'(PD 12/4 10:27, 15·50·85% 프레임 눈 검사 — 얼굴·간판·번호판 0)
ROLE = {
    'winter': 38259259,    # 0장 평지 고층 단지 원경(흐린 빛, 19초 뒤만 — 앞쪽은 경기장 보임) · 4장 · 8장 정리 뒤 (12/6 23시 30975009 산·빌라촌 → 교체)
    'walk': 34836711,      # 1장 단지 사이 산책로·낙엽 벤치, 사람 없음
    'street': 5914825,     # 2장 저녁 상가 거리, 불 켜진 창, 간판 글자 0
    'calc': 6185254,       # 3장 계산기·색연필, 손가락 하나 · 7장 실거래 찾기
    'ginkgo': 34465237,    # 3장 끝 은행나무 가지·겨울 하늘
    'papers': 7710596,     # 4장 서류철 넘기는 손(영어 글자 → blur)
    'living': 39969575,    # 5장 해 드는 거실 창가·빈 의자
    'mail': 6787193,       # 6장 식탁 우편물·봉투 여는 손
    'dusk': 37873585,      # 8장 해 질 녘 한국 중층 단지(고정 타임랩스, 노을→푸른 저녁, 숨 쉴 3초+·끝 그림) (12/6 23시 8064155 외국 도시 → 교체)
    'open': 37873585,      # 0장 여는 원경 — 같은 중층 구축 단지의 밝은 앞 구간(0~5초), 끝과 같은 단지로 여닫음 (12/7 PD: 38259259 새 고층·전체 흐림 → 심사관3 못함3)
}
BLUR = {'dusk': [{'x': 1617, 'y': 407, 'w': 40, 'h': 48}, {'x': 1580, 'y': 528, 'w': 22, 'h': 22}, {'x': 1590, 'y': 708, 'w': 22, 'h': 24}],   # 12/6 23시: 37873585 오른쪽 동 옆벽 동 번호 '17'·뒤 동 '1x' 둘(고정 카메라, 1920x1080 그대로) — 끝 그림 dusk_end.jpg에도 같은 칸 구워 넣음
        'papers': [{'x': 0, 'y': 520, 'w': 1020, 'h': 560}, {'x': 960, 'y': 420, 'w': 960, 'h': 660}]}   # 12/6 PD: TallyBroll blur는 사각형 목록(True면 ovcheck .map 오류) — 1366x720 cover 1.5배, 아래 펼친 책·오른쪽 검은 쪽 영어 글자
BLUR['open'] = BLUR['dusk']   # 같은 고정 카메라 — 동 번호 칸 같음
DIM = {'open': 0.72}
BIG = {'open': (1.5, '반으로')}   # 12/7 PD 심사관4 못함1: 큰 글 1.5배·'반으로'만 주황(경쟁 '심의 통과' 노랑 외곽선 크기 대비)   # 12/7 PD: 밝은 하늘 위 흰 큰 글 대비(심사관3 '바탕 없이 떠 있음')
SOFT = {'winter': 3}   # 12/6 PD: 38259259 드론이 움직여 동 번호(202·141 등)·브랜드 문양을 사각형으로 못 따라감 → 화면 전체 3px 흐림(TallyBroll soft)
HAVE = {}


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
    fr = l['frames'] - GAP_TRIM
    if l.get('audio'): assert fr >= int(l['sec'] * FPS + 0.999), ('소리가 잘림', i)
    return {'text': l['text'], 'audio': l.get('audio'), 'frames': fr, 'cap': None, 'i': i}


def silent(fr): return {'text': '', 'audio': None, 'frames': fr, 'cap': None, 'i': None}


def S(kind, idx, **data):
    ls = [L(i) for i in idx]
    return {'kind': kind, 'lines': ls, 'frames': sum(l['frames'] for l in ls), 'data': data}


ASKF = os.path.join(EP, 'motion_preview', 'md1_asks.json')   # motion 요청 12/4 13시(장 카드 1~7, askprops.py 틀 — 글자는 script.md에서 assert)
ASK = json.load(open(ASKF, encoding='utf-8'))['asks'] if os.path.exists(ASKF) else None


def ask(ch, idx):
    if ASK is None: MISSING.append('장 카드 motion_preview/md1_asks.json (motion)'); a = {'q': HEADS[ch]}
    else: a = ASK[str(ch)]
    s = S('ask', idx, **a)
    if not idx: s['lines'].append(silent(ASK_SILENT)); s['frames'] += ASK_SILENT
    s['data']['n'] = f'{ch}장'; s['data']['head'] = HEADS[ch]; s['data']['end'] = s['frames']
    return s


BOARDS = []


def board(f, idx, z=(1.0, 1.04)):
    BOARDS.append(f)
    if not os.path.exists(os.path.join(PUB, 'bg', 'md1', 'board', f + '.png')): MISSING.append(f'판 bg/md1/board/{f}.png (visual)')
    return S('pic', idx, pic=f'bg/md1/board/{f}.png', license='파이어맵 자체 제작 판(출처는 판 안)', baked=True, inset=0.80, dark=True, zoom=list(z), cx=50, cy=45)


MOF = os.path.join(EP, 'motion_preview', 'md1_motion.json')   # motion 12/4 12:34 — 숫자는 md1motion.py가 calc_out_1202·script.md에서 assert
MO = json.load(open(MOF, encoding='utf-8'))['uses'] if os.path.exists(MOF) else {}


def mo(use, idx):
    u = MO.get(use)
    if u is None:
        MISSING.append(f'motion 쓰임 {use}'); return S('mo', idx, part='tiles', p={}, title='', sub=None, source='', chapter='')
    if u.get('lines_from') and SAY[idx[0]] != u['lines_from']: MISSING.append(f'motion {use} 첫 줄 어긋남: {SAY[idx[0]][:20]} ≠ {u["lines_from"][:20]} (재녹음 뒤 md1motion.py 다시)')
    p = json.loads(json.dumps(u['data']))
    s = S('mo', idx, part=u['part'], p=p, title=u.get('title', ''), sub=None, source=u.get('source', ''), chapter='')
    p['end'] = s['frames']
    return s


USEDBG = {}


def broll(role, idx, say=None, frm=None, quiet=0):
    cid = str(ROLE[role])
    s = S('broll', idx, src=CR[cid]['file'] if cid in CR else f'bg/md1/stock/{cid}.mp4',
          license=f"Pexels {cid} 무료({CR[cid]['author'].strip()})" if cid in CR else '', say=say, side='left', _role=role)
    if role in BLUR: s['data']['blur'] = BLUR[role]
    if role in SOFT: s['data']['soft'] = SOFT[role]
    if role in DIM: s['data']['dim'] = DIM[role]
    if role in BIG: s['data']['sayScale'], s['data']['hi'] = BIG[role]
    s['data']['tag'] = '자료화면'   # 12/7 PD 심사관4 사실: 실제 목동인지 확인 안 되는 스톡 — 모든 실사 오른쪽 위에 작게
    if quiet: s['lines'].append(silent(quiet)); s['frames'] += quiet
    h = have(cid)
    if h is None or cid not in CR: MISSING.append(f'실사 {role}(Pexels {cid} 파일·credits used)'); return s
    k = USEDBG.get(cid, 0); USEDBG[cid] = k + 1; h -= 0.5
    sec = s['frames'] / FPS
    if frm is None: frm = 0 if k == 0 else min(max(0, h - sec), k * 3)   # 같은 클립을 다시 쓰면 다른 구간
    s['data']['from_'] = int(frm * FPS); s['data']['_need'] = round(sec + frm, 1); s['data']['_have'] = h
    return s


scenes = []
# 0 여는 질문 (0~6) — 첫 줄 인사 없이 거래 반(C-37), 답 숫자는 3장에서
scenes += [broll('open', [0], '거래가 거의 반으로', frm=0), board('bars_q', [1]), mo('tiles_q', [2, 3]), broll('calc', [4, 5, 6], '단계와 값을 같이')]
# 1 14개 단지는 어디까지 (7~30)
scenes += [ask(1, []), mo('tiles_lit', [7, 8, 9]), mo('ladder_intro', [10, 11, 12, 13]), board('consent70', [14]),
           board('ladder_three', [15, 16, 17]), board('six_first', [18, 19, 20, 21]), broll('walk', [22], '계단 첫 칸은 언제'),
           board('timeline', [23, 24, 25, 26]), board('timeline_dash', [27, 28]), board('trust8', [29, 30])]
# 2 1년 거래 (31~46)
scenes += [ask(2, []), broll('street', [31], '실제로 신고한 매매'), board('bars_805', [32]), board('bars_415', [33, 34]),
           board('monthly', [35, 36, 37, 38]), board('table14', [39, 40, 41]), broll('street', [42], '두 단지는 반대'),
           board('table14_37', [43, 44, 45]), broll('walk', [46], '조금 뒤에 다시')]
# 3 값 (47~63)
scenes += [ask(3, [47]), broll('calc', [48], '크기를 맞춰서'), board('formula', [49]), mo('tiles_up', [50, 51]), board('rise_bars', [52]),
           mo('rise_over', [53, 54, 55, 56]), board('rise_bars_ends', [57, 58, 59]), board('dots5', [60, 61]), broll('ginkgo', [62, 63], '짐작으로 채우지 않기')]
# 4 단계 vs 오름폭 (64~82)
scenes += [ask(4, [64]), board('two_rows', [65, 66, 67, 68, 69]), broll('papers', [70, 71], '법에 이런 조항이'),
           board('law39', [72, 73, 74, 75]), board('seoul25', [76]), mo('tiles_stage', [77, 78, 79]), broll('winter', [80, 81, 82], '원인으로 묶지 않기', frm=19)]
# 5 84㎡ 한 채 (83~97)
scenes += [ask(5, [83]), broll('living', [84], '흔히 부르는 크기'), board('cards84', [85, 86]), board('cards84_dots', [87, 88]),
           board('md14_84', [89, 90, 91, 92, 93, 94]), broll('ginkgo', [95, 96, 97], '공식 숫자를 못 찾음')]
# 6 처지별 (98~112)
scenes += [ask(6, [98]), board('three_ways', [99, 100, 101, 102]), broll('mail', [103, 104, 105, 106], '세 가지를 먼저'),
           board('exceptions', [107, 108, 109]), board('three_ways_rent', [110]), mo('ladder_move', [111, 112])]
# 7 함정 셋 (113~123)
scenes += [ask(7, []), board('trap1', [113, 114]), board('trap2', [115, 116, 117]), board('trap3', [118, 119]),
           broll('calc', [120], '실제로 팔린 값'), board('rt_steps', [121, 122, 123])]
# 8 정리 (124~128) — 장 카드 없음, 정리 표가 8장 시작 · 숨 쉴 실사 3초+(말 없음) → 다음 편 안내 + 최종 화면 20초
scenes += [board('summary', [124, 125]), broll('winter', [126, 127], '다음에 지켜볼 것', frm=26), broll('dusk', [], None, frm=11, quiet=150)]
dc = str(ROLE['dusk'])
END_PIC = 'bg/md1/stock/dusk_end.jpg'
scenes += [S('pic', [128], pic=END_PIC, license=f"Pexels {dc} 무료({CR[dc]['author'].strip()})" if dc in CR else '', baked=True, zoom=[1.0, 1.10], cx=50, cy=50)]
scenes[-1]['frames'] += END_PAD
scenes[-1]['lines'].append({'text': '', 'audio': None, 'frames': END_PAD, 'cap': None, 'i': None})

assert USED == set(range(N)), ('안 쓴 줄', [i for i in range(N) if i not in USED])
order = [l['i'] for s in scenes for l in s['lines'] if l['i'] is not None]; assert order == sorted(order), '줄 순서'
for s in scenes: assert s['kind'] != 'broll' or not re.search(r'\d', s['data']['say'] or ''), ('실사 say 숫자', s['data']['say'])
for s in scenes: assert s['kind'] != 'broll' or len(s['data']['say'] or '') <= 18, ('say 18자 넘음', s['data']['say'])
for a, b in zip(scenes, scenes[1:]):
    assert a['data'].get('pic') is None or a['data'].get('pic') != b['data'].get('pic'), ('같은 그림 연달아', a['data']['pic'])
    ra, rb = a['data'].get('_role'), b['data'].get('_role')
    assert ra is None or ra != rb, ('같은 실사 연달아', ra)
short = [(s['data']['src'], s['data']['_need'], s['data']['_have']) for s in scenes if '_need' in s['data'] and s['data']['_need'] > s['data']['_have'] + 0.5]
runs, cur = [], 0
for s in scenes[:-1]:
    if s['kind'] in ('pic', 'mo') and '/stock/' not in s['data'].get('pic', ''): cur += s['frames']
    else: runs.append(cur); cur = 0
runs.append(cur)
tot = sum(s['frames'] for s in scenes) + TAIL
live = sum(s['frames'] for s in scenes if s['kind'] == 'broll' or (s['kind'] == 'pic' and '/board/' not in s['data']['pic']))
stat = (f'{tot / FPS:.1f}초({tot / FPS / 60:.2f}분){" (녹음 없는 줄 어림 포함)" if stale else ""} · 장면 {len(scenes)} · 판 {len(set(BOARDS))}장 · 실사 {live / tot * 100:.1f}%'
        f' · 판·움직임 묶음 최장 {max(runs) / FPS:.1f}초(12/3 사장님: 참고만) · 실사 모자람 {short}')
if not CHECK: assert not short, stat
if tot / FPS < 480: MISSING.append(f'롱폼 8분 바닥 미달 {tot / FPS:.1f}초 — 말 {480 - tot / FPS:.0f}초 넘게 더 필요(youtube-loop 대본, 채우려 늘리기 금지)')
if CHECK or MISSING:
    print('MD-1 배치 점검:', stat)
    print('아직 없는 것' if MISSING else '재료 다 있음', *sorted(set(MISSING)), sep='\n  ')
    sys.exit(0 if CHECK else 1)

if not os.path.exists(os.path.join(PUB, END_PIC)):
    import imageio_ffmpeg
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-sseof', '-0.6', '-i', os.path.join(PUB, CR[dc]['file']),
                    '-frames:v', '1', '-q:v', '2', os.path.join(PUB, END_PIC)], check=True)
for s in scenes:
    d = s['data']; d.pop('_role', None)
    if 'from_' in d: d['from'] = d.pop('from_'); d.pop('_need'); d.pop('_have')
scenes[-1]['frames'] += TAIL
for s in scenes:
    for l in s['lines']: l.pop('i')

SKIP = {'audio', 'src', 'license', 'kind', 'from', 'side', 'pic', 'inset', 'zoom', 'cx', 'cy', 'baked', 'dark', 'badge', 'blur', 'soft', 'hi', 'sayScale', 'x', 'part', 'seed', 'p'}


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

_st, _a = [], 0
for s in scenes:
    if s['kind'] == 'ask': _st.append(_a)
    _a += s['frames']
assert len(_st) == 7, _st
_st8 = sum(s['frames'] for s in scenes[:next(k for k, s in enumerate(scenes) if s['data'].get('pic') == 'bg/md1/board/summary.png')])
_hd = [[a - 15, a + s['frames']] for a, s in zip(_st, [x for x in scenes if x['kind'] == 'ask'])]
# 12/7 PD 눈 확인: 움직이는 판(mo: tiles·ladder·rise)은 밝은 종이 바탕(오른쪽 위 밝기 239)인데 dark가 편 전체라 장 띠가 흰 글자로 안 보였다(50초 프레임) → mo 구간만 빼고 dark
_dk, _b = [], 0
for s in scenes:
    if s['kind'] != 'mo':
        if _dk and _dk[-1][1] == _b: _dk[-1][1] = _b + s['frames']
        else: _dk.append([_b, _b + s['frames']])
    _b += s['frames']
_dk[-1][1] += 999
strip = {'chapters': [{'n': c, 'name': HEADS[c]} for c in range(1, 9)], 'starts': _st + [_st8], 'total': 8, 'topic': None, 'side': 'right', 'dark': _dk, 'hide': _hd, 'top': 3, 'fs': 20}
json.dump({'fps': FPS, 'scenes': scenes, 'badge': '', 'strip': strip}, open(os.path.join(VID, 'md1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump([{'id': n, 'file': CR[n]['file'], 'used': USEDBG[n], 'desc_line': CR[n].get('desc_line', '')} for n in sorted(USEDBG)],
          open(os.path.join(EP, 'bg_used.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
root = os.path.join(VID, 'src', 'Root.tsx'); r = open(root, encoding='utf-8').read()
if "from './MD1'" not in r:
    r = r.replace("import ndx1 from '../ndx1.json';", "import ndx1 from '../ndx1.json';\nimport {MD1, MD1Props, md1Frames} from './MD1';\nimport md1 from '../md1.json';", 1)
    r = r.replace('  const nx1 = ndx1 as unknown as NDX1Props;', '  const nx1 = ndx1 as unknown as NDX1Props;\n  const mm1 = md1 as unknown as MD1Props;', 1)
    i = r.index('<Composition id="NDX1"')
    r = r[:i] + ('<Composition id="MD1" component={MD1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={md1Frames(mm1)} fps={mm1.fps}\n'
                 '      width={1920} height={1080} defaultProps={mm1 as unknown as Record<string, unknown>}\n'
                 '      calculateMetadata={({props: pp}) => ({durationInFrames: md1Frames(pp as unknown as MD1Props)})} />\n    ') + r[i:]
    assert "from './MD1'" in r and 'const mm1' in r, 'Root.tsx 붙이기 실패'
    open(root, 'w', encoding='utf-8').write(r)
print(f'MD-1 md1.json: {stat} · numcheck {nnum}덩이 불일치 0 · 다음: lfrender.py text → editor stamp → render')
