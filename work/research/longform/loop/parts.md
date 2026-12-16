# 화면 부품 목록 (RULES 6-3)
| 부품 | 파일 | 참고한 경쟁 영상 | 처음 쓴 편 | 그 편 성과 |
|---|---|---|---|---|
| 지수 타일·선 차트·손그림 동그라미 | video/src/Weekly.tsx | 수페TV·WSJ·이코노미스트(longform-research.md) | 시안 v2 | — |
| 동네 지도 줌·보행 경로·거래 점 그래프·평당가 막대 | video/src/Tour.tsx | 인플레하우스·거부킴TV | 공덕동 시안 v3 | — |
| 진행 막대(왼쪽 5칸)·숫자 카운트업·자막 카드·장면 틀(Page)·로고 | video/src/parts/fm.tsx | 똑재TV 목록 복귀(study/2026-09-30) | A-1(미공개) | — |
| 검색창 질문 카드·흐름도·원문 인용 카드·도넛·숫자 쌍·쌓은 막대·두 선 그래프·음수 막대·원화 표·보유 상위 10·세금 카드+쪼개기 막대·기준선 막대·월별 기둥·계산기 입력+나이 기둥 | video/src/A1.tsx(A-1 전용, 다음 편에서 쓰면 parts/로 옮김) | 수페TV·똑재TV·은퇴머니 그림 종류(longform-research.md) | A-1(미공개) | — |
| 선+고점→저점 음영(여는 장면)·같은 출발점 100 선·낙폭 막대+6~8월 달력 띠·작은 막대 3폭(1년 전 테두리)·이익률 선 3개·쌍 막대(이익 배수 vs 주가 배수)·Form 4 카운터+표·원문 카드→가격 변동 범위 띠·일정 카드·입력 카드+나이 막대(0축)·정리 표·문장 카드(목록에 없는 장) | video/src/E1.tsx(E-1 전용, 재료 ep/E-1/e1props.py → video/e1.json, 단계 시점은 문장 속 말로 찾음) | 경쟁 3편 ytbreak(ep/E-1/compare.md) | E-1(미공개) | — |
| 세로 막대 계열(강조·테두리·점선 추정 막대+오차 막대)·범위 띠+실제 점·전후 가로 막대(배수 꼬리표)·도넛·저울·한글 공시 원문 카드·계단 막대 | video/src/parts/charts.tsx(범용 — 숫자는 전부 props) · E1.tsx의 mu8·guide·seg·dsdx·stairs·quotes2·scale·outlook 장면이 씀 | 경쟁 3편 ytbreak(ep/E-1/compare.md) — 전망치 대신 공시 원문을 그리는 그림 | E-1(10/3 예정) | — |
| 조건 꼬리표(CondTag)·흐름도(상자+꺾은 화살표, Flow)·칸 채우는 계산식(Tokens, 빈칸 점선→채움+아래 이름)·절벽 막대(CliffBars, 하한 점선+점프 괄호 꼬리표)·달력 줄(MonthRows, 해마다 12칸+구간 칠하기)·기간 띠(PeriodBand, n개월 눈금)·단계 카드(StepCards)·체크리스트(CheckList) | video/src/parts/explain.tsx(범용 — 글·숫자 전부 props, 색은 fm.tsx 토큰만) · D1.tsx(재료 ep/D-1/d1props.py → video/d1.json, 장면 16종) | 제도 설명형(건보료) — 계산식·조문·시점을 그림으로 | D-1(무음 리허설 10/1) | — |

## beats.tsx (2026-10-02 motion) — 영상미 고칠 점 5개, 새 편부터 opt-in
- `HookNumber {to, digits, prefix, suffix, label, color, dark, x, y, size}` — 여는 장면 첫 1.2초 안 숫자. 마지막 값 = 사실표 값.
- `beatCues(cues, total, fps, maxGap=6)` + `<Beat cues n>{(focus, o) => ...}</Beat>` — 문장 시작 프레임(at(s,i))을 넣으면 6초 넘는 빈틈에 스스로 다음 요소로 초점을 옮긴다. `o(i)`를 각 요소 opacity로.
- `<Drift frames seed>` — 오래 머무는 표·원문 판을 장면 길이 동안 1.035배까지 천천히 민다.
- `HeroNumber {to, top, bottom, source, start}` — 화면 가득 숫자 하나. 한 편 2번까지, 여는 장면에 안 씀.
- `PenMark {kind: under|arrow|bracket, x, y, w, h, cue, seed}` — 펜 긋는 숫자는 글자색 잉크.
- `<Wipe seed dur at>` — 장면 맨 앞에 넣는다. 방향·띠 색이 seed(편 이름)로 바뀐다.
- 미리보기: Root.tsx `MotionKit` 컴포지션(12초), 렌더 ep/E-1/motion_preview/motionkit_5fix.mp4.
- 관문: `py -3.12 work/video/motioncheck.py <렌더 mp4>` — 첫 3초 움직임·정지 15초 이하. 경쟁 수치는 motion-bench.md.

## parts/ledger.tsx (2026-10-02 23:07, PD · E-2 테슬라에서 처음)
- ComboBarLine(10분기 매출 막대+이익률 선, 최고·최저 꼬리표) · Waterfall(총이익→비용→영업이익) · SlopeRows(전→후 기울기 줄, 값 글자 46px 벌림) · AreaCircles(넓이 비교 원 2개) · FillBar(계획 테두리 안 실적 채움+남은 칸+비교 막대). 다른 종목 장부 편에 그대로 쓴다.

## parts/rank.tsx (2026-10-03 02:31, PD · N-1 나 vs 남들에서 처음)
- PctStrip(100칸 띠 + 역삼각 자리 표시, 왼쪽=상위) · HundredBars(100칸 막대, cap 넘는 칸 ≈ 표시) · PctRuler(P10~P90 눈금자, 값 두 줄, 핀) · DivergeRows(0 기준 좌우 증감 막대, 음수 파랑 왼쪽). 나 vs 남들 다음 편에 그대로 쓴다.

## parts/receipt.tsx (2026-10-03 10:32, PD · R-1 1억의 1년 영수증에서 처음)
- ReceiptPaper(영수증 종이: 위에서 내려오며 줄마다 인쇄, 세금 빨강·통장 굵은 주황·빈 줄 빗금) · Stamp('확인 안 함' 비스듬 도장) · DotStrip(상품 하나 = 점 하나 띠, 중앙·최저·최고) · Coins(분배금 동전 n개 떨어짐). X-SERIES-1 영수증 다음 편에 그대로 쓴다.

## parts/reverse.tsx (2026-10-06 02:44, PD · M-1 월배당 거꾸로에서 처음)
- RuleCards(규칙 카드 줄, 안 나온 카드는 점선 자리표) · Gauge(가로 문턱 게이지: 문턱선·차오름·목표 꼬리표) · Timeline(구간 띠 3칸) · FlowBoxes(거꾸로 화살표 상자) · ProductCard(상품 카드 + 분배율·필요한 돈) · Calendar12(12칸 달력·동전) · GroupBars(묶음 막대, 나란히 — 쌓지 않음) · Grid(표·칸 도장·강조 칸). 쓰임 video/src/M1.tsx, 재료 ep/M-1/m1props.py
- 2026-10-06 02:44 PD · 공용 고침: motion/TallyBars 꼬리표 모드에서 valueText ''면 꼬리표 안 그림(빈 검은 점 생김) · motion/TallyFrame 자막([자막]) 길면 줄바꿈(nowrap이라 판 밖으로 넘쳤음)

## parts/gold.tsx (2026-10-07 02:36, PD · G-1 금값 영수증에서 처음)
- DivRows(0 기준 좌우 막대 — 이름 왼쪽 고정 칸·값 오른쪽 고정 칸이라 음수 글자가 이름을 안 덮음, 안 나온 줄 점선 자리표, total 줄) · LossRows(줄어든 만큼 막대 + 받는 돈 글자) · SplitBar(낸 돈을 두 몫으로 — 금값 몫/부가세, 겹치지 않음) · SpreadBand(기준값 위아래 살 때 +%/팔 때 −% 띠). 쓰임 video/src/G1.tsx(장면 28·종류 19), 재료 ep/G-1/g1props.py(calc_out 파싱 — 공개 전날 calc 재실행 뒤 다시 돌리면 끝, 대본 자막과 기준일 다르면 멈춤)
- (10/8 18:42 PD) parts/withdraw.tsx — C-1에서 처음: ScoreBoard(오른쪽 위 점수판, 칸 값만 바뀜)·Tank(통장 통+매달 빠지는 동전)·VsTiles(두 칸 대결)·Duo(두 사람+가운데 같은 돈)·Ruler(문턱 자, 문턱 선+채움)·YearBars(해마다 막대, 하락 파랑+태그)·StartTiles(시작 해 칸 줄, 조건 칸만 켜짐+묶음 상자). 재사용: 인출·은퇴 순서·문턱 주제.
- (10/9 06:33 PD) parts/weekly.tsx — W-1 '이번 주 뉴스가 내 돈에 얼마'에서 처음: WeekStrip(월~금 다섯 칸, 쉬는 날 빗금·연 날 막대 0축)·BridgeBars(바닥 자른 다리 막대 + '아래 n 생략' 물결 — 큰 금액 위 작은 차이, 환율 몫·주가 몫)·DotCount(점 n개 = n번, 오른쪽 큰 숫자)·NextCal(다음 주 달력 + 뒤 날짜 칩)·MiniLine(작은 선, 축 다른 두 값을 위아래로)·WeekTotal(오른쪽 위 '이번 주 영수증' 고정 칸 — 장마다 한 줄 채움, C-1 ScoreBoard와 같은 모양에 머리글만 props). 쓰임 video/src/W1.tsx(장면 26·종류 23), 재료 ep/W-1/w1props.py(calc_out·DART 표·ECOS 일별 파싱 — 매주 calc 뒤 다시 돌리면 끝). 재사용: W-2 이후 매주.
- (10/13 PD) video/src/H1.tsx — H-1 '84㎡ 1년 실거래 전부로 둘러본 세 동네'에서 처음(H-1 전용, 다음 부동산 편에서 쓰면 parts/로 옮김): MapView(세 동네 tour json 셋을 한 좌표계 미터로 — 단지 경계·평당 색·보행로 그려짐·손품 씨네 핀, 시점은 줄마다 views로 옮김)·SideCards(오른쪽 카드 줄, 지금 줄 카드만 검게 — U5)·Dots(1년 거래 전부 점, 값 순 줄 세우기 ↔ 달 자리, 한 달만 남기고 흐리게)·PairBars·Period(겹치지 않는 세 기간 막대)·Cal(달마다 건수 칸)·Floors(층 그림+그 층 거래값)·Deal(실거래 원자료 칸 카드)·Lines(달별 가운데 값 선, 4·5월 띠)·Walk(걸음 거리 자)·Diff(새 단지 기준 왼쪽으로 뻗는 차이 막대, 표본 적은 줄은 점선)·Vol(동별 작은 막대 셋)·Deadline(신고 기한 30일 달력)·Gap(계산서: 보증금 → 단지별 더 드는 돈, 음수는 파랑 왼쪽)·Table·Person(가상 인물 카드, 실존 인물 사진 없음). 재료 ep/H-1/h1props.py(장면은 줄 번호가 아니라 '이 말이 처음 나오는 줄'로 자름 — 대본이 바뀌어도 다시 돌리면 끝). 그림 종류 19.
- (10/14 PD) video/src/C2.tsx — C-2 '정우 씨 팔아 쓰기'에서 처음: 그림 장면(SVG 인물 16:9 켄 번스·해 칩·숫자 카드·말풍선) ↔ 흰 보드 15종(통장 선 그래프 — x는 그해 1월=전년 말, 꼬리표 자동 겹침 피함 · 해마다 막대 · 환율 칸 · 달력 벽 37칸 · 꺼낸 돈별 막대 · 기간 경주 · 줄였다면 표 · 칸 쌓기 합계) + 고정 칸 '바닥나는 해: ?'→답. 장면 안에서 말 줄(k)마다 한 칸 바뀜. props = ep/C-2/c2props.py(숫자 기계 대조). 인물 이야기 편에서 그대로 재사용 가능
- (10/14 18:5x PD) C2.tsx CutAway + UnderCut — 흰 보드 장면의 몇 줄 동안 장면 그림을 화면 전체로 덮는다(props data.cutaways=[[줄, 그림, 시작비율, 끝비율]]). 덮는 동안 밑 보드는 안 그림(겹침 검사가 가려진 글자를 잡음). 새 글자 0이라 화면 글자 서명 그대로. 쓰임: 렌더본 '같은 화면 8초' 거부 8곳(빈 흰 보드 2줄 이상) 고침. 다른 편 보드에도 옮겨 쓸 수 있음
- (10/17 PD) parts/t1kit.tsx — T-1 v4.1 양도세에서 처음(T1.tsx가 C2 틀 big·pair·rows·bars·ask·list5 + 이 9종): KTable(연도 칸 표 — 줄마다 한 칸 켜짐, 정부 vs 파이어맵 검산 표로도) · KCells(해마다 칸 10개 두 줄 — 공제율 채움) · KPrice(판 값 막대: 기준 12억 회색·넘는 몫 주황 / 산 값·번 돈 파랑 — 같은 12억 두 숫자를 색으로 가름) · KCal(석 달 달력, 칸 번호 없음 — 잔금일 → 그달 말일 → 두 달 뒤 말일) · KZones(지도 두 칸 조정/조정 아님 → 기한 칸) · KMemo(메모 세 줄 체크) · KStairs(세율 계단 8칸, 한 사람 몫 vs 반씩 나눈 몫 — 칸 % 숫자는 양 끝만) · KBand(관리처분 인가 → 공사 기간 → 입주 띠, 절반 색) · KFive(갈래 다섯 줄 — 지금 줄 켜짐·지난 줄 체크, 20초 넘으면 실사 끼고 두 장면으로). 글자·숫자 전부 props(ep/T-1/t1props.py numcheck·need). 재사용: 세금·제도 편(기한·요건·연도별 세율).
- (10/17 PD) parts/fx.tsx — X-1 v3 환율 편에서 처음(TallyFrame 자식, 글자 전부 HTML): TwoLines(같은 기간 두 선 — 달러로 본 수익 vs 원화로 본 수익, 0% 점선·끝 값 큰 칩) · DcaCal12(12칸 달력 — 칸마다 달 이름·그날 환율·막대, 평균 줄·지금 줄이 칸을 가로질러 하나, 평균보다 비싼 달 칸 연주황, 결과 칩) · CardSlips(카드 결제/취소 전표 두 장 — 우리가 그린 종이, 실제 카드사 양식·상표 없음, 가운데 '환율 n원 ↓' 칩) · EqSteps(곱셈 식 상자 '주가 × 환율 = 원화 계좌' + 줄마다 보기 한 줄). 쓰임 video/src/X1.tsx(장면 115·종류 15), 재료 ep/X-1/x1props.py(calc_out·script numcheck). 재사용: 환율·환전·카드 결제 주제.
- (10/17 PD) X1.tsx kind 'mo' — motion 부품(HedgeFlip·EvenLadder·DaysBelow) 한 장면이 20초를 넘을 때 줄 단위 조각으로 나눠 사이에 실사·질문 카드를 끼우는 법: 부품은 전체 줄 시간표(beats = tallyStarts(전체 줄))로 돌고, 조각 장면은 `<Sequence from={-off}>`로 그 시간표의 off 프레임부터 보여 준다(자막·[자막] 띠도 전체 줄 기준). 다른 편 긴 부품 장면에 그대로 쓴다.

## parts/map.tsx — 지도 부품 (2026-12-17, 지도 이동 견본을 정식 부품으로 · 부동산 ⑦·주식 ⑧)
- 부품: `MapMove {data}`(지도 이동 장면 한 덩어리) · `FrameMap`(프레임마다 카메라를 맞추고 타일·글자가 다 그려질 때까지 기다리는 바탕지도) · `camAt`·`fitCam`·`project`(카메라 이동·화면 좌표) · `Pin`(점 + 이름·큰 숫자·꼬리표 카드) · `CreditBar`(출처 띠) · `MapChip`(위 왼쪽 칩). 세로(쇼츠) 크기에서도 그대로 돈다(출처 띠는 두 줄).
- 입력은 데이터 `MapMoveData`: `points`(id·좌표·name·value·tag) · `route`(이동 순서: id·zoom·chip·via·move·hold초) · `start`·`end`(칩·점선) · `credit`(화면 출처, 기본 MAP_CREDIT) · `note`(출처 띠 오른쪽, 예 '가격은 설명용 예시 값'). 길이는 `mapMoveFrames(data, fps)`. 먼 두 곳 사이는 가운데서 둘 다 보일 만큼 빠졌다 들어간다.
- 핀 라벨 자리: 지점에 멈춘 화면과 마지막 전체 화면에서 지도에 실제로 그려진 글자를 MapLibre로 읽어 여덟 자리 중 지명이 가장 적게 깔리는 쪽에 놓는다(화면 밖·칩·출처 띠·다른 핀·마지막 점선도 피함). 핀 점이 지명 한가운데를 덮으면 그 지명만 지도에서 뺀다(`hideUnderPin`). 자리를 고정하려면 point에 `side`.
- 쓰는 법: 편 컴포지션에서 `<Sequence>` 안에 `<MapMove data={...} />`. 좌표는 OSM Nominatim 등 출처를 주석에 적는다. 따로 확인할 때는 진입점 `video/src/map_index.ts`(컴포지션 MapMove, props 없으면 압구정 → 광명 15초 견본). Root.tsx에는 등록하지 않았다.
- 렌더: 타일 서버가 켜져 있어야 한다. `node scripts/maptiles.mjs render <진입점> <컴포지션> <출력.mp4> [remotion 인자]`(서버를 켜고 렌더 뒤 끔, --gl=angle·동시 2탭 기본) 또는 `node scripts/maptiles.mjs serve`를 켜 둔 채 평소 렌더(그때도 `--gl=angle` 필요). 서버가 꺼져 있거나 한도에 걸리면 빈 지도로 찍지 않고 렌더가 멈춘다.
- 타일 캐시(OpenFreeMap 약관 https://openfreemap.org/tos/ 의 오프라인 다운로드 조건): 한 번 실행에 타일 2,500개·45MB에서 멈춤(약관 3,000타일·50MB) · 동시 요청 4개 · 고유 User-Agent · 받은 파일은 `video/.maptiles/`(git 제외)에 두고 다시 받지 않음 · 스타일·타일 버전은 처음 받은 것을 고정(`--refresh`로만 갱신) · 받은 양은 `.maptiles/_downloads.log`.
- 출처 표기(필수): 화면에 늘 `지도: OpenFreeMap © OpenMapTiles Data from OpenStreetMap`(CreditBar가 띄움, 끄지 않는다). 설명란에 `OpenFreeMap © OpenMapTiles Data from OpenStreetMap — https://www.openstreetmap.org/copyright`(MAP_DESC_CREDIT). 근거 work/reports/지도·사진 장면 조사.md.
- 금지: 구글·카카오·네이버·브이월드 지도(화면·타일·캡처 전부) · 네이버 부동산 화면 · 현재 매물(가격·조건 소개 = 공인중개사법 제18조의2③) · OSM 공식 타일 서버(tile.openstreetmap.org) 녹화 · 예시 값을 실제 값처럼 보이게 하기(꼬리표 '예시 값'·note로 밝힌다).
- 검증 렌더: 압구정 → 광명 15초(12/17), 프레임 3장 눈으로 확인 — 지도·한글·출처 보임, 라벨이 지명을 피함.
