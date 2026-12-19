# 서울 25개 구 경계 — OpenStreetMap(Nominatim, ODbL) 구마다 1초 간격. overpass 3곳 12/19 09:1x 모두 502/빈 응답이라 대신 씀.
import json, os, time, urllib.request, urllib.parse, sys
sys.stdout.reconfigure(encoding='utf-8')
GU = '종로구 중구 용산구 성동구 광진구 동대문구 중랑구 성북구 강북구 도봉구 노원구 은평구 서대문구 마포구 양천구 강서구 구로구 금천구 영등포구 동작구 관악구 서초구 강남구 송파구 강동구'.split()
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw', 'seoul_gu_nominatim.json')
out = json.load(open(P, encoding='utf-8')) if os.path.exists(P) else {}
for g in GU:
    if g in out: continue
    q = urllib.parse.urlencode({'q': f'{g}, 서울특별시', 'format': 'jsonv2', 'polygon_geojson': 1, 'polygon_threshold': 0.0003, 'limit': 3, 'countrycodes': 'kr'})
    r = json.load(urllib.request.urlopen(urllib.request.Request('https://nominatim.openstreetmap.org/search?' + q, headers={'User-Agent': 'firemap-map/1.0'}), timeout=60))
    r = [x for x in r if x.get('geojson', {}).get('type') in ('Polygon', 'MultiPolygon')]
    assert r, g
    out[g] = {'osm_id': r[0]['osm_id'], 'osm_type': r[0]['osm_type'], 'name': r[0]['display_name'], 'geojson': r[0]['geojson']}
    print(g, r[0]['osm_type'], r[0]['osm_id'], r[0]['geojson']['type'])
    json.dump(out, open(P, 'w', encoding='utf-8'), ensure_ascii=False); time.sleep(1.2)
print(len(out))
