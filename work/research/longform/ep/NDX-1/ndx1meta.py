# NDX-1 meta.json — video/ndx1.json(장 카드 시작)·voice.json·bg_used.json(실사 출처) → meta.json + desc_1202.txt(editor 설명란 서명용)
#   py -3.12 work/research/longform/ep/NDX-1/ndx1meta.py   (ndx1props.py 다음에. 장 카드 글·녹음·숫자가 바뀌면 다시)
# 12/2 06:2x PD: CC-1 cc1meta.py 꼴.
#   제목 = copywriter copy/ndx1/titles.md 1위 e(짝 비교 10/10, 결론 숫자 없음 C-36·검색어 맨 앞 C-30, 숫자 2덩이 C-28)
#   썸네일 = visual/NDX-1-thumb/ndx1_b2.png(copywriter 11/30 16:15 — b2 '나스닥100 · 1986년부터 40년' 대 b3 2/2, C-39 8/9)
#   설명 첫 두 줄 = copywriter 제안 문장(titles.md '박힌 날짜 시험') + research.md 대조 — 11/20·−19.8%는 12/3 올리기 전 확인에서 바뀌면 FIRST2만 고친다
#   ndx1.json이 아직 없으면(visual 판 22장 전) 챕터는 비워 두고 todo에 적는다 — 판이 오면 ndx1props.py → 이 스크립트 다시
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
EP = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(EP, '..', '..', '..', '..', '..'))
VID = os.path.join(ROOT, 'work', 'video')
PP = os.path.join(VID, 'ndx1.json')
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
MP = os.path.join(EP, 'meta.json')
m = json.load(open(MP, encoding='utf-8')) if os.path.exists(MP) else {}
TITLES = ['나스닥100 고점에 샀다면 언제 본전? 1986년부터 하락 35번 다 세 봤다',
          '나스닥100 고점에서 산 사람, 1986년부터 하락 35번은 얼마나 기다렸나']
THUMB = os.path.join(ROOT, 'work', 'research', 'visual', 'NDX-1-thumb', 'ndx1_d3.png')  # 12/2 visual d3 (이전 b2)
THUMB_TOP, THUMB_TEXT = '나스닥100 · 1986년부터 40년', '고점에 물렸던 하락 35번 / 언제 본전 됐나?'
HEADS = ['여는 말', '지금 어디쯤', '지난 35번 전부', '닷컴은 왜 15년', '이번 하락은 표 어디에', '매달 넣었다면', '그래서, 내 경우라면', '놓치기 쉬운 것', '정리']   # script.md ## [0~8] 이름(8 '끝'은 정리 판부터라 '정리')

chapters, CH, note = [], '', 'ndx1.json 없음 — visual 판 22장(12/2 18:00) 뒤 ndx1props.py → ndx1meta.py 다시'
if os.path.exists(PP):
    P = json.load(open(PP, encoding='utf-8')); fps = P.get('fps', 30)
    starts = [0] + list(P['strip']['starts'])
    assert len(starts) == len(HEADS) == 9, (len(starts), len(HEADS))
    chapters = [[round(st / fps), h] for st, h in zip(starts, HEADS)]
    assert all(b[0] - a_[0] >= 10 for a_, b in zip(chapters, chapters[1:])), chapters
    fmt = lambda f: f"{int(f / fps) // 60}:{int(f / fps) % 60:02d}"
    CH = '\n'.join(f"{fmt(st)} {h}" for st, h in zip(starts, HEADS))
    note = f"video/ndx1.json strip.starts(ndx1props.py) — props 길이 {round(sum(s['frames'] for s in P['scenes']) / fps, 1)}초"

# 값: research.md '# 대조'(S1 FRED NASDAQ100·S3 ECOS) · calc_out_1125(35번·34번 중 31번) — '지금' 값(11/20 −19.8%)은 12/3 올리기 전 확인 대상
FIRST2 = ["2026년 11월 20일 종가로 나스닥100은 10월 6일 고점보다 19.8% 아래였습니다. 1986년부터 고점에서 10% 넘게 빠진 35번(끝난 34번 + 지금 1번)이 고점을 되찾기까지 걸린 날을 다 셌어요.",
          "끝난 34번 중 31번은 1년 안에 고점을 되찾았고, 20%보다 깊었던 8번 중에선 5번이었어요. 원화로 세면 고점이 6월 30일이라 더 깊게 빠졌어요. 고점에 한 번에 넣었을 때와 매달 나눠 넣었을 때 본전 날도 FRED·한국은행 원자료로 셌습니다."]
DIS = '특정 상품을 사거나 팔라는 뜻이 아닙니다. 지난 지수 값만 센 비교 자료이고, 지난 날수는 앞날을 말해 주지 않습니다.'
tpl = '\n'.join(FIRST2) + '\n' + DIS + '''

카페에 올린 하락 35번 전체 표(시작·바닥·깊이·되찾은 날·날수, 원화 포함): {CAFE}
파이어맵: https://firemap.kr/?utm_source=youtube&utm_medium=description&utm_campaign=ndx-1

{CHAPTERS}

출처
· 나스닥100 지수 일별 종가 1986-01-02~: FRED NASDAQ100(NASDAQ OMX Group, 가격지수 — 배당 빠짐) https://fred.stlouisfed.org/series/NASDAQ100
· 원·달러 매매기준율 일별(원화 값 본값): 한국은행 ECOS 731Y001 https://ecos.bok.or.kr/
· 원·달러 대조(뉴욕 정오 매입률, 2차): FRED DEXKOUS(연준 H.10) https://fred.stlouisfed.org/series/DEXKOUS
· FOMC 일정: 미국 연방준비제도 https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm
{STOCK}
계산 가정: 하락 한 번 = 그날까지 가장 높던 종가에서 10% 넘게 빠졌다가 그 고점 종가를 다시 넘은 날까지 · 날수는 달력 날 · 가격지수라 배당·환전 수수료·세금 빠짐 · 원화 값 = 지수 × 같은 날 매매기준율

내레이션은 AI 음성 내레이션(Google Cloud Text-to-Speech Chirp 3 HD)이에요. 숫자는 모두 위 원문에서 가져와 파이어맵이 계산했습니다.'''
bu = os.path.join(EP, 'bg_used.json')
src = json.load(open(bu, encoding='utf-8')) if os.path.exists(bu) else json.load(open(os.path.join(VID, 'public', 'bg', 'ndx1', 'stock', 'credits.json'), encoding='utf-8'))
credits = list(dict.fromkeys(c['desc_line'] for c in src if c.get('desc_line')))
cafe = m.get('cafe_url') or 'https://cafe.naver.com/firemap'
desc = tpl.replace('{CAFE}', cafe).replace('{CHAPTERS}', CH or '(챕터 — ndx1.json 뒤)').replace('{STOCK}', '\n'.join(credits))
m.update({
    'ep': 'NDX-1', 'series': '지수투자 — 나스닥100',
    'title': TITLES[0], 'title_by': "copywriter copy/ndx1/titles.md 1위 e(짝 비교 10/10 · 날짜판 4개도 e 2/2, 11/28) · 결론 숫자 없음 C-36", 'title_candidates': TITLES,
    'thumb_text_top': THUMB_TOP, 'thumb_text': THUMB_TEXT, 'thumb': THUMB,
    'thumb_status': "visual 12/2 d3('35번' 주황+우리 나스닥100 1986~ 선 화면) — AI 짝 비교 1:1(자리 편향) · 심사관 40·50·60 C-39 짝 판 순서 바꿔 2번 6/6 새판 · 이전 b2(copywriter 11/30 b2 대 b3 2/2, C-39 8/9) · 근거 visual/top1202/result.md",
    'desc_first2': FIRST2, 'desc_first2_src': "copywriter titles.md '박힌 날짜 시험' 제안 문장 + research.md 대조(S1·S4, calc_out_1125) · 12/3 올리기 전 확인에서 '지금' 값 바뀌면 고침",
    'tags': ['나스닥100', 'QQQ', '나스닥100 하락', '나스닥100 고점', '미국 지수 ETF'],
    'desc_tpl': tpl, 'desc': desc, 'chapter_titles': HEADS, 'chapters': chapters, 'chapters_note': note,
    'voice': f"Chirp 3 HD Charon {V.get('speakingRate')} · {V.get('done')}줄 · {V.get('seconds')}초",
    'missing': V.get('missing', 0),
    'publishAt': '2026-12-04T11:30:00+09:00', 'privacy': 'private', 'privacy_note': '예약 공개(private+publishAt) — 정해진 시각에 공개로 바뀜',
    'paid': False, 'coupang': None, 'synthetic': True, 'veo': False,
    'synthetic_note': 'AI 음성 내레이션 → containsSyntheticMedia True. AI 생성 그림 없음(판은 calc 값으로 그림, 실사는 Pexels)',
    'answers': {
        'q1_바꿔끼우기': "아니오 — FRED 1986년부터 일별 종가 10,307일로 −10% 넘은 하락 35번 전부를 직접 세어 한 표(점 그림)에 놓고 지금 하락을 그 위 점으로 둠, 원화 고점(6/30)을 ECOS로 따로 셈. 경쟁 24편 중 35번 전부를 한 표에 놓은 편 0·원화 고점 날 0(research.md 경쟁).",
        'q2_연달아보기': '예 — 앞 편 12/2 NDG-1(부동산)과 축이 다르고 이틀 띄움. 지수 축 앞 편 SQ-1(11/28, 섞는 비율)과 질문이 다름(고점 회복 날수).',
        'q3_약속이행': "예 — 제목 '언제 본전?'은 0장·2장이 '34번 중 31번 1년 안'·깊이별 날수로 바로 답하고, 썸네일 '하락 35번 언제 본전 됐나?'는 2장 점 그림과 표가 답한다.",
        'q4_조언으로들리나': "아니오 — 금지 말(사라·팔라·기회·바닥·전망) 0, 8장 '이번 하락이 어느 쪽이 될지는 지난 날수가 말해 주지 않아요'·끝 자막 '계산·비교 자료이며 매수·매도 권유가 아닙니다'·설명 면책 줄.",
        'q5_사람의몫': "예 — '같은 깊이 10번은 짧으면 석 달 길면 열 달'·'원화로 세면 고점 날이 달라 더 깊다'·'매달 넣었으면 아홉 달 가까이 먼저 본전'은 원자료로 갈라 낸 우리 판단."},
    'endscreen': {'how': 'Studio 최종 화면 — 업로드 뒤', 'status': '미정 — link-plan-1125.md 짝 표대로(채팅 세션 몫)'},
    'made_by': 'firemap-video-producer', 'made_at': '2026-12-02',
    'video': os.path.join(VID, 'out', 'ndx1_ds.mp4').replace('\\', '/'),
    'click_ok': [],
    'todo': '12/2 06:2x PD 첫 판 — 남은 것: visual 판 22장·motion 점 그림(12/2 18:00) → ndx1props.py → ndx1meta.py 다시(챕터) → lfrender text·editor stamp → 렌더 → screen·bgcheck·눈 검사·scorecard → 12/3 올리기 전 확인(FIRST2·지금 값) → cafe_url → gate·예약 12/4 11:30(관문 12/3 11:30)'})
json.dump(m, open(MP, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
open(os.path.join(EP, 'desc_1202.txt'), 'w', encoding='utf-8').write(m['title'] + '\n\n' + desc + '\n')
print(CH or note); print(f'설명 {len(desc)}자 · 실사 출처 {len(credits)}줄 · missing {m["missing"]} · 제목 {len(m["title"])}자')
