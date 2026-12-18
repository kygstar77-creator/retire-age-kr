# BD-1 meta.json + desc_1217.txt — video/bd1.json(장 시작)·voice.json·실사 credits·썸네일 사진 출처 → 설명란
#   py -3.12 work/research/longform/ep/BD-1/bd1meta.py   (bd1props.py 다음에)
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
EP = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(EP, '..', '..', '..', '..', '..'))
VID = os.path.join(ROOT, 'work', 'video'); TD = os.path.join(ROOT, 'work', 'research', 'visual', 'BD-1-thumb')
J = lambda p: json.load(open(p, encoding='utf-8'))
MP = os.path.join(EP, 'meta.json'); m = J(MP) if os.path.exists(MP) else {}
V = J(os.path.join(EP, 'voice.json')); P = J(os.path.join(VID, 'bd1.json'))
R = open(os.path.join(EP, 'research.md'), encoding='utf-8').read()
for need in ('146곳 3년', '+44.6%', '+9.6% / +24.7% / +20.8%', '+5.9% / +8.4% / +29.0%', '+54.9% / +43.4%'): assert need in R, need
SC = open(os.path.join(EP, 'script.md'), encoding='utf-8').read()
HEADS = [h.strip() for h in re.findall(r'^## \[(?:[\d-]+\.\s*)?(.*?)\]\s*$', SC, re.M)]
HEADS[0] = '여는 말'; HEADS[-1] = '정리'
starts = [0] + list(P['strip']['starts']); fps = P['fps']
assert len(starts) == len(HEADS), (len(starts), len(HEADS))
chapters = [[round(s / fps), h] for s, h in zip(starts, HEADS)]
assert all(b[0] - a[0] >= 10 for a, b in zip(chapters, chapters[1:])), chapters
CH = '\n'.join(f"{s // 60}:{s % 60:02d} {h}" for s, h in chapters)
# 12/18 사장님 '뽑히긴 뭘 뽑혀' — 제목·썸네일도 대본 v2.7 묶음 이름(선도지구 단지·선정되지 않은 단지), 결론 숫자 없음(C-36)
TITLES = ['분당 선도지구 단지, 발표 뒤 정말 더 올랐을까? 첫해와 그다음 해, 더 오른 쪽이 달랐다',   # 12/18 코디: '정반대'는 과장(두 해 모두 둘 다 오름), '순서'는 사장님 12/18 '순서가 뒤집힌단 말 이상하고'
          '분당 재건축 선도지구 단지가 더 올랐을까? 발표 뒤 첫해와 그다음 해, 더 오른 쪽이 달랐다']
THUMB = os.path.join(TD, 'bd1_i.png')
# 썸네일 문구(12/18 정함) — 그림은 디자인 규칙 결정(12/18 21:00) 뒤 이 문구로 다시 만든다. 그 전엔 그림(bd1_i.png.lines.json)과 달라 ytlong이 막는다(옛 그림이 나가지 않게)
TL = {'top': '분당 재건축 · 국토부 실거래', 'lines': ['선도지구 단지·선정 안 된 단지', '어느 쪽이 더 올랐나']}
# 12/18 v2.10 본 빌드: 묶음 이름은 대본 v2.7 규칙(선도지구 단지·선정되지 않은 단지, '1차·그 밖' 안 씀)
FIRST2 = ['분당 재건축 선도지구 단지 12곳은 발표 뒤 첫해 24.7% 올라 선정되지 않은 단지 120곳(8.4%)보다 많이 올랐고, 그다음 해에는 선정되지 않은 단지가 29.0%로 선도지구 단지(20.8%)보다 더 올랐어요.',
          '발표 전 1년과 최근 1년을 견주면 선도지구 단지 54.9%, 선정되지 않은 단지 43.4%입니다. 국토교통부 실거래로 분당 아파트 146곳을 비교했어요.']
# 12/18 v2.10 본 빌드는 Pexels 실사를 안 쓴다 — 화면에 실제로 들어간 사진(bd1.json license)만 출처로(check/photo_license_1218.md)
_bj = json.dumps(P, ensure_ascii=False)
assert 'bg/bd1/stock/' not in _bj, '실사가 다시 들어갔으면 credits.json 줄을 되살린다'
PHOTO_SRC = {'p01_saetbyeol_aerial.jpg': ('경기도', 'https://gnews.gg.go.kr/briefing/brief_gongbo_viewPBOD.do?BS_CODE=&number=53648&subject_Code=PBOD'),
             'p02_saetbyeol_wall.jpg': ('경기도', 'https://gnews.gg.go.kr/briefing/brief_gongbo_viewPBOD.do?BS_CODE=&number=53648&subject_Code=PBOD'),
             'p04_hansol5_jeongja.jpg': ('성남시', 'https://gnews.gg.go.kr/briefing/brief_gongbo_view.do?BS_CODE=S003&number=101968'),
             'p09_yuldong_park.jpg': ('성남시', 'https://gnews.gg.go.kr/briefing/brief_gongbo_view.do?BS_CODE=S003&number=105015')}
used_ph = sorted(set(re.findall(r'bg/bd1/photo/([\w.]+\.jpg)', _bj)))
assert used_ph and all(x in PHOTO_SRC for x in used_ph), used_ph
cr = []
for who in ('경기도', '성남시'):
    pages = list(dict.fromkeys(PHOTO_SRC[x][1] for x in used_ph if PHOTO_SRC[x][0] == who))
    if pages: cr.append(f'사진: {who}(공공누리 제1유형) ' + ' · '.join(pages))
cr.append('지도: OpenFreeMap © OpenMapTiles Data from OpenStreetMap · 단지 경계·역 위치 © OpenStreetMap 기여자(ODbL) https://www.openstreetmap.org/copyright')
ph = J(os.path.join(TD, 'photo', 'sources.json'))['scp_pond9.jpg']
cr.append(f"썸네일 사진: {ph['file']} · {ph['by']} · CC BY-SA 4.0 https://creativecommons.org/licenses/by-sa/4.0/ · {ph['page']} (글자를 얹고 잘라 씀, 썸네일도 같은 라이선스)")
cafe = m.get('cafe_url')
cafe_line = f'146곳 단지별 네 해 표(카페 글): {cafe}' if cafe else '파이어맵 카페: https://cafe.naver.com/firemap'
desc = '\n'.join(FIRST2) + f'''
계산·비교 자료이며 매수·매도 권유가 아닙니다.

{cafe_line}
파이어맵: https://firemap.kr/?utm_source=youtube&utm_medium=description&utm_campaign=bd-1

{CH}

출처
· 국토교통부 아파트 매매 실거래(분당구, 2022-12~2026-11 계약분, 2026-12-16까지 신고분) https://rt.molit.go.kr · https://www.data.go.kr/
· 공동주택 단지 기본 정보(국토교통부 공동주택 단지 목록·기본정보) https://www.data.go.kr/
· 선도지구 발표(국토교통부, 2024-11-27) https://www.korea.kr/briefing/pressReleaseView.do?newsId=156662680
· 2026년 특별정비구역·2027년 계획(성남시) http://snvision.seongnam.go.kr/23389 · https://snvision.seongnam.go.kr/23713
· 노후계획도시 정비 특별법 https://www.law.go.kr/법령/노후계획도시정비및지원에관한특별법
· 선도지구 구역 지정 고시 보도 https://www.hankyung.com/article/202601200340h
''' + '\n'.join(dict.fromkeys(cr)) + '''

계산: 해제 거래를 뺀 ㎡당 가운데 값 · 네 해 모두 5건 이상인 146곳(거래가 적은 단지는 빠짐) · 2026년 11월 계약은 신고 기한이 남아 값이 바뀔 수 있습니다.
내레이션은 AI 음성 내레이션(Google Cloud Text-to-Speech Chirp 3 HD)이에요.'''
m.update({'ep': 'BD-1', 'series': '부동산 — 분당 재건축 선도지구', 'title': TITLES[0], 'title_by': 'copywriter copy/bd1/titles.md X1',
    'title_candidates': TITLES, 'thumb': THUMB, 'thumb_text_top': TL['top'], 'thumb_text': ' / '.join(TL['lines']),
    'desc_first2': FIRST2, 'desc': desc, 'chapter_titles': HEADS, 'chapters': chapters,
    'tags': ['분당 재건축', '선도지구', '분당 아파트', '1기 신도시', '분당 실거래가'],
    'missing': V.get('missing', 0),
    'voice': f"Chirp 3 HD Charon {V.get('speakingRate')} · {V.get('done')}줄 · {V.get('seconds')}초",
    'publishAt': '2026-12-20T11:30:00+09:00', 'privacy': 'private', 'paid': False, 'coupang': None, 'synthetic': True, 'veo': False,
    'answers': {
        'q1_바꿔끼우기': '아니오 — 국토부 실거래 17,946건을 단지 146곳으로 직접 세고 1차 선도지구 여부를 토지이음 지번으로 대조한 편입니다.',
        'q2_연달아보기': '예 — 앞 편 12/10 SN-1(지수)과 축이 다르고, 같은 부동산 축 12/8 MD-1과 지역·질문이 다릅니다.',
        'q3_약속이행': "예 — '선도지구 단지가 더 올랐나'는 3장이 해마다 나눠 답합니다.",
        'q4_조언으로들리나': '아니오 — 권유 말 없음, 자막·설명에 권유 아님 줄.',
        'q5_사람의몫': '예 — 첫해와 그다음 해가 뒤집힌다는 것, 같은 나이끼리 견주면 차이가 좁다는 것은 원자료를 갈라 낸 판단입니다.'},
    'made_by': 'firemap-video-producer', 'made_at': '2026-12-18',
    'video': os.path.join(VID, 'out', 'bd1.mp4').replace('\\', '/')})
json.dump(m, open(MP, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
open(os.path.join(EP, 'desc_1217.txt'), 'w', encoding='utf-8').write(m['title'] + '\n\n' + desc + '\n')
print(CH); print(f'설명 {len(desc)}자 · 실사 출처 {len(cr)}줄 · 제목 {len(m["title"])}자')
