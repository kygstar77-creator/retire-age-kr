# BD-1 1단계 견본(12/18) props 만들기 — 카드 2장·지도 이동·시범현대 손품 화면
#   py -3.12 build_props.py → data/bd1s_props.json (video/src/bd1s_index.ts 가 읽는 형식)
# 자료: 국토교통부 아파트 매매 실거래(../../loop/slot1214b/raw·raw_pre, 해제 거래 뺌) · 공동주택 단지정보(data/kapt_sibeom.json, kapt_fetch.py)
#       OSM(ODbL) 단지 경계·역·학교(data/osm_zones.json·osm_poi.json, Overpass 2026-12-18) · 오른 폭은 calc_out_1216_g/h(우리 계산)만
import json, glob, math, os, sys, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, '..', '..', '..', 'loop', 'slot1214b')
D = lambda f: json.load(open(os.path.join(HERE, 'data', f), encoding='utf-8'))

# 금액 표기 하나(12/18): video/src/bd1s/geo.ts won()과 같은 규칙 — '21억 8,500만 원'
def won(man):
    e, r = divmod(man, 10000)
    return (f'{e}억 {r:,}만 원' if r else f'{e}억 원') if e else f'{r:,}만 원'

zones = {e['id']: e for e in D('osm_zones.json')['elements']}
poi = D('osm_poi.json')['elements']
def ring(wid): return [[round(p['lon'], 6), round(p['lat'], 6)] for p in zones[wid]['geometry']]
def cen(wids):
    pts = [p for w in wids for p in ring(w)]
    return round(st.mean(p[0] for p in pts), 6), round(st.mean(p[1] for p in pts), 6)
def hav(a, b):
    R = 6371000; la1, lo1, la2, lo2 = map(math.radians, (a[1], a[0], b[1], b[0]))
    return 2 * R * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))

# 구역(S1 국토부 2024-11-27 · S2 성남시 2026-09-29 · S5 단지 구성) → OSM way
Z1 = [  # 선도지구
    {'id': 'saet', 'name': '샛별마을', 'ways': [478610799, 472309885, 472294301, 478603024, 986882702]},
    {'id': 'yang', 'name': '양지마을', 'ways': [473595457, 473595458, 473594246, 473594245, 1376904945, 476859539, 476859540, 476859541]},
    {'id': 'sib2', 'name': '시범단지', 'ways': [469436302, 476918936]},
]
Z2 = [  # 추가 선정(2026)
    {'id': 'imae1', 'name': '이매촌1', 'ways': [432327132, 432331806]},
    {'id': 'sib1', 'name': '시범단지1', 'ways': [445054200, 438938503]},
    {'id': 'park', 'name': '파크타운', 'ways': [476875401, 476884854, 1376904946, 476887056, 1376904947, 476909667]},
    {'id': 'pureun', 'name': '푸른마을', 'ways': [476931356, 477264788, 478583024]},
    {'id': 'hansol2', 'name': '한솔마을2', 'ways': [468782736, 471161344, 471497816]},
]
for z in Z1 + Z2:
    z['polys'] = [ring(w) for w in z.pop('ways')] if 'ways' in z else z['polys']
for z in Z1 + Z2:
    pts = [p for r in z['polys'] for p in r]; z['lng'] = round(st.mean(p[0] for p in pts), 6); z['lat'] = round(st.mean(p[1] for p in pts), 6)

# 실거래(해제 뺌)
rows = []
for f in sorted(glob.glob(os.path.join(RAW, 'raw_pre', '*.json')) + glob.glob(os.path.join(RAW, 'raw', '*.json'))):
    rows += [r for r in json.load(open(f, encoding='utf-8')) if r['aptNm'] == '시범현대' and not r.get('cdealType')]
num = lambda s: int(str(s).replace(',', '').strip() or 0)
def is84(r): return 84 <= float(r['excluUseAr']) < 85
deals = sorted([{'ym': f"{r['dealYear']}-{int(r['dealMonth']):02d}", 'd': int(r['dealDay']), 'amt': num(r['dealAmount']), 'fl': int(r['floor']), 'ar': float(r['excluUseAr'])} for r in rows if is84(r)], key=lambda x: (x['ym'], x['d']))
print('시범현대 84㎡ 거래', len(deals), deals[0]['ym'], '~', deals[-1]['ym'])
recent = deals[-3:][::-1]

# 단지 정보(K-apt)
kapt = {v['b']['doroJuso'].split('분당구 ')[-1]: v for v in D('kapt_sibeom.json').values()}
k = kapt['중앙공원로 20']['b']
hd = cen([476918936])
stations = {}
for e in poi:
    t = e.get('tags', {})
    if t.get('railway') == 'station' and t.get('name') in ('서현', '수내', '이매'):
        stations.setdefault(t['name'], (e['lon'], e['lat']))
near = sorted(((hav(hd, v), n, v) for n, v in stations.items()))
st_dist, st_name, st_ll = near[0]
print('가까운 역', st_name, round(st_dist), 'm', [(n, round(d)) for d, n, _ in near])
schools = []
for nm in ('서현초등학교', '서현고등학교'):  # K-apt 교육시설 목록에 있는 학교 중 OSM에 이름 있는 곳
    e = next(e for e in poi if e.get('tags', {}).get('name') == nm)
    b = e['bounds']; schools.append({'name': nm.replace('등학교', '').replace('학교', ''), 'lng': round((b['minlon'] + b['maxlon']) / 2, 6), 'lat': round((b['minlat'] + b['maxlat']) / 2, 6)})
# 분당초(OSM 학교 영역 476918937, 이름 태그 없음 — 건물 '분당초등학교' 468759342 자리) · 서현중(건물 468756020 '서현중학교')
schools += [{'name': '분당초', 'lng': 127.12954, 'lat': 37.378763}]  # 서현중(건물 468756020)은 정보 칸에 가려 지도에서 뺌
park = next(e for e in poi if e.get('tags', {}).get('name') == '중앙공원'); pb = park['bounds']

neigh = [  # 발표 전 1년(2023-12~2024-11) → 최근 1년(2025-12~2026-11) 단지 전체 ㎡당 가운데 오른 폭 — calc_out_1216_g·h
    {'name': '시범현대', 'pct': 64.6, 'tag': '선도지구', 'll': hd},
    {'name': '시범한양', 'pct': 63.0, 'tag': '추가 선정', 'll': cen([438938503])},
    {'name': '시범우성', 'pct': 57.5, 'tag': '선도지구', 'll': cen([469436302])},
    {'name': '시범한신', 'pct': 40.4, 'tag': '추가 선정', 'll': (127.12905, 37.38330)},  # 삼성·한신 한 경계(445054200) — 한신 쪽 동(101~115) 자리
]

props = {
    'card3': {'kind': 'pair', 'chip': '3장 · 선도지구 단지가 더 올랐나', 'big': '24.7%', 'label': '선도지구 단지 12곳, 발표 뒤 첫해 오른 폭',
              'bars': [{'name': '선도지구 단지', 'n': '12곳', 'v': 24.7, 'on': True}, {'name': '선정되지 않은 단지', 'n': '120곳', 'v': 8.4, 'on': False}],
              'source': '국토교통부 아파트 매매 실거래 · 단지별 ㎡당 가운데 값 · 2023.12~2024.11 → 2024.12~2025.11'},
    'card31': {'kind': 'deals', 'chip': '3-1장 · 선도지구 단지끼리도', 'big': won(207000), 'label': '시범현대 전용 84㎡, 2026년 3월 실거래',
               'deals': [{'when': '2024년 8월', 'amt': won(149000), 'v': 149000, 'on': False}, {'when': '2026년 3월', 'amt': won(207000), 'v': 207000, 'on': True}],
               'source': '국토교통부 아파트 매매 실거래 · 시범현대(서현동) 전용 84.95㎡ 27층 · 84.57㎡ 11층'},
    'tour': {'z1': Z1, 'z2': Z2, 'start': {'lng': 127.1215, 'lat': 37.3765, 'zoom': 12.9}},
    'sonpum': {
        'name': '시범현대', 'addr': '서현동 · 중앙공원로 20', 'tag': '선도지구',
        'll': hd, 'poly': [ring(476918936)],
        'facts': [{'k': '사용승인', 'v': f"{k['kaptUsedate'][:4]}년 {int(k['kaptUsedate'][4:6])}월"}, {'k': '세대수', 'v': f"{int(float(k['kaptdaCnt'])):,}세대"},
                  {'k': '동·최고층', 'v': f"{k['kaptDongCnt']}개 동 · {k['kaptTopFloor']}층"}, {'k': f'{st_name}역', 'v': f'직선 {int(round(st_dist, -1)):,}m'}],
        'station': {'name': f'{st_name}역', 'line': '수인·분당선', 'll': st_ll, 'dist': int(round(st_dist, -1))},
        'schools': schools, 'park': {'name': '중앙공원', 'll': [round((pb['minlon'] + pb['maxlon']) / 2, 6), round((pb['minlat'] + pb['maxlat']) / 2, 6)]},
        'deals': deals, 'mark': [{'ym': '2024-08', 'd': 26, 'amt': 149000}, {'ym': '2026-03', 'd': 23, 'amt': 207000}],
        'recent': recent, 'neigh': neigh,
        'steps': [{'date': '2024.11', 'what': '선도지구 선정', 'by': '국토교통부 2024-11-27'}, {'date': '2026.01', 'what': '특별정비구역 지정 고시', 'by': '성남시 고시 제2026-18호(2026-01-19)'}],
        'source': '파이어맵 · 국토교통부 실거래 · 공동주택 단지정보(K-apt)', 'bubble': (127.1306, 37.3768),  # 주 말풍선은 단지 안 남쪽(분당초 표시를 가리지 않게)
    },
}
json.dump(props, open(os.path.join(HERE, 'data', 'bd1s_props.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('최근 3건', recent)
print('facts', props['sonpum']['facts'])
