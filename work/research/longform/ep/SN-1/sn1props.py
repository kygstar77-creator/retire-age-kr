# SN-1 화면 재료 — script.md(v1.8, 144줄) + voice.json(Chirp 3 HD Charon 1.1) + shot_plan.md → work/video/sn1.json (Remotion 'SN1' = MD1.tsx + Mo에 MonthGrid)
#   py -3.12 work/research/longform/ep/SN-1/sn1props.py          # 재료가 다 있으면 sn1.json을 쓰고 Root.tsx에 SN1을 붙인다
#   py -3.12 work/research/longform/ep/SN-1/sn1props.py --check  # 무엇이 아직 없는지·길이·8분 바닥만 본다
# 12/7 01시 PD: md1props.py 틀. 판 = visual 종이 판(bg/sn1/board/<이름>.png, 목록 board_list.md) ↔ Pexels 실사 8(shot_plan '# 실사 확정')
#   ↔ 장 카드 ChapterAsk(motion sn1_asks.json 1~7, 모두 말 없이 2.5초) ↔ motion MonthGrid(sn1_grid.json uses open·fill·s27, two_grids·trap2는 있으면 씀)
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
N = 144
SCRIPT = open(os.path.join(EP, 'script.md'), encoding='utf-8').read()
SRCDOC = SCRIPT + ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in
                          ('calc_out_1203.txt', 'research.md'))
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
assert abs(V.get('speakingRate', 0) - 1.1) < 1e-9 and V['voice'] == 'ko-KR-Chirp3-HD-Charon'
VL = [l for s in V['sections'] for l in s['lines']]
SAY = [re.sub(r'^-\s*', '', s).strip() for s in SCRIPT.split('\n') if s.startswith('- ')]
assert len(SAY) == N, len(SAY)
HEADS = [re.sub(r'^\[?\d+\.\s*|\]$', '', h).strip() for h in re.findall(r'^## (.+)$', SCRIPT.split(chr(10) + '---' + chr(10))[0], re.M)]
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
if stale: MISSING.append(f'녹음 없는 줄 {len(stale)}개(script v1.8 기준, editor 서명 뒤 lfvoice make) — ' + ','.join(map(str, stale)))
if len(V['sections']) != 9 or len(VL) != N: MISSING.append(f'voice.json 줄 수 {len(VL)} ≠ {N} — 서명 뒤 다시 녹음')

CRF = os.path.join(PUB, 'bg', 'sn1', 'stock', 'credits.json')
CR = {str(c['id']): c for c in json.load(open(CRF, encoding='utf-8')) if c.get('used')} if os.path.exists(CRF) else {}
for c in CR.values():
    if not c['file'].startswith('bg/'): c['file'] = 'bg/sn1/stock/' + c['file']
# shot_plan '# 실사 확정'(PD 12/4 10:27, 15·50·85% 프레임 눈 검사 — 얼굴·간판·번호판 0)
ROLE = {
    'news': 27956814,    # 1장 식탁 신문·커피(4초)
    'coins': 34263260,   # 2장 유리병 동전
    'rain': 5197762,     # 3장 비 오는 창
    'memo': 7744341,     # 4장 주간 메모장 뜯기
    'bills': 5466779,    # 5장 지폐 세는 손
    'scale': 8431825,    # 6장 양팔 저울
    'calc': 5466763,     # 7장 계산기 두드리는 손
    'dusk': 8890683,     # 8장 해 질 녘 창가 3초+ · 끝 그림
}
BLUR, DIM, BIG, SOFT = {}, {}, {}, {}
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


ASKF = os.path.join(EP, 'motion_preview', 'sn1_asks.json')   # motion 요청 12/4 13시(장 카드 1~7, askprops.py 틀 — 글자는 script.md에서 assert)
ASK = json.load(open(ASKF, encoding='utf-8'))['asks'] if os.path.exists(ASKF) else None


def ask(ch, idx):
    if ASK is None: MISSING.append('장 카드 motion_preview/sn1_asks.json (motion)'); a = {'q': HEADS[ch]}
    else: a = ASK[str(ch)]
    s = S('ask', idx, **a)
    if not idx: s['lines'].append(silent(ASK_SILENT)); s['frames'] += ASK_SILENT
    s['data']['n'] = f'{ch}장'; s['data']['head'] = HEADS[ch]; s['data']['end'] = s['frames']
    return s


BOARDS = []


def board(f, idx, z=(1.0, 1.04)):
    BOARDS.append(f)
    if not os.path.exists(os.path.join(PUB, 'bg', 'sn1', 'board', f + '.png')): MISSING.append(f'판 bg/sn1/board/{f}.png (visual)')
    return S('pic', idx, pic=f'bg/sn1/board/{f}.png', license='파이어맵 자체 제작 판(출처는 판 안)', baked=True, inset=0.80, dark=True, zoom=list(z), cx=50, cy=45)


MOF = os.path.join(EP, 'motion_preview', 'sn1_grid.json')   # motion 12/4 12:34 — 숫자는 sn1motion.py가 calc_out_1202·script.md에서 assert
MO = json.load(open(MOF, encoding='utf-8'))['uses'] if os.path.exists(MOF) else {}


def mo(use, idx, fallback=None):
    u = MO.get(use)
    if u is None and fallback: return board(fallback, idx)
    if u is None:
        MISSING.append(f'motion 쓰임 {use}'); return S('mo', idx, part='tiles', p={}, title='', sub=None, source='', chapter='')
    if u.get('lines_from') and SAY[idx[0]] != u['lines_from']: MISSING.append(f'motion {use} 첫 줄 어긋남: {SAY[idx[0]][:20]} ≠ {u["lines_from"][:20]} (재녹음 뒤 sn1motion.py 다시)')
    p = json.loads(json.dumps(u['data']))
    s = S('mo', idx, part=u.get('part', 'grid'), p=p, title=u.get('title', ''), sub=None, source=u.get('source', ''), chapter='')
    p['end'] = s['frames']
    return s


USEDBG = {}


def broll(role, idx, say=None, frm=None, quiet=0):
    cid = str(ROLE[role])
    s = S('broll', idx, src=CR[cid]['file'] if cid in CR else f'bg/sn1/stock/{cid}.mp4',
          license=f"Pexels {cid} 무료({CR[cid]['author'].strip()})" if cid in CR else '', say=say, side='left', _role=role)
    if role in BLUR: s['data']['blur'] = BLUR[role]
    if role in SOFT: s['data']['soft'] = SOFT[role]
    if role in DIM: s['data']['dim'] = DIM[role]
    if role in BIG: s['data']['sayScale'], s['data']['hi'] = BIG[role]
    if quiet: s['lines'].append(silent(quiet)); s['frames'] += quiet
    h = have(cid)
    if h is None or cid not in CR: MISSING.append(f'실사 {role}(Pexels {cid} 파일·credits used)'); return s
    k = USEDBG.get(cid, 0); USEDBG[cid] = k + 1; h -= 0.5
    sec = s['frames'] / FPS
    if frm is None: frm = 0 if k == 0 else min(max(0, h - sec), k * 3)   # 같은 클립을 다시 쓰면 다른 구간
    s['data']['from_'] = int(frm * FPS); s['data']['_need'] = round(sec + frm, 1); s['data']['_have'] = h
    return s


scenes = []
# 0 여는 말 (0~6) — 첫 줄 질문(C-37), 격자 371칸이 켜짐(motion open)
scenes += [mo('open', [0, 1, 2, 3, 4, 5, 6])]
# 1 두 지수 (7~16)
scenes += [ask(1, []), broll('news', [7], '먼저 두 지수부터'), board('boxes500', [8, 9]), board('lines86', [10, 11]), board('valley', [12, 13]),
           board('price_only', [14, 15, 16])]
# 2 371번 전부 (17~37)
scenes += [ask(2, []), mo('fill', list(range(17, 27))), board('mult_q', [27]), board('mult_open', [28, 29]), broll('coins', [30], '양 끝을 보면'),
           board('best', [31, 32]), board('worst_q', [33]), board('worst_open', [34, 35, 36, 37])]
# 3 S&P500이 이긴 27번 (38~63)
scenes += [ask(3, []), mo('s27', list(range(38, 46))), board('valley9812', [46, 47, 48, 49, 50, 51]), board('y1997', [52, 53]),
           broll('rain', [54, 55], '댓글에 있던 질문'), board('table4_q', [56, 57]), board('table4', [58, 59]), board('jan2001', [60, 61, 62, 63])]
# 4 들고 있는 길이 (64~82)
scenes += [ask(4, []), broll('memo', [64], '더 짧게, 더 길게'), board('hold_q', [65, 66]), board('hold_5', [67]), board('hold_10', [68]), board('hold_15', [69]),
           board('hold_20', [70, 71, 72]), board('loss_table', [73, 74, 75]), board('loss_depth', [76, 77]), board('loss15', [78, 79, 80, 81, 82])]
# 5 원화로 (83~100)
scenes += [ask(5, []), broll('bills', [83, 84], '우리는 원화로 산다'), board('fx_formula', [85]), board('fx_bars', [86, 87, 88]), board('fx_rate', [89]),
           board('fx_krw', [90, 91]), mo('two_grids', [92, 93, 94], fallback='two_grids'), board('loss_fx', [95, 96, 97]), board('fx_flip', [98, 99, 100])]
# 6 하나만·반반 (101~117)
scenes += [ask(6, []), broll('scale', [101, 102], '하나만, 아니면 반반'), board('three_q', [103, 104, 105]), board('three_open', [106, 107]),
           board('three_loss', [108, 109]), board('three_2000', [110, 111]), board('three_between', [112, 113, 114]), board('my_period', [115, 116, 117])]
# 7 함정 (118~137)
scenes += [ask(7, []), broll('calc', [118], '걸리기 쉬운 세 곳'), board('trap1', [119, 120]), board('trap1_etf', [121, 122, 123, 124, 125]),
           board('trap1_fee', [126, 127, 128, 129, 130, 131]), mo('trap2', [132, 133, 134], fallback='trap2'), board('trap3', [135, 136, 137])]
# 8 끝 (138~143) — 정리 표 → 숨 쉴 실사 5초(말 없음) → 다음 편 안내 + 최종 화면 20초
scenes += [board('summary', [138, 139, 140, 141]), broll('dusk', [], None, frm=0, quiet=150)]
dc = str(ROLE['dusk'])
END_PIC = 'bg/sn1/stock/dusk_end.jpg'
scenes += [S('pic', [142, 143], pic=END_PIC, license=f"Pexels {dc} 무료({CR[dc]['author'].strip()})" if dc in CR else '', baked=True, zoom=[1.0, 1.10], cx=50, cy=50)]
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
    print('SN-1 배치 점검:', stat)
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
_st8 = sum(s['frames'] for s in scenes[:next(k for k, s in enumerate(scenes) if s['data'].get('pic') == 'bg/sn1/board/summary.png')])
_hd = [[a - 15, a + s['frames']] for a, s in zip(_st, [x for x in scenes if x['kind'] == 'ask'])]
strip = {'chapters': [{'n': c, 'name': HEADS[c]} for c in range(1, 9)], 'starts': _st + [_st8], 'total': 8, 'topic': None, 'side': 'right', 'dark': [[0, _a + 999]], 'hide': _hd, 'top': 3, 'fs': 20}
json.dump({'fps': FPS, 'scenes': scenes, 'badge': '', 'strip': strip}, open(os.path.join(VID, 'sn1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump([{'id': n, 'file': CR[n]['file'], 'used': USEDBG[n], 'desc_line': CR[n].get('desc_line', '')} for n in sorted(USEDBG)],
          open(os.path.join(EP, 'bg_used.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
root = os.path.join(VID, 'src', 'Root.tsx'); r = open(root, encoding='utf-8').read()
if "from './SN1'" not in r:
    r = r.replace("import md1 from '../md1.json';", "import md1 from '../md1.json';\nimport {SN1, SN1Props, sn1Frames} from './SN1';\nimport sn1 from '../sn1.json';", 1)
    r = r.replace('  const mm1 = md1 as unknown as MD1Props;', '  const mm1 = md1 as unknown as MD1Props;\n  const sn1p = sn1 as unknown as SN1Props;', 1)
    i = r.index('<Composition id="MD1"')
    r = r[:i] + ('<Composition id="SN1" component={SN1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={sn1Frames(sn1p)} fps={sn1p.fps}\n'
                 '      width={1920} height={1080} defaultProps={sn1p as unknown as Record<string, unknown>}\n'
                 '      calculateMetadata={({props: pp}) => ({durationInFrames: sn1Frames(pp as unknown as SN1Props)})} />\n    ') + r[i:]
    assert "from './SN1'" in r and 'const sn1p' in r, 'Root.tsx 붙이기 실패'
    open(root, 'w', encoding='utf-8').write(r)
print(f'SN-1 sn1.json: {stat} · numcheck {nnum}덩이 불일치 0 · 다음: lfrender.py text → editor stamp → render')
