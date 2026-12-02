# NDG-1 meta.json — video/ndg1.json(장 카드 시작)·voice.json·bg_used.json(실사 출처) → meta.json + desc_1201.txt
#   py -3.12 work/research/longform/ep/NDG-1/ndg1meta.py   (ndg1props.py 다음에, 녹음·말·숫자가 바뀌면 다시)
# 12/1 14시 PD: h6meta.py 꼴.
#   제목 = copywriter copy/ndg1/titles.md 1위 #11 · 2위 #2 · 썸네일 visual/NDG-1-thumb/ut3/ndg1_d.png(C-39 4차 d안)
#   설명 첫 줄 = 같은 파일 '설명 첫 줄' A안(3만 8천 건 — 12/1 국토부 38,202건, 38,500 안 넘음)
#   카페 줄 = 짝 글 ndg1pair1202(12/2 10:10 칸) 주소가 나오면 meta cafe_url에 넣고 다시 → 설명란 videos.update
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
EP = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(EP, '..', '..', '..', '..', '..'))
VID = os.path.join(ROOT, 'work', 'video')
P = json.load(open(os.path.join(VID, 'ndg1.json'), encoding='utf-8'))
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
MP = os.path.join(EP, 'meta.json')
m = json.load(open(MP, encoding='utf-8')) if os.path.exists(MP) else {}
TITLES = ['노도강 아파트, 거래 끊겼다는데 신고가는 어디서 나왔을까?', '노도강 아파트, 거래 절벽과 신고가 둘 다 맞을까']
THUMB = os.path.join(ROOT, 'work', 'research', 'visual', 'NDG-1-thumb', 'ut3', 'ndg1_d.png')
assert os.path.exists(THUMB), THUMB

heads = ['여는 질문', '노도강은 어떤 곳', '거래는 정말 끊겼나', '2021년 꼭대기의 몇 %', '신고가 355곳은 어디',
         '월계동에서 무슨 일이', '누구라면', '함정과 직접 확인', '정리']   # script.md ## 제목(8장 '끝' → 정리)
starts, a = [0], 0
for s in P['scenes']:
    if s['kind'] == 'ask' and str((s.get('data') or {}).get('n', '')).endswith('장'): starts.append(a)
    a += s['frames']
fps = P.get('fps', 30)
assert len(starts) == len(heads) == 9, (len(starts), len(heads))
chapters = [[round(st / fps), h] for st, h in zip(starts, heads)]
assert all(b[0] - a_[0] >= 10 for a_, b in zip(chapters, chapters[1:])), chapters
fmt = lambda f: f"{int(f / fps) // 60}:{int(f / fps) % 60:02d}"
CH = '\n'.join(f"{fmt(st)} {h}" for st, h in zip(starts, heads))

FIRST2 = ["노원·도봉·강북 아파트 매매 3만 8천 건(2021년 1월~2026년 11월, 국토교통부 실거래)을 다 세어 '거래 끊겼다'와 '신고가' 두 이야기를 맞대 봤어요.",
          "같은 단지·같은 면적 460묶음은 가운데쯤이 2021년 꼭대기의 90%였고, 신고가 거래가 많은 여덟 묶음은 모두 월계동이었어요."]
DIS = '노도강 아파트를 사거나 팔라는 뜻이 아닙니다. 지난 실거래 값만 정리했습니다.'
tpl = '\n'.join(FIRST2) + '\n' + DIS + '''

노도강 묶음 전체 표(카페): {CAFE}
파이어맵: https://firemap.kr/?utm_source=youtube&utm_medium=description&utm_campaign=ndg-1
직접 보기: 국토교통부 실거래가 공개시스템 https://rt.molit.go.kr → 아파트 → 서울 노원구·도봉구·강북구 → 단지·면적·기간

{CHAPTERS}

출처
· 매매 실거래: 국토교통부 아파트 매매 실거래 상세(공공데이터포털 RTMSDataSvcAptTradeDev, 노원·도봉·강북 2021.01~2026.11, 서울 25개 구 비교 포함, 2026-12-01 받음, 해제 거래 뺌)
· 신고 기한: 부동산 거래신고 등에 관한 법률 제3조① https://www.law.go.kr/법령/부동산거래신고등에관한법률/제3조
· 광운대역 물류부지 개발: 서울시 '내 손안에 서울' https://mediahub.seoul.go.kr/archives/2012569
{STOCK}
계산 가정: 묶음 = 같은 단지·같은 전용면적 · 가운데 값 = 그 기간 거래를 값 순서로 줄 세운 한가운데 값 · 2026년 7~11월 가운데 값 ÷ 2021년 최고가 · 계약일 기준 · 최근 한 달은 신고 기한(30일) 안이라 건수가 늘 수 있음

내레이션은 AI 음성 내레이션(Google Cloud Text-to-Speech Chirp 3 HD)이에요. 숫자는 모두 위 원문에서 가져와 파이어맵이 계산했습니다.'''
credits = list(dict.fromkeys(c['desc_line'] for c in json.load(open(os.path.join(EP, 'bg_used.json'), encoding='utf-8'))))
cafe = m.get('cafe_url') or 'https://cafe.naver.com/firemap'
desc = tpl.replace('{CAFE}', cafe).replace('{CHAPTERS}', CH).replace('{STOCK}', '\n'.join(credits))
assert len(desc) < 5000 and '{' not in desc
m.update({
    'ep': 'NDG-1', 'series': '부동산 — 실거래',
    'title': TITLES[0], 'title_by': 'copywriter copy/ndg1/titles.md 1위 #11(11/25 짝 비교 2/2) · 11/30 18:51 확인', 'title_candidates': TITLES,
    'thumb_text_top': '2021년부터 노도강 실거래 3만 8천 건', 'thumb_text': '거래 끊겼다 vs 신고가 / 어느 쪽이 맞았나?', 'thumb': THUMB,
    'thumb_status': 'copywriter 11/27 C-39 4차 d안(visual/NDG-1-thumb/ut3/ndg1_d.png, 412·168 축소본 있음) — 결론 숫자 없음(C-36), 12/1 다시 받기에 안 흔들림',
    'desc_first2': FIRST2, 'desc_first2_src': "copywriter titles.md 설명 첫 줄 A(11/30) + 둘째 줄 PD 12/1 — 대본 3장 460·90%, 4장 '여덟 묶음 모두 월계동'(calc 12/1)",
    'tags': ['노도강', '노도강 아파트', '노원구 아파트', '월계동 아파트', '아파트 실거래가'],
    'desc_tpl': tpl, 'desc': desc, 'chapter_titles': heads, 'chapters': chapters,
    'chapters_note': f'video/ndg1.json 장 카드 시작 프레임(12/1 PD ndg1meta.py) — props 길이 {round(a / fps, 1)}초',
    'cafe_first': "대본 8장 '설명란에 링크한 파이어맵 카페 글에 460곳 표' → 짝 글 ndg1pair1202가 12/2 10:10 칸(영상 11:30보다 먼저, write-b 관문 통과 12/1 08:09) — 나오면 cafe_url 넣고 설명란 고침",
    'voice': f"Chirp 3 HD Charon {V.get('speakingRate')} · 127줄 · 12/1 v1.9 바뀐 말 15줄+조사 3줄 녹음·5줄 다시 받기(editor 58ab2fb7) · A117로 1장 23·24·26행 렌더에서 뺌",
    'missing': V.get('missing', 0),
    'publishAt': '2026-12-02T11:30:00+09:00', 'privacy': 'private', 'privacy_note': '예약 공개(private+publishAt) — 정해진 시각에 공개로 바뀜',
    'paid': False, 'coupang': None, 'synthetic': True, 'veo': False,
    'synthetic_note': 'AI 음성 내레이션 → containsSyntheticMedia True. AI 생성 그림 없음(판은 국토부 값으로 그림, 실사는 Pexels)',
    'answers': {
        'q1_바꿔끼우기': "아니오 — 국토부 매매 38,202건을 같은 단지·같은 면적 묶음으로 직접 세어 '거래는 4월의 절반'과 '460묶음 가운데 90%·같거나 넘은 85곳·신고가 상위 여덟 묶음 모두 월계동'을 한 자료로 맞댔다(calc·calc3·calc_dots·calc_seoul 12/1 다시 받음). 경쟁 16편 중 두 주장을 같은 원자료로 맞댄 편 0(research '경쟁').",
        'q2_연달아보기': '예 — 앞 편 11/28 SQ-1(배당ETF)·뒤 편 12/4 NDX-1(지수)과 축이 다름. 부동산 앞 편 H-6(은마)은 11/26으로 사이에 다른 축 한 편.',
        'q3_약속이행': "예 — 제목 '거래 끊겼다는데 신고가는 어디서 나왔을까?'는 2장(거래 4월의 절반)과 4장(신고가 355곳·상위 여덟 묶음 모두 월계동)이 바로 답하고, 썸네일 '신고가는 어디서?'도 4~5장이 받는다.",
        'q4_조언으로들리나': "아니오 — 설명 면책 줄·끝 판 '계산·비교 자료이며 매수·매도 권유가 아닙니다'. 할 일은 내 단지·면적의 요즘 가운데 값을 2021년 최고가로 나눠 보기(7장)뿐. '언제까지 가냐'(8장 댓글 질문)는 지난 숫자로 답할 수 없다고 말함.",
        'q5_사람의몫': "예 — '거래 절벽'과 '신고가'가 둘 다 맞는 이유(줄어든 거래 안에서도 묶음마다 갈림)·'한 건짜리 신고가 아님'(그랑빌 서른 건 넘음)·'월계동 이유는 원문에 없음, 공사 진행까지만'은 원자료로 가른 우리 판단."},
    'endscreen': {'how': 'Studio 최종 화면 — 업로드 뒤', 'status': '미정'},
    'made_by': 'firemap-video-producer', 'made_at': '2026-12-01',
    'video': os.path.join(VID, 'out', 'ndg1_dsl1201.mp4').replace('\\', '/'),   # 12/1 렌더 → deess --chirp → loudnorm --fix
    'click_ok': [122.8],
    'click_ok_note': '12/1 17:31 PD: ndg1.mp4 122.8초 치직 의심 = 문장 wav 45a28a6536c6c898("그래서 이번 달 숫자는…", 문장 wav 치직 0) 전체 정렬(영상 121.043초 시작) 뒤 122.5~122.9초 0.2초 창 상관 0.995~0.999 — 같은 말소리, 잡음 아님(파형 대조, H-1·W-1과 같은 법)',
    'todo': '12/1 PD: 렌더 → screen·bgcheck·deess·clickscan → gate → ytlong 예약 12/2 11:30 → 짝 글 주소 나오면 cafe_url·설명란'})
json.dump(m, open(MP, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
open(os.path.join(EP, 'desc_1201.txt'), 'w', encoding='utf-8').write(m['title'] + '\n\n' + desc + '\n')
print(CH); print(f'설명 {len(desc)}자 · 실사 출처 {len(credits)}줄 · missing {m["missing"]} · 제목 {len(m["title"])}자')
