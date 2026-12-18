# 네이버 블로그·카페 글 요소표 + 코드 검사. 요소는 출처가 있는 것만 넣었다(네이버 공식 도움말·검색 공식 블로그·서치어드바이저, 공개 저장소, 논문, 사장님 지시).
#   py -3.12 work/gen/cafe/elements.py <pkg>         → 코드 검사 결과(걸린 것만)
#   py -3.12 work/gen/cafe/elements.py --coverage    → work/gen/COVERAGE.md '블로그·카페' 절 본문
# 숫자 문턱은 짓지 않는다: 공식 숫자(제목 100자·태그 30개)만 그대로 쓰고, 나머지 '얼마나'는 우리 발행 글 실측 분포(ref_*)와 견준다.
#   실측 창 = 매체별 최근 발행 15편(PUB_N) — 이 15는 내 판단(12/3 어미 실측을 한 창과 같게 둠), 출처 없음.
import collections, glob, hashlib, json, os, re, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(os.path.dirname(HERE))
RESEARCH = os.path.join(WORK, 'research')
sys.path.insert(0, WORK)
PUB_N = 15

NS = 'https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo='
HB = 'https://help.naver.com/service/5593/contents/'
HC = 'https://help.naver.com/service/5622/contents/'
HS = 'https://help.naver.com/service/5626/contents/'
SA = 'https://searchadvisor.naver.com/guide/'
NB = 'github.com/0x8905/naver-blog-automation nblog/gate.py(MIT)'
MID = 'research/longform/loop/RULES.md 5-1 원론 금지·중급 이상만(사장님 2026-12-17, 카페도 같은 기준)'

# ───────── 요소표 ─────────
# m: b=블로그 c=카페 bc=둘 다 · auto: 자동 / 자동(기존) / 수동 / 해당 없음 / 사장님 결정
# req: WritingBench 질의(checklist.build_query)에 그대로 넣는 요구 한 줄 — 출처 문구를 우리말로 옮긴 것만
E = [
    dict(k='title_len', el='제목 길이 100자 이하', m='b', src=[HB + '15514'], code='elements.py:title_len', auto='자동',
         copied='도움말 숫자 100자 그대로', sig='—'),
    dict(k='title_body', el='제목이 본문을 대표(제목의 숫자·낱말이 본문에 있다)', m='bc', src=[NS + '220736004033', SA + 'content-basic'],
         code='elements.py:title_in_body · readcheck.title_kw_in_body', auto='자동', copied='제목 숫자는 본문에 그대로 있어야 한다(코드), 낱말은 readcheck 기존 검사',
         sig='제목 지시문은 optimize cafe_post·blog_post 갈래로 바뀐다', req='제목은 본문 내용을 대표해야 하고 본문에 없는 내용을 약속하지 않는다'),
    dict(k='title_repeat', el='제목에 같은 키워드 2회 이상 반복 금지', m='bc', src=[SA + 'markup-content', NS + '224335446939'],
         code='elements.py:title_repeat', auto='자동', copied='"2회 이상" 그대로', sig='—'),
    dict(k='title_special', el='제목 장식 특수문자', m='bc', src=[NS + '220736004033'], code='elements.py:title_special', auto='자동',
         copied='"과도한 특수문자" — 개수 기준은 공식에 없어 장식 기호(★♥【】 등)가 하나라도 있으면 지적', sig='—'),
    dict(k='clickbait', el='낚시 제목(제목과 내용 불일치)', m='bc', src=[NS + '224335446939', NS + '222147478268'],
         code='checklist.py(WritingBench 기준·예/아니오 항목)', auto='자동', copied='질의 요구 줄로 넣어 LLM 채점', sig='checklist 점수 기록',
         req='제목과 내용이 어긋나는 낚시성 제목을 쓰지 않는다'),
    dict(k='title_gen', el='제목 후보 생성·고르기', m='bc', src=['work/gen/cafe/run.py 기존'], code='run.py:main ⑥ · blog.py:title', auto='자동',
         copied='후보 5개 → 숫자 공식 원문 대조(pack.ask_lines)', sig='optimize 지시문(cafe_post·blog_post)이 제목 요청 뒤에 붙는다'),
    dict(k='title_dup', el='같은 제목 반복', m='bc', src=[SA + 'content-basic', NB], code='elements.py:title_dup', auto='자동',
         copied='nblog gate "같은 제목이 이미 큐에 있음" — 우리 지난 묶음 제목과 같으면 지적', sig='—'),
    dict(k='kw_stuff', el='키워드 과다 삽입', m='bc', src=[HS + '22928', HS + '22945'], code='elements.py:kw_stuff', auto='자동',
         copied='공식 % 기준 없음 → 주제어가 1,000자당 나온 횟수를 우리 발행 글 최댓값과 견줌', sig='발행 글이 쌓이면 기준 분포도 바뀐다'),
    dict(k='kw_context', el='맥락 없는 키워드 나열', m='bc', src=[NS + '224296857688'], code='checklist.py', auto='자동', copied='질의 요구 줄',
         sig='checklist 점수 기록', req='키워드를 맥락 없이 늘어놓지 않고 문장 안에서 쓴다'),
    dict(k='hidden', el='숨김 텍스트', m='bc', src=[NS + '224335446939', HS + '22928'], code='elements.py:hidden', auto='자동',
         copied='보이지 않는 글자(폭 없는 공백 등)를 찾는다', sig='—'),
    dict(k='reader', el='독자·목적(TPO)', m='bc', src=[NS + '224305800678'], code='storm_ko.ADD_READER · checklist.build_query', auto='자동',
         copied='독자(50대 전후)·목적을 질의에 적는다', sig='—', req='누가 왜 읽는지(50대 전후 독자, 배당·지수·부동산 정보)를 생각해 그 독자가 바로 쓸 정보를 준다'),
    dict(k='subhead', el='소제목·문단 나누기·짧은 문장', m='bc', src=[NS + '224296857688', SA + 'content-basic', NB],
         code='elements.py:subheads · readcheck', auto='자동', copied='nblog "H2 소제목 없음" → 카페 "## ", 블로그 "■"', sig='—',
         req='소제목으로 나누고 문단과 문장을 짧게 쓴다'),
    dict(k='howto', el='절차·비교·사례', m='bc', src=[NS + '224305800678'], code='checklist.py', auto='자동', copied='질의 요구 줄', sig='checklist 점수 기록',
         req='필요하면 절차·비교·실제 사례(공식 원문 값)로 보여 준다'),
    dict(k='no_info', el='"모은 정보에는 ~이 없다" 같은 빈 약속·자료 얘기', m='bc', src=['사장님 12/3 지시(사람이 읽고 걸리는 것: 깨진 약속·AI 티)', 'samdivstorm1205v2 손 읽기 12/3: "모은 정보에는 … 없으므로" 2곳'],
         code='elements.py:no_info', auto='자동', copied='글쓴이가 모은 자료를 말하는 문장(모은 정보·자료에는 … 없) 정규식', sig='Self-Refine 지적'),
    dict(k='hearsay', el='이름 없는 2차 출처("일부 자료는", "알려져")', m='bc', src=['사장님 12/2 "사실·숫자는 공식 원문에서만"', 'samdivstorm1205v2 손 읽기 12/3: "일부 자료는 … 특별 배당으로 소개"'],
         code='elements.py:hearsay', auto='자동', copied='이름 없는 출처 말(일부 자료·일부 보도·알려져·전해) 정규식', sig='Self-Refine 지적'),
    dict(k='fact_repeat', el='같은 사실(숫자)을 여러 번 다시 말함', m='bc', src=['순돌이 12/3 지시 "같은 사실을 2번 넘게 다시 말하면 걸리도록, 사실표 키나 숫자 단위로"', 'samdivstorm1205v2 손 읽기 12/3: 15.4% ×3 · 5,347원 누적 ×3'],
         code='elements.py:fact_repeat · pack.code_fix ③', auto='자동', copied='원·% 붙은 값을 문단 단위로 셈(한눈에 정리 뺌), 3문단부터 숫자를 잃지 않는 문장 지움', sig='Self-Refine 지적'),
    dict(k='claim_repeat', el='같은 주장(숫자 없는 말 포함)을 본문·요약에서 되풀이', m='bc',
         src=['사장님 12/3 "누적액은 연간 확정액이 아니므로 … 비교하면 안 된다"가 첫 문단·비교 기준·한눈에 정리 3번 — 요약 1회 + 본문 1회까지'],
         code='elements.py:claim_repeat · pack.code_fix ⑲', auto='자동', copied='12자 조각(cross_dup 자) 또는 원·% 값 모음이 같고 숫자가 포함 관계면 같은 주장, 본문 1·요약 1 넘으면 뒤의 것을 지움', sig='Self-Refine 지적'),
    dict(k='generic', el='이 글이 아니어도 되는 정의·훈계 문장', m='bc',
         src=['사장님 12/3 "현금 배당은 주주 계좌로 현금이 지급되는 방식이다" 등', '기억 no-filler-no-ai-tell "문장마다 할 일"'],
         code='elements.py:generic · pack.code_fix ⑳', auto='자동', copied='사실표(facts.txt) 숫자도 이 글의 고유명사(주제 이름·법 이름·원문 기관)도 없으면 지움', sig='Self-Refine 지적'),
    dict(k='why_change', el='가장 큰 변화(급등·급락)의 이유', m='bc',
         src=['사장님 12/3 "3분기 4,601원이 1·2분기의 12배인데 왜가 없다"'],
         code='rm.dart_dividend_reason · storm.official_for(직전 분기 대비 배수) · pack.code_fix ⑱ · checklist.FIXED', auto='자동',
         copied='결의일이 적힌 정기보고서 「배당에 관한 사항」 문장을 사실표로, 첫 문단에 배수·사유 한 문장씩', sig='checklist 고정 항목'),
    dict(k='buy_deadline', el='배당 받으려면 언제까지 사야 하나(매수 기한)', m='bc',
         src=['한국거래소 Global KRX Ex-dividends·Ex-rights 설명(T+2) https://global.krx.co.kr/contents/GLB/06/0602/0602010204/GLB0602010204T1.jsp'],
         code='rm.krx_settlement · pack.images 02 카드', auto='자동', copied='규칙(기준일 2영업일 전)만 — 휴장일 자료(특일정보 API 미신청 403)가 없어 날짜는 계산 안 함', sig='—'),
    dict(k='closing_repeat', el='같은 맺음꼴 반복("~해 보세요"·"~하는 편이 좋아요")', m='bc', src=['aitell.py 같은 문장 꼬리 두 어절 ×3(기존 기준)', 'samdivstorm1205v2 손 읽기 12/3: "확인해 보세요" ×3'],
         code='elements.py:closing_repeat · pack.code_fix ④', auto='자동', copied='aitell 꼬리 두 어절 ×3에서 앞 어절은 끝 음절만 봄, 세 번째부터 숫자를 잃지 않는 문장 지움', sig='Self-Refine 지적'),
    dict(k='year_gap', el='해마다 흐름에서 사이 해 건너뜀', m='bc', src=['checklist 점검 "연도별 흐름에서 중간 연도를 건너뛰지 않는가" 12/3 아니오', 'samdivstorm1205v2 손 읽기 12/3: 2019 빠짐 · 2020→2023'],
         code='elements.py:year_gap · pack.code_fix ②', auto='자동', copied='facts.txt 해마다 줄 기준, 건너뛰면 그 줄 값 그대로 목록', sig='Self-Refine 지적'),
    dict(k='sum_parts', el='합계·누계를 말하면 더한 값도 다 쓰기', m='bc', src=['사장님 12/3 지시(깨진 약속)', 'samdivstorm1205v2 손 읽기 12/3: 1~3분기 누계 5,347원인데 2분기 374원이 본문에 없음'],
         code='checklist.py(요구 줄 → 점검 항목)', auto='자동', copied='질의 요구 줄', sig='checklist 지적 → Self-Refine',
         req='합계·누계를 말하면 그 합을 이루는 값(분기별·연도별 금액)을 빠짐없이 함께 쓴다. 연도 흐름을 말하면 중간 해를 건너뛰지 않는다'),
    dict(k='meta_lead', el='첫 문단이 글 소개(메타 설명)로 끝나지 않기', m='bc',
         src=['arXiv 2503.05244 부록 C.6("An introduction or overview that does not truly complete the query is a failed response")', 'work/selfcheck.py SELF_TALK'],
         code='elements.py:meta_lead · checklist.py', auto='자동', copied='C.6 채점 규칙 + SELF_TALK 말 목록', sig='checklist 지적 → Self-Refine',
         req='첫 문단은 글을 소개하지 말고 독자가 찾는 답(핵심 값)부터 말한다'),
    dict(k='register', el='어미(문체) 일관', m='bc', src=['사장님 12/3 지시("어미가 섞인 것")', '기억 owner: 카페 합쇼·해요 / 블로그 평어체', 'work/selfcheck.py TARGET'],
         code='elements.py:register', auto='자동', copied='절마다 합쇼·해요·평어 비율이 우리 발행 글 절 비율 범위(실측)를 벗어나면 지적',
         sig='발행 글이 쌓이면 범위가 바뀐다', req={'c': '말투는 우리 카페 지난 글처럼 "-요"와 "-습니다"를 한 절 안에서 고르게 섞고, 절마다 섞는 비율이 크게 바뀌지 않게 한다(한 가지 어미로만 통일하라는 뜻이 아니다)',
              'b': '말투는 평어체("-다")로만 쓴다'}),   # 12/3 v2 시험: '말투 일관'을 채점기가 '한 어미로 통일'로 읽어 카페 섞어 쓰기(발행 글 실측)를 실패로 판정
    dict(k='table_text', el='표 내용은 검색에 안 잡힘 → 글로도', m='bc', src=[HB + '15520', HB + '15537', HC + '15278'],
         code='elements.py:table_text', auto='자동', copied='표 안 숫자가 표 밖 글에도 있는지', sig='—'),
    dict(k='img_text', el='그림 정보를 글로도 쓰기', m='bc', src=[NS + '224296857688', NS + '224305800678'], code='elements.py:img_text · pack.images(img_text.json)',
         auto='자동', copied='표지·그림 숫자가 본문에 있는지', sig='—', req='그림에 담은 핵심 숫자는 본문 글로도 쓴다'),
    dict(k='img_reuse', el='관련 없는·재사용 그림', m='bc', src=[NS + '224296857688', NS + '220754140850'], code='elements.py:img_reuse', auto='자동',
         copied='지난 묶음 그림과 바이트 해시가 같으면 지적', sig='—'),
    dict(k='cover', el='대표사진', m='bc', src=[HB + '15524', HC + '15338'], code='pack.cover · gates 대표사진 정사각형', auto='자동(기존)', copied='—', sig='—'),
    dict(k='caption', el='캡션이 제목 반복 금지', m='bc', src=[NS + '220736004033'], code='—', auto='해당 없음', copied='우리 묶음은 캡션을 달지 않는다(order.txt 꼴)', sig='—'),
    dict(k='alt', el='그림 대체텍스트(alt)', m='bc', src=[SA + 'content-basic'], code='—', auto='수동',
         copied='서치어드바이저(웹 문서) 안내뿐, 스마트에디터 ONE·카페 도움말에 alt 입력 칸 안내 없음(조사 확인 범위)', sig='—'),
    dict(k='source', el='출처·원문 표기', m='bc', src=[NS + '224296857688', HB + '15532', HC + '15251'], code='pack.write_pkg · blog.write_pkg · elements.py:source_line',
         auto='자동', copied='출처는 이름으로(본문 맨 주소는 링크 카드 깨짐 — readcheck)', sig='—', req='출처(공식 기관·문서 이름)를 밝힌다'),
    dict(k='official', el='공식 출처 인용·숫자 원문 대조', m='bc', src=[NS + '224296857688', '사장님 12/2 "숫자는 원문 출처 없으면 쓰지 않는다"'],
         code='storm.official_for · verify.verify(SAFE·RARR) · pack.keep_checked', auto='자동(기존)', copied='—', sig='—'),
    dict(k='causal', el='출처 없는 인과 주장', m='bc', src=['사장님 12/3 지시', 'SAFE(arXiv 2403.18802) rate'], code='checklist.py:causal', auto='자동',
         copied='인과 표지가 든 문장을 공식 원문만 지식으로 SAFE 판정', sig='checklist 지적 → Self-Refine', req='원인·이유를 말할 때는 공식 원문에 그 이유가 적혀 있을 때만 쓴다'),
    dict(k='tags_n', el='블로그 태그 30개 이하', m='b', src=[HB + '15541'], code='blog.py:tags · elements.py:tags', auto='자동', copied='30 그대로(naverpost도 [:30])', sig='—'),
    dict(k='tags_sum', el='태그가 글을 요약', m='b', src=[HB + '15425'], code='blog.py:tags · elements.py:tags', auto='자동',
         copied='태그 후보 중 본문에 있는 말만, 월 검색수(kwvol) 순', sig='kwvol 검색수가 바뀌면 고르는 태그도 바뀐다'),
    dict(k='cafe_tags', el='카페 태그', m='c', src=[HC + '12240'], code='elements.py:cafe_no_tags', auto='자동', copied='입력 불가(2026-12-02 공지) → 태그 줄을 안 쓴다', sig='—'),
    dict(k='scope', el='주제 일관성', m='bc', src=[NS + '224296857688', SA + 'content-basic'], code='aitell.scope_check · checklist.build_query', auto='자동(기존)',
         copied='배당·지수·부동산만(사장님 11/19)', sig='—'),
    dict(k='category', el='블로그 카테고리', m='b', src=[HB + '15233', NS + '220760111725'], code='blog.py:category', auto='자동',
         copied='지난 블로그 묶음 중 제목이 가까운 글의 카테고리 다수결', sig='—'),
    dict(k='board', el='카페 게시판', m='c', src=[HC + '15705', HC + '15683'], code='run.py --board', auto='자동(기존 인자)', copied='—', sig='—'),
    dict(k='head', el='카페 말머리·글 양식', m='c', src=[HC + '15706'], code='—', auto='해당 없음', copied='우리 카페 게시판은 말머리·양식을 쓰지 않는다(order.txt 꼴)', sig='—'),
    dict(k='public', el='공개·검색 허용', m='bc', src=[HB + '15420', HC + '15212'], code='naverpost 전체공개 선택', auto='자동(기존)', copied='—', sig='—'),
    dict(k='schedule', el='예약 발행·발행 시각', m='bc', src=[HB + '15428'], code='research/slots.json · naverpost', auto='사장님 결정', copied='빈도·시각은 사장님만(기억)', sig='—'),
    dict(k='interval', el='고정 간격·하루 상한(숫자 비공개)', m='bc', src=[NS + '220760111725', HB + '20795', HC + '855'], code='naverpost DAY_CAP', auto='자동(기존)',
         copied='블로그 1·카페 6(사장님)', sig='—'),
    dict(k='template', el='템플릿 대량 생산·자기 중복', m='bc', src=[NS + '224335446939', NS + '221570404745'], code='elements.py:self_dup', auto='자동',
         copied='지난 같은 매체 묶음과 12자 조각 겹침 — 기준은 발행 글끼리 겹침 최댓값(실측)', sig='—'),
    dict(k='length', el='충분한 길이', m='bc', src=[NS + '223367781299', NB], code='checklist.py · pack.bench(경쟁 글 글자 수)', auto='자동',
         copied='공식 숫자 없음 → 질의 요구 줄 + 경쟁 글 글자 수 비교(기존 bench)', sig='checklist 점수 기록', req='독자 질문에 충분히 답할 만큼 쓴다(공식 숫자 기준은 없다)'),
    dict(k='links', el='외부 링크 과다·같은 링크 반복·죽은 링크', m='bc', src=[NS + '224296857688', NS + '220748087250', NS + '221849996116'],
         code='elements.py:links', auto='자동', copied='같은 주소 2번 이상 지적, 주소마다 응답 확인', sig='—'),
    dict(k='img_link', el='그림 링크 고지', m='bc', src=[HS + '22928'], code='—', auto='해당 없음', copied='그림에 링크를 걸지 않는다', sig='—'),
    dict(k='affiliate', el='협찬·제휴 고지', m='bc', src=[NS + '224296857688', NS + '222115575681', HS + '22928', NB], code='elements.py:affiliate', auto='자동',
         copied='nblog "제휴 고지문구 없음" — 쿠팡 등 제휴 주소가 있으면 고지 줄 필수', sig='—'),
    dict(k='review', el='내돈내산 컴포넌트', m='b', src=[HB + '22399'], code='—', auto='해당 없음', copied='상품 후기 글이 아니다', sig='—'),
    dict(k='ai_notice', el='생성형 AI 사용 고지', m='bc', src=[NS + '223367781299', 'work/selfcheck.py 197행'], code='elements.py:ai_notice · pack.write_pkg · blog.write_pkg',
         auto='자동', copied='"생성형 AI를 활용했다면 해당 사실을 문서에 명시할 것을 권고" — 블로그 지난 고지 줄 꼴', sig='—'),
    dict(k='ai_leak', el='AI 자기소개·허용 외 문자', m='bc', src=[NB], code='elements.py:ai_leak', auto='자동', copied='AI_LEAK·FOREIGN 정규식 그대로', sig='—'),
    dict(k='machine', el='기계적으로 만든 티', m='bc', src=[NS + '221570404745'], code='aitell.gate_pkg · checklist.py', auto='자동(기존)', copied='—', sig='aitell 점수'),
    dict(k='cross_dup', el='블로그↔카페 같은 글 금지', m='bc', src=[NS + '221387860477', HB + '9564', HS + '11951', '기억 blog-noindex 9/29 12자 조각 실측 0.00'],
         code='elements.py:cross_dup', auto='자동', copied='12자 조각 겹침(출처·고지 줄 뺌), 발행 글 실측 0.00이 기준', sig='—'),
    dict(k='update', el='지난 글 갱신', m='bc', src=[NS + '224296857688', HS + '22929'], code='카페: work/cafeedit.py(naverpost edit·editimg, 기존) · 블로그: 없음', auto='수동',
         copied='카페는 적용 코드(cafeedit.py — editor 통과 표시 edit-ok 뒤 --apply)가 있지만 갱신할 글 고르기·새 원고 만들기는 이 생성기에 안 이어졌고, '
                '적용은 로그인 편집기라 이번 지시(로그인·발행 금지)로 시험 못 함. 블로그 글 고치기 코드는 없음', sig='—'),
    dict(k='wrong', el='틀린 정보·전화번호·개인정보', m='bc', src=[NS + '224335446939', HS + '22928'], code='verify.verify · elements.py:pii', auto='자동',
         copied='전화번호·주민번호 꼴 정규식', sig='—'),
    dict(k='disclaim', el='투자 권유 아님', m='bc', src=['사장님 지시', 'work/disclaim.py'], code='pack.DISCLAIM · editgate.disclaim_check', auto='자동(기존)', copied='—', sig='—',
         req='특정 종목을 사거나 팔라고 권하지 않는다'),
    dict(k='closing', el='마무리(한눈에 정리·기준일·출처)', m='bc', src=['work/research/samdiv1103·jamwon1001 지난 묶음 꼴'], code='pack.write_pkg · blog.write_pkg', auto='자동',
         copied='공식 마무리 꼴은 없음 → 지난 묶음 꼴', sig='—'),
    dict(k='wb', el='질의별 기준 5개 채점(글 잘 쓰기)', m='bc', src=['arXiv 2503.05244', 'github.com/X-PLUG/WritingBench(Apache-2.0)'], code='checklist.py', auto='자동',
         copied='부록 C.5 기준 만들기·C.6 채점 프롬프트 한국어판, 기준마다 따로 채점 후 평균', sig='checklist.json 점수 → optimize record extra'),
    dict(k='checkeval', el='예/아니오 점검 항목', m='bc', src=['CheckEval arXiv 2611.04091'], code='checklist.py:items', auto='자동',
         copied='기준을 긍정문 예/아니오 항목으로 쪼갠다(부정문은 불일치 5.6배)', sig='못 지킨 항목 → Self-Refine'),
    dict(k='omni', el='개요 넓히기', m='bc', src=['arXiv 2501.09751', 'github.com/zjunlp/OmniThink(MIT)'], code='omnithink.py · run.py ②-2 · blog.py ②', auto='자동',
         copied='MindMap(GenConcept·ExtendConcept, depth 2) → PolishPageOutline', sig='—'),
    dict(k='refine', el='지적받은 곳 고치기', m='bc', src=['Self-Refine arXiv 2303.17651'], code='pack.refine · run.py ⑧ · blog.py', auto='자동', copied='—', sig='관문·checklist 지적'),
    dict(k='feedback', el='성과 되먹임(카페 조회·댓글, 블로그 공감·댓글·색인)', m='bc', src=[HC + '21851', HC + '5064', HS + '22924'], code='feedback.py → optimize.record·decide · daily.py(매일 cycle, --slot 발행 뒤 optimize.link)',
         auto='자동', copied='카페 ArticleListV2dot1(readCount·commentCount), 블로그 공개 post-list(sympathyCnt·commentCnt)', sig='Thompson 배정·OPRO 새 지시문'),
    dict(k='daily', el='하루치 지휘(주제 → 카페판·블로그판 → 관문 → 발행)', m='bc', src=['work/gen/daily.py 단계 표(12/3)', 'work/gen/topicfind/out/cafe_topics.json·blog_topics.json'],
         code='daily.py:main(만들기·대기) · daily.py:slot_main(--slot 칸 발행·빈칸 메우기)', auto='자동', copied='topicfind argv를 run.py에 그대로, 칸 시각은 옛 firemap-write(-b) 지시문에서 옮긴 SLOTS, 발행은 naverpost.py 관문 그대로(강제 인자 없음), 메우기는 work/watchdog.py 순서', sig='시간 예산 = 지난 기록의 한 편 최대 소요'),
    dict(k='blog_views', el='블로그 글별 조회수·검색 유입', m='b', src=['기억 "조회수·유입경로는 공개 안 됨"'], code='—', auto='수동',
         copied='글별 조회·유입은 로그인한 통계 화면에만 있다(공개 API 없음), 로그인 금지', sig='—'),
    # ── 12/17 사장님 "카페 글도 이 기준으로 바꿔" = research/longform/loop/RULES.md 5-1 '원론 금지·중급 이상만' ①~⑧ (근거 reports/시장 수요 주제 조사.md 3-1·6·9절) ──
    dict(k='term_def', el='용어 설명·정의 문장 금지', m='bc', src=[MID, '시장 수요 주제 조사.md 3-1(용어 질문 1,442개 중 18개)·6절(깊은 분석 7편 중 5편 용어 설명 없음)'],
         code='elements.py:term_def · storm_ko.ADD_MID', auto='자동', copied='"~이란 ~을 말합니다"·"~란 무엇"·"~라는 뜻입니다"·"줄임말" 꼴 정규식', sig='checklist 지적 → Self-Refine',
         ),
    dict(k='lead_number', el='첫 문단에 결과 숫자', m='bc', src=[MID + ' ⑤', '시장 수요 주제 조사.md 6절 "30초 안에 결과 숫자"'],
         code='elements.py:lead_number · storm_ko.ADD_MID', auto='자동', copied='첫 문단(meta_lead와 같은 문단)에서 날짜·시점 숫자(해·월·일·분기)를 뺀 뒤 숫자가 남는지',
         sig='checklist 지적 → Self-Refine'),
    dict(k='basis_date', el='기준일·가정 밝히기', m='bc', src=[MID + ' ⑤', '시장 수요 주제 조사.md 9절 "기준일과 가정을 말로 밝힌다"'],
         code='elements.py:basis_date · pack.write_pkg 기준일 줄 · storm_ko.ADD_MID', auto='자동', copied='"기준일" 말과 날짜(YYYY-MM-DD·YYYY년 M월)가 한 줄에 있는지',
         sig='checklist 지적 → Self-Refine'),
    dict(k='counter', el='결론에 불리한 반례 1개 + 조건부 결론', m='bc', src=[MID + ' ⑤·⑥', '시장 수요 주제 조사.md 9절 "반례"·"단정 뒤에는 조건"'],
         code='storm_ko.ADD_MID(지시문만)', auto='지시', copied='생성 지시문 줄 — 관문 아님', sig='—'),
    # ↑ 12/17 dry(pair1217-YnsLem): 이 넷을 WritingBench 질의 요구 줄(req)로도 넣었더니 LLM 점검이 '반례'·'첫 문단 기준일·가정'을 아니오로 답했다.
    #   지시 '새 관문이 다 막으면 적용 말고 보고' → 질의 요구 줄은 빼고, 보정(지난 글 625개·오늘 글)에서 오탐 없던 코드 검사(term_def·lead_number·basis_date·legal_ad·filler)만 관문에 둔다.
    dict(k='legal_ad', el='투자 권유·현재 매물 광고 문구', m='bc',
         src=[MID + ' ⑦·⑧ 법 경계', '공인중개사법 제18조의2③(개업공인중개사 아닌 자의 중개대상물 표시·광고 금지) — 서울시 news.seoul.go.kr/safe/archives/518733',
              '금융위 2021 보도자료 fsc.go.kr/po010105/75847'],
         code='elements.py:legal_ad', auto='자동', copied='"꼭 사세요"·"매수 추천"·"목표가 숫자"·"수익 보장" 꼴(바로 뒤 부정 "않/아니/없"은 뺌) + 호가·현재 매물의 가격·조건 문장(실거래는 뺌)',
         sig='checklist 지적 → Self-Refine'),
    dict(k='filler', el='사람인 척하는 추임새·더듬기', m='bc', src=[MID + ' ⑤ (사장님 "똑똑하게 말해야지")', '시장 수요 주제 조사.md 9절 "추임새나 더듬는 말은 없다"'],
         code='elements.py:filler · storm_ko.ADD_MID', auto='자동', copied='문장 첫머리 "음,·어,·아,·흠…" · "뭐랄까·있잖아요·ㅎㅎ·ㅋㅋ·(웃음)" 정규식', sig='checklist 지적 → Self-Refine'),
    dict(k='source_clutter', el='본문에 출처·방법 말 없음 · 출처는 끝 한 줄', m='bc', src=['사장님 12/17 "쓸데없는 출처 같은 걸 넣어서 지저분하게 쓰지 마"', 'work/research/helio1203/pkg c00·c01·c06(실제 예)'],
         code='elements.py:source_clutter · pack.footer · pack.code_fix ⑧ · storm_ko.ADD_CLEAN', auto='자동',
         copied='본문(끝 메타 제외)의 "출처·자료:·자료는·내려받·http·※"(계획된 링크 한 줄 제외) · 끝 메타 2줄 초과 · 끝 줄 "기준일 … · 출처 …" 꼴', sig='checklist 지적 → Self-Refine',
         # 12/17 dry: WritingBench 기준이 '원화 계산 방식과 근사 여부를 설명했는가'·'관측 기간과 기준일을 밝혔는가'를 만들어 사장님 규칙(본문에 방법·용어 설명 금지)과 거꾸로 막았다 → 질의에 규칙을 넣는다
         req='본문에는 숫자와 그 해석만 씁니다. 자료를 어디서·어떻게 받았는지, 계산 방식, 용어 뜻, 뺀 것은 쓰지 않습니다. 결론을 바꿀 수 있는 한계만 한 문장으로 씁니다. 기준일과 출처는 글 끝 "기준일 … · 출처 …" 한 줄로만 밝히고, 그 아래 투자 권유 아님·생성형 AI 사용 고지 한 줄을 둡니다(법·정책 고지).'),
]
REQ = {x['k']: x['req'] for x in E if x.get('req')}


# ───────── 묶음 읽기 ─────────
def load(pkg):
    order = open(os.path.join(pkg, 'order.txt'), encoding='utf-8').read().splitlines()
    medium = 'blog' if order and '블로그' in order[0] else 'cafe'
    meta = {}
    for l in order:
        m = re.match(r'^(카테고리|태그|게시판)\s*[:：]\s*(.+)$', l.strip())
        if m: meta[m.group(1)] = m.group(2).strip()
    parts = [(l.strip(), open(os.path.join(pkg, l.strip()), encoding='utf-8').read()) for l in order if re.match(r'^[bc]\d\d\.txt$', l.strip())]
    imgs = [os.path.join(pkg, l.strip()) for l in order if l.strip().startswith('img/')]
    tf = os.path.join(pkg, 'title.txt')
    title = open(tf, encoding='utf-8').read().strip() if os.path.exists(tf) else ''
    img_text = []
    for f in ('cover_meta.json', 'img_text.json'):
        p = os.path.join(pkg, f)
        if os.path.exists(p):
            j = json.load(open(p, encoding='utf-8'))
            img_text += ([str(j.get(k, '')) for k in ('topic', 'num', 'sub') if j.get(k)] if f == 'cover_meta.json'   # cafecover.py가 그림에 쓰는 글 칸만
                         else [t for x in j.values() for t in x if isinstance(t, str)])
    return {'pkg': pkg, 'medium': medium, 'title': title, 'parts': parts, 'body': '\n\n'.join(t for _, t in parts), 'meta': meta,
            'tags': [t.strip() for t in meta.get('태그', '').split(',') if t.strip()], 'imgs': imgs, 'img_text': img_text}


def published(medium, n=PUB_N):
    """우리가 실제로 발행한 묶음(published.txt에 그 매체 주소) 최근 n개."""
    key = 'cafe.naver' if medium == 'cafe' else 'blog.naver'
    out = []
    for d in glob.glob(os.path.join(RESEARCH, '*', 'pkg')):
        p = os.path.join(d, 'published.txt')
        try:
            if os.path.exists(p) and key in open(p, encoding='utf-8').read(): out.append((os.path.getmtime(p), d))
        except Exception: pass
    return [d for _, d in sorted(out)[-n:]]


NUM = re.compile(r'\d[\d,]*(?:\.\d+)?')
def nums(s): return {m.group(0).replace(',', '') for m in NUM.finditer(s) if len(m.group(0).replace(',', '')) >= 2}
def is_meta_line(l): return l.strip().startswith(('※', '출처', '자료:', '- 출처', '- 자료', '- 확인용', '- 계산', '- 이 글은', 'http', '기준일 ', FOOT_NOTE_HEAD))   # 12/17 끝 두 줄(pack.footer)도 메타
FOOT_NOTE_HEAD = '투자 권유가 아니며'   # pack.FOOT_NOTE 첫머리(pack이 elements를 부르므로 여기 둔다)
# 12/17 사장님 "카페에 글 쓸 때 내용에 쓸데없는 출처 같은 걸 넣어서 지저분하게 쓰지 마." — 본문(끝 출처 줄 제외)에 있으면 안 되는 출처·방법 말.
#   꼴은 조정자 12/17 지시 4의 낱말 그대로: '출처', '자료:', '자료는', '내려받', 'http', '※'.
SRC_TALK = re.compile(r'출처|자료\s*[:：]|자료는|내려받|에 따르면|https?://|※|\b(?:[a-z0-9-]+\.)+(?:kr|com|org|net)\b')   # 맨 도메인(helio1203 c06 'rt.molit.go.kr')도 주소 · 12/17 dry(tf1217-3) '한국거래소에 따르면 …'도 어디서 받았는지 말
FOOT_L = re.compile(r'^기준일 \S+ · 출처 \S')
def planned_link(l):
    """계획된 링크 한 줄(readcheck.PLANNED_LINK — 우리 계산기 utm·우리 영상 youtu.be): 출처가 아니라 editgate.calc_check가 요구하는 줄."""
    try: import readcheck
    except ImportError: sys.path.insert(0, WORK); import readcheck
    return bool(readcheck.PLANNED_LINK.fullmatch(re.sub(r'^\s*[-•·]\s*', '', l.strip())))
def tail_split(body):
    """(본문 줄, 끝 메타 줄): 끝에서부터 메타(is_meta_line)인 줄을 끝 묶음으로 본다. 빈 줄은 뺀다."""
    ls = [l for l in body.split('\n') if l.strip()]
    k = len(ls)
    while k and (is_meta_line(ls[k - 1]) or _tail_note(ls[k - 1])) and not planned_link(ls[k - 1]): k -= 1   # 계산기 줄(맨 주소로 시작)은 끝 안내가 아니다
    return ls[:k], ls[k:]
def _tail_note(l):   # 끝 안내 줄: 권유 아님(disclaim.PAT 꼴) 또는 AI 고지
    return bool(re.search(r'(권유|팔라는|라는 뜻)[^\n]{0,30}?(아닙니다|아니|아님)', l) or re.search(r'생성형\s*AI', l))
def source_clutter(P):
    body, tail = tail_split(P['body'])
    out = [f'본문에 출처·방법 말 "{m.group(0)}" — 숫자와 해석만, 출처는 끝 한 줄로: {l.strip()[:60]}'
           for l in body if (m := SRC_TALK.search(l)) and not planned_link(l)]
    if len(tail) > 2: out.append(f'끝 출처·안내 줄 {len(tail)}줄(2줄까지) — "기준일 YYYY-MM-DD · 출처 기관" 한 줄 + 권유 아님 한 줄: ' + ' / '.join(t.strip()[:30] for t in tail))
    if not tail or not FOOT_L.match(tail[0].strip()): out.append('끝 출처 줄 없음 — 글 맨 끝에 "기준일 YYYY-MM-DD · 출처 기관 이름" 한 줄')
    return out
def text_lines(body): return [l for l in body.split('\n') if l.strip() and not is_meta_line(l)]


# ───────── 검사(돌려주는 값: 지적 문자열 목록, 비면 통과) ─────────
def title_len(P): return [f'제목 {len(P["title"])}자 > 100자'] if P['medium'] == 'blog' and len(P['title']) > 100 else []


def title_in_body(P):
    miss = sorted(nums(P['title']) - nums(P['body']))
    return [f'제목 숫자 {", ".join(miss)}가 본문에 없음'] if miss else []


def _words(s): return re.findall(r'[가-힣A-Za-z0-9]{2,}', s)
def title_repeat(P):
    import readcheck   # title_nouns는 앞 3개만 돌려줘서 형태소는 kiwi로 직접(같은 품사 거르기)
    try: ns = [t.form for t in readcheck.kiwi().tokenize(P['title']) if t.tag in ('NNG', 'NNP', 'SL') and len(t.form) >= 2]
    except Exception: ns = _words(P['title'])
    rep = sorted({w for w in ns if sum(1 for x in ns if x == w) >= 2})
    return [f'제목에 "{w}" 2회 이상' for w in rep]


DECOR = re.compile(r'[★☆♥♡◆◇■□●○▶▷◀◁【】『』♣♠※✔✅🔥]')
def title_special(P):
    s = DECOR.findall(P['title'])
    return [f'제목 장식 기호 {"".join(s)}'] if s else []


def title_dup(P):
    same = []
    for d in glob.glob(os.path.join(RESEARCH, '*', 'pkg', 'title.txt')) + glob.glob(os.path.join(HERE, 'out', '*', 'pkg*', 'title.txt')):
        if os.path.dirname(os.path.abspath(d)) == os.path.abspath(P['pkg']): continue
        try:
            if open(d, encoding='utf-8').read().strip() == P['title']: same.append(os.path.relpath(d, WORK))
        except Exception: pass
    return [f'같은 제목: {same[0]}'] if same else []


def _per_k(body, kw):
    t = re.sub(r'\s+', '', body); k = re.sub(r'\s+', '', kw)
    return t.count(k) * 1000 / max(len(t), 1) if k else 0


def kw_stuff(P, topic=None):
    kw = (topic or P['title']).split()[0] if (topic or P['title']).split() else ''
    if len(kw) < 2: return []
    v = _per_k(P['body'], kw)
    ref = []
    for d in published(P['medium']):
        try:
            Q = load(d); w = Q['title'].split()[0] if Q['title'].split() else ''
            if len(w) >= 2: ref.append(_per_k(Q['body'], w))
        except Exception: pass
    return [f'주제어 "{kw}" 1,000자당 {v:.1f}회 > 발행 글 최댓값 {max(ref):.1f}회({len(ref)}편)'] if ref and v > max(ref) else []


ZW = re.compile('[​‌‍⁠﻿­]')
def hidden(P):
    n = len(ZW.findall(P['body'] + P['title']))
    return [f'보이지 않는 글자 {n}개'] if n else []


def subheads(P):
    pat = r'^\s*■' if P['medium'] == 'blog' else r'^##\s'
    return [] if re.search(pat, P['body'], re.M) else ['소제목 없음(' + ('■' if P['medium'] == 'blog' else '## ') + ')']


SELF_RE = re.compile(r'(이|본|오늘|이번)\s*글(은|의|에서는|에서|에선)|정리(했|해 ?봤|해 ?보았|해 ?드릴|하겠)|알아보(겠|려고|도록|ㄹ게)|살펴보(겠|려고|도록)')
def meta_lead(P):
    import selfcheck
    first = next((t for _, t in P['parts']), '')
    para = next((p for p in re.split(r'\n\s*\n', first) if p.strip() and not p.strip().startswith('#')), '')
    hits = [w for w in selfcheck.SELF_TALK if w in para] + [m.group(0) for m in SELF_RE.finditer(para)]
    return [f'첫 문단이 글 소개(메타): "{h}" — {para.strip()[:80]}' for h in dict.fromkeys(hits)]


NO_INFO = re.compile(r'(모은|찾은|받은|제공된|주어진)\s*(정보|자료|사실표|문서)\w{0,3}\s[^.!?\n]*?(없|않)')
# 12/3 v2 블로그 "제공된 두 시점의 자료를 보면 …" — 없다·않다로 안 끝나도 '우리가 받은 자료' 얘기는 독자에게 뜻이 없다(NO_INFO를 넓힘, 말 목록은 그대로)
# 12/3 v14: Self-Refine이 img_text 지적에 "그림에는 '세후 389,245원'이 함께 표시돼 있어요"를 지었다 — 그림 얘기도 자료 얘기(그 숫자는 본문 다른 곳에 써야 한다)
# 12/3 v8: STORM 조사 단위 말 '조각'이 본문에 샜다("4분기 배당 금액과 일정은 이 조각에 제시되지 않았어요") — 같은 자료 얘기
DATA_TALK = re.compile(r'(모은|찾은|받은|제공된|주어진)\s*(?:[가-힣\d]+\s+){0,2}?(정보|자료|사실표|문서)|사실표|(?:이|이번|해당|위)\s*조각|조각에\s*(?:제시|나온|나와|있|적)|그림(?:에는|엔|에)\s*[^.!?\n]{0,40}?(?:표시|나와\s*있|적혀|담겨)')
DATA_CLAUSE = re.compile(r'^(?:[가-힣\d]+\s+){0,2}?(모은|찾은|받은|제공된|주어진)\s*(?:[가-힣\d]+\s+){0,2}?(정보|자료|사실표|문서)(?:를|을|에서는|에서|에)?\s*(?:보면|따르면|기준으로|살펴보면)\s*,?\s*')
def no_info(P):
    return [f'자료 얘기 문장(독자에게 빈 약속) — 지운다: {s.strip()[:90]}' for s in re.split(r'(?<=[.!?])\s+|\n', P['body']) if NO_INFO.search(s) or DATA_TALK.search(s)]


# ───────── 12/3 순돌이 지시: Self-Refine에 말로 시켜도 안 고쳐진 것은 코드로 센다(새 기준 숫자 없음) ─────────
def body_paras(P):
    """'한눈에 정리' 절·출처/고지 줄·소제목 줄을 뺀 문단(빈 줄로 나눔 — 붙은 목록 줄 묶음은 한 문단)."""
    out = []
    for _, t in P['parts']:
        if re.match(r'(## |■ ?)한눈에 정리', t.strip()): continue
        for p in re.split(r'\n\s*\n', t):
            ls = [l for l in p.split('\n') if l.strip() and not is_meta_line(l) and not l.strip().startswith(('#', '■'))
                  and not re.match(r'^\s*-\s*(기준일|지난 기록|자료 수집)', l)]
            if not ls: continue
            # 12/3 블로그 v28: 블로그는 목록 줄 사이에 빈 줄을 넣어(one_per_line) 해마다 표('· 2021년 1주당 1,444원'·2022·2023 같은 값)가 문단 셋으로 세어져 fact_repeat —
            #   끝맺음 없는 값 줄(표 칸, claim_units와 같은 기준)이 빈 줄 건너 이어지면 한 문단
            cell = lambda x: all(LIST_L.match(l) and not re.search(r'[.!?]$', l.strip()) for l in x.split('\n'))
            if out and out[-1][0] == id(t) and cell(out[-1][1]) and cell('\n'.join(ls)): out[-1] = (id(t), out[-1][1] + '\n' + '\n'.join(ls))
            else: out.append((id(t), '\n'.join(ls)))
    return [p for _, p in out]


FACT_TOK = re.compile(r'\d[\d,]*(?:\.\d+)?\s*(?:%p|%|원)')
def fact_tokens(s): return {re.sub(r'\s', '', m.group(0)) for m in FACT_TOK.finditer(s)}
def fact_repeat(P):
    """같은 사실 숫자(원·% 붙은 값)를 문단 3곳 넘게 다시 말함. 12/3 v2 카페: 15.4% ×3 · '5,347원은 9/30까지 누적' ×3.
    기준 '2번까지'는 지휘자 지시("같은 사실을 2번 넘게 다시 말하면 걸리도록") 그대로, '한눈에 정리'는 되짚는 절이라 뺀다."""
    c = collections.Counter(t for p in body_paras(P) for t in fact_tokens(p))
    return [f'같은 숫자 "{t}"를 {n}문단에서 말함 — 2문단까지만, 그 뒤는 지운다' for t, n in sorted(c.items()) if n > 2]


LIST_L = re.compile(r'^\s*[-·•*]\s+')
def claim_units(P):
    """주장 단위 [(한눈에 정리인가, 글)] — 문장(마침표로 나눔)과 목록 줄('- '·'· ' 한 줄 = 한 단위). 소제목·출처/고지 줄·끝맺음 없는 이름표 줄은 뺀다.
    fact_repeat(body_paras)와 달리 '한눈에 정리'도 넣는다(12/3 사장님 기준 '요약 1회 + 본문 1회까지')."""
    out = []
    for _, t in P['parts']:
        summ = bool(re.match(r'(## |■ ?)한눈에 정리', t.strip()))
        for l in t.split('\n'):
            if not l.strip() or is_meta_line(l) or l.strip().startswith(('#', '■', '|')) or re.match(r'^\s*-\s*(기준일|지난 기록|자료 수집|계산)', l): continue
            if LIST_L.match(l):   # 목록 줄은 문장으로 끝날 때만 주장(값만 늘어놓은 줄 '· 2025년 1주당 1,668원'은 표 칸)
                if re.search(r'[.!?]$', l.strip()): out.append((summ, LIST_L.sub('', l).strip()))
                continue
            for s in re.split(r'(?<=[.!?])\s+', l.strip()):
                if re.search(r'[.!?]$', s.strip()): out.append((summ, s.strip()))
    return out


def _sh(s, k=12):
    t = re.sub(r'\s+', '', s)
    return {t[i:i + k] for i in range(max(0, len(t) - k + 1))}
def _alln(s): return {m.group(0).replace(',', '') for m in NUM.finditer(s)}
def same_claim(a, b):
    """같은 주장: (12자 조각 겹침(cross_dup·self_dup과 같은 자) 또는 원·% 값 모음이 같음) 그리고 한쪽 숫자가 다른 쪽 숫자에 다 들어 있음.
    해마다 목록 줄('2021년 1주당 1,444원, 연결 배당성향 …')은 조각이 겹쳐도 숫자가 달라 다른 주장, '4,601원 … 지급 예정일 11월 27일'은 날짜를 더 말해 다른 주장."""
    ta, tb, na, nb = fact_tokens(a), fact_tokens(b), _alln(a), _alln(b)
    # 12/3 v24: '이번 배당은 직전 분기보다 계산하면 약 12.3배예요. 계산하면 이번 배당은 직전 분기의 약 12.3배예요.' — 어순이 달라 12자 조각이 안 겹쳤다 → 숫자 모음이 똑같으면 같은 주장
    return bool(na and na == nb and any(len(n.replace('.', '')) >= 2 for n in na)) or (((ta and ta == tb) or bool(_sh(a) & _sh(b))) and (na <= nb or nb <= na))
def claim_groups(units):
    """union-find로 같은 주장끼리 묶는다 → [[단위 번호…]]"""
    par = list(range(len(units)))
    def f(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i in range(len(units)):
        for j in range(i + 1, len(units)):
            if same_claim(units[i][1], units[j][1]): par[f(j)] = f(i)
    g = collections.defaultdict(list)
    for i in range(len(units)): g[f(i)].append(i)
    return [v for v in g.values() if len(v) > 1]
def claim_repeat(P):
    """같은 주장을 본문 2번 이상 또는 요약 2번 이상. 12/3 사장님: '누적액은 연간 확정액이 아니므로 … 비교하면 안 된다'가 첫 문단·비교 기준·한눈에 정리 3번인데
    fact_repeat가 못 잡음 — 원인 ① '한눈에 정리'를 셈에서 뺌 ② 원·% 값 없는 주장은 안 셈 ③ 본문 2문단까지 허용. 기준은 사장님 말 '요약 1회 + 본문 1회'."""
    U = claim_units(P); out = []
    for g in claim_groups(U):
        b, s = [i for i in g if not U[i][0]], [i for i in g if U[i][0]]
        if len(b) > 1 or len(s) > 1: out.append(f'같은 주장 본문 {len(b)}번·요약 {len(s)}번(본문 1·요약 1까지): ' + ' / '.join(U[i][1][:40] for i in g))
    return out


def facts_of_pkg(pkg):
    """묶음 옆 facts.txt(storm.fill_facts가 쓰는 공식 원문 사실표) — 없으면 None."""
    p = os.path.join(os.path.dirname(os.path.abspath(pkg)), 'facts.txt')
    return open(p, encoding='utf-8').read() if os.path.exists(p) else None
def proper_nouns(facts):
    """이 글의 고유명사: 사실표 '주제:' 첫 낱말(회사·종목 이름) + 사실표에 나온 법 이름(소득세법 등) + DART. 내가 짓는 목록 아님 — 사실표에서만 뽑는다."""
    m = re.search(r'주제:\s*(\S+)', facts)
    # 12/17 짝 글 '주제: S&P500·나스닥100, 원화로…': 첫 낱말이 'S&P500·나스닥100,'(쉼표·가운뎃점 붙음)라 본문 어디에도 그 꼴이 없어
    #   '나스닥100이 원화 기준에서도 앞섭니다'까지 일반론으로 지워졌다 → 가운뎃점으로 나누고 끝 문장부호를 뗀다(이름 자체는 사실표 첫 낱말 그대로)
    first = [x for x in (re.sub(r'[,.?!:;]+$', '', y) for y in re.split(r'[·/]', m.group(1))) if x] if m else []
    return {x for x in first + re.findall(r'[가-힣]+법(?=\s*제\d)', facts) + re.findall(r'([가-힣]{3,}) 원문(?::|\s*\|)', facts)   # '한국거래소 원문:'(rm.krx_settlement) · 12/4 사장님 승인: 표 형태 사실행 인식('| 한국거래소 원문 |')
            + (['DART'] if 'DART' in facts else []) if x}
def generic(P):
    """사실표 값도 이 글의 고유명사도 없는 문장 = 이 글이 아니어도 되는 정의·훈계(12/3 사장님: '현금 배당은 주주 계좌로 현금이 지급되는 방식이다' 등).
    판정은 코드: 두 자리 이상 숫자가 사실표(facts.txt)에 있거나, proper_nouns 중 하나가 들어 있으면 통과. 새 숫자 기준 없음(no-filler 원칙 '문장마다 할 일')."""
    # 12/18 저녁 사장님 반려(jdrate1218 v1): "카페글은 내용을 너무 줄이려고 숫자만 드립다 나열한거야."
    #   이 검사가 숫자 없는 문장을 모두 '일반론'으로 잡아, 숫자를 풀어 주는 문장까지 지워졌다(v2 초안에서 풀이 문장 30개가 걸림).
    #   → 같은 문단에 사실표 숫자가 든 문장이 있으면, 그 문단의 숫자 없는 문장은 그 숫자의 풀이로 본다(readcheck.num_spread가 요구하는 문장).
    #   숫자 하나 없는 문단의 정의·훈계(12/3 '현금 배당은 주주 계좌로 현금이 지급되는 방식이다')는 그대로 걸린다.
    facts = facts_of_pkg(P['pkg'])
    if not facts: return []
    fn, pn = nums(facts), proper_nouns(facts)
    paras = [p for p in re.split(r'\n\s*\n', P['body']) if p.strip()]
    backed = [p for p in paras if nums(p) & fn]
    explains = lambda s: any(s in p for p in backed)
    return [f'사실표 값·고유명사 없는 일반론: {s[:60]}' for _, s in claim_units(P) if is_generic(s, fn, pn) and not explains(s)]
def is_generic(s, fn, pn): return not (nums(s) & fn) and not any(p in s for p in pn)


def row_backed(s, facts):
    """12/4 순돌이: 사실표 규칙 줄이 받친 문장 — pack.code_fix ⑳ 정리 단계만 쓴다(관문 generic은 그대로).
    사실표 줄 '| <기관> 원문 | … | … | S14 …|'과 같은 출처 번호(S14)의 '| 위 원문을 옮긴 것 | <규칙> |' 줄이 있을 때,
    문장이 그 기관 이름(한국거래소)을 쓰고 규칙 줄의 숫자 낱말(예: '2영업일', 'T+2') 하나 이상을 함께 쓰면 받쳐진 것. 사실표에 없는 줄·낱말 예외는 없다."""
    if not facts: return False
    rows = [[c.strip() for c in l.strip().strip('|').split('|')] for l in facts.splitlines() if l.lstrip().startswith('|')]
    sid = lambda r: next((m.group(0) for c in r[2:] for m in [re.match(r'S\d+', c)] if m), None)
    orgs = {}
    for r in rows:
        m = len(r) >= 2 and re.fullmatch(r'([가-힣]{2,}) 원문', r[0])
        if m and sid(r): orgs.setdefault(sid(r), set()).add(m.group(1))
    tok = lambda t: set(re.findall(r'T\+\d|\d+[가-힣]+', t))
    for r in rows:
        if len(r) < 2 or not r[0].startswith('위 원문을 옮긴') or sid(r) not in orgs: continue
        if any(o in s for o in orgs[sid(r)]) and tok(s) & tok(r[1]): return True
    return False


def closing_key(s):
    """맺음꼴 — aitell '같은 문장 꼬리 두 어절'에서 앞 어절은 끝 음절만 남긴다('확인해 보세요'·'비교해 보세요' → '해 보세요')."""
    w = re.sub(r'[.!?…"\')\]]+$', '', s.strip()).split()
    return (re.sub(r'[^가-힣]', '', w[-2])[-1:] + ' ' + w[-1]) if len(w) >= 4 and re.search(r'[가-힣]', w[-2]) else None
def closing_repeat(P):
    """같은 맺음꼴 3번 이상(aitell 꼬리 두 어절 ×3 기준 그대로). 12/3 v2 카페: '확인해 보세요' ×3 · '편이 좋아요' ×3.
    목록 줄은 aitell --skip-list처럼 뺀다."""
    import aitell
    ss = aitell.sentences(aitell.skip_blocks('\n\n'.join(body_paras(P)))[0])
    c = collections.Counter(k for k in map(closing_key, ss) if k)
    return [f'같은 맺음 "~{k}" ×{n} — 둘까지만' for k, n in sorted(c.items()) if n >= 3]


YEAR_ROW = re.compile(r'^\|\s*(\d{4})년\(사업보고서[^|]*\|\s*1주 ([\d,\-]+)원(?: · 연결 배당성향 ([^%|]+)%)?(?: · 시가배당률 ([^%|]+)%)?', re.M)
def yearly(pkg):
    """facts.txt(묶음 폴더 옆)의 해마다 줄 {해: (1주 배당금, 연결 배당성향, 시가배당률)} — rm.dart_dividend가 쓰는 줄."""
    f = os.path.join(os.path.dirname(os.path.abspath(pkg)), 'facts.txt')
    if not os.path.exists(f): return {}
    return {int(m.group(1)): m.groups()[1:] for m in YEAR_ROW.finditer(open(f, encoding='utf-8').read())}
def year_gap(P):
    """사실표에 해마다 값이 있는데 본문이 그 사이 해를 건너뜀. 12/3 v2 카페 2019 빠짐 · 블로그 '2020년 → 2023년'(checklist '중간 연도를 건너뛰지 않는가' 아니오)."""
    Y = yearly(P['pkg'])
    said = sorted(y for y in Y if re.search(rf'(?<!\d){y}년', '\n'.join(text_lines(P['body']))))
    miss = [y for y in sorted(Y) if said and said[0] < y < said[-1] and y not in said]
    return [f'해마다 흐름에서 {", ".join(f"{y}년" for y in miss)}이 빠짐({said[0]}~{said[-1]}년 사이) — 건너뛰지 말고 해마다 목록으로'] if miss else []


HEARSAY = re.compile(r'일부\s*(자료|보도|기사|매체|전문가|분석)|일부에서는|알려져\s*있|전해졌|라는\s*(말|얘기|평가)이\s*있')
def hearsay(P):
    return [f'이름 없는 출처 — 공식 원문 값만 남기고 지운다: {s.strip()[:90]}' for s in re.split(r'(?<=[.!?])\s+|\n', P['body']) if HEARSAY.search(s)]


# 12/3 v10: 'ㅂ니다'는 낱자라 '다릅니다·보여줍니다'(완성 글자)를 못 잡아 평어로 셌다 → 합쇼 평서·의문은 끝 '니다·니까'로
# 12/3 b18: 끝 '니다'만 보면 평어 '아니다'(블로그 '연간 확정액이 아니다.')를 합쇼로 셌다 → '니다·니까' 앞 글자가 ㅂ받침(합·입·됩·습·릅…)일 때만
_B_JONG = ''.join(chr(0xAC00 + i * 28 + 17) for i in range(399))
H_END = re.compile(rf'([{_B_JONG}]니다|[{_B_JONG}]니까|십시오)[.!?]?$')
Y_END = re.compile(r'(요|죠)[.!?]?$')
P_END = re.compile(r'(다|라|까)[.!?]?$')
def _register(text):
    ss = [s.strip() for s in re.split(r'(?<=[.!?])\s+|\n', text) if s.strip() and not s.strip().startswith(('#', '■', '-', '|', '※', '출처', '자료', 'http'))]
    h = sum(1 for s in ss if H_END.search(s)); y = sum(1 for s in ss if Y_END.search(s)); p = sum(1 for s in ss if P_END.search(s) and not H_END.search(s))
    n = h + y + p
    return (h / n, y / n, p / n, n) if n else None


_REF = {}
def register_ref(medium):
    """우리 발행 글 절마다 (합쇼, 해요, 평어) 비율 — 분류된 문장 3개 이상인 절만(12/3 실측과 같은 거르기)."""
    if medium not in _REF:
        rows = []
        for d in published(medium):
            try:
                for _, t in load(d)['parts']:
                    r = _register(t)
                    if r and r[3] >= 3: rows.append(r[:3])
            except Exception: pass
        _REF[medium] = rows
    return _REF[medium]


def register(P):
    ref = register_ref(P['medium'])
    if not ref: return ['어미 기준 없음(발행 글 못 읽음)']
    lo = [min(r[i] for r in ref) for i in range(3)]; hi = [max(r[i] for r in ref) for i in range(3)]
    out, name = [], ('합쇼체', '해요체', '평어체')
    for f, t in P['parts']:
        r = _register(t)
        if not r or r[3] < 3: continue
        for i in range(3):
            if not lo[i] - 1e-9 <= r[i] <= hi[i] + 1e-9:
                out.append(f'{f}: {name[i]} {r[i]:.2f} — 발행 글 절 범위 {lo[i]:.2f}~{hi[i]:.2f}({len(ref)}절) 밖(말투가 절마다 바뀜)')
    return out


def table_text(P):
    # 12/18 저녁: 근거(네이버 도움말)는 편집기 '표' 칸 글자가 검색에 안 잡힌다는 것. 그런데 우리 발행기 naverpost.read_pkg는 .txt의
    #   마크다운 표를 md_tables_to_lines로 '첫칸: 머리 값, …' 글 줄로 바꿔 올린다(편집기 표를 만들지 않음) — 표 숫자도 글로 나간다.
    #   그래서 그 바꾼 줄을 표 밖 글로 친다. 바꾼 줄이 원래 표와 같은 숫자를 다 가지면 걸리지 않는다(사장님 '비교는 표 하나로' 12/18).
    try:
        sys.path.insert(0, WORK); from naverpost import md_tables_to_lines
        flat = md_tables_to_lines(P['body'])
        if not any(l.strip().startswith('|') for l in flat.split('\n')): return []
    except Exception: pass
    rows = [l for l in P['body'].split('\n') if l.strip().startswith('|')]
    if not rows: return []
    outside = '\n'.join(l for l in P['body'].split('\n') if not l.strip().startswith('|'))
    miss = sorted(nums('\n'.join(rows)) - nums(outside))
    return [f'표에만 있는 숫자 {len(miss)}개(검색 미반영): {", ".join(miss[:6])}'] if miss else []


def img_text(P):
    miss = [t for t in P['img_text'] if nums(t) and not nums(t) <= nums(P['body'])]
    return [f'그림 글 "{t[:40]}"의 숫자 {", ".join(sorted(nums(t) - nums(P["body"])))}가 본문에 없음' for t in miss]


def _md5(p): return hashlib.md5(open(p, 'rb').read()).hexdigest()
def img_reuse(P):
    mine = {_md5(p): p for p in P['imgs'] if os.path.exists(p)}
    seen = {}
    for d in glob.glob(os.path.join(RESEARCH, '*', 'pkg', 'img', '*.png'))[-3000:]:
        try: seen.setdefault(_md5(d), d)
        except Exception: pass
    return [f'{os.path.basename(p)} = 지난 그림 {os.path.relpath(seen[h], WORK)}' for h, p in mine.items() if h in seen]


def source_line(P):   # 12/17 끝 한 줄 꼴('기준일 … · 출처 …', pack.footer)도 출처 줄로 센다
    return [] if re.search(r'^(※\s*)?(출처|자료)\s*[:：]|^-\s*(출처|자료)\s*[:：]|^기준일 \S+ · 출처 \S', P['body'], re.M) else ['출처 줄 없음']


def tags(P):
    if P['medium'] != 'blog': return []
    out = [f'태그 {len(P["tags"])}개 > 30개'] if len(P['tags']) > 30 else []
    if not P['tags']: out.append('태그 없음')
    b = re.sub(r'\s+', '', P['body'])
    out += [f'태그 "{t}"가 본문에 없음' for t in P['tags'] if re.sub(r'\s+', '', t) not in b]
    return out


def cafe_no_tags(P): return ['카페 묶음에 태그 줄(입력 불가)'] if P['medium'] == 'cafe' and P['tags'] else []


def self_dup(P, ref_pairs=6):
    """지난 같은 매체 묶음과 12자 조각 겹침. 기준 = 발행 글끼리 겹침 최댓값(최근 ref_pairs편 서로 비교, 실측)."""
    pubs = published(P['medium'])
    mine = shingles(P['body'])
    if not mine or len(pubs) < 2: return []
    sh = {d: shingles(load(d)['body']) for d in pubs}
    base = [ovl(sh[a], sh[b]) for i, a in enumerate(pubs[-ref_pairs:]) for b in pubs[-ref_pairs:][i + 1:]]
    worst = max(((ovl(mine, s), d) for d, s in sh.items() if os.path.abspath(d) != os.path.abspath(P['pkg'])), default=(0, ''))
    return [f'지난 글 {os.path.relpath(worst[1], WORK)}와 12자 조각 겹침 {worst[0]:.3f} > 발행 글끼리 최댓값 {max(base):.3f}'] if base and worst[0] > max(base) else []


def shingles(body, k=12):
    t = re.sub(r'\s+', '', '\n'.join(text_lines(body)))
    return {t[i:i + k] for i in range(max(0, len(t) - k + 1))}
def ovl(a, b): return len(a & b) / len(a) if a else 0.0


def cross_dup(blog_pkg, cafe_pkg):
    """블로그·카페 묶음 12자 조각 겹침(출처·고지 줄 뺌). 9/29 실측(발행 원고 블로그 118 vs 카페 136) 최대 0.00 → 0.005 이상이면 지적."""
    B, C = load(blog_pkg), load(cafe_pkg)
    a, b = shingles(B['body']), shingles(C['body'])
    v = ovl(a, b)
    if round(v, 2) == 0: return [], v
    same = [l.strip() for l in text_lines(B['body']) if shingles(l) & b]
    return [f'블로그↔카페 12자 조각 겹침 {v:.3f}(발행 실측 0.00)'] + [f'겹친 문장: {s[:80]}' for s in same[:8]], v


URL = re.compile(r'https?://[^\s)\]>"]+')
def links(P, live=True):
    us = URL.findall(P['body']); out = []
    for u in sorted(set(us)):
        if us.count(u) >= 2: out.append(f'같은 주소 {us.count(u)}번: {u[:80]}')
        if live:
            try: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=15)
            except Exception as e:
                c = getattr(e, 'code', None)
                if c not in (403, 405, 429): out.append(f'열리지 않는 주소({c or type(e).__name__}): {u[:80]}')
    return out


AFF = re.compile(r'coupang\.com|link\.coupang|coupa\.ng|smartstore\.naver|aliexpress|amzn\.to')
def affiliate(P):
    if not AFF.search(P['body']): return []
    return [] if re.search(r'수수료|제휴|파트너스', P['body']) else ['제휴 주소가 있는데 고지 줄 없음']


AI_NOTICE = re.compile(r'생성형\s*AI|AI\s*\(|인공지능')
def ai_notice(P): return [] if AI_NOTICE.search(P['body']) else ['생성형 AI 사용 고지 줄 없음']


AI_LEAK = re.compile(r"(as an ai|language model|저는\s*ai|인공지능으로서|as a large language)", re.I)   # nblog/gate.py 그대로
FOREIGN = re.compile(r"[Ѐ-ӿ֐-׿؀-ۿऀ-ॿ฀-๿]")                                                      # nblog/gate.py 그대로
def ai_leak(P):
    return (['AI 자기소개 문장'] if AI_LEAK.search(P['body']) else []) + (['허용 외 스크립트 문자'] if FOREIGN.search(P['body']) else [])


PII = [(re.compile(r'\b0\d{1,2}-\d{3,4}-\d{4}\b'), '전화번호'), (re.compile(r'\b\d{6}-[1-4]\d{6}\b'), '주민등록번호 꼴')]
def pii(P): return [f'{n} 꼴: {m.group(0)}' for r, n in PII for m in r.finditer(P['body'])]


# ───────── 12/17 사장님 '원론 금지·중급 이상만'(RULES.md 5-1) — 카페·블로그도 같은 기준, 지시문 말고 코드로 ─────────
def _sents(P):
    """출처·고지 줄을 뺀 문장들(마침표·줄바꿈으로 나눔)."""
    return [s.strip() for l in text_lines(P['body']) for s in re.split(r'(?<=[.!?])\s+', l) if s.strip()]


# 정의 문장: '배당락이란 … 날을 말합니다' · 'ISA란 무엇일까' · '~의 줄임말입니다'
#   ('~라는 뜻이에요'는 '연간 확정액이 아니라는 뜻'처럼 숫자 해석에도 쓰여 넣지 않았다)
TERM_DEF = re.compile(r'[가-힣A-Za-z0-9)]\s?(?:이)?란\s[^.!?\n]{0,80}?(?:말합니다|말해요|말한다|뜻합니다|뜻해요|뜻한다|의미합니다|의미해요|의미한다|'
                      r'가리킵니다|가리켜요|가리킨다|일컫|이라고\s?(?:합니다|해요|한다|부릅니다|불러요))'
                      r'|[가-힣A-Za-z0-9)]\s?(?:이)?란\s?(?:무엇|뭘까|뭔가요|뭐예요|뭐죠|어떤\s?(?:것|뜻))'
                      r'|줄임말(?:입니다|이에요|예요|이다|로)')
def term_def(P):
    return [f'용어 정의 문장(원론 금지) — 지우고 결과 숫자로: {s[:80]}' for s in _sents(P) if TERM_DEF.search(s)]


# 날짜·시점 숫자(2026년·2026-09·202609·11월·27일·3분기)는 결과 숫자로 안 센다 — 지운 뒤 숫자가 남아야 한다(지수 101.60·39개·4,601원 모두 남음)
DATEISH = re.compile(r'(?:19|20)\d{2}\s?(?:년|[-./]\s?\d{1,2}(?:\s?[-./]\s?\d{1,2})?)|(?<!\d)(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?!\d)|\d{1,2}\s?(?:월|일|분기|시)(?![가-힣])|\d{1,2}\s?(?:월|분기)')
def lead_paragraph(P):
    first = next((t for _, t in P['parts']), '')
    return next((p for p in re.split(r'\n\s*\n', first) if p.strip() and not p.strip().startswith(('#', '■'))), '')
def lead_number(P):
    para = lead_paragraph(P)
    return [] if re.search(r'\d', DATEISH.sub(' ', para)) else [f'첫 문단에 결과 숫자 없음(날짜만 있거나 숫자 없음) — 첫 문장에 핵심 값부터: {para.strip()[:80]}']


BASIS = re.compile(r'기준일[^\n]{0,80}?(?:\d{4}\s?[-.년]\s?\d{1,2})|(?:\d{4}\s?[-.년]\s?\d{1,2}[^\n]{0,60}?기준)')
def basis_date(P):
    return [] if BASIS.search(P['body']) else ['기준일 표기 없음 — "기준일: YYYY-MM-DD"처럼 숫자의 기준 날짜를 밝힌다']


NEG_AFTER = re.compile(r'^[^.!?\n]{0,12}?(?:않|아니|없|못|금지|말아|마세요)')
LEGAL = re.compile(r'꼭\s?사(?:세요|야\s?(?:합니다|해요|한다)|라|십시오)|무조건\s?(?:사|매수|잡으)|매수\s?(?:를\s?)?추천|추천\s?(?:종목|매수)|사야\s?할\s?(?:종목|주식|아파트|단지)'
                   r'|목표\s?주가|목표가(?:는|를|로|은)?\s?[\d,]+|수익\s?(?:을|이)?\s?보장|지금\s?(?:당장\s?)?(?:사세요|사야|매수하세요|잡으세요)')
PRICE = re.compile(r'\d[\d,.]*\s?(?:억|천만|만\s?원|원)')
LISTING_NOW = re.compile(r'(?:현재|지금|최근)\s?(?:나와|올라|등록|게시)|급매로\s?나온|매물\s?(?:문의|연락)|연락\s?주세요|중개\s?(?:문의|해\s?드)')
DONE_DEAL = re.compile(r'실거래|거래된|거래됐|거래되었|계약된|신고된|거래\s?금액|거래가')
def legal_ad(P):
    """투자 권유·현재 매물 광고. ① 권유 문구(바로 뒤 12자 안에 '않·아니·없' 같은 부정이 오면 면책 문장이라 뺀다)
    ② 공인중개사법 제18조의2③: 호가 + 가격, 또는 매물 + (가격·지금 나와 있음·문의) — 이미 거래된 실거래 문장은 뺀다."""
    out = []
    for s in _sents(P):
        for m in LEGAL.finditer(s):
            if not NEG_AFTER.search(s[m.end():]): out.append(f'투자 권유 문구 "{m.group(0)}" — 지운다(유사투자자문·권유 금지): {s[:80]}'); break
        if ('호가' in s and PRICE.search(s)) or ('매물' in s and (PRICE.search(s) or LISTING_NOW.search(s)) and not DONE_DEAL.search(s)):
            out.append(f'현재 매물 호가·조건 소개(공인중개사법 제18조의2③) — 이미 거래된 실거래로 바꾼다: {s[:80]}')
    return out


FILLER = re.compile(r'(?:^|[.!?]\s+|\n)\s*(?:음+|어+|아+|에+|흠+|으음|저기요?|그러니까요)\s?[,…~]|뭐랄까|있잖아요|ㅎㅎ|ㅋㅋ|하하|\(웃음\)|\.\.\.\s?음')
def filler(P):
    return [f'사람인 척하는 추임새·더듬기 "{m.group(0).strip(" .!?\n")}" — 지운다' for m in FILLER.finditer(P['body'])]


CHECKS = [('title_len', title_len), ('title_body', title_in_body), ('title_repeat', title_repeat), ('title_special', title_special),
          ('title_dup', title_dup), ('kw_stuff', kw_stuff), ('hidden', hidden), ('subhead', subheads), ('meta_lead', meta_lead), ('no_info', no_info), ('hearsay', hearsay),
          ('fact_repeat', fact_repeat), ('claim_repeat', claim_repeat), ('generic', generic), ('closing_repeat', closing_repeat), ('year_gap', year_gap),
          ('register', register), ('table_text', table_text), ('img_text', img_text), ('img_reuse', img_reuse), ('source', source_line),
          ('tags', tags), ('cafe_tags', cafe_no_tags), ('template', self_dup), ('links', links), ('affiliate', affiliate),
          ('ai_notice', ai_notice), ('ai_leak', ai_leak), ('wrong', pii),
          ('term_def', term_def), ('lead_number', lead_number), ('basis_date', basis_date), ('legal_ad', legal_ad), ('filler', filler),
          ('source_clutter', source_clutter)]


def check(pkg, skip=()):
    P = load(pkg); out = []
    for k, fn in CHECKS:
        if k in skip: continue
        try: out += [(k, b) for b in fn(P)]
        except Exception as e: out.append((k, f'검사 실패 {type(e).__name__}: {str(e)[:80]}'))
    return out


def requirements(medium):
    """WritingBench 질의에 넣을 요구 줄(출처 있는 것만)."""
    return [(x['req'][medium[0]] if isinstance(x['req'], dict) else x['req']) for x in E if x.get('req') and medium[0] in x['m']]


def coverage_md():
    rows = ['| # | 요소 | 매체 | 출처 URL | 우리 코드(파일:함수) | 자동화 여부 | 무엇을 베꼈나 | 스스로 나아지는 신호 |', '|---|---|---|---|---|---|---|---|']
    for i, x in enumerate(E, 1):
        m = {'b': '블로그', 'c': '카페', 'bc': '둘 다'}[x['m']]
        rows.append(f"| {i} | {x['el']} | {m} | {' · '.join(x['src'])} | {x['code']} | {x['auto']} | {x['copied']} | {x['sig']} |")
    return '\n'.join(rows)


def count():
    na = [x for x in E if x['auto'] in ('해당 없음', '사장님 결정')]
    auto = [x for x in E if x['auto'].startswith('자동')]
    man = [x for x in E if x['auto'] == '수동']
    return len(E), len(na), len(auto), man


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1:] == ['--coverage']: print(coverage_md()); sys.exit()
    res = check(sys.argv[1])
    for k, b in res: print(f'걸림 {k} — {b}')
    print(f'코드 검사 {len(CHECKS)}종 · 걸림 {len(res)}')
