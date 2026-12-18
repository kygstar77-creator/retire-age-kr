# BD-1 v3(12/18 전체 빌드) 손품 재료 받기 — K-apt 단지 정보(분당구 목록 → 대본에 이름 나오는 단지 상세) · OSM(단지 경계·역·학교·공원·탄천)
#   py -3.12 fetch.py kapt   → data/kapt_list.json · data/kapt_pick.json (키는 Documents\datago_key.txt, 출력하지 않음)
#   py -3.12 fetch.py osm    → data/osm_v3.json (Overpass, 502면 쉬었다 다시)
import json, os, sys, time, urllib.request, urllib.parse
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = lambda f: os.path.join(HERE, 'data', f)
PICK_CODES = ['A10026318', 'A46383325', 'A46383329', 'A46374428', 'A46383323', 'A46377706']  # 파크타운아파트(수내동)·한솔 주공4·5·6차·한솔 청구·시범현대 — kapt_list.json에서 이름으로 고름
if sys.argv[1] == 'kapt':
    KEY = [l.split('=', 1)[1].strip() for l in open(r'C:\Users\강영준\Documents\datago_key.txt', encoding='utf-8-sig') if l.startswith('KEY=')][0]
    def api(path, q): return json.loads(urllib.request.urlopen(f'https://apis.data.go.kr/1613000/{path}?serviceKey={KEY}&{q}', timeout=30).read().decode('utf-8', 'ignore'))
    lst = []
    for page in range(1, 5):
        b = api('AptListService4/getSigunguAptList4', f'sigunguCode=41135&numOfRows=200&pageNo={page}')['response']['body']
        it = b.get('items') or []; lst += it if isinstance(it, list) else [it]
        if len(lst) >= int(b.get('totalCount', 0)): break
    json.dump(lst, open(OUT('kapt_list.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    norm = lambda s: (s or '').replace(' ', '').replace('(', '').replace(')', '').replace('주공', '')
    out = {}
    for x in lst:
        if x['kaptCode'] in PICK_CODES:
            c = x['kaptCode']
            out[c] = {'list': x, 'b': api('AptBasisInfoServiceV5/getAphusBassInfoV5', 'kaptCode=' + c)['response']['body']['item'],
                      'd': api('AptBasisInfoServiceV5/getAphusDtlInfoV5', 'kaptCode=' + c)['response']['body']['item']}
            b, d = out[c]['b'], out[c]['d']
            print(c, b.get('kaptName'), b.get('kaptAddr'), b.get('doroJuso'), '세대', b.get('kaptdaCnt'), '동', b.get('kaptDongCnt'), '사용승인', b.get('kaptUsedate'), '최고층', b.get('kaptTopFloor'), '|', d.get('subwayLine'), d.get('subwayStation'), d.get('kaptdWtimesub'), '|', d.get('educationFacility'))
    json.dump(out, open(OUT('kapt_pick.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
elif sys.argv[1] == 'osm':
    bbox = '37.33,127.08,37.42,127.17'
    q = f'''[out:json][timeout:120];
(
 way["landuse"="residential"]({bbox}); relation["landuse"="residential"]({bbox});
 node["railway"="station"]({bbox});
 way["amenity"="school"]({bbox}); node["amenity"="school"]({bbox}); way["building"="school"]({bbox});
 way["leisure"="park"]["name"]({bbox});
 way["waterway"="river"]["name"="탄천"]({bbox});
);
out geom tags;'''
    for k in range(6):
        try:
            r = urllib.request.urlopen(urllib.request.Request('https://overpass-api.de/api/interpreter', data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': 'map-research-script'}), timeout=180).read()
            open(OUT('osm_v3.json'), 'wb').write(r); print('받음', len(r)); break
        except Exception as e:
            print('다시', k, e); time.sleep(20 + 20 * k)
