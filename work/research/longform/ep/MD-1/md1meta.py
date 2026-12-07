# MD-1 meta.json — video/md1.json(장 시작)·voice.json·bg_used.json(실사 출처) → meta.json + desc_1206.txt(editor 설명란 서명용)
#   py -3.12 work/research/longform/ep/MD-1/md1meta.py   (md1props.py 다음에. 장 카드·녹음·숫자가 바뀌면 다시)
# 12/6 22시 PD: NDX-1 ndx1meta.py 꼴.
#   제목 = copywriter copy/md1/titles.md 1위 #1(짝 비교 2쌍 2/2, 결론 숫자 없음 C-36·검색어 맨 앞 C-30)
#   썸네일 = visual/MD-1-thumb/md1_d3b_t136.png(visual 12/4 09:13 본안, copywriter 1위 문구 d3b)
#   설명 첫 두 줄 = calc_out_1202.txt 값(아래 assert) + research.md 원문 S1·S2 — 12/7 올리기 전 확인에서 바뀌면 FIRST2만 고친다
#   md1.json이 아직 없으면(visual 판 30장 전) 챕터는 비워 두고 todo에 적는다
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
EP = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(EP, '..', '..', '..', '..', '..'))
VID = os.path.join(ROOT, 'work', 'video')
PP = os.path.join(VID, 'md1.json')
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
MP = os.path.join(EP, 'meta.json')
m = json.load(open(MP, encoding='utf-8')) if os.path.exists(MP) else {}

# 숫자는 calc_out_1202.txt에서 읽어 맞는지 본다(사실표 기계 대조)
CO = open(os.path.join(EP, 'calc_out_1202.txt'), encoding='utf-8').read()
assert '최근 1년 415 · 그 전 1년 805' in CO
assert '단지 가운데 변화 +17.8% · 오른 곳 14 / 14 · 최대 10 · 최소 5' in CO
assert re.search(r'^10\|.*\|\+36\.9%$', CO, re.M) and re.search(r'^5\|.*\|\+3\.8%$', CO, re.M)
assert len(re.findall(r'^\d+\|조합설립인가\|', CO, re.M)) == 13

TITLES = ['목동 재건축 단지, 거래는 절반 가까이 줄었는데 값은 어떻게 됐을까? 14개 단지 1년 실거래', '목동 재건축, 조합 설립이 늦은 단지는 덜 올랐을까? 14개 단지 실거래로 다 세 봤다']   # 2위: copywriter 12/7 07:54 (copy/md1/titles.md #2, 공개 뒤 교체 대비)
THUMB = os.path.join(ROOT, 'work', 'research', 'visual', 'MD-1-thumb', 'md1_d3b_t136.png')
THUMB_TOP, THUMB_TEXT = '1단지~14단지 국토부 실거래', '거래 줄어든 목동 재건축 / 값은 내렸을까?'
THUMB_PILL = '1년 새 거래 805→415건'   # 12/7 PD: 그림 lines.json pill과 맞춤(ytlong 썸네일 글자 대조)
SC = open(os.path.join(EP, 'script.md'), encoding='utf-8').read()
HEADS = [re.sub(r'^\[?\d+\.\s*|\]$', '', h).strip() for h in re.findall(r'^## (.+)$', SC, re.M)]
HEADS[0] = '여는 말'; HEADS[-1] = '정리'          # [0. 여는 질문]·[8. 끝] — 끝은 정리 판부터라 '정리'(NDX-1과 같게)
assert len(HEADS) == 9, HEADS

chapters, CH, note = [], '', 'md1.json 없음 — visual 판 30장 뒤 md1props.py → md1meta.py 다시'
if os.path.exists(PP):
    P = json.load(open(PP, encoding='utf-8')); fps = P.get('fps', 30)
    starts = [0] + list(P['strip']['starts'])
    assert len(starts) == len(HEADS), (len(starts), len(HEADS))
    chapters = [[round(st / fps), h] for st, h in zip(starts, HEADS)]
    assert all(b[0] - a_[0] >= 10 for a_, b in zip(chapters, chapters[1:])), chapters
    fmt = lambda f: f"{int(f / fps) // 60}:{int(f / fps) % 60:02d}"
    CH = '\n'.join(f"{fmt(st)} {h}" for st, h in zip(starts, HEADS))
    note = f"video/md1.json strip.starts(md1props.py) — props 길이 {round(sum(s['frames'] for s in P['scenes']) / fps, 1)}초"

FIRST2 = ["목동신시가지 1~14단지 아파트 매매 실거래를 국토교통부 신고분으로 셌어요. 최근 1년(2025년 12월~2026년 11월 계약) 거래는 415건으로, 그 전 1년 805건의 절반 가까이로 줄었습니다.",
          "㎡당 가운데 값은 14개 단지 모두 그 전 1년보다 높았고, 오른 폭은 단지마다 4%에서 37%까지 달랐어요(한가운데 18% 정도). 14곳 중 13곳이 조합설립인가 단계이고 사업시행인가는 아직 한 곳도 없습니다. 조합원 지위 양도 제한(도시정비법 39조)도 원문으로 봤어요."]
DIS = '특정 단지를 사거나 팔라는 뜻이 아닙니다. 신고된 거래로 센 비교 자료이고, 거래가 적은 단지는 몇 건 차이로 값이 크게 움직입니다.'
tpl = '\n'.join(FIRST2) + '\n' + DIS + '''

카페에 올린 14개 단지 전체 표(단계·거래 전후·㎡당 값·84㎡): {CAFE}
파이어맵: https://firemap.kr/?utm_source=youtube&utm_medium=description&utm_campaign=md-1

{CHAPTERS}

출처
· 아파트 매매 실거래(양천구, 계약 2024-12~2026-11, 해제 거래 뺌): 국토교통부 실거래가 공개(공공데이터포털) https://rt.molit.go.kr/
· 재건축 진행 단계·추진경과: 서울시 정비몽땅 https://cleanup.seoul.go.kr/
· 정비구역 지정 고시: 토지이음 고시정보 https://www.eum.go.kr/
· 도시 및 주거환경정비법 제35조·제39조·제72조: 국가법령정보센터 https://www.law.go.kr/
· 투기과열지구 지정 공고·토지거래허가구역: 국토교통부·법제처 공고, 2025-10-15 주택시장 안정화 대책
{STOCK}
계산 가정: ㎡당 값 = 거래값 ÷ 전용면적, 단지마다 줄 세운 가운데 값 · 그 전 1년 = 2024-12~2025-11 계약, 최근 1년 = 2025-12~2026-11 계약 · 2026-12-01에 받은 신고분 기준 · 11월 계약은 신고 기한(30일)이 남아 덜 쌓였을 수 있음(12/7 다시 받으니 3단지 1건 늘고 8단지 1건 해제 — 합계 415건 그대로)

내레이션은 AI 음성 내레이션(Google Cloud Text-to-Speech Chirp 3 HD)이에요. 숫자는 모두 위 원문에서 가져와 파이어맵이 계산했습니다.'''
bu = os.path.join(EP, 'bg_used.json')
src = json.load(open(bu, encoding='utf-8')) if os.path.exists(bu) else json.load(open(os.path.join(VID, 'public', 'bg', 'md1', 'stock', 'credits.json'), encoding='utf-8'))
if isinstance(src, dict): src = list(src.values())
credits = list(dict.fromkeys(c['desc_line'] for c in src if isinstance(c, dict) and c.get('desc_line')))
cafe = m.get('cafe_url') or 'https://cafe.naver.com/firemap'
desc = tpl.replace('{CAFE}', cafe).replace('{CHAPTERS}', CH or '(챕터 — md1.json 뒤)').replace('{STOCK}', '\n'.join(credits))
m.update({
    'ep': 'MD-1', 'series': '부동산 — 재건축',
    'title': TITLES[0], 'title_by': "copywriter copy/md1/titles.md 1위 #1(짝 비교 2쌍 2/2) · 결론 숫자 없음 C-36", 'title_candidates': TITLES,
    'thumb_text_top': THUMB_TOP, 'thumb_text': THUMB_TEXT, 'thumb_pill': THUMB_PILL, 'thumb': THUMB,
    'thumb_status': "visual 12/4 09:13 본안 md1_d3b_t136(흰 줄 136px, copywriter 1위 문구 d3b) · 근거 visual/MD-1-thumb/lines.json",
    'desc_first2': FIRST2, 'desc_first2_src': "calc_out_1202.txt(415·805·+17.8%·14/14·10단지 +36.9%·5단지 +3.8%·조합설립인가 13) assert · research.md S1·S2·S5 · 12/7 올리기 전 확인에서 바뀌면 고침",
    'tags': ['목동 재건축', '목동신시가지', '목동 아파트 실거래가', '재건축 조합원 지위 양도', '양천구 아파트'],
    'desc_tpl': tpl, 'desc': desc, 'chapter_titles': HEADS, 'chapters': chapters, 'chapters_note': note,
    'voice': f"Chirp 3 HD Charon {V.get('speakingRate')} · {V.get('done')}줄 · {V.get('seconds')}초",
    'missing': V.get('missing', 0),
    'publishAt': '2026-12-08T11:30:00+09:00', 'privacy': 'private', 'privacy_note': '예약 공개(private+publishAt) — 정해진 시각에 공개로 바뀜',
    'paid': False, 'coupang': None, 'synthetic': True, 'veo': False,
    'synthetic_note': 'AI 음성 내레이션 → containsSyntheticMedia True. AI 생성 그림 없음(판은 calc 값으로 그림, 실사는 Pexels)',
    'answers': {
        'q1_바꿔끼우기': "아니오 — 국토부 실거래 1,220건을 14개 단지로 직접 나눠 거래 전·후·㎡당 가운데 값을 세고, 정비몽땅 단계·토지이음 고시·도시정비법 39·72조 원문을 한 편에 묶음. 경쟁 영상은 단지 몇 곳·호가 위주(toc_compare·shot_plan 경쟁 24장면).",
        'q2_연달아보기': '예 — 앞 편 12/4 NDX-1(지수)과 축이 다르고 나흘 띄움. 부동산 축 앞 편 NDG-1(12/2, 노도강 거래)과 지역·질문(재건축 단계·조합원 지위)이 다름.',
        'q3_약속이행': "예 — 제목 '값은 어떻게 됐을까?'는 3장이 14곳 ㎡당 변화(가운데 18% 정도, 4~37%)로 답하고, 썸네일 '값은 내렸을까?'도 같은 3장이 답한다.",
        'q4_조언으로들리나': "아니오 — 금지 말(사라·팔라·기회·바닥·전망) 0, 6장은 처지별 확인할 것(조합원 지위·토허 허가)만, 설명 면책 줄.",
        'q5_사람의몫': "예 — '단계가 앞선 단지가 더 오른 것은 아니다'(지정 순서 vs 오름폭 엇갈림)·'거래 7건 단지 값은 한 건에 흔들린다'는 원자료로 갈라 낸 우리 판단."},
    'endscreen': {'how': 'Studio 최종 화면 — 업로드 뒤', 'status': '미정 — 채팅 세션 몫'},
    'made_by': 'firemap-video-producer', 'made_at': '2026-12-06',
    'video': os.path.join(VID, 'out', 'md1_ds.mp4').replace('\\', '/'),
    'click_ok': [],
    'todo': '12/6 22시 PD 첫 판 — 남은 것: visual 판 30장·motion 장 카드 → md1props.py → md1meta.py 다시(챕터) → lfrender text·editor stamp(화면 글자·설명) → 렌더 → screen·bgcheck·눈 검사·scorecard → 12/7 올리기 전 확인(youtube-loop) → cafe_url → gate·예약 12/8 11:30'})
json.dump(m, open(MP, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
open(os.path.join(EP, 'desc_1206.txt'), 'w', encoding='utf-8').write(m['title'] + '\n\n' + desc + '\n')
print(CH or note); print(f'설명 {len(desc)}자 · 실사 출처 {len(credits)}줄 · missing {m["missing"]} · 제목 {len(m["title"])}자')
