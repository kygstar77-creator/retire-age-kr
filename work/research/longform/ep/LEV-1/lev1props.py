# LEV-1 화면 재료 — script.md v2.1(91줄) + voice.json(Chirp 3 HD Charon 1.1) + lev1data.py(판 글자·숫자) → work/video/lev1.json (Remotion 'LEV1' = BD1.tsx 틀 + parts/lev1kit.tsx)
# 12/18 v2.1: 옛 종이 판 PNG 22장(baked) → 'lb' 판 24장. 판 글자는 props 문자열이라 lfrender text가 본다. 판 배치는 script.md '(화면: …)' 지시 → 바로 뒤 말 줄부터.
#   py -3.12 work/research/longform/ep/LEV-1/lev1props.py          # 재료가 다 있으면 lev1.json을 쓰고 Root.tsx에 LEV1을 붙인다
#   py -3.12 work/research/longform/ep/LEV-1/lev1props.py --check  # 무엇이 아직 없는지·길이·8분 바닥만 본다
# 12/17 19시 PD: bd1props.py 틀. 판 = visual 종이 판(bg/lev1/board/<이름>.png 22장) ↔ Pexels 실사(bg/lev1/stock/<역할>.mp4, credits.json의 file로 찾음)
#   ↔ 장 카드(ask, cells 없으면 BD1.tsx 옛 카드 — motion asks json이 생기면 ASKF로 붙음). 판 배치는 script.md '(화면: …)' 지시 → 바로 뒤 말 줄부터.
import json, os, re, sys, subprocess
sys.stdout.reconfigure(encoding='utf-8')
CHECK = '--check' in sys.argv
OUTP = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None   # 12/19 --draft --out <파일>: 판 스틸·관문용 사본(lev1.json·bg_used·Root는 안 건드림)
EP = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(EP, '..', '..', '..', '..'))
VID = os.path.join(WORK, 'video')
PUB = os.path.join(VID, 'public')
FPS, TAIL = 30, 75
GAP_TRIM = 3
END_PAD = 20 * 30 - TAIL
ASK_SILENT = 75
N = 97
SCRIPT = open(os.path.join(EP, 'script.md'), encoding='utf-8').read()
SRCDOC = SCRIPT + open(os.path.join(EP, 'research.md'), encoding='utf-8').read()
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
assert abs(V.get('speakingRate', 0) - 1.1) < 1e-9 and V['voice'] == 'ko-KR-Chirp3-HD-Charon'
VL = [l for s in V['sections'] for l in s['lines']]
SAY = [re.sub(r'^-\s*', '', s).strip() for s in SCRIPT.split('\n') if s.startswith('- ')]
assert len(SAY) == N, len(SAY)
HEADS = {}
for h in re.findall(r'^## \[([\d-]+)\.\s*(.+?)\]$', SCRIPT, re.M): HEADS[h[0]] = h[1].strip()
assert list(HEADS) == [str(k) for k in range(9)] and HEADS['8'] == '끝', HEADS
sys.path.insert(0, EP)
from lev1data import B as LB, G as LG
SHOT = open(os.path.join(EP, 'shot_plan.md'), encoding='utf-8').read()

MISSING = []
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
if stale: MISSING.append(f'녹음 없는 줄 {len(stale)}개(editor 재서명 뒤 lfvoice retake) — ' + ','.join(map(str, stale)))
if len(VL) != N: MISSING.append(f'voice.json 줄 수 {len(VL)} ≠ {N}')

STK = os.path.join(PUB, 'bg', 'lev1', 'stock')
CRF = os.path.join(STK, 'credits.json')
CR = {}
if os.path.exists(CRF):
    for c in json.load(open(CRF, encoding='utf-8')):
        if not c.get('used'): continue
        f = c['file'] if c['file'].startswith('bg/') else 'bg/lev1/stock/' + c['file']
        c['file'] = f; CR[os.path.basename(f)] = c
# 역할 → shot_plan '파일' 칸 이름(실사 자리, motion 12/19 18:00). wet_road는 script 61행 지시(shot_plan 줄 없음 — 12/17 PD가 motion에 더해 달라 함)
ROLE = {'laptop': None, 'boat': 'coins_desk.mp4', 'office': 'crt_desk.mp4', 'wet_road': 'wet_road.mp4', 'calendar': 'calendar_flip.mp4',
        'stairs': 'stairs_down.mp4', 'phone': 'phone_lecture.mp4', 'plant': 'chart_screens.mp4', 'dawn': 'dawn_window.mp4'}
ROLE['laptop'] = 'open_desk.mp4'   # credits.json used(Pexels 7272375)
BLUR = {}
DIM, BIG, SOFT = {}, {}, {'phone': 10, 'calendar': 8}   # 화면 글자·날짜 흐림(shot_plan '글자 흐림')
FADED = {'office'}   # 3장 바랜 색(1990년대 말) — TallyBroll dim으로 대신, 필터는 motion이 파일에 구워 오면 뺀다
HAVE = {}


def have(fn):
    if fn in HAVE: return HAVE[fn]
    p = os.path.join(PUB, CR[fn]['file']) if fn in CR else None
    if not p or not os.path.exists(p): return None
    import cv2
    v = cv2.VideoCapture(p); HAVE[fn] = round(v.get(7) / v.get(5), 1); return HAVE[fn]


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


ASKF = os.path.join(EP, 'motion_preview', 'lev1_asks.json')
ASK = json.load(open(ASKF, encoding='utf-8'))['asks'] if os.path.exists(ASKF) else {}


def ask(ch, idx):
    # 12/18 gfxgate: 옛 장 카드(kind ask)는 막힌다 → gfx ask(질문 = 대본 장 제목, 'N장' 꼬리표 없음)
    s = S('gfx', idx, title=HEADS[ch], chart='ask'); s['ch'] = True   # 장 시작(값 없는 판의 ask 배치와 구별)
    if not idx: s['lines'].append(silent(ASK_SILENT)); s['frames'] += ASK_SILENT
    return s


BOARDS = []


def lb(name, idx):   # 12/18: 판 = parts/gfx GfxScene(kind gfx), 글자·숫자 = lev1data.G[name] · 손품만 B
    assert name not in BOARDS, ('같은 판 두 번', name); BOARDS.append(name)
    if name == 'sonpum': return S('lsp', idx, **LB[name])   # 손품 화면 = lev1kit LSonpum(옛 꼴 유지, 코디 12/18)
    s = S('gfx', idx, **json.loads(json.dumps(LG[name])))
    st = [sum(l['frames'] for l in s['lines'][:k]) for k in range(len(s['lines']))] or [0]
    for a in (s['data'].get('line') or {}).get('annots', []):   # 박자(몇 번째 줄 + late) → 장면 안 프레임(lev1kit useBeat과 같은 식)
        k = min(max(0, a['at']), len(st) - 1); a['at'] = st[k] + (4 if k > 0 else 8) + a.pop('late', 0)
    return s


USEDBG = {}


def broll(role, idx, say=None, frm=None, quiet=0):
    fn = ROLE[role]
    s = S('broll', idx, src=CR[fn]['file'] if fn in CR else f'bg/lev1/stock/{fn}',
          license=f"Pexels {CR[fn].get('id', '')} 무료({str(CR[fn].get('author', '')).strip()})" if fn in CR else '', say=say, side='left', _role=role)
    if role in BLUR: s['data']['blur'] = BLUR[role]
    if role in SOFT: s['data']['soft'] = SOFT[role]
    if role in DIM: s['data']['dim'] = DIM[role]
    if role in FADED: s['data']['dim'] = 0.35
    if role in BIG: s['data']['sayScale'], s['data']['hi'] = BIG[role]
    if quiet: s['lines'].append(silent(quiet)); s['frames'] += quiet
    h = have(fn)
    if h is None or fn not in CR: MISSING.append(f'실사 {role}(bg/lev1/stock/{fn} 파일 + credits.json used, motion 12/19 18:00)'); return s
    k = USEDBG.get(fn, 0); USEDBG[fn] = k + 1; h -= 0.5
    sec = s['frames'] / FPS
    if frm is None: frm = 0 if k == 0 else min(max(0, h - sec), k * 3)
    s['data']['from_'] = int(frm * FPS); s['data']['_need'] = round(sec + frm, 1); s['data']['_have'] = h
    return s


R = lambda a, b: list(range(a, b + 1))
scenes = []
# 0 여는 말 (0~7) — 첫 줄 질문 실사 → 이름 셋 → 238.1배 카드 → 1985년부터 흐름선
scenes += [broll('laptop', [0], 'TQQQ·QLD 오래 갖고 있으면'), lb('names', [1, 2]), lb('card238', [3, 4, 5]), lb('line1985', [6, 7])]
# 1 3배는 하루 단위로 움직인다 (8~20)
scenes += [ask('1', []), lb('eq1', R(8, 12)), lb('eq3', [13, 14]), broll('boat', [15], '매일 빠지는 비용'), lb('cost', [16]), lb('cost2', R(17, 20))]   # 12/19 막대 칸 납작 → 비용 숫자는 둘째 판
# 2 2010년부터 갖고 있었다면 (21~29) — 손품 화면(TQQQ 정보 칸)
scenes += [ask('2', []), lb('since2010', [21, 22, 23]), lb('sonpum', R(24, 29))]
# 3 고점에 샀다면 (30~45) — 원금의 29% 카드
scenes += [ask('3', []), broll('office', [30, 31], '닷컴 거품이 가장 컸던 때'), lb('peak2000', [32, 33]), lb('peak2000b', [34]), lb('peak2000c', R(35, 37)),   # 12/19 주석 겹침 → 말 줄마다 판   # 12/18 코디: 옛 판 9·10(card29) 한 장으로
           broll('wet_road', [38], '가장 최근 고점'), lb('peak2021', R(39, 42)), lb('peak2007', [43, 44]), lb('three', [45])]
# 4 거래일마다 샀다면 (46~61) — 73.6% 카드
scenes += [ask('4', []), broll('calendar', [46], '거래일마다 샀다면'), lb('note', [47]), lb('card736', R(48, 52)), lb('bands', [53, 54]), lb('bands2', [55]), lb('tworow', R(56, 61))]   # 12/19 글자 54px: 판 23 둘로(55줄 '2010년 뒤')
# 5 가장 크게 빠졌을 때, 그리고 QLD와 TQQQ (62~74)
scenes += [ask('5', []), lb('mdd', [62, 63, 64]), lb('under', [65, 66, 67]), broll('stairs', [68], '다른 지수였다면'), lb('dots', [69, 70]), lb('qlvtq', R(71, 74))]
# 6 사기 전에 정해진 것 (75~82)
scenes += [ask('6', []), broll('phone', [75], '해외 레버리지 ETF 거래 조건'), lb('rule', R(76, 79)), lb('rule1b', R(80, 82)), lb('rule2', R(83, 85)), lb('rule3', R(86, 88))]   # 12/19 글자 54px: 다섯 줄 판 둘을 넷으로
# 7 누구라면 (83~87)
scenes += [ask('7', []), lb('who', [89, 90, 91]), broll('plant', [92], '지난 숫자로 알 수 없는 것'), lb('check', [93])]
# 12/18 말 없는 hold 뺌(8분은 실제 내용으로 — 6장 제도 줄 6개 더함)
# 8 끝 (88~90) — 세 줄 표 → 새벽 실사 5초(말 없음) → 최종 화면 20초
scenes += [lb('summary', [94, 95, 96]), broll('dawn', [], None, frm=0, quiet=150)]
dfn = ROLE['dawn']
END_PIC = 'bg/lev1/stock/dawn_end.jpg'
scenes += [S('pic', [], pic=END_PIC, license=f"Pexels {CR[dfn].get('id', '')} 무료({str(CR[dfn].get('author', '')).strip()})" if dfn in CR else '', baked=True, zoom=[1.0, 1.10], cx=50, cy=50)]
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
    if s['kind'] in ('gfx', 'lsp') and not s.get('ch'): cur += s['frames']
    else: runs.append(cur); cur = 0
runs.append(cur)
tot = sum(s['frames'] for s in scenes) + TAIL
live = sum(s['frames'] for s in scenes if s['kind'] == 'broll' or s['kind'] == 'pic')
_bstat = sorted(((s['frames'] / FPS, BOARDS[k]) for k, s in enumerate(x for x in scenes if x['kind'] in ('gfx', 'lsp') and not x.get('ch'))), reverse=True)[:3]
stat = (f'{tot / FPS:.1f}초({tot / FPS / 60:.2f}분){" (녹음 없는 줄 어림 포함)" if stale else ""} · 장면 {len(scenes)} · 판 {len(set(BOARDS))}장 · 실사 {live / tot * 100:.1f}%'
        f' · 판 묶음 최장 {max(runs) / FPS:.1f}초(12/3 사장님: 참고만) · 가장 긴 판 {[(round(a, 1), b.split("/")[-1]) for a, b in _bstat]} · 실사 모자람 {short}')
if not CHECK: assert not short, stat
if tot / FPS < 480: MISSING.append(f'롱폼 8분 바닥 미달 {tot / FPS:.1f}초')
DRAFT = '--draft' in sys.argv and all(m.startswith(('녹음', 'voice.json', '실사')) for m in MISSING)   # 화면 글자 뽑기용(실사 빠져도) — 렌더 전 --draft 없이 다시
if CHECK or (MISSING and not DRAFT):
    print('LEV-1 배치 점검:', stat)
    print('아직 없는 것' if MISSING else '재료 다 있음', *sorted(set(MISSING)), sep='\n  ')
    sys.exit(0 if CHECK else 1)

if dfn in CR and not os.path.exists(os.path.join(PUB, END_PIC)):
    import imageio_ffmpeg
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-sseof', '-0.6', '-i', os.path.join(PUB, CR[dfn]['file']),
                    '-frames:v', '1', '-q:v', '2', os.path.join(PUB, END_PIC)], check=True)
for s in scenes:
    d = s['data']; d.pop('_role', None)
    if 'from_' in d: d['from'] = d.pop('from_'); d.pop('_need'); d.pop('_have')
scenes[-1]['frames'] += TAIL
for s in scenes:
    for l in s['lines']: l.pop('i')

SKIP = {'ticks', 'chart', 'tone', 'audio', 'src', 'license', 'kind', 'from', 'side', 'pic', 'inset', 'zoom', 'cx', 'cy', 'baked', 'dark', 'badge', 'blur', 'soft', 'hi', 'sayScale', 'x', 'part', 'seed', 'p', 'mark', 'layout', 'bare', 'dim', 'end'}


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

CHS = [str(k) for k in range(1, 8)]
_st, _a = [], 0
for s in scenes:
    if s.get('ch'): _st.append(_a)
    _a += s['frames']
assert len(_st) == len(CHS), _st
_st8 = sum(s['frames'] for s in scenes[:next(k for k, s in enumerate(scenes) if s['kind'] == 'gfx' and s['data'].get('title') == LG['summary']['title'])])
_hd = [[a - 15, a + s['frames']] for a, s in zip(_st, [x for x in scenes if x.get('ch')])]
_t = 0
for s in scenes:   # 12/18 디자인 채택: 그래프 판 위에는 장 꼬리표를 두지 않는다(tokens.md 금지 목록)
    if s['kind'] in ('gfx', 'lsp') and not s.get('ch'): _hd.append([_t, _t + s['frames']])
    _t += s['frames']
_dk, _t = [], 0
for s in scenes:
    if s['kind'] not in ('mo', 'gfx', 'lsp'): _dk.append([_t, _t + s['frames']])
    _t += s['frames']
strip = {'chapters': [{'n': k + 1, 'name': HEADS[c]} for k, c in enumerate(CHS + ['8'])], 'starts': _st + [_st8], 'total': len(CHS) + 1, 'topic': None,
         'side': 'right', 'dark': _dk, 'hide': _hd, 'top': 3, 'fs': 20}
json.dump({'fps': FPS, 'scenes': scenes, 'badge': '', 'strip': strip}, open(OUTP or os.path.join(VID, 'lev1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
if OUTP: print(f'LEV-1 사본 {OUTP}: {stat} · numcheck {nnum}덩이 불일치 0'); sys.exit(0)
if USEDBG:
    json.dump([{'id': CR[n].get('id'), 'file': CR[n]['file'], 'used': USEDBG[n], 'desc_line': CR[n].get('desc_line', '')} for n in sorted(USEDBG)],
              open(os.path.join(EP, 'bg_used.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
tsx = os.path.join(VID, 'src', 'LEV1.tsx')
if not os.path.exists(tsx):
    b = open(os.path.join(VID, 'src', 'BD1.tsx'), encoding='utf-8').read()
    b = '// LEV-1(TQQQ·QLD 오래 갖고 있으면) 롱폼 화면 — 12/17 PD: BD1.tsx 그대로(이름만). props work/video/lev1.json ← ep/LEV-1/lev1props.py\n' + \
        b.replace('BD1Props', 'LEV1Props').replace('bd1Frames', 'lev1Frames').replace('export const BD1:', 'export const LEV1:')
    open(tsx, 'w', encoding='utf-8').write(b)
root = os.path.join(VID, 'src', 'Root.tsx'); r = open(root, encoding='utf-8').read()
if "from './LEV1'" not in r:
    r = r.replace("import bd1 from '../bd1.json';", "import bd1 from '../bd1.json';\nimport {LEV1, LEV1Props, lev1Frames} from './LEV1';\nimport lev1 from '../lev1.json';", 1)
    r = r.replace('  const bd1p = bd1 as unknown as BD1Props;', '  const bd1p = bd1 as unknown as BD1Props;\n  const lev1p = lev1 as unknown as LEV1Props;', 1)
    i = r.index('<Composition id="BD1"')
    r = r[:i] + ('<Composition id="LEV1" component={LEV1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={lev1Frames(lev1p)} fps={lev1p.fps}\n'
                 '      width={1920} height={1080} defaultProps={lev1p as unknown as Record<string, unknown>}\n'
                 '      calculateMetadata={({props: pp}) => ({durationInFrames: lev1Frames(pp as unknown as LEV1Props)})} />\n    ') + r[i:]
    assert "from './LEV1'" in r and 'const lev1p' in r, 'Root.tsx 붙이기 실패'
    open(root, 'w', encoding='utf-8').write(r)
print(f'LEV-1 lev1.json: {stat} · numcheck {nnum}덩이 불일치 0 · 다음: lfrender.py text → editor stamp → render')
