# BD-1 화면 재료 v3(12/18) — script.md v2.10(85줄, firemap-editor 서명) + voice.json(Chirp 3 HD Charon 1.1) → work/video/bd1.json (Remotion 'BD1')
#   py -3.12 work/research/longform/ep/BD-1/bd1props.py          # bd1.json을 쓴다
#   py -3.12 work/research/longform/ep/BD-1/bd1props.py --check  # 길이·8분 바닥·숫자 대조만
# 12/18 본 빌드(조정 담당 지시): 옛 종이 판 PNG·Pexels 실사를 모두 뺐다(다른 동네 실사 금지). 화면 = 숫자 카드(big·pair·rows, 글자는 전부 여기 props)
#   + motion 동 지도·흐름선(bd1_motion.json) + 지도 이동(tour) + 단지 손품 화면 3곳(sonpum: 시범현대·파크타운 서안·한솔 주공 4·5단지) + 쓸 수 있다고 확인한 사진 4장(check/photo_license_1218.md: p01·p02·p04·p09).
#   매물·호가·네이버 부동산 화면 없음(공인중개사법 제18조의2③). 지도: OpenFreeMap(OSM) — 출처 띠는 화면 아래(CreditBar).
# 옛 v1.6 빌더(종이 판·실사)는 bd1props.py.pre1218v3.
import json, os, re, sys, glob, math, subprocess, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
CHECK = '--check' in sys.argv
EP = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(EP, '..', '..', '..', '..'))
VID = os.path.join(WORK, 'video')
PUB = os.path.join(VID, 'public')
LOOP = os.path.join(WORK, 'research', 'longform', 'loop', 'slot1214b')
SMP = os.path.join(EP, 'sample_1218')
FPS, TAIL = 30, 75
GAP_TRIM = 3
END_PAD = 20 * 30 - TAIL
ASK_SILENT = 75
N = 85
SCRIPT = open(os.path.join(EP, 'script.md'), encoding='utf-8').read()
SRCDOC = SCRIPT + open(os.path.join(EP, 'research.md'), encoding='utf-8').read() + ''.join(
    open(os.path.join(LOOP, f), encoding='utf-8').read() for f in sorted(os.listdir(LOOP)) if f.startswith('calc_out_121') and f.endswith('.txt'))
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
assert abs(V.get('speakingRate', 0) - 1.1) < 1e-9 and V['voice'] == 'ko-KR-Chirp3-HD-Charon'
VL = [l for s in V['sections'] for l in s['lines']]
SAY = [re.sub(r'^-\s*', '', s).strip() for s in SCRIPT.split('\n') if s.startswith('- ')]
assert len(SAY) == N and len(VL) == N, (len(SAY), len(VL))
for i, (a, b) in enumerate(zip(SAY, VL)): assert a == b['text'].strip(), ('녹음 글자 ≠ 대본', i, a[:30], b['text'][:30])
for l in VL: assert l.get('audio') and os.path.exists(os.path.join(PUB, l['audio'])), ('녹음 파일 없음', l['text'][:30])
HEADS = dict(re.findall(r'^## \[([\d-]+)\.\s*(.+?)\]$', SCRIPT, re.M))
assert list(HEADS) == ['0', '1', '2', '3', '3-1', '4', '4-1', '5', '6', '7', '8'] and HEADS['8'] == '끝', HEADS
HEADS['8'] = '정리'
HEADS['6'] = '분당에 집이 있다면'   # 12/18 편집 검수 4: '누구라면'은 혼자 뜻이 안 됨, 장 카드 질문과 같게(script.md 머리는 편집 담당이 맞춤)

USED = set()


def L(i):
    assert i not in USED, ('두 번 씀', i); USED.add(i)
    l = VL[i]; fr = l['frames'] - GAP_TRIM
    assert fr >= int(l['sec'] * FPS + 0.999), ('소리가 잘림', i)
    return {'text': l['text'], 'audio': l['audio'], 'frames': fr, 'cap': None, 'i': i}


def silent(fr): return {'text': '', 'audio': None, 'frames': fr, 'cap': None, 'i': None}


def S(kind, idx, **data):
    ls = [L(i) for i in idx]
    return {'kind': kind, 'lines': ls, 'frames': sum(l['frames'] for l in ls), 'data': data}


def lstart(s, k): return sum(l['frames'] for l in s['lines'][:k])


ASK = json.load(open(os.path.join(EP, 'motion_preview', 'bd1_asks.json'), encoding='utf-8'))['asks']


# 12/18 편집: 대본은 장 질문을 소리 내어 묻지 않으므로 장 카드 제목은 물음표 없는 주제 꼴(aitell A87). gfx ask: 주제는 제목 자리, hint는 그 밑 한 줄. 'N장'은 오른쪽 위 장 띠(회색)가 보여 준다
QS = {'1': ('분당 전체가 얼마나 올랐는지', '146곳의 오른 폭 중간값, 발표 전 1년과 최근 1년'),
      '2': ('선도지구가 무엇인지', '노후계획도시 정비 및 지원에 관한 특별법'),
      '3': ('선도지구 단지가 더 올랐는지', '선도지구 단지와 선정되지 않은 단지, 해마다 오른 폭'),
      '3-1': ('선도지구 단지끼리도 달랐는지', '선도지구 12곳, 발표 전 1년과 최근 1년'),
      '4': ('어느 단지가 더 올랐는지', '추가 선정 단지, 같은 구역 안 단지, 아파트 나이'),
      '4-1': ('집 크기에 따라 달랐는지', '전용 60㎡ 이하, 60~85㎡, 85㎡ 넘음'),
      '5': ('발표 뒤 거래가 몇 건이었는지', '해제 뺀 매매 건수, 발표 뒤 첫해'),
      '6': ('분당에 집이 있다면 볼 것', '시장 흐름, 먼저 확인할 세 가지, 2027년 일정'),
      '7': ('놓치기 쉬운 것', '같은 자료, 다른 기간')}


def ask(ch):
    a = ASK[ch]; assert a['q'] == HEADS[ch], ('장 카드 글자 ≠ 대본 장 제목', ch, a['q'], HEADS[ch])
    q, hint = QS[ch]
    s = S('gfx', [], title=q, chart='ask', ask={'hint': hint}); s['lines'].append(silent(ASK_SILENT)); s['frames'] += ASK_SILENT
    s['_ch'] = ch
    return s


MO = json.load(open(os.path.join(EP, 'motion_preview', 'bd1_motion.json'), encoding='utf-8'))['uses']


def mo(use, idx, beats=None, edit=None, title=None):
    """beats: 줄 시작 대신 쓸 박자(장면 안 프레임 비율 0~1, 줄 수보다 박자가 많을 때) · edit: p를 고치는 함수(말과 안 맞는 큰 글 뺌)"""
    u = MO[use]; p = json.loads(json.dumps(u['data']))
    if edit: edit(p)
    s = S('mo', idx, part=u.get('part', 'dongmap'), p=p, title=title or u.get('title', ''), sub=None, source=u.get('source', ''), chapter='')
    p['end'] = s['frames']
    if beats: s['data']['beats'] = [int(round(b * s['frames'])) if isinstance(b, float) else lstart(s, b) for b in beats]
    return s


SRC_RT = '국토교통부 아파트 매매 실거래(성남시 분당구) · 해제 거래 뺌 · 단지별 ㎡당 중간값'
P1 = '2023-12~2024-11 → 2024-12~2025-11'   # 발표 뒤 첫해
P0 = '2022-12~2023-11 → 2023-12~2024-11'   # 발표 전 해
P2 = '2024-12~2025-11 → 2025-12~2026-11'   # 그다음 해
PA = '2023-12~2024-11 → 2025-12~2026-11'   # 발표 전 1년 → 최근 1년


def big(idx, title, v, s=None, c='accent', source='', rv_line=None):
    sc = S('big', idx, title=title, v=v, s=s, c=c, source=source, chapter='')
    if rv_line is not None: sc['data']['rv'] = lstart(sc, rv_line) + 6
    return sc


def pair(idx, title, v1, s1, v2, s2, c1='ink', c2='accent', source='', at2=None):
    sc = S('pair', idx, title=title, v1=v1, s1=s1, c1=c1, v2=v2, s2=s2, c2=c2, source=source, chapter='')
    if at2 is not None: sc['data']['at2'] = at2
    return sc


def rows(idx, title, rs, source='', hot=True):
    return S('rows', idx, title=title, rows=[list(r) for r in rs], source=source, chapter='', hot=hot)


# ── 12/18 채택안 gfx 부품(work/video/src/parts/gfx · tokens.md): 제목 = 결론 한 문장, 흰 바탕, 막대 0에서, 주황 하나 ──
GSRC = '국토교통부 아파트 매매 실거래, 성남시 분당구, 해제 거래 뺌, 단지별 ㎡당 중간값'


def bar(idx, title, sub, rs, mx, step, unit='%', source=GSRC, note=None):
    """rs: (이름, 작은 줄, 값, 값 글자, 주황?)"""
    rows_ = [{k: v for k, v in dict(name=n, sub=sb, v=v, label=lb, hl=h or None).items() if v is not None} for n, sb, v, lb, h in rs]
    b = {'rows': rows_, 'max': mx, 'step': step, 'unit': unit}
    if note: b['note'] = note
    return S('gfx', idx, title=title, sub=sub, source=source, chart='barh', barh=b)


def gline(use, idx, title, sub, annots=(), shade=None):
    u = MO[use]['data']; ser = u['series']; tone_ = ['acc', 'g1', 'g2']; dy = [-20, 20, 0]
    series = [{'name': u['names'][k], 'end': str(ser[k][-1]), 'pts': [[i, v] for i, v in enumerate(ser[k])], 'tone': tone_[k], 'dy': dy[k]} for k in (2, 1, 0)]
    ln = {'x': {'min': 0, 'max': len(u['q']) - 1, 'ticks': [{'t': i, 'label': q[:4]} for i, q in enumerate(u['q']) if q.endswith('Q1')]},
          'y': {'max': 3000, 'step': 1500, 'unit': '만원'}, 'series': series, 'annots': list(annots)}
    if shade: ln['shade'] = shade
    return S('gfx', idx, title=title, sub=sub, source='국토교통부 아파트 매매 실거래, 성남시 분당구, 해제 거래 뺌, 자체 계산', chart='line', line=ln)


def lst(idx, title, sub, rs, source, head=None, note=None, nameW=None):
    """rs: (이름, 값, 주황 1/0) 또는 (이름, [값, 값], 주황 칸 번호 또는 None) — 한 줄 안 주황은 값 하나만(12/18)"""
    rows_ = [{k: v for k, v in dict(name=n, value=v, hl=(h if isinstance(v, list) else (True if h else None))).items() if v is not None} for n, v, h in rs]
    l = {'rows': rows_}
    if head: l['head'] = head
    if note: l['note'] = note
    if nameW: l['nameW'] = nameW
    return S('gfx', idx, title=title, sub=sub, source=source, chart='list', list=l)


def none(idx, title, sub, value, label, source, hl=True):
    return S('gfx', idx, title=title, sub=sub, source=source, chart='none', none={'value': value, 'label': label, 'hl': hl})


# ── 사진(공공누리 제1유형 · check/photo_license_1218.md) → public/bg/bd1/photo/ 1920px ──
PHOTO = {'p01': ('p01_saetbyeol_aerial.jpg', '사진: 경기도(공공누리 제1유형)'), 'p02': ('p02_saetbyeol_wall.jpg', '사진: 경기도(공공누리 제1유형)'),
         'p04': ('p04_hansol5_jeongja.jpg', '사진: 성남시(공공누리 제1유형)'), 'p09': ('p09_yuldong_park.jpg', '사진: 성남시(공공누리 제1유형)'),
         # 12/19 실사 비중(bgcheck 9%→약 11.8%): p03 샛별마을(선도지구) 주차장 옹벽 · p05 정자동 일대(어느 건물이 느티마을인지 미확인 → 단지 이름 안 씀)
         'p03': ('p03_saetbyeol_parking.jpg', '사진: 경기도(공공누리 제1유형)'), 'p05': ('p05_neuti34_jeongja.jpg', '사진: 성남시(공공누리 제1유형)')}


def photo(key):
    f, lic = PHOTO[key]; rel = f'bg/bd1/photo/{f}'; dst = os.path.join(PUB, rel)
    if not os.path.exists(dst) and not CHECK:
        import imageio_ffmpeg
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-y', '-loglevel', 'error', '-i', os.path.join(SMP, 'photos', f), '-vf', 'scale=1920:-2', '-q:v', '2', dst], check=True)
    return rel, lic


def pic(key, idx, chip=None, zoom=(1.0, 1.08), cx=50, cy=45, quiet=0, place=None):
    rel, lic = photo(key)
    s = S('pic', idx, pic=rel, license=lic, zoom=list(zoom), cx=cx, cy=cy)
    if chip: s['data']['chip'] = chip
    if place: s['data']['place'] = place   # 12/19 장소 이름(54px) — 원 게시물이 장소를 밝힌 사진만
    if quiet: s['lines'].append(silent(quiet)); s['frames'] += quiet
    return s


# ── 지도 재료: OSM 경계·역(sample_1218/data, Overpass 2026-12-18) · 실거래 raw(loop/slot1214b, 해제 뺌) · K-apt(v3/data/kapt_pick.json) ──
D = lambda f: json.load(open(os.path.join(SMP, 'data', f), encoding='utf-8'))
ZON = {e['id']: e for e in D('osm_zones.json')['elements']}
POI = {e['id']: e for e in D('osm_poi.json')['elements']}
def ring(wid): return [[round(p['lon'], 6), round(p['lat'], 6)] for p in ZON[wid]['geometry']]
def cen(wids):
    pts = [p for w in wids for p in ring(w)]
    return [round(st.mean(p[0] for p in pts), 6), round(st.mean(p[1] for p in pts), 6)]
def node(nid): e = POI[nid]; return [e['lon'], e['lat']]
def hav(a, b):
    R = 6371000; la1, lo1, la2, lo2 = map(math.radians, (a[1], a[0], b[1], b[0]))
    return 2 * R * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))
def won(man):
    e, r = divmod(man, 10000)
    m = f'{r // 1000}천만 원' if r % 1000 == 0 else f'{r:,}만 원'   # 12/18 편집 검수 7: 판 24 막대·말과 같은 '14억 9천만 원' 꼴
    return (f'{e}억 {m}' if r else f'{e}억 원') if e else m


RAW = []
for f in sorted(glob.glob(os.path.join(LOOP, 'raw_pre', '*.json')) + glob.glob(os.path.join(LOOP, 'raw', '*.json'))):
    RAW += [r for r in json.load(open(f, encoding='utf-8')) if not str(r.get('cdealType') or '').strip()]
num = lambda s: int(str(s).replace(',', '').strip() or 0)
def deals(name, lo=84, hi=85):
    out = [{'ym': f"{r['dealYear']}-{int(r['dealMonth']):02d}", 'd': int(r['dealDay']), 'amt': num(r['dealAmount']), 'fl': int(r['floor']), 'ar': float(r['excluUseAr'])}
           for r in RAW if r['aptNm'] == name and lo <= float(r['excluUseAr']) < hi]
    return sorted(out, key=lambda x: (x['ym'], x['d']))
def recent(ds, ym):
    return [{'date': f"{int(x['ym'][5:])}월 {x['d']}일", 'fl': f"{x['fl']}층", 'amt': won(x['amt'])} for x in ds if x['ym'] == ym]
def ticks(lo, hi): return [v for v in range(0, hi + 1, 50000) if lo <= v <= hi]

KAPT = json.load(open(os.path.join(EP, 'v3', 'data', 'kapt_pick.json'), encoding='utf-8'))
def kapt(name):
    return next(v['b'] for v in KAPT.values() if v['b']['kaptName'] == name)
def used(b): u = b['kaptUsedate']; return f'{u[:4]}년 {int(u[4:6])}월'
CREDIT_SRC = '국토교통부 실거래 · 공동주택 단지 정보 · 단지 경계 OpenStreetMap'

# 시범현대(서현동) — way 476918936 · 서현역 node 6312484225
sb_ll = cen([476918936]); sb_st = node(6312484225); sb_d = deals('시범현대'); kb = kapt('시범현대아파트')
assert round(hav(sb_ll, sb_st), -1) == 920, hav(sb_ll, sb_st)
SB = {'name': '시범현대', 'addr': '서현동 · 중앙공원로 20', 'tag': '선도지구', 'll': sb_ll, 'poly': [ring(476918936)],
      'facts': [{'k': '사용승인', 'v': used(kb)}, {'k': '세대수', 'v': f"{int(kb['kaptdaCnt']):,}세대"}, {'k': '동 수', 'v': f"{kb['kaptDongCnt']}개 동"}, {'k': '서현역까지', 'v': '직선 920m'}],
      'station': {'name': '서현역', 'line': '수인·분당선', 'll': sb_st, 'distText': '직선 920m'},
      'schools': [{'name': '서현초', 'lng': 127.12733, 'lat': 37.381606}, {'name': '분당초', 'lng': 127.12954, 'lat': 37.378763}],
      'bubbles': [{'name': '시범현대 · 발표 전 1년 → 최근 1년', 'text': '+64.6%', 'll': [sb_ll[0], sb_ll[1] - 0.0012], 'main': True}],
      'chart': {'title': '전용 84㎡ 실거래', 'sub': '점 하나 = 거래 하나 · 점선 = 선도지구 발표', 'unit': '억', 'lo': 120000, 'hi': 250000, 'ticks': ticks(120000, 250000),
                'vline': {'ym': '2024-11', 'd': 27}, 'deals': [{'ym': x['ym'], 'd': x['d'], 'amt': x['amt']} for x in sb_d],
                'marks': [{'ym': '2024-08', 'd': 26, 'amt': 149000, 'label': won(149000)}, {'ym': '2026-03', 'd': 23, 'amt': 207000, 'label': won(207000)}]},
      'recent': {'title': '11월 전용 84㎡ 거래', 'rows': recent(sb_d, '2026-11')},
      'hi': [{'at': 0, 'key': 'f0'}, {'at': 1, 'key': 'f1'}, {'at': 2, 'key': 'f3'}, {'at': 3, 'key': 'recent'}], 'source': CREDIT_SRC}
assert [r['amt'] for r in SB['recent']['rows']] == ['22억 4,500만 원', '21억 8,500만 원'], SB['recent']
for m in SB['chart']['marks']: assert any(x['ym'] == m['ym'] and x['d'] == m['d'] and x['amt'] == m['amt'] for x in sb_d), m
# 12/19 손품 세 쪽(b8c5ba9): 이 장면 말 줄은 단지 사실 3줄 + 11월 거래 1줄이라 그래프 쪽(B)까지 넣으면 B·C가 2초씩만 보임.
#   B(84㎡ 실거래 점, 14억 9천만 → 20억 7천만)는 바로 앞 판(장면 25)과 같은 내용 → 이 장면에서는 빼고 A(사실) → C(11월 거래)만
SB.pop('chart')

# 파크타운 서안(수내동 52) — way 476887056 + 1376904947 · 수내역 node 6312484224 · 같은 구역 나머지 경계는 점선
sa_w = [476887056, 1376904947]; sa_ll = cen(sa_w); sa_st = node(6312484224); sa_d = deals('파크타운(서안)')
assert round(hav(sa_ll, sa_st), -1) == 1060, hav(sa_ll, sa_st)
pk_rest = [476875401, 476884854, 1376904946, 476909667]
sa_lo, sa_hi = (min(x['amt'] for x in sa_d) // 10000) * 10000 - 10000, (max(x['amt'] for x in sa_d) // 10000 + 1) * 10000 + 10000
sa_rec = recent(sa_d, '2026-11')
assert [r['amt'] for r in sa_rec] == ['23억 500만 원', '22억 3천만 원', '20억 원'], sa_rec
SA = {'name': '파크타운 서안', 'addr': '수내동 52 · 파크타운 구역', 'tag': '추가 선정', 'll': sa_ll, 'poly': [ring(w) for w in sa_w],
      'extra': [{'name': '파크타운 구역 다른 세 단지', 'poly': [ring(w) for w in pk_rest], 'll': cen(pk_rest)}],
      'facts': [{'k': '지은 해', 'v': '1993년'}, {'k': '구역', 'v': '파크타운(네 단지)'}, {'k': '오른 폭', 'v': '+55.1%'}, {'k': '수내역까지', 'v': '직선 1,060m'}],
      'station': {'name': '수내역', 'line': '수인·분당선', 'll': sa_st, 'distText': '직선 1,060m'},
      'bubbles': [{'name': '서안 · 발표 전 1년 → 최근 1년', 'text': '+55.1%', 'll': [sa_ll[0] + 0.0004, max(p[1] for w in sa_w for p in ring(w)) + 0.0002], 'main': True}],  # 12/18 스틸: 단지 가운데에 두면 '구역 다른 세 단지' 이름을 가림 → 단지 위
      'chart': {'title': '전용 84㎡ 실거래', 'sub': '점 하나 = 거래 하나 · 점선 = 추가 선정 발표', 'unit': '억', 'lo': sa_lo, 'hi': sa_hi, 'ticks': ticks(sa_lo, sa_hi),
                'vline': {'ym': '2026-09', 'd': 29}, 'deals': [{'ym': x['ym'], 'd': x['d'], 'amt': x['amt']} for x in sa_d],
                'marks': [dict(ym=x['ym'], d=x['d'], amt=x['amt'], label=won(x['amt'])) for x in sa_d if x['ym'] == '2026-11' and x['amt'] in (230500, 200000)]},
      'recent': {'title': '11월 전용 84㎡ 거래 세 건', 'rows': sa_rec},
      'hi': [{'at': 0, 'key': 'f0'}, {'at': 1, 'key': 'f3'}, {'at': 2, 'key': 'recent'}, {'at': 3, 'key': 'chart'}], 'source': CREDIT_SRC}

# 한솔마을 주공 4단지(정자동 102) — way 469030650 · 5단지 468719744 점선 · 정자역 node 5881432712
h4_ll = cen([469030650]); h5_ll = cen([468719744]); jz = node(5881432712); k4 = kapt('정자한솔마을주공4차')
assert round(hav(h4_ll, jz), -1) == 900, hav(h4_ll, jz)
h4_all = deals('한솔마을(4단지)(주공)', 0, 999)
assert len(h4_all) == 416 and max(x['ar'] for x in h4_all) < 43, (len(h4_all), max(x['ar'] for x in h4_all))
from collections import Counter
h4_ar = Counter(x['ar'] for x in h4_all)
h4_last = h4_all[-1]; assert (h4_last['ym'], h4_last['d'], h4_last['amt'], h4_last['ar']) == ('2026-11', 25, 112000, 41.85), h4_last
HS = {'name': '한솔마을 주공 4단지', 'addr': '정자동 · 선도지구도 추가 선정도 아님', 'tag': '선정 안 됨', 'll': h4_ll, 'poly': [ring(469030650)],
      'extra': [{'name': '주공 5단지 +76.8%', 'poly': [ring(468719744)], 'll': h5_ll}],
      'facts': [{'k': '사용승인', 'v': used(k4)}, {'k': '세대수', 'v': f"{int(k4['kaptdaCnt']):,}세대"}, {'k': '동 수', 'v': f"{k4['kaptDongCnt']}개 동"}, {'k': '정자역까지', 'v': '직선 900m'}],
      'station': {'name': '정자역', 'line': '수인·분당선 · 신분당선', 'll': jz, 'distText': '직선 900m'},
      'bubbles': [{'name': '4단지 · 발표 전 1년 → 최근 1년', 'text': '+81.5%', 'll': [h4_ll[0], h4_ll[1] - 0.0008], 'main': True}],
      'areas': {'title': '4년 거래 416건 · 전용 면적별', 'rows': [{'k': f'{a:g}㎡', 'n': f'{n}건', 'v': n} for a, n in sorted(h4_ar.items())]},
      'recent': {'title': '가장 최근 거래', 'rows': [{'date': '11월 25일', 'fl': f"{h4_last['fl']}층 · 41.85㎡", 'amt': won(112000)}]},
      'hi': [{'at': 0, 'key': 'f0'}, {'at': 1, 'key': 'f1'}, {'at': 2, 'key': 'f3'}, {'at': 3, 'key': 'areas'}, {'at': 5, 'key': 'recent'}, {'at': 6, 'key': 'x0'}],
      'source': CREDIT_SRC}
assert [r['n'] for r in HS['areas']['rows']] == ['150건', '63건', '128건', '75건'], HS['areas']

# 지도 이동: 선도지구 세 구역 → 추가 선정 다섯 구역(sample_1218/build_props.py 구역 → OSM way)
Z1 = [{'id': 'saet', 'name': '샛별마을', 'ways': [478610799, 472309885, 472294301, 478603024, 986882702]},
      {'id': 'yang', 'name': '양지마을', 'ways': [473595457, 473595458, 473594246, 473594245, 1376904945, 476859539, 476859540, 476859541]},
      {'id': 'sib2', 'name': '시범단지', 'ways': [469436302, 476918936]}]
Z2 = [{'id': 'imae1', 'name': '이매촌1', 'ways': [432327132, 432331806]}, {'id': 'sib1', 'name': '시범단지1', 'ways': [445054200, 438938503]},
      {'id': 'park', 'name': '파크타운', 'ways': [476875401, 476884854, 1376904946, 476887056, 1376904947, 476909667]},
      {'id': 'pureun', 'name': '푸른마을', 'ways': [476931356, 477264788, 478583024]}, {'id': 'hansol2', 'name': '한솔마을2', 'ways': [468782736, 471161344, 471497816]}]
for z in Z1 + Z2:
    ws = z.pop('ways'); z['polys'] = [ring(w) for w in ws]; z['lng'], z['lat'] = cen(ws)
TOUR = {'z1': Z1, 'z2': Z2, 'start': {'lng': 127.1215, 'lat': 37.3765, 'zoom': 12.9}, 'chips': ['선도지구 세 구역', '선도지구 세 구역', '선도지구 3구역 · 추가 선정 5구역'],
        'tag': '선도지구', 'legend': ['선도지구(2024년 11월)', '추가 선정(2026년 9월)'], 'note': '구역 경계: OpenStreetMap 단지 경계 · 구역: 국토교통부·성남시 발표'}

R = lambda a, b: list(range(a, b + 1))
scenes = []
# 0 여는 질문(0~4) — 첫 줄 통념(C-37) 위에 샛별마을 사진
scenes += [pic('p01', [0], chip=['선도지구가 되면', '집값이 더 오른다?'], cy=40),
           # 12/19 B: 숫자 판(none) → 실사. 말 줄과 같은 사실만(2024년 11월 말 첫 발표 · 국토교통부 보도자료 2024-11-27)
           pic('p03', [1], chip=['2024년 11월 말 첫 발표', '2년이 지났다'], place='분당 샛별마을'),   # 경기도 게시물 53648: 샛별마을 삼부아파트
           none([2, 3, 4], ['해마다 5건 이상 거래된', '분당 146개 단지를 비교했다'], '4년 동안 해제 거래를 뺀 매매 신고 17,946건', '146곳',
                '선도지구 12곳, 추가 선정 14곳, 선정되지 않은 단지 120곳', source='국토교통부 아파트 매매 실거래, 성남시 분당구, 2022-12~2026-11 계약, 해제 거래 뺌')]
# 1 분당, 얼마나 올랐나(5~10)
def _on(p): p['big'][1]['text'] = '+44.6%'; p['big'][1]['pre'] = '146곳 중간값'; p['big'][0]['at'] = 0.55; p['big'][1]['at'] = 1
def _49(p): p['steps'] = [s for s in p['steps'] if not s.get('mark1')]; p['big'] = p['big'][:1] + [p['big'][2]]; p['big'][1]['at'] = 2
def _col(p): p['open'] = p['open'][:2]; p['big'] = [{'at': 3, 'pre': '구미동 오른 폭은 대장동의', 'text': '4.2배', 'accent': True}]
scenes += [ask('1'), mo('dongmap_on', [5, 6, 7], edit=_on, title='146개 단지 모두 올랐고, 중간값은 44.6%였다'),
           mo('dongmap_49', [8], beats=[0.0, 0.3, 0.62], edit=_49, title='거래가 적어 뺀 48개 단지도 거의 다 올랐다'),
           mo('dongmap_color', [9, 10], beats=[0, 1, 0.78, 0.9], edit=_col, title='동네마다 오른 폭은 크게 달랐다')]
# 12/18 편집 검수 6: 동 지도 제목은 '·' 잇기 대신 그 장면 말의 결론 문장으로(큰 글 4.2배와 겹치지 않게 9번 줄 말)
# dongmap_color 박자: 0 = 9번 줄(색칠) · 1 = 10번 줄(구미동 열림) · 비율 박자는 장면 안 위치 — 아래에서 줄 시작 기준으로 다시 맞춤
_s = scenes[-1]; _a = lstart(_s, 1); _f = _s['frames']; _s['data']['beats'] = [0, _a, _a + int((_f - _a) * 0.4), _a + int((_f - _a) * 0.62)]
# 2 선도지구가 뭔가(11~14) — 지도 이동: 세 구역 → 추가 선정 다섯
def _3c(p): pass
# 12/19 A: 11줄(선도지구란)은 p05 실사, 지도 이동은 12줄(세 구역 이름)부터. Tour 박자는 [줄1·줄2·줄3 시작]이라 0프레임 빈 줄을 앞에 두어
#   b=[0, 0, 12줄 길이] — 첫 칩('분당 전체') 단계 없이 바로 세 구역으로 간다(소리 없음 · 길이 그대로)
_tour = S('tour', [12, 13], d=TOUR); _tour['lines'].insert(0, silent(0))
# p05: 원 게시물 102499 사진 설명 '정자동 느티마을 3·4단지 일대' · 사진 속 외벽 '느티마을 401'
scenes += [ask('2'), pic('p05', [11], chip=['정자동 일대']), _tour, mo('dongmap_3color', [14], beats=[0.0, 0.3, 0.7], title='146개 단지 중 선정되지 않은 단지가 120개다')]
# 3 선도지구 단지가 더 올랐나(15~30)
scenes += [ask('3'),
           bar([15, 16], ['발표 전 해에도', '선도지구 단지가 더 올랐다'], f'㎡당 실거래 중간값이 오른 폭, {P0}', [('선도지구 12곳', None, 9.6, '+9.6%', 1), ('선정되지 않은 120곳', None, 5.9, '+5.9%', 0)], 30, 10),
           bar([17], ['발표 뒤 첫해에는', '선도지구 단지가 24.7% 올랐다'], f'㎡당 실거래 중간값이 오른 폭, {P1}', [('선도지구 12곳', None, 24.7, '+24.7%', 1), ('선정되지 않은 120곳', None, 8.4, '+8.4%', 0)], 30, 10),
           none([18], ['발표 뒤 첫해 선도지구 단지의 오른 폭은', '선정되지 않은 단지의 2.9배였다'], ['㎡당 실거래 중간값이 오른 폭', P1], '2.9배', '선도지구 단지 +24.7%, 선정되지 않은 단지 +8.4%', source=GSRC),
           bar([19], ['그다음 해에는', '선정되지 않은 단지가 29.0% 올랐다'], f'㎡당 실거래 중간값이 오른 폭, {P2}', [('선도지구 12곳', None, 20.8, '+20.8%', 1), ('선정되지 않은 120곳', None, 29.0, '+29.0%', 0)], 30, 10),
           gline('flow3', [20], ['분기마다 봐도', '선도지구도 나머지도 다 올랐다'],   # 12/19 humanko: '세 묶음'은 사람 글에 거의 없음
                 '석 달마다 ㎡당 실거래 중간값(만원), 2023년 1분기~2026년 4분기',
                 annots=[{'t': 7, 'v': MO['flow3']['data']['series'][0][7], 'text': '선도지구 발표 2024년 11월', 'dx': -300, 'dy': 70, 'at': 20},   # 12/19 제목 두 줄로 그래프가 낮아져 주석을 선 아래 빈칸으로
                         {'t': 14, 'v': MO['flow3']['data']['series'][1][14], 'text': '추가 선정 2026년 9월', 'dx': -150, 'dy': 250, 'at': 50}]),
           bar([21], ['2년 동안', '선도지구 단지는 54.9% 올랐다'], f'㎡당 실거래 중간값이 오른 폭, {PA}', [('선도지구 12곳', None, 54.9, '+54.9%', 1), ('선정되지 않은 120곳', None, 43.4, '+43.4%', 0)], 60, 20),
           pic('p02', [22], chip=['1991~1994년', '선도지구 12곳을 지은 해']),
           bar([23], '같은 시기에 지은 아파트끼리는 비슷했다', ['1996년까지 지은 단지끼리, ㎡당 실거래 중간값이 오른 폭', PA], [('선도지구 단지', '1991~1994년, 12곳', 54.9, '+54.9%', 1), ('선정되지 않은 단지', '1996년까지, 72곳', 51.2, '+51.2%', 0)], 60, 20),
           bar([24], '발표 뒤 첫해는 선도지구 단지가 더 올랐다', ['1996년까지 지은 단지끼리, ㎡당 실거래 중간값이 오른 폭', P1], [('선도지구 단지', '1991~1994년, 12곳', 24.7, '+24.7%', 1), ('선정되지 않은 단지', '1996년까지, 72곳', 9.8, '+9.8%', 0)], 30, 10),
           lst([25, 26, 27], ['발표 뒤 첫해에 금리가 내렸고,', '그 뒤 분당은 규제지역이 됐다'], '기준금리와 분당 규제, 2024년 11월~2025년 10월',
               [('기준금리, 2025년 5월까지', '3.25% → 2.50%', 1), ('2025년 10월 16일 분당', '규제지역', 0),
                ('2025년 10월 20일 분당', '토지거래허가구역', 0), ('규제지역 주담대 LTV', '70% → 40%', 0)], nameW=760,
               source='한국은행 기준금리(ECOS 722Y001), 10.15 주택시장 안정화 대책(정책브리핑 2025-10-15)'),
           lst([28, 29, 30], ['그다음 해에는', '규제 속에서 금리가 다시 올랐다'], '기준금리와 토지거래허가구역 기한, 2026년',
               [('기준금리, 2026년 7·8·11월', '2.50% → 3.25%', 1), ('발표 뒤 첫해', '금리 내리던 해', 0),
                ('그다음 해', '규제 속 금리 오른 해', 0), ('토지거래허가구역 기한', '12월 31일, 연장 발표 없음', 0)], nameW=760,
               source='한국은행 기준금리(ECOS 722Y001, 2026-12-15 값 3.25%), 2026-12-18 기준 연장 발표 없음')]
# 3-1 선도지구 단지끼리도(31~37)
scenes += [ask('3-1'),
           bar([31, 32], ['선도지구 단지끼리도', '64.6%와 21.1%로 갈렸다'], ['선도지구 12곳 중 가장 많이 오른 곳과 가장 덜 오른 곳', f'㎡당 실거래 중간값이 오른 폭, {PA}'], [('서현동 시범현대', None, 64.6, '+64.6%', 1), ('가장 덜 오른 단지', None, 21.1, '+21.1%', 0)], 80, 40),
           bar([33], ['시범현대 84㎡, 14억 9천만 원에서', '20억 7천만 원에 팔렸다'], '서현동 시범현대 전용 84㎡ 실거래 금액', [('2024년 8월, 발표 전', None, 14.9, '14억 9천만 원', 0), ('2026년 3월, 최근', None, 20.7, '20억 7천만 원', 1)], 30, 15, unit='억', source='국토교통부 아파트 매매 실거래, 해제 거래 뺌'),
           S('sonpum', R(34, 37), d=SB)]
# 4 어디가 더 올랐나(38~55)
scenes += [ask('4'),
           bar([38], ['추가 선정 14곳은', '최근 1년에 31.1% 올랐다'], '추가 선정 14곳, ㎡당 실거래 중간값이 오른 폭, 해마다', [('발표 전 해', None, 7.1, '+7.1%', 0), ('발표 뒤 첫해', None, 10.4, '+10.4%', 0), ('최근 1년', None, 31.1, '+31.1%', 1)], 40, 20),
           # 12/19 글자 54px: 막대 3줄에 기간 sub·note가 안 들어가 판을 나눔 — 39줄(발표가 올가을이라 발표 뒤 가격은 아직 모름)에 기간·발표일
           lst([39], ['추가 선정 발표가 올가을이라', '발표 뒤 가격은 아직 모른다'], '오른 폭을 잰 기간', [('발표 전 해', '2023-12~2024-11', 0), ('발표 뒤 첫해', '2024-12~2025-11', 0), ('최근 1년', '2025-12~2026-11', 1)],
               note='추가 선정 발표는 2026년 9월 29일', source=GSRC),
           bar([40], ['파크타운 구역에서는', '서안이 55.1%로 가장 많이 올랐다'], [f'파크타운 구역 네 단지, {PA}', '다른 세 단지 중 가장 낮은 곳은 +30.4%'], [('파크타운 서안', None, 55.1, '+55.1%', 1), ('다른 세 단지 중 1위', None, 48.0, '+48.0%', 0)], 60, 20),
           S('sonpum', R(41, 44), d=SA),
           # 12/19 글자 54px: 막대 4줄 + note가 안 들어가 판을 나눔 — 45줄 막대, 46줄(오른 폭은 81.5%) 카드에 note 내용
           bar([45], '한솔마을 주공 4단지가 가장 많이 올랐다', f'해마다 20건 넘게 거래된 단지, {PA}',
                [('한솔마을 주공 4단지', None, 81.5, '+81.5%', 1), ('한솔마을 주공 5단지', None, 76.8, '+76.8%', 0), ('무지개마을 12단지', None, 76.8, '+76.8%', 0), ('한솔마을 주공 6단지', None, 73.9, '+73.9%', 0)], 100, 50),
           none([46], ['한솔마을 주공 4단지와 5단지는', '선도지구도 추가 선정 단지도 아니다'], '해마다 20건 넘게 거래된 단지 중 가장 많이 오른 곳', '+81.5%', '한솔마을 주공 4단지', source=GSRC),
           pic('p04', [47], chip=['+76.8%', '한솔마을 주공 5단지']),
           S('sonpum', R(48, 54), d=HS),
           bar([55], ['1996년까지 지은 단지는', '50.3% 올랐다'], f'지은 해에 따라, {PA}', [('1996년까지 98곳', None, 50.3, '+50.3%', 1), ('1997년 이후 48곳', None, 26.6, '+26.6%', 0)], 60, 20)]
# 4-1 집 크기에 따라(56~58)
scenes += [ask('4-1'),
           bar([56], ['작은 집일수록', '더 올랐다'], f'146곳, 집 크기별, {PA}', [('전용 60㎡ 이하', None, 60.2, '+60.2%', 1), ('60~85㎡', None, 46.0, '+46.0%', 0), ('85㎡ 넘음', None, 29.8, '+29.8%', 0)], 80, 40),
           bar([57], ['1996년까지 지은 단지만 봐도', '작은 집이 더 올랐다'], f'1996년까지 지은 단지, 크기별, {PA}', [('전용 60㎡ 이하', None, 62.0, '+62.0%', 1), ('60~85㎡', None, 47.9, '+47.9%', 0), ('85㎡ 넘음', None, 33.5, '+33.5%', 0)], 80, 40),
           bar([58], ['작은 집과 큰 집이 같이 있는 8곳,', '모두 작은 집이 더 올랐다'], f'8곳 중간값, {PA}', [('전용 60㎡ 이하', None, 68.5, '+68.5%', 1), ('85㎡ 넘음', None, 32.7, '+32.7%', 0)], 80, 40)]
# 12/19 편집 판정(humanko_ok_pending editor '고쳐야 함(화면)' 6건): 장면 10·40·42·56 글자를 편집 제안 문장으로
# 5 발표 뒤 몇 달, 거래는 몇 건(59~62)
scenes += [ask('5'),
           bar([59, 60], ['발표 뒤 첫해에는', '선정되지 않은 단지의 거래가 더 늘었다'], [f'해제 뺀 매매 건수가 늘어난 폭, {P1}', '선도지구 373건 → 473건, 선정 안 됨 3,173건 → 4,750건'], [('선도지구 단지', None, 26.8, '+26.8%', 1), ('선정되지 않은 단지', None, 49.7, '+49.7%', 0)], 60, 20, source='국토교통부 아파트 매매 실거래, 해제 거래 뺌'),
           none([61, 62], ['추가 선정 단지는 발표 뒤', '거래가 가장 많은 단지도 20건뿐이다'], '2026년 10~11월 계약 신고분, 11월분은 아직 신고 기한 안', '20건', '추가 선정 단지 중 가장 많은 곳',
                source='국토교통부 아파트 매매 실거래, 해제 거래 뺌')]
# 6 누구라면(63~73)
scenes += [ask('6'),
           lst([63, 64], ['파이어맵 신호등 노란 칸,', '1년 뒤에도 올라 있던 달이 70%였다'], '지금 칸, 2008년 1월~2026년 10월 달마다',
               [('서울 아파트 가격 흐름', '오름', 0), ('은행 주택대출 증가 속도', '느려짐', 0), ('1년 뒤에도 올라 있던 달', '70%', 1)],
               source='KB 서울 아파트 매매지수(ECOS 901Y062), 주택관련 가계대출(ECOS 151Y005)'),
           lst([65, 66, 67], ['2010년 초와 2021년 말', '고점 바로 앞에도 이 칸이었다'], '파이어맵 신호등 노란 칸에 들어간 때',
               [('2010년 초 고점 앞', '이 칸', 0), ('2021년 말 고점 앞', '이 칸', 0), ('이 칸에 들어간 횟수', '6번', 1)],
               source='파이어맵 부동산 신호등 백테스트, 구간 6개 중 2010-02와 2021-12가 고점 직전'),
           lst([68], ['분당에 집이 있다면', '세 가지를 먼저 확인한다'], '투자 권유 아님, 선정은 성남시 평가 결과에 따름',
               [('사업 계획 확정 시기', '구역 일정', 0), ('직접 들어가 살 수 있는지', '토지거래허가', 0), ('대출이 얼마나 나오는지', '대출 한도', 0)],
               source='비전성남 2026-11-25, 10.15 주택시장 안정화 대책(정책브리핑 2025-10-15)'),
           lst([69, 70, 71], ['성남시는 2027년 특별정비구역', '일정을 이미 발표했다'], '2027년, 봄 평가 뒤 여름 주민 동의서',
               [('자문 신청', '2월 22~26일', 0), ('평가 제안, 새 구역은 동의서도', '4월 15~16일', 0), ('평가 결과', '5월 21일', 1), ('본안, 주민 동의서', '6월 1일~7월 30일', 0)],
               nameW=760, source='비전성남 2026-11-25'),
           lst([72, 73], ['추가 선정 단지는', '12월 구역 지정 고시부터 확인한다'], '공고문은 성남시 누리집에',
               [('공고문', '성남시 누리집 일반공고, 새소식', 0), ('추가 선정 구역', '12월 지정 고시 여부', 1)], source='비전성남 2026-09-29, 2026-11-25')]
# 7 놓치기 쉬운 것(74~81)
_w = MO['flow3_window']['data']['series'][2]; _w11 = round(_w[11] / 3 + _w[12] * 2 / 3)   # 2025-12(최근 1년 시작) 선정 안 됨 선의 값 — 칸 시작을 짚는 점 자리만
# 12/19 글자 54px: 부제 3줄이면 그래프 칸이 190px로 눌려 판을 나눔 — 74줄(최근 1년만) · 75줄(발표 전 1년부터)
scenes += [ask('7'), gline('flow3_window', [74], ['최근 1년만 보면', '선도지구가 덜 올랐다'], ['석 달마다 ㎡당 실거래 중간값(만원), 2023년 1분기~2026년 4분기', '최근 1년은 선도지구 +20.8%, 선정 안 됨 +29.0%'],
                 annots=[{'t': 11.667, 'v': _w11, 'text': '최근 1년', 'dx': 0, 'dy': 130, 'at': 20}], shade={'from': 11.667, 'to': 15.667}),
           gline('flow3_window', [75], ['같은 자료도 기간에 따라', '더 오른 쪽이 달라진다'], ['석 달마다 ㎡당 실거래 중간값(만원), 2023년 1분기~2026년 4분기', '발표 전 1년부터는 선도지구 +54.9%, 선정 안 됨 +43.4%'],
                 shade={'from': 3.667, 'to': 15.667, 'label': '발표 전 1년부터'}),
           lst([76, 77], ['선도지구 장안타운 건영 3차와', '실거래 자료 장안타운 건영은 다른 단지다'], '이름이 거의 같은 두 아파트',
               [('선도지구', '장안타운 건영 3차', 1), ('실거래 자료', '장안타운 건영', 0)], source='국토교통부 보도자료 2024-11-27, 국토교통부 아파트 매매 실거래'),
           lst([78, 79, 80], ['분당동 66번지 장안타운 건영은', '선도지구가 아니다'], '토지이음에서 지번 확인',
               [('장안타운 건영 3차', ['분당동 113', '선도지구'], None), ('장안타운 건영', ['분당동 66', '선도지구 아님'], 1)], head=['지번', '선도지구'],
               source='토지이음 토지이용계획(확인 2026-12-07)'),
           lst([81], '구역 이름과 단지 이름은 다르다', '구역 하나에 여러 단지',
               [('파크타운 구역', '롯데, 대림, 삼익, 서안', 0), ('한솔마을2 구역', '한솔마을 1·2·3단지', 0)], source='언론 보도 기준(하우징워치, 스마트투데이, 한국경제)')]
# 8 끝(82~84) — 보는 법 → 정리 → 숨 쉴 사진 5초(말 없음) + 최종 화면 20초
scenes += [lst([82], ['살고 계신 단지 가격은', '국토교통부 실거래가 공개시스템에서 본다'], '단지와 면적을 선택하면 거래가 나온다',
               [('주소', 'rt.molit.go.kr', 1), ('단지, 면적 선택', '가진 집과 같은 크기', 0), ('계약 뒤 취소된 거래', '해제 표시', 0)], source='국토교통부 실거래가 공개시스템'),
           lst([83], '기간에 따라 더 오른 쪽이 달랐다', '단지별 ㎡당 실거래 중간값이 오른 폭, 146곳 중간값은 +44.6%',
               [('발표 뒤 첫해', ['+24.7%', '+8.4%'], None), ('그다음 해', ['+20.8%', '+29.0%'], None), ('2년, 같은 시기 지은 아파트끼리', ['+54.9%', '+51.2%'], None)],
               head=['선도지구 단지', '선정되지 않은 단지'], nameW=760, note='신고된 거래 가격이고 오른 이유를 말하는 자료는 아님, 매수·매도 권유 아님', source=GSRC),
           pic('p09', [84], zoom=(1.0, 1.10), cx=50, cy=50, quiet=150)]
scenes[-1]['frames'] += END_PAD
scenes[-1]['lines'].append(silent(END_PAD))

assert USED == set(range(N)), ('안 쓴 줄', [i for i in range(N) if i not in USED])
order = [l['i'] for s in scenes for l in s['lines'] if l['i'] is not None]; assert order == sorted(order), '줄 순서'
for a, b in zip(scenes, scenes[1:]): assert a['data'].get('pic') is None or a['data'].get('pic') != b['data'].get('pic'), ('같은 사진 연달아', a['data']['pic'])
tot = sum(s['frames'] for s in scenes) + TAIL
from collections import Counter as _C
stat = f'{tot / FPS:.1f}초({tot / FPS / 60:.2f}분) · 장면 {len(scenes)} · ' + ' '.join(f'{k} {v}' for k, v in _C(s['kind'] for s in scenes).items())
MISSING = []
if tot / FPS < 480: MISSING.append(f'롱폼 8분 바닥 미달 {tot / FPS:.1f}초')

# 숫자 대조: 화면 글자 숫자 덩이는 모두 대본·research·calc_out에 있어야 한다(경계 좌표·거래 점·날짜 키는 뺌)
SKIP = {'audio', 'src', 'license', 'kind', 'from', 'side', 'pic', 'inset', 'zoom', 'cx', 'cy', 'baked', 'dark', 'badge', 'blur', 'soft', 'hi', 'sayScale', 'x', 'part', 'seed', 'p',
        'mark', 'layout', 'bare', 'll', 'poly', 'polys', 'lng', 'lat', 'ym', 'd', 'deals', 'start', 'ticks', 'at', 'beats', 'rv', 'at2', 'end', 'id', 'schools_ll'}


def strings(x):
    if isinstance(x, dict):
        for k, v in x.items():
            if k in SKIP and not (k == 'd' and isinstance(v, dict)): continue
            yield from strings(v)
    elif isinstance(x, list):
        for v in x:
            if not isinstance(v, (int, float)): yield from strings(v)
    elif isinstance(x, str): yield x


# 12/18 편집(firemap-editor): 장 카드·motion 재료(json)의 글자를 대본 말과 맞춘다 — 숫자는 그대로
EDFIX = {}   # 동마다 가운데 값 제목은 12/18 편집 검수 6으로 mo(title=)이 덮음   # 장 카드 칸 글자 셋은 12/18 gfx ask로 바뀌며 빠짐(QS)
_edhit = set()


def _edfix(x):
    if isinstance(x, dict): return {k: _edfix(v) for k, v in x.items()}
    if isinstance(x, list): return [_edfix(v) for v in x]
    if isinstance(x, str) and x in EDFIX: _edhit.add(x); return EDFIX[x]
    return x


for s in scenes: s['data'] = _edfix(s['data'])
assert _edhit == set(EDFIX), ('편집 글자 못 찾음', set(EDFIX) - _edhit)
bad = []; nnum = 0
for s in scenes:
    for t in strings(s['data']):
        for d in re.findall(r'\d[\d,.]*', t):
            d = d.rstrip('.,'); nnum += 1
            if d not in SRCDOC: bad.append((t[:40], d))
if bad: print('숫자 대조 불일치', bad); sys.exit(1)
if CHECK or MISSING:
    print('BD-1 배치 점검:', stat, f'· 숫자 {nnum}덩이 불일치 0'); print(*MISSING, sep='\n  '); sys.exit(0 if CHECK else 1)

scenes[-1]['frames'] += TAIL
CHS = ['1', '2', '3', '3-1', '4', '4-1', '5', '6', '7']
_st, _a, _st8 = [], 0, None
for k, s in enumerate(scenes):
    if s.get('_ch'): _st.append(_a)
    if s['lines'] and s['lines'][0]['i'] == 82: _st8 = _a
    _a += s['frames']
assert len(_st) == len(CHS) and _st8, (_st, _st8)
_hd = []   # 12/18 gfx ask 카드에는 'N장'이 없다 → 장 띠를 숨기지 않고 회색(mute)으로 보여 준다
# 장 띠 흰 글자는 어두운 화면(사진)에서만 — 종이 카드·지도·motion은 밝은 바탕
_dk, _t = [], 0
for s in scenes:
    if s['kind'] == 'pic': _dk.append([_t, _t + s['frames']])
    _t += s['frames']
for s in scenes:
    s.pop('_ch', None)
    for l in s['lines']: l.pop('i')
# 12/18 스틸: 장 띠 번호가 차례 번호(4장·10장)라 장 카드(3-1장·8장)와 달랐다 → 대본 장 번호를 쓴다
strip = {'chapters': [{'n': c, 'name': HEADS[c]} for k, c in enumerate(CHS + ['8'])], 'starts': _st + [_st8], 'total': len(CHS) + 1, 'topic': None,
         'side': 'right', 'dark': _dk, 'hide': _hd, 'top': 3, 'fs': 20}
json.dump({'fps': FPS, 'scenes': scenes, 'badge': '', 'strip': strip}, open(os.path.join(VID, 'bd1.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'BD-1 bd1.json: {stat} · 숫자 {nnum}덩이 불일치 0 · 다음: lfrender.py text → editor stamp → render')
