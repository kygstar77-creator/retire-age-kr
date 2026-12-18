# BD-1 손품 견본: 국토부 공동주택 단지 목록(AptListService4)·기본/상세(AptBasisInfoServiceV5) — 분당구 시범단지 5곳 (2026-12-18)
# 키는 Documents\datago_key.txt(출력하지 않음). 결과 data/kapt_sibeom.json
import json, os, sys, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
KEY = [l.split('=', 1)[1].strip() for l in open(r'C:\Users\강영준\Documents\datago_key.txt', encoding='utf-8-sig') if l.startswith('KEY=')][0]
def api(path, q): return json.loads(urllib.request.urlopen(f'https://apis.data.go.kr/1613000/{path}?serviceKey={KEY}&{q}', timeout=30).read().decode('utf-8', 'ignore'))
lst = []
for page in range(1, 5):
    b = api('AptListService4/getSigunguAptList4', f'sigunguCode=41135&numOfRows=200&pageNo={page}')['response']['body']
    it = b.get('items') or []
    lst += it if isinstance(it, list) else [it]
    if len(lst) >= int(b.get('totalCount', 0)): break
print('분당구 단지 목록', len(lst))
want = [x for x in lst if '시범' in (x.get('kaptName') or '')]
out = {}
for x in want:
    c = x['kaptCode']
    out[c] = {'list': x, 'b': api('AptBasisInfoServiceV5/getAphusBassInfoV5', 'kaptCode=' + c)['response']['body']['item'],
              'd': api('AptBasisInfoServiceV5/getAphusDtlInfoV5', 'kaptCode=' + c)['response']['body']['item']}
    b = out[c]['b']; d = out[c]['d']
    print(c, b.get('kaptName'), b.get('doroJuso'), '세대', b.get('kaptdaCnt'), '동', b.get('kaptDongCnt'), '사용승인', b.get('kaptUsedate'), '최고층', b.get('kaptTopFloor'), '역', d.get('subwayLine'), d.get('subwayStation'), d.get('kaptdWtimesub'), '교육', d.get('educationFacility'))
json.dump(out, open(os.path.join(HERE, 'data', 'kapt_sibeom.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
