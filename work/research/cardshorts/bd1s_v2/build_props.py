# BD-1 새 쇼츠(bd1s_v2, 12/18) 세로 화면 견본 props — 숫자는 calc_out_1216_e(첫해·그다음 해)·calc_out_1218_sbhd84(시범현대 84㎡)만.
# 지도 구역·손품 단지 정보는 롱폼 견본 props(ep/BD-1/sample_1218/data/bd1s_props.json)를 그대로 가져온다(새로 짓지 않음).
#   py -3.12 work/research/cardshorts/bd1s_v2/build_props.py  →  props.json
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
src = json.load(open(os.path.join(ROOT, 'longform', 'ep', 'BD-1', 'sample_1218', 'data', 'bd1s_props.json'), encoding='utf-8'))

# 사실표 대조: 화면에 쓰는 값이 계산 결과 파일에 그대로 있는지 본다(없으면 멈춤)
e = open(os.path.join(ROOT, 'longform', 'loop', 'slot1214b', 'calc_out_1216_e.txt'), encoding='utf-8').read()
assert re.search(r'1차 12곳 .*발표 뒤 1년\(Y1→Y2\) \+24\.7% .*그다음 해\(Y2→Y3\) \+20\.8%', e)
assert re.search(r'그밖 120곳 .*발표 뒤 1년\(Y1→Y2\) \+8\.4% .*그다음 해\(Y2→Y3\) \+29\.0%', e)
s = open(os.path.join(ROOT, 'longform', 'loop', 'slot1214b', 'calc_out_1218_sbhd84.txt'), encoding='utf-8').read()
assert re.search(r'2차 14곳 ', e)
assert '2024-08-26 149,000만원' in s and '2026-03-23 207,000만원' in s

so = src['sonpum']
props = {
  'open': {
    'photo': 'bd1shorts/p01_saetbyeol_aerial.jpg',
    'photoCredit': '사진: 경기도뉴스포털(공공누리 제1유형) · 샛별마을',
    'title': ['분당 선도지구 단지', '발표 뒤 첫해 얼마나 올랐을까'],
    'chip': '발표 뒤 첫해 · 2024.12~2025.11',
    'big': '24.7%', 'label': '선도지구 단지 12곳',
    'bars': [{'name': '선도지구 단지', 'n': '12곳', 'v': 24.7, 'on': True}, {'name': '선정되지 않은 단지', 'n': '120곳', 'v': 8.4, 'on': False}],
    'sub': '발표 뒤 첫해에는 선도지구 단지가 24.7%',
  },
  'map': {
    'z1': src['tour']['z1'], 'z2': src['tour']['z2'],
    'chip': '분당 아파트 146개 단지',
    'legend': [{'c': 'a', 'text': '선도지구 단지 12곳 · 2024년 11월'}, {'c': 't', 'text': '추가 선정 단지 14곳 · 2026년 9월'}, {'c': 'g', 'text': '선정되지 않은 단지 120곳'}],
    'sub': '국토교통부 실거래가로 146개 단지를 비교했습니다',
    'note': '구역 경계: OpenStreetMap · 구역: 국토교통부·성남시 발표',
  },
  'sonpum': {**{k: so[k] for k in ('name', 'addr', 'tag', 'll', 'poly', 'facts', 'station', 'neigh', 'steps', 'bubble')},
    'deal84': [{'when': '2024년 8월', 'amt': '14억 9천만 원', 'v': 149000, 'on': False}, {'when': '2026년 3월', 'amt': '20억 7천만 원', 'v': 207000, 'on': True}],
    'dealNote': '전용 84㎡ 실거래',
    'source': '국토교통부 실거래 · 공동주택 단지정보(K-apt)'},
}
json.dump(props, open(os.path.join(HERE, 'props.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('props.json', len(json.dumps(props, ensure_ascii=False)), 'bytes')
