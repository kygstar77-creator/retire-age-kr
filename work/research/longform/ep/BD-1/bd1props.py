# BD-1 화면 재료 — script.md(v1.6, 129줄) + voice.json(Chirp 3 HD Charon 1.1) + board_list.md + shot_plan '# 실사 확정' → work/video/bd1.json (Remotion 'BD1' = SN1.tsx 틀)
#   py -3.12 work/research/longform/ep/BD-1/bd1props.py          # 재료가 다 있으면 bd1.json을 쓰고 Root.tsx에 BD1을 붙인다
#   py -3.12 work/research/longform/ep/BD-1/bd1props.py --check  # 무엇이 아직 없는지·길이·8분 바닥만 본다
# 12/8 13시 PD: sn1props.py 틀. 판 = visual 종이 판(bg/bd1/board/<이름>.png, board_list.md 1~29) ↔ Pexels 실사 7(shot_plan '# 실사 확정')
#   ↔ 장 카드 ChapterAsk(motion bd1_asks.json 1·2·3·3-1·4·4-1·5·6·7, 말 없이 2.5초) ↔ motion M1~M6(bd1_motion.json uses dongmap_on·dongmap_49·dongmap_color·dongmap_3color·flow3·flow3_window)
# 판 배치 = board_list.md '대본 행' → 그 행 바로 뒤 말 줄부터 다음 화면 지시 앞 말 줄까지. '?'→열림 판은 질문 말 줄에 _q, 숫자 말 줄부터 _a.
import json, os, re, sys, subprocess
sys.stdout.reconfigure(encoding='utf-8')
CHECK = '--check' in sys.argv
EP = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(EP, '..', '..', '..', '..'))
VID = os.path.join(WORK, 'video')
PUB = os.path.join(VID, 'public')
LOOP = os.path.join(WORK, 'research', 'longform', 'loop', 'slot1214b')
FPS, TAIL = 30, 75
GAP_TRIM = 3
END_PAD = 20 * 30 - TAIL
ASK_SILENT = 75
N = 129
SCRIPT = open(os.path.join(EP, 'script.md'), encoding='utf-8').read()
SRCDOC = SCRIPT + open(os.path.join(EP, 'research.md'), encoding='utf-8').read() + ''.join(
    open(os.path.join(LOOP, f), encoding='utf-8').read() for f in sorted(os.listdir(LOOP)) if f.startswith('calc_out_1216') and f.endswith('.txt')) \
    if os.path.isdir(LOOP) else SCRIPT
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
assert abs(V.get('speakingRate', 0) - 1.1) < 1e-9 and V['voice'] == 'ko-KR-Chirp3-HD-Charon'
VL = [l for s in V['sections'] for l in s['lines']]
SAY = [re.sub(r'^-\s*', '', s).strip() for s in SCRIPT.split('\n') if s.startswith('- ')]
assert len(SAY) == N, len(SAY)
HEADS = {}
for h in re.findall(r'^## \[([\d-]+)\.\s*(.+?)\]$', SCRIPT.split(chr(10) + '---' + chr(10))[0], re.M): HEADS[h[0]] = h[1].strip()
assert list(HEADS) == ['0', '1', '2', '3', '3-1', '4', '4-1', '5', '6', '7', '8'] and HEADS['8'] == '끝', HEADS
HEADS['8'] = '정리'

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
if stale: MISSING.append(f'녹음 없는 줄 {len(stale)}개(script v1.6 기준, editor 재서명 뒤 lfvoice retake) — ' + ','.join(map(str, stale)))
if len(VL) != N: MISSING.append(f'voice.json 줄 수 {len(VL)} ≠ {N} — v1.6 뺀 줄·바뀐 줄 반영(lfvoice) 뒤 다시')

CRF = os.path.join(PUB, 'bg', 'bd1', 'stock', 'credits.json')
CR = {str(c['id']): c for c in json.load(open(CRF, encoding='utf-8')) if c.get('used')} if os.path.exists(CRF) else {}
for c in CR.values():
    if not c['file'].startswith('bg/'): c['file'] = 'bg/bd1/stock/' + c['file']
# shot_plan '# 실사 확정'(PD 12/08 10:40, 20·50·85% 프레임 눈 검사 stock/sheet_picks.jpg)
ROLE = {
    'apt': 30975009,     # 12/9 PD: 41271642(유럽식 저층) 새 심사관 못함 → 한국 아파트 원경
    # 'apt' 옛:     # 0장 11행 중층 단지(겨울 오후)
    'paper': 7732805,    # 1장 29행 서류 위 손 — 영문 서식 글자 → 전체 blur
    'window': 28587785,  # 3장 82행 유리창에 비친 겨울 거리
    'plant': 41093332,   # 4-1장 159행 창가 화분·햇빛
    'phone': 853985,     # 5장 178행 휴대폰 넘기는 손
    'map': 38259256,     # 12/9 PD: 3010398(영문 미국 지도) 못함 → 강 건너 아파트 해 질 녘
    # 'map' 옛:      # 6장 203행 지도 보는 손 — 영문 지도 글자 → blur
    'dusk': 38259259,    # 12/9 PD: 8064155(외국 고층) 못함 → 빽빽한 아파트 해 질 녘
    # 'dusk' 옛:     # 8장 236행 해 질 녘 창마다 불 3초+ · 끝 그림
}
BLUR = {}
DIM, BIG, SOFT = {}, {}, {'paper': 14}   # 12/17 PD: 전체 흐림은 soft(px) — blur는 사각형 목록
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


ASKF = os.path.join(EP, 'motion_preview', 'bd1_asks.json')   # motion M7 12/8(장 카드 1~7 + 3-1·4-1, askprops.py 틀 — 글자는 script.md에서 assert)
ASK = json.load(open(ASKF, encoding='utf-8'))['asks'] if os.path.exists(ASKF) else None


def ask(ch, idx):
    if ASK is None or ch not in ASK: MISSING.append(f'장 카드 {ch} motion_preview/bd1_asks.json (motion)'); a = {'q': HEADS[ch]}
    else: a = dict(ASK[ch])
    assert a['q'] == HEADS[ch], ('장 카드 글자 ≠ 대본 장 제목', ch, a['q'], HEADS[ch])
    s = S('ask', idx, **a)
    if not idx: s['lines'].append(silent(ASK_SILENT)); s['frames'] += ASK_SILENT
    s['data']['n'] = f'{ch}장'; s['data']['head'] = HEADS[ch]; s['data']['end'] = s['frames']
    s['_ch'] = ch
    return s


BOARDS = []
BL = open(os.path.join(EP, 'board_list.md'), encoding='utf-8').read()


def board(f, idx, z=(1.0, 1.04)):
    BOARDS.append(f)
    base = f[:-2] if f.endswith(('_q', '_a')) else f
    assert re.search(r'\| ' + re.escape(base) + r'( |/|_q|_a)', BL) or f in BL, ('board_list.md에 없는 판', f)
    if not os.path.exists(os.path.join(PUB, 'bg', 'bd1', 'board', f + '.png')): MISSING.append(f'판 bg/bd1/board/{f}.png (visual, 시한 12/11 12:00)')
    return S('pic', idx, pic=f'bg/bd1/board/{f}.png', license='파이어맵 자체 제작 판(출처는 판 안)', baked=True, inset=0.80, dark=True, zoom=list(z), cx=50, cy=45)


MOF = os.path.join(EP, 'motion_preview', 'bd1_motion.json')   # motion M1~M6(시한 12/11 18:00) — 숫자는 motion 스크립트가 calc_out·script.md에서 assert
MO = json.load(open(MOF, encoding='utf-8'))['uses'] if os.path.exists(MOF) else {}


def mo(use, idx):
    u = MO.get(use)
    if u is None:
        MISSING.append(f'motion 쓰임 {use} (bd1_motion.json, 시한 12/11 18:00)'); return S('mo', idx, part='tiles', p={}, title='', sub=None, source='', chapter='')
    if u.get('lines_from') and SAY[idx[0]] != u['lines_from']: MISSING.append(f'motion {use} 첫 줄 어긋남: {SAY[idx[0]][:20]} ≠ {u["lines_from"][:20]}')
    p = json.loads(json.dumps(u['data']))
    s = S('mo', idx, part=u.get('part', 'dongmap'), p=p, title=u.get('title', ''), sub=None, source=u.get('source', ''), chapter='')
    p['end'] = s['frames']
    return s


USEDBG = {}


def broll(role, idx, say=None, frm=None, quiet=0):
    cid = str(ROLE[role])
    s = S('broll', idx, src=CR[cid]['file'] if cid in CR else f'bg/bd1/stock/{cid}.mp4',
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
    if frm is None: frm = 0 if k == 0 else min(max(0, h - sec), k * 3)
    s['data']['from_'] = int(frm * FPS); s['data']['_need'] = round(sec + frm, 1); s['data']['_have'] = h
    return s


R = lambda a, b: list(range(a, b + 1))
scenes = []
# 0 여는 질문 (0~6) — 첫 줄 통념 질문(C-37) 실사 → 통념 판 → 1만 8천 건
scenes += [broll('apt', [0], '선도지구, 정말 더 올랐나'), board('myth_q', [1, 2]), board('deals18k', R(3, 6))]
# 1 분당, 얼마나 올랐나 (7~20) — M1 동 지도 점 켜기 → 서류 실사 → M2 흐린 점 49 → M3 동 색칠
scenes += [ask('1', []), mo('dongmap_on', [7, 8, 9]), broll('paper', [10, 11], '평균 대신 가운데 값'), mo('dongmap_49', R(12, 15)), mo('dongmap_color', R(16, 20))]
# 2 선도지구가 뭔가 (21~32)
scenes += [ask('2', []), board('law_line', [21, 22, 23]), board('zone1_cards', R(24, 27)), board('zone2_cards', [28, 29, 30]), mo('dongmap_3color', [31, 32])]
# 3 뽑힌 단지가 더 올랐나 (33~53) — 답 첫 열림 first_a(C-38 2분 안), 손 동그라미는 판에 구움(79행 지시, visual)
scenes += [ask('3', []), board('cal_strip', [33]), board('pre_q', [34]), board('pre_a', [35, 36]), board('first_q', [37]), board('first_a', [38, 39]),
           broll('window', [40, 41], '그다음 해에는'), board('second_a', [42]), mo('flow3', [43, 44]), board('span_a', [45, 46, 47]),
           board('sameage_q', [48, 49]), board('sameage_a', R(50, 53))]
# 3-1 먼저 뽑힌 단지끼리도 (54~62)
scenes += [ask('3-1', []), board('p1_dots', [54, 55, 56]), board('p1_low_q', [57]), board('p1_low_a', [58]), board('won84_q', [59]), board('won84_a', [60, 61, 62])]
# 4 어디가 더 올랐나 (63~79) — 78~79 파크뷰 줄은 판 30 parkview(PD 12/8 13시 board_list에 더함)
scenes += [ask('4', []), board('p2_bars_q', [63]), board('p2_bars_a', [64, 65]), board('parktown_q', [66]), board('parktown_a', [67, 68, 69]),
           board('age_a', [70, 71, 72]), board('hansol456', R(73, 77)), board('parkview', [78, 79])]
# 4-1 집 크기에 따라 (80~88)
scenes += [ask('4-1', []), board('size_q', [80]), board('size_a', [81, 82]), broll('plant', [83], '오래된 단지만 다시'), board('size_old_a', [84]), board('size8', R(85, 88))]
# 5 발표 뒤 몇 달, 거래는 몇 건 (89~97)
scenes += [ask('5', []), board('deals_q', [89]), board('deals_a', R(90, 93)), broll('phone', [94, 95], '몇억 올랐다는 이야기'), board('ask_vs_real', [96, 97])]
# 6 누구라면 (98~111)
scenes += [ask('6', []), board('three_roads', [98, 99, 100]), board('cal2027', R(101, 107)), board('cal2027_dec', [108]), board('three_roads', [109, 110, 111])]
# 7 놓치기 쉬운 것 (112~122)
scenes += [ask('7', []), mo('flow3_window', R(112, 115)), board('two_traps_age', [116, 117]), board('two_traps_price', [118]), board('unfold_names', R(119, 122))]
# 8 끝 (123~128) — 정리 표 → 숨 쉴 실사 5초(말 없음) → 다음 편 안내 + 최종 화면 20초
scenes += [board('summary', R(123, 127)), broll('dusk', [], None, frm=0, quiet=150)]
dc = str(ROLE['dusk'])
END_PIC = 'bg/bd1/stock/dusk_end.jpg'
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
_bstat = sorted(((s['frames'] / FPS, s['data'].get('pic', s['kind'])) for s in scenes if s['kind'] == 'pic'), reverse=True)[:3]
stat = (f'{tot / FPS:.1f}초({tot / FPS / 60:.2f}분){" (녹음 없는 줄 어림 포함)" if stale else ""} · 장면 {len(scenes)} · 판 {len(set(BOARDS))}장 · 실사 {live / tot * 100:.1f}%'
        f' · 판·움직임 묶음 최장 {max(runs) / FPS:.1f}초(12/3 사장님: 참고만) · 가장 긴 판 {[(round(a, 1), b.split("/")[-1]) for a, b in _bstat]} · 실사 모자람 {short}')
if not CHECK: assert not short, stat
if tot / FPS < 480: MISSING.append(f'롱폼 8분 바닥 미달 {tot / FPS:.1f}초 — 말 {480 - tot / FPS:.0f}초 넘게 더 필요(youtube-loop 대본, 채우려 늘리기 금지)')
# --draft: 빠진 것이 '녹음'뿐일 때 화면 글자 뽑기용 bd1.json을 쓴다(12/17 PD — 대본·화면 글자를 editor가 한 번에). 렌더 전에는 --draft 없이 다시 돌릴 것
DRAFT = '--draft' in sys.argv and all(m.startswith(('녹음', 'voice.json')) for m in MISSING)
if CHECK or (MISSING and not DRAFT):
    print('BD-1 배치 점검:', stat)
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

SKIP = {'audio', 'src', 'license', 'kind', 'from', 'side', 'pic', 'inset', 'zoom', 'cx', 'cy', 'baked', 'dark', 'badge', 'blur', 'soft', 'hi', 'sayScale', 'x', 'part', 'seed', 'p', 'mark', 'layout', 'bare'}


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

CHS = ['1', '2', '3', '3-1', '4', '4-1', '5', '6', '7']
_st, _a = [], 0
for s in scenes:
    if s['kind'] == 'ask': _st.append(_a)
    _a += s['frames']
assert len(_st) == len(CHS), _st
_st8 = sum(s['frames'] for s in scenes[:next(k for k, s in enumerate(scenes) if s['data'].get('pic') == 'bg/bd1/board/summary.png')])
_hd = [[a - 15, a + s['frames']] for a, s in zip(_st, [x for x in scenes if x['kind'] == 'ask'])]
for s in scenes: s.pop('_ch', None)
# 12/17 PD: 장 띠 흰 글자는 어두운 바깥(판 inset)·실사에서만 — motion 종이 화면(mo)에선 흰 바탕 흰 글자였다
_dk, _t = [], 0
for s in scenes:
    if s['kind'] != 'mo': _dk.append([_t, _t + s['frames']])
    _t += s['frames']
strip = {'chapters': [{'n': k + 1, 'name': HEADS[c]} for k, c in enumerate(CHS + ['8'])], 'starts': _st + [_st8], 'total': len(CHS) + 1, 'topic': None,
         'side': 'right', 'dark': _dk, 'hide': _hd, 'top': 3, 'fs': 20}
json.dump({'fps': FPS, 'scenes': scenes, 'badge': '', 'strip': strip}, open(os.path.join(VID, 'bd1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump([{'id': n, 'file': CR[n]['file'], 'used': USEDBG[n], 'desc_line': CR[n].get('desc_line', '')} for n in sorted(USEDBG)],
          open(os.path.join(EP, 'bg_used.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
root = os.path.join(VID, 'src', 'Root.tsx'); r = open(root, encoding='utf-8').read()
if "from './BD1'" not in r:
    r = r.replace("import sn1 from '../sn1.json';", "import sn1 from '../sn1.json';\nimport {BD1, BD1Props, bd1Frames} from './BD1';\nimport bd1 from '../bd1.json';", 1)
    r = r.replace('  const sn1p = sn1 as unknown as SN1Props;', '  const sn1p = sn1 as unknown as SN1Props;\n  const bd1p = bd1 as unknown as BD1Props;', 1)
    i = r.index('<Composition id="SN1"')
    r = r[:i] + ('<Composition id="BD1" component={BD1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={bd1Frames(bd1p)} fps={bd1p.fps}\n'
                 '      width={1920} height={1080} defaultProps={bd1p as unknown as Record<string, unknown>}\n'
                 '      calculateMetadata={({props: pp}) => ({durationInFrames: bd1Frames(pp as unknown as BD1Props)})} />\n    ') + r[i:]
    assert "from './BD1'" in r and 'const bd1p' in r, 'Root.tsx 붙이기 실패'
    open(root, 'w', encoding='utf-8').write(r)
print(f'BD-1 bd1.json: {stat} · numcheck {nnum}덩이 불일치 0 · 다음: lfrender.py text → editor stamp → render')
