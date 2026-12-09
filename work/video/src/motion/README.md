# video/src/motion — 재사용 모션 부품 (firemap-motion-designer)

숫자는 props로만 받는다(spec·facts.txt 원문). 부품 안에 숫자를 쓰지 않는다. 편마다 `seed`(편 이름)를 바꿔 방향·간격·좌우가 달라진다 — 같은 틀 반복은 유튜브 '진정성 없는 콘텐츠' 신호.

| 부품 | 하는 일 | 근거 |
|---|---|---|
| `RollNumber` | 숫자 자리마다 **제 숫자만** 아래(또는 위)에서 올라와 임계 감쇠로 선다. 0프레임에도 숫자 70%가 보인다. 가짜 중간 숫자 없음 | 모션 475 'BUILD THE FLOOR' |
| `settle(frame,fps,stiffness)` | 튀지 않는 스프링(damping=2√k) | 같음 |
| `CardToBar` | 숫자 밑 바닥 선 → 차트 0 기준선, 숫자 → 제 막대 이름표, 비교 막대가 옆에 자람. 막대는 기준선에서만 자란다, 높이는 값 비례 | 모션 475 'Taxtello' 물체 전환 + dataviz |
| `ZoomOutOpen` | 롱폼 첫 장면(1920x1080, TallyFrame 안). 점 하나 확대 → 줌아웃하며 갈래 N개 '?' → 날짜 축·같은 금액이 갈래를 따라감 → 갈래 빠지고 간격 막대(세금 전→뒤, 값 비례). 갈래는 대본 순서 고정(순위 암시 금지) | 모션 475 #5 · R-1 10/5 |
| `ShortIntro` | 위 둘을 묶은 쇼츠 첫 2초(1080x1920). Root id `ShortIntro` | — |

## 쇼츠에 붙이는 법
1. props JSON을 만든다(예 `video/intro_e2_interest.json`): seed·chip·title(spec 제목 그대로)·hook·a·b·unit·source·numW(큰 숫자 폭 px, 스틸로 잼)·aFirst(카드 순서와 맞출 때).
2. `npx remotion render src/index.ts ShortIntro <out>.mp4 --props=<json> --codec=h264 --pixel-format=yuv420p`
3. 쇼츠 spec에 `"intro_mp4": "<절대경로>"` → `py -3.12 work/cardshort.py <spec> <out>`. 인트로가 있으면 표지(cover/cover_png) 대신 들어가고, 카드는 다 자란 상태(t=2)로 시작한다.
4. `py -3.12 work/video/motioncheck.py <out>`(정지 ≤15초) · 0초·0.5초·2.0초·2.1초 프레임에 사실표 밖 숫자 0 확인 · 심사 3명 평균 7.

## 편마다 바꿀 것(반복 방지 체크)
- seed 바꾸기(자동), 막대 좌우(aFirst), 비교 상대(값 2개가 아닌 경우 다른 부품), 강조색은 spec 카드 색 안에서.
- 매 편 '숫자→막대'만 쓰지 않는다: 다음 후보는 줌아웃(모션 475 #5), 계산 곡선(#3).

## 롱폼 첫 장면 줌아웃(ZoomOutOpen) 쓰는 법
1. 재료 JSON: `seed·dot·names·nameAt·from·to·q·travel·gap·gapHead·pre[글자,값]·post[글자,값]·cut`. q·travel·gap = 말 2·3·4 시작 프레임. 예: `research/longform/ep/R-1/motion_preview/zoomprops.py`가 r1.json·facts.txt 대조로 만든다.
2. 미리보기(본편 Root와 따로): `npx remotion render src/motion/preview/entry.ts OpenZoom <out>.mp4 --props=<json> --codec=h264 --pixel-format=yuv420p`
3. 본편: 장면 컴포넌트에서 `<ZoomOutOpen {...zoom} />` (TallyFrame 자식으로).
4. 편마다 바뀜: seed로 점 높이·부채 폭. 갈래 순서는 바꾸지 않는다(순위처럼 읽힘). 비교할 값이 둘이 아니면 막대 단계는 다른 부품으로.

## 롱폼 첫 장면 거꾸로 묻기(ReverseAsk) 쓰는 법 — '목표에서 거꾸로' 주제(월배당·은퇴 자금)
1. 재료 JSON: `seed·big·ask0·goal·goalSub·bars[[이름,값,글자]]·low{i,v,label,times,tag}·also[{i,v,label,times}]·note[[i,글자]]·fwd·nope·rev·land·grow·hi[[프레임,번호]]·low0`. 예: `research/longform/ep/M-1/motion_preview/m1props.py`(calc_out.txt·대본 assert 대조).
2. 미리보기: `npx remotion render src/motion/preview/entry.ts M1Open <out>.mp4 --props=<json> --scale=0.5 --pixel-format=yuv420p`
3. 규칙: 한 막대를 다른 기준으로 늘리면 같은 기준이 있는 막대는 모두 `also`로 같이 늘린다(없으면 `note`로 이유). 말이 가리키는 막대=진한 잉크, 주황=핵심 숫자(low)만.
4. 편마다 바뀜: seed로 막대 폭·간격·화살표 휨·격자 간격. 막대 순서·높이는 바꾸지 않는다.

## 롱폼 첫 장면 산 날 영수증(BuyDateOpen) 쓰는 법 — '언제 샀나' 주제(금값·주가 고점 매수)
1. 재료 JSON: `seed·hookTop·hookBig·hookOut·pts·min·max·ticks·xlabels·draw·now[값,글자]·paid·paidText·buys[{i,v,date,value,text,pct,at}]·same·sameText`. 예: `research/longform/ep/G-1/motion_preview/g1open.py`.
2. 미리보기: `npx remotion render src/motion/preview/entry.ts G1Open <out>.mp4 --props=<json> --scale=0.5 --pixel-format=yuv420p`
3. 규칙: 선을 솎을 때 산 날은 반드시 남긴다(점 = 그날 실제 값) · 점선은 '낸 돈' 한 뜻만 · 막대 높이 = 값÷낸 돈 · 덩이는 점에서 출발('center bottom' 축소면 top=py−h0).
4. 편마다 바뀜: seed로 막대 폭·간격. 산 날 순서는 대본 순서 그대로.

## 세 조각 폭포 막대(WaterfallPieces) 쓰는 법 — 곱으로 된 변화 분해(금값 = 달러 금값 × 환율 × 웃돈 등)
1. 재료 JSON: `seed·min·max·zeroText·steps[{name,sub,pp,text,at}]·total{…,won}·prem[[글자,프레임]]·hit·note[글자,프레임]·intro`. 예: `research/longform/ep/G-1/motion_preview/wfprops.py`(calc_out %p assert).
2. 미리보기: `npx remotion render src/motion/preview/entry.ts G1Waterfall <out>.mp4 --props=<json> --scale=0.5 --pixel-format=yuv420p`
3. 규칙: 막대 길이 = 로그 몫 %p(합이 정확히 전체), 글자 = 곱 % — 둘이 다르니 값 아래 '막대 %p'를 반드시 보인다(레드팀 2026-10-09) · 주황은 합계만 · 판 위 끝 254~300은 [자막] 띠 자리.
4. 정지 방지: 말마다 다가갔다 물러남(pulse), 사건 사이 6초 넘으면 가운데 한 번 더. 편마다 seed로 칸 폭·막대 폭.

## 내려온 폭 vs 올라갈 폭(AsymClimb) 쓰는 법 — '떨어진 만큼 올라서는 모자란다'(손실 회복 산수, 고점→오늘→고점)
1. 재료 JSON: `seed·top·now·peakText·nowText·peakName·nowName·downText·upText·downBase·upBase·intro·drop·slide·climb·base·short·shortText·shortLack·fee[글자,프레임]`. 예: `research/longform/ep/G-1/motion_preview/asymprops.py`(calc_out 첫 줄 assert, 문장 안 시점은 음절 비례).
2. 미리보기: `npx remotion render src/motion/preview/entry.ts G1Asym <out>.mp4 --props=<json> --scale=0.5 --pixel-format=yuv420p`
3. 규칙: 막대 높이 = 값(0부터) · 두 폭은 같은 높이라 '같은 폭' 글자만, 차액 숫자는 만들지 않는다 · 빗금 = '내려온 폭' 한 뜻(모자란 몫은 무늬 없는 주황 면) · '34%만 오르면' 상자는 속을 비워 아래 빨강이 비치게(레드팀 2026-10-10).
4. 정지 방지: 말이 가리키는 칸으로 옆 이동 + 사건마다 pulse + 끝 도장 뒤 두 % 글자 차례로 짚기. 편마다 seed로 막대 폭·칸 위치·고점 높이.

## 겹침·같은 화면 관문(OverlapProbe · ovcheck.mjs · lfrender screen) — U5 (10/11)
- 렌더 전: `py -3.12 work/lfrender.py overlap <ep폴더>` → 편 컴포지션 옆에 OverlapProbe를 붙여 1초마다 숫자 글자가 카드·글자·도형에 가려지는지 잰다(ep/<편>/overlap.json). `render`가 자동으로 부르고, 1건이라도 있으면 렌더하지 않는다.
- 렌더 뒤: `py -3.12 work/lfrender.py screen <ep폴더>` → 같은 화면 최장 8초 이하(그래픽 영역 4% 넘게 바뀌어야 새 화면) + 겹침 0 → out/<편>.screen.json. ytupload가 롱폼 렌더본(10/11 12:00 뒤)은 이 기록이 통과여야 올린다.
- 가림으로 치지 않는 것: 화면 절반 넘는 판(장면 층·훅 카드), 글자 뒤 바탕과 같은 색 가림막(차례로 드러내기), 선만 있는 도형(손그림 동그라미). 글자끼리는 실제 글자 자리로 본다.
- 실측: M-1 0:20.5~23초 기준일 카드가 4.85억·5.10억을 가림 잡음(첫 30초 오탐 0). G-1 실제 겹침 2건 잡아 고침. 부분만: `node work/video/ovcheck.mjs G1 g1.json out.json 0.5 3800-4300`.
- 새 부품을 만들면: 숫자 위에 카드·꼬리표를 띄우는 자리는 끝 이름표(선 그래프 series 이름)·0선 이름과 부딪히는지 overlap으로 한 번 잰다.

## 실사 장 머리(StockShot) 쓰는 법 — 장이 바뀔 때 2.5~4초 주제 실사 + 장 물음 (10/12, 사장님 10/11 "다른 애들도 다 장면 넣고 있구만")
1. 재료: `py -3.12 work/pexelsvid.py "<영어 검색어>" 4 work/research/longform/ep/<편>` → ep/<편>/stock/<id>.mp4(깃 제외) + credits.json(작가·주소·라이선스·desc_line). Pexels 라이선스 원문(10/12 확인): 영상 무료·출처 의무 없음·고쳐 써도 됨 / 금지 = 알아볼 수 있는 사람을 나쁘게, 사람·상표가 보증하는 듯, 원본 그대로 재판매.
2. 고르기(심사 1차 5·5에서 배운 것): **얼굴·국적·글자·숫자·연도·상표가 안 보이는 컷**만. 얼굴 있는 사람 위에 '깎임'류 제목을 얹으면 그 사람이 대상처럼 읽힌다(레드팀). 외국 거리 위 수명 숫자 = 그 사람 수명처럼 읽힘. 영문 달력 날짜 = 사실 날짜처럼 읽힘. 손·발·물건·풍경 클로즈업이 안전하다. 남은 상표는 `blur`(화면 1920x1080 좌표)로.
3. 재료 JSON: `shots[{seed·src('stock/<id>.mp4')·from(앞 자를 프레임)·chapter·title(대본 장 제목 그대로)·chip(facts 원문)·chipAt·dur·side·blur}]`. 예: `research/longform/ep/P-1/motion_preview/stockprops.py`(장 제목·칩 근거 assert, public/stock 복사, credits used 표시).
4. 미리보기: `npx remotion render src/motion/preview/entry.ts StockReel <out>.mp4 --props=<json> --scale=0.5 --pixel-format=yuv420p`
5. 본편: 장 첫 장면 앞에 `<StockShot {...shot} />`(TallyFrame 밖, 화면 전체) dur 105(3.5초) — 장 첫 말을 그 위에 깔면 dur를 그 줄 길이로(8초 넘기지 말 것 — U5). 설명란 끝에 credits.json desc_line(used=true) 줄을 붙인다.
6. 편마다 바뀜: 글자 쪽(한 편 안에서 번갈아 — side), seed로 밀어 들어가는 방향·제목 등장 방향·색 입힘(잉크/남색). 같은 컷을 다른 편에 다시 쓰지 않는다(credits.json used).

## 문턱 위 계단(StepCliff) 쓰는 법 — '선을 넘으면 툭 깎인다'(감액·과세 구간 문턱, 10/13 P-1 5장)
1. 재료 JSON: `seed·xMin·xMax·yMax·a·gap·cap·tiers[[초과 하한,그때 값,기울기]]·xticks·yticks·oldText·newText·plusText·zeroText·axisX·axisY·notWage·formula[]·salary·ask·jumpText·stair·pts[{x,text,at}]·capText·period·slips·zone·beats[15]`. 예: `research/longform/ep/P-1/motion_preview/stepprops.py`(곡선 식을 calc_out 점과 원 단위 assert).
2. 미리보기: `py -3.12 research/longform/ep/P-1/motion_preview/steprender.py`(원래 크기 렌더 + 줄마다 스틸 + motioncheck). 0.5배 렌더로 심사하지 않는다.
3. 규칙: 곡선은 식으로만(점은 calc_out과 맞는지 assert) · 원문 확인 안 된 옛 법 곡선은 그리지 않는다 · 가정(연금 월 100만원)은 세로축 제목에 늘 보인다 · 문턱 글자는 '이 선부터'(이상).
4. U5: beats = 말 줄 시작 프레임. 줄마다 왼쪽 빈 칸(문턱 아래 0원 구간 위)에 카드가 바뀌어 들어오고 카메라 초점이 옮겨 간다 → 58초 장면에 8초 넘는 같은 화면 0.
5. **SVG `<text>`는 카메라 변형(scale·translate) 안에서 렌더 프레임마다 자리가 어긋난다**(still은 정상, mp4만) — 축 눈금 같은 글자는 HTML div로 둔다.
6. 편마다 바뀜: seed로 왼쪽 여백·카드 기울기. 다른 문턱 주제(건보 피부양자·금융소득 2천만원 등)는 tiers·축만 바꿔 쓴다.

## 쇼츠 틀 c2person(C2P.tsx) 쓰는 법 — 장면마다 그림 1장 + 큰 3줄 자막 + 숫자 하나 (10/14, c1clip 10편 연속 ⓓ 막힘 풀기)
- 화면: 위 63%(1210px) 그림 꽉 채움(인물 가운데 cx, 켄 번스 zoom·pan·focus) · 고정 질문 2줄 · 주황 해 카드 · 오른쪽 위 가상 인물 배지 · 그림 아래 가장자리 흰 숫자 카드 1개 · 아래 어두운 칸 상자 없는 3줄 자막(숫자 노랑, red/green 낱말 색).
- props 만들기: research/cardshorts/c2s_jungwoo/c2pclip.py를 복사해 편 바꿈. sc(그림, 해 카드, [말 줄 앞부분], 숫자, 부제, zoom/pan/focus/gray/blur/red/green). 숫자·해는 말 줄·calc에 없으면 assert로 멈춘다. 장면 8초 넘으면 멈춘다.
- 렌더: `cd work/video && npx remotion render src/c2p_index.ts C2P out/<편>.mp4 --props=<편>.json` (약 4분/58초).
- 남의 돈·다른 사람 장면은 주인공 얼굴 위에 두지 않는다(blur: true + 해 카드에 '○○년 시작'). 배지는 '지수·환율은 실제, 통장은 계산'처럼 무엇이 계산인지 쓴다(레드팀 10/14).
- 반복 템플릿 피하기: 편마다 숫자 카드 위치(왼/오)·해 카드 색·그림 칸 높이를 바꿀 것(다음 편 할 일) — 같은 그림 6장으로 한 편 이상 만들지 않는다.

## 회사가 산 날들 vs 오늘 종가(BuybackDays) 쓰는 법 — 자사주·평균 매입가 비교(10/15 W-1 2화 2장)
1. 재료 JSON: `seed·days[{d,v}]·min·max·yticks·months·close·avg·lo·hi·card[머리,큰 금액,'A = B']·closeText·avgText·loText·hiText·first·last·total·allAbove·dotName·stemName·unsold·beats`. 예: `research/longform/ep/W-1/w1016/motion_preview/buyprops.py`(DART xml에서 하루 평균단가 바로 읽음, B9·B10·B11 assert).
2. 미리보기: `py -3.12 research/longform/ep/W-1/w1016/motion_preview/buyrender.py`(원래 크기 + 줄마다 스틸 2장 + motioncheck).
3. 규칙: 세로축이 0부터가 아니면 막대 금지 → 점 · 줄기 = 종가보다 높은 만큼(범례로 뜻 밝힘) · 가정 차이(회사 평균값에 샀다면 −318만원)는 화면에 내지 않는다 — 시청자가 내 손실로 읽음(심사 10/15) · 카드 한 칸에 기준 하나, 둘이면 구분선과 기준 글자.
4. U5: ① 점 날짜 순 찍힘 ② 종가 점선이 오른쪽에서 쓸며 줄기·최저·최고·검은 띠 ③ 점 흐려지고 평균선·카드. 편마다 seed로 왼쪽 여백.

## 환율 선 + 바꾼 날 → 같은 1억 막대(FxDates) 쓰는 법 — '언제 바꿨나/샀나'에 따라 같은 돈이 달라짐(10/16 X-1 1·2장)
1. 재료 JSON: `seed·vals(일별 원문)·min·max·yticks·months·now·nowText·nowAll·marks[{i,name,date,rate,won,pct,say}]·peak·peakTag·markAt·fill·base·baseText·allDown·barHead·legendDrop·legendGap·b1·b2`. 예: `research/longform/ep/X-1/motion_preview/fxprops.py`(ECOS 원문·calc_out assert, 이름 시점 음절 비례).
2. 미리보기: `py -3.12 research/longform/ep/X-1/motion_preview/fxrender.py`(X1Fx = 1장 phase line + 2장 phase bars 이어 붙임, 스틸·motioncheck).
3. 규칙: 막대는 날짜 순(말 순서로 바꾸지 않음 — 순위로 읽힘), 내려앉는 순서만 말을 따른다(fill) · 막대 높이 0부터 값 비례 · 빨강 = '줄어든 것' 한 뜻(왼쪽 내린 환율·오른쪽 줄어든 원화) · 막대 위 큰 글자는 말 속 반올림 금액, 정확한 값은 [자막] 띠.
4. 편마다 바뀜: seed로 왼쪽 여백·막대 폭·간격. 다른 주제(금값 산 날·주가 산 날·금리 가입 날)는 vals·marks만 바꿔 쓴다.

## X-1 v3 새 장면 셋(10/17) — HedgeFlip · EvenLadder · DaysBelow
공통: TallyFrame 자식, props `{...data, beats: tallyStarts(lines)}`. 재료 = `research/longform/ep/X-1/motion_preview/v3props.py`(script·calc_out·raw assert, 장면 시작·끝 말 문구로 줄 자름) → x1_v3.json. 미리보기 `v3render.py`(X1V3 = 세 장면 이어 붙임, 줄마다 스틸 board_<k>.png, motioncheck). U5는 `lfrender.still_runs(mp4)`로 바로 잰다(motioncheck 통과 ≠ U5 통과).
- **HedgeFlip — 같은 돈, 두 상품(환노출 vs H, 배당 재투자 vs 안 함 같은 쌍 비교)**: `pairs[{date,name,a,ap,b,bp,gap}]·order(말 순서)·base·nameA/tagA/nameB/tagB·sayA·sayB·why·ask·flip·rates[3]·fx24·fx24pk·end`. 쌍 자리는 날짜 순, 켜짐만 말 순서. 차 글자·괄호는 **이긴 쪽 색과 이긴 쪽 이름**('환노출형이 … 더') — 색이 하나면 뒤집힌 쌍도 같은 쪽이 이긴 걸로 읽힘(레드팀 10/17). 12줄 고정 시점(말 줄 → 일 대응은 v3props 주석).
- **EvenLadder — '얼마가 돼야 본전'(본전 환율·본전 주가·손익분기 금리)**: `now·min·max·ticks·evens[{name,rate,mult,even,evenText,say}]·formula[3]·ex[3]·app[2]·gapSay·aboveTag·belowTag·warn·both·end`. 오른쪽 세로 눈금 위 본전 줄, 지금보다 위 = 빨강 틈, 아래 = 파랑 틈. 왼쪽 어두운 카드가 줄마다 자람(밝은 글자만 나타나면 U5가 같은 화면으로 셈). 보기 숫자 옆 % 는 **어느 날 기준인지** 붙인다(16%가 최고점 날로 읽힘).
- **DaysBelow — '지나간 날 중 지금보다 쌌던 날'(환율·금값·금리 위치 세기)**: `usd·jpy(일별 원문)·years·min/max·now·nowText·name·noAns·past·total·usdCount·usdRatio·jpyCount·sumUp[2]·mid`. 오른쪽 '앞날' 빈 칸(전망 안 함을 그림으로), 지금 줄 아래 날만 주황 점. 두 선을 겹칠 땐 선 이름을 선 시작에 직접. 끝에 몰린 점(엔화 4일)은 고리로 감싼다.
- 편마다 바뀜: seed로 여백·막대 폭. U5 요령(이번에 6곳 → 0곳): 줄마다 **어두운 면적이 판의 4% 넘게** 바뀌게 — 띠·카드·작은 선 상자를 어둡게, 같은 자리에 비슷한 칩을 이어 놓지 않기(4줄 칩 → 5줄 칩 같은 자리면 같은 화면).

## 견본 방식 부품(10/18) — EqStack · LoanSteps (H-2 5장)
10/18 순돌이 [지시] 견본 방식(src/Sample1017.tsx: 식을 조각으로 쌓고 답 자리 '?' → 말이 닿을 때 열기 · 주황은 답 하나 · 손 동그라미 한 번)을 여러 편에 쓰는 부품으로. TallyFrame 자식, 판 안에 종이 결(paper.png 곱하기, `paper:false`로 끔). 재료 = `research/longform/ep/H-2/motion_preview/eqprops.py`(facts·calc_out·script [자막] assert) → h2_eq.json. 미리보기 `eqrender.py`(PreviewRoot `H2Eq`, 스틸 board_<k>.png, motioncheck, U5).
- **EqStack — 영수증 계산서(빼기·더하기 식)**: `baseLabel·blank·terms[{op,label,v,at}]·ansLabel·rounds[{at,name,price,ans}]·revealQ[]·note·who`. 첫 줄 값이 라운드마다 바뀌고 답은 '?' → 줄 안 revealQ 자리(말이 답 숫자에 닿는 쯤)에서 열림 + 손 동그라미, 지난 답은 회색 칩. 답 글자 크기는 가장 긴 답에 맞춰 자동. seed로 계산서 좌우·칩 쪽·밑줄(실선/점선)이 바뀜. 가정 계산이면 who에 '가상 인물', note에 뺀 것(세금 등).
- **LoanSteps — 규칙 계단(한도 = min(비율×값, 금액 한도))**: `phase rule|edge·xMax·yMax·ltv·caps[[경계,한도,글자]]·xTicks·show[]`. rule: 40% 면 → '둘 중 작은 쪽' 면(min 모양) → 칸마다 굵은 선, 오른쪽엔 지금 칸 한도 하나만 주황. edge: 경계 확대, 점이 넘는 순간 '?' → 새 한도 + 동그라미 + '절반', 끝 줄은 'A? B?'(확정처럼 안 보이게). 다른 규칙(세율 구간·건보 기준)에도 caps만 바꿔 씀.
- 함정(10/18): ① 경계 칸 이름은 **양쪽 끝을 다 쓴다**('25억 이하 4억' ✗ → '15억~25억 4억', 레드팀·Claude 둘 다 잡음) ② '금액 한도' 면을 계단 그대로 칠하면 15억 아래가 다 6억으로 읽힘 → min 모양으로 ③ still_runs는 회색 24단계 넘게 바뀐 칸만 셈 — 옅은 면(불투명 0.2 아래)은 안 바뀐 걸로 친다, 줄마다 면을 0.3 넘게 켜고 끈다 ④ 길이 0인 둥근 끝 선은 점으로 남는다(ruleP>0일 때만 그림).

## 잔액 경로 선 그래프(BalancePath) 쓰는 법 — '시간에 따라 변하는 돈'(잔액·적립금) 사람 2~3줄 (10/19 벤치마크 지시, quality-gap-1019 ①)
1. 재료 JSON: `seed·y0·y1·min·max·ticks[[값,글자]]·xlabels[[해,글자]]·base[값,글자]·people[{name,color,start,vals[],at,per,floor{year,text}|end}]`. 가로축 = 달력 해, 점 i = start+i 해의 값. 예: `research/longform/ep/C-2/motion_preview/balprops.py`(calc_n1_out.txt 표에서 뽑고 assert).
2. 미리보기: `npx remotion still src/motion/preview/entry.ts C2Balance <out>.png --props=<json> --frame=900` (영상은 `render`).
3. LineS(X1.tsx, TallyLineChart)와 나눠 쓰기: 원자료 한 줄을 통째로 닦아 그리면 LineS, 사람마다 시작 해가 다르고 해마다 점이 '찍혀야' 하면 BalancePath.
4. 규칙: 점 = 표에 있는 값만(사이 값 지어내지 않음) · 바닥 난 줄은 floor(빨간 세로 띠 + 꼬리표), 버틴 줄은 end · 주황은 한 줄만 · 머리 꼬리표 '해 1월 · 값'이 끝을 따라감.
5. 움직임: per 프레임(0.5~1초)마다 점 하나 → bgcheck '8초 안 요소 추가 판'(40초까지) · 판 전체 1.00→1.03 다가가기 · 편마다 seed로 점 크기·그래프 왼쪽 여백.

## 가로식 계산(10/19) — EqRow (T-1 2장)
- **EqRow — 한 줄 식(값 ÷·−·+·× 값 = ?)**: `rows[{label, parts[{t, sub?, op?, at}], ans, reveal, ansSub?}]·note·who`. `at`·`reveal` = 말 줄 번호 + 줄 안 비율(1.4 = 둘째 줄 40%). 값 조각은 계산기 키 칸(#c9d0da — 더 옅으면 U5 160×90 회색에서 안 셈), 답 '?' → 주황 + 옅은 주황 바탕 + 손 동그라미, 새 줄이 오면 지난 식은 회색 한 줄로. 판 전체 1.00→1.05 다가가기(장면 길이 맞춤). seed로 정렬(왼/가운데)·지난 줄 위/아래·'?' 밑줄 모양. 줄이 하나면 판 가운데 높이. 예: ep/T-1/motion_preview/rowprops.py.

## 천장 막대 · 끌려가는 평균(10/29) — CapStop · MeanPull (N-3 3장·7장)
- **CapStop — '어디서부터 안 는다'(연금 상한·세율 한도·공제 한도)**: `bars[{label, v, at}]·cap·capLabel·capAt·stopText·stopAt·axis`. 낮은 막대는 스프링으로 자라고, `v ≥ cap` 막대는 빨리 자라 천장에 부딪혀 살짝 눌렸다 멈춘다. 천장 점선 이름은 왼쪽(낮은 막대 쪽), 답(주황)·손 동그라미는 닿은 막대들 위. 천장이 없었다면 얼마였을지(유령 막대)는 그리지 않는다 — 사실표에 없는 숫자. 무엇의 막대인지(axis)는 왼쪽 위(아래는 출처 줄 자리 — 10/29 겹침).
- **MeanPull — '평균이 가운데보다 높은 이유'(소수 큰 값이 평균을 끈다)**: `xMax·ticks·unit·mean{v,label,text,at}·mid{v,label,text,at,stay}·top{label,text,at,pull}·gap{text,at}`. 돈 자 위 깃발 둘 + 자 끝 너머(// 끊김) 추가 줄로 평균 깃발을 당김. **평균 깃발 자리는 옮기지 않는다**(옮기면 '1%를 뺀 평균'이 생김) — 기울기·화살표로만. N1·N2 '100명 줄'(사람 점)과 다른 꼴.
- 회색 깃발(#8a909b)은 U5 160×90 회색에서 4%를 못 넘겨 9.0초 같은 화면이었다 → T.ink2. 새 요소가 옅은 색이면 말 줄 앞쪽(at x.15)에 둔다.
- 예: work/research/longform/ep/N-3/motion_preview/n3props.py(calc_out·research 대조 assert) · n3render.py(렌더+줄별 스틸+motioncheck+U5).

## 오린 블록 쌓기 · 거꾸로 계단(11/1) — PayBlocks · RaiseStairs (N-3 3장·5장)
- **PayBlocks — '무엇은 같은 비율, 무엇만 가파르게'(보험료 vs 소득세, 수수료 vs 세금)**: `cols[{label, ins[], tax}]·insLabel·taxLabel·axis·insAt·taxAt·flatAt·steepAt`. 값은 몫(0~1, 공제 ÷ 세전). 회색 블록 넷이 칸마다 떨어져 쌓이고(seed로 기울기·순서), 그 위 검은 블록 → flatAt에 회색 윗선 점선(거의 평평) → steepAt에 검은 블록만 주황 + 꼭대기 잇는 손 선 + 마지막 칸 손 동그라미. 화면 % 글자 없음. 상한에 닿는 칸은 '같은 비율'이 깨지니 props에서 뺀다(assert).
- **RaiseStairs — '같은 걸음, 갈수록 높은 계단'(목표 금액별 필요 연봉·필요 원금)**: `steps[{goal, pay, v, at, openAt}]·gaps[{text, at}]·gapAt·unitText·unitAt·axis`. 첫 칸은 처음부터 서 있음(앞 장면에서 말한 값 — at·openAt 0). 칸이 앞 칸 높이까지 오른 뒤 차만큼 솟고, 값은 '?' → 말에서 열림. gapAt부터 솟은 부분(챌면)이 진해지고 흰 차 글자, 마지막 차는 그 말에서만 주황 + 손 동그라미. 높이 = 차 비례, 바닥 = 첫 칸 값(0원 축 아님 — 첫 칸 글자가 그 값). seed로 방향(가끔 오른→왼)·칸 폭·탄성.
- 자리: 바닥 BASE 780~790 — 아래 출처 줄(y≈860)과 칸 이름이 겹친다(11/1 첫 렌더 눈 검사). 맨 위 값 글자는 제목(≈y 175) 아래로 — 솟는 높이 390px.
- 예: work/research/longform/ep/N-3/motion_preview/n3props.py(blocks·stairs, calc_out assert) · n3render2.py(렌더+줄별 스틸+motioncheck+U5) · judge.py blocks stairs.

## 선 넘은 날 세기(DaysOver) · 두 선 순서 바뀜(CrossOver) · 같은 쪽 달 점판(SameDirDots) — K-1 (11/3)
1. 재료: `research/longform/ep/K-1/motion_preview/k1props.py`가 raw 원자료(FRED 일별·한은 월별)를 그대로 읽고 facts 글자와 assert → k1_motion.json(over·cross·dots, V3S 꼴). 미리보기 `py -3.12 research/longform/ep/K-1/motion_preview/k1render.py`(원래 크기 + 줄마다 스틸 + motioncheck + U5).
2. **작은 public**: 이 셋은 글꼴·종이 결만 쓴다 → k1render.py가 %TEMP%/k1_motion_pub(6MB)를 만들어 `--public-dir`로 넘긴다. 번들마다 public 5.9GB 복사를 피함(디스크 18GB에서 렌더). 새 부품 미리보기도 같은 수법을 쓴다.
3. DaysOver 규칙: 확대는 카메라가 아니라 x·y 범위 보간(선이 굵어지지 않음) · 세는 숫자 = 찍힌 점 수 · '넘은'과 '이상'을 원문대로(경계값 = 기준값인 날이 있으면 수가 다름 — K-1 9/15 = 5.00) · 지난번 띠가 기준선에 붙어 보이면 `past.below`로 '못 닿음'을 말로.
4. CrossOver 규칙: 교점은 두 칸 사이 직선 교점(값을 지어내지 않음), 동그라미는 두 칸을 감쌀 만큼 · 눈금은 끝까지(축이 0부터가 아니면 칠한 면 크기를 재는 자) · 말이 부른 선은 시작값 위 면을 옅게(U5).
5. SameDirDots 규칙: 칸 순서 = 달 순서, 점 수 = calc 수(assert) · 판 이름을 바꿀 땐 두 판을 같은 기준으로 같이(`swapR`) — 한쪽만 바꾸면 짝이 어긋나 오독(심사 '틀림' 11/3) · 원인 글자 금지.
6. 편마다 바뀜: seed로 왼쪽 여백(셋 다)·판 간격과 찍히는 빠르기(SameDirDots).

## TallyFrame 출처 위 작은 줄(cap) — 11/8 고침
- 전: 22px 고정·nowrap·overflow hidden → 긴 근거가 오른쪽에서 잘림(H-3 v5 30곳↑, PD 알림).
- 지금: `capLineSize` = 22px에서 한 줄(x 120~1400)에 들게 줄임, 하한 13px(출처 srcSize와 같은 값, 새 기준 아님). 13px로도 넘치면 `capFits`=false → 두 줄로 접고 한 줄 위로(잘림 없음). 22px에 드는 줄은 화면 그대로(K-1 cap 0줄 → 변화 없음).
- 렌더 전: `py -3.12 work/video/capfit.py <props.json>` — 13px로도 넘치는 cap(작은 글자가 출처 포함 3줄 됨)을 찍고 종료 코드 1. 넘치면 props·대본에서 줄인다(지난 편: h3 13줄·x1 2·h1 1·p1 1).
- 시험: research/longform/motion_preview_capfit/board_capfit.png(17·76·99·191칸 네 줄, 잘림 0).

## 받은 돈 합 경주(SumRace) — '늦게 시작하면 몇 살에 같아지나'(11/16 JT-1 3장)
- props: `from·to(나이)·ticks·tickLabel·ageTicks·a{name,start,monthly}·b{…}·sweep[줄,줄]·missed·years·meet·slices[{age,text,at}]·after` — at은 줄 번호(소수=줄 안 비율).
- 걷는 나이 바늘이 두 누적 선을 그리고(늦게 든 쪽은 시작 나이까지 0), 세로 괄호(못 받은 돈)·가로 괄호(메우는 햇수)·교점 손 동그라미·중간 나이 차이·교점 뒤 연주황. 교점은 두 직선 식(meetAge)으로 계산, 지어내지 않음.
- 국민연금 조기·연기수령, 연금 받는 나이 비교에도 그대로 씀. 반복 방지: seed로 왼쪽 여백·면 결 기울기, 편마다 선 이름·괄호 글자 바꾸기.

## 쌓이는 잔액 막대(StackGrow) — '대출 잔액에 무엇이 쌓이나'(11/17 JT-1 4장)
- props: `seed·bars(4~8)·names{pay,fee,int}·build[줄,줄]|null·focus[{layer|null,at}]·balance{text,at}|null·first{text,at}|null·wobble{at}|null·foot{text,at}|null` — at은 줄 번호(소수=줄 안 비율, 음수=처음부터).
- 금액 축 없는 모양 그림: 막대가 왼쪽부터 아래에서 차오르고 층(받은 돈 → 보증료 → 이자, 이자는 뒤로 갈수록 두꺼움)이 쌓임 · focus 층만 진하게 · 마지막 막대 '대출 잔액' 세로 괄호 · first = 첫 막대 보증료 칸 손 동그라미 + 주황 값 · wobble = 이자 층 출렁 + '↕ 변동' · foot = 판 아래 주황 한 줄.
- 숫자 글자는 first.text 하나만(편 props 스크립트가 calc assert). 출처 줄에 '그림은 모양만(금액 아님)'을 꼭 넣는다. 주택연금·역모기지·마이너스 통장·장기요양 본인부담 누적처럼 '현금 대신 빚에 쌓이는' 이야기에 씀. 반복 방지: seed로 x 여백·면 결 기울기·이자 층 비율.

## ChapterStrip · RankLegend · StripOver (11/18·11/19)
- ChapterStrip: 오른쪽 위 상시 장 띠('3장 이름 3/8' + 손 밑줄). `top`·`fs`로 한 줄 작게(11/19 추가).
- RankLegend: 오른쪽 세로 범례, 말하는 칸에 주황 점·손 밑줄.
- StripOver: 편 컴포넌트를 고치지 않고 위 둘을 얹는 겉싸개. `<StripOver inner={편} p={props} strip={...} legend={...} />`.
  장 시작은 ask 장면 data.n 'N장'에서 자동, 장 카드·실사(broll·live)는 흰 글자, pic 판은 한 줄 20px(판 윗변 피함), 범례는 pic·ask·table·grid·rows에서 끈다.
  미리보기: `npx remotion still src/stripover_index.ts StripOverPreview out.png --props=<json> --frame=N` (H-5 장면 틀로 시험).
- 같은 틀 반복 막기: 편마다 side(left/right)·topic 유무를 바꾼다.

## 실거래 점 줄(DealDots) — '한 단지 1년 실거래, 얼마 내렸나'(11/20 H-6 은마 84㎡)
- props: `seed·deals[{d,v,fl}]·from·to·min·max·ticks·unit·months[{d,text}]·dropAt·peak{i,text,at}·last{i,text,at,gap,gapAt}·steps[{a,b,v,text}]·stepsAt·stepGap{text,at}·mark{d,text,at}·before{text,at}` — at은 줄 번호(소수=줄 안 비율).
- 점이 날짜 순서로 떨어짐(첫 줄 내내, 카메라가 왼쪽에서 물러남) → 최고 한 건 동그라미·높이 점선(다가감) → 마지막 한 건·두 높이 사이 띠·차 괄호 → 묶음 가운데 값 계단 + 아래 면 → 고시일 세로 점선, 그 앞 계단 면만 진해지고 앞 몫 괄호 주황.
- 규칙: 축은 0원이 아니면 바닥 물결 + 눈금 글자 늘 보임 · 한 건(최고 대비)과 가운데 값을 꼭 같이(골라 뽑기 오해 막기) · '때문에' 인과 글자 금지(앞 몫만) · 주황은 지금 답 하나.
- bgcheck ⑥: 면 위에 눈금 선이 지나가면 칸이 상자로 잡힌다 → 면이 오면 눈금 선을 뺀다. 네모 면(rect)으로 구간을 칠하지 말고 데이터 면을 잘라 쓴다.
- 예: research/longform/ep/H-6/motion_preview/h6props.py(calc_out 직접 읽기·assert) · h6render.py. 아파트 실거래 편(H-2·H-4·H-5류)에 그대로 씀. 반복 방지: seed로 왼쪽 여백·떨어지는 빠르기, 편마다 묶음 길이·고시일 대신 다른 사건(규제·금리 날짜).

## 단지별 변화 가로 막대(GapBars) — '여러 단지 중 이 단지는 몇 번째로 내렸나'(11/21 H-6 강남구 21곳)
- props: `seed·rows[{name,v,n0,n1}](변화 오름차순)·min·max·ticks·hi·mid·countText·downText·upText·hiText·hiRank·midText·countAt·growAt·midAt·hiAt·backAt` — at은 줄 번호.
- ① 0선 + 막대가 위→아래로 자람 ② 'N곳' 찍기 ③ 내림·오름 색 갈라짐 + 수 ④ 가운데 값 세로 점선·밑줄 ⑤ 그 단지 주황·끝 동그라미·순위·거래 건수 ⑥ 그 단지 막대 중 가운데 값 몫을 회색으로 덮어 넘친 몫만 주황.
- 규칙: 막대 두께 18px 이하(bgcheck ⑥ 852폭 16px 문턱) · 눈금은 글자만, 세로 눈금 선 없음 · 이름표는 주인공·가운데 둘만 · 다가가기 크게 하지 않음(제목·출처 줄에 닿음) · 주황 위 주황 화살은 안 보임.
- 예: research/longform/ep/H-6/motion_preview/h6gapprops.py(calc3_out assert) · h6gaprender.py. 반복 방지: seed로 색 갈라지는 순서.

## 끝날 바꾸면 뒤집힘(EndFlip) 쓰는 법 — '기간을 어디서 자르느냐' 같은 줄별 짝 비교(2026-11-26, CC-1 7장)
1. 재료 JSON: `seed·names[A,B]·rows[{date,a,b}](시간순)·order(말한 순서의 줄 번호)·restAt·tallyAt(박자, 소수=그 줄 안 비율)·tallyText·unit·max·end`. 예: `research/longform/ep/CC-1/motion_preview/endflipprops.py`(calc 출력·대본 자막 assert).
2. 미리보기: `py -3.12 research/longform/ep/CC-1/motion_preview/endflip_render.py`(작은 public — 글꼴·종이만 복사, Root CC1Ends) → mp4·스틸·motioncheck·U5.
3. 규칙: 줄은 말한 순서로 열림(시간순 아님) · 앞선 쪽 = 진한 막대+체크, 진 쪽 = 옅은 막대 · 주황은 지금 줄 체크, 끝엔 세기 글자 하나 · 세기는 그 말이 나오는 줄 박자에(앞 줄 자막과 겹치면 다른 뜻으로 읽힘) · 0에 가까운 값도 막대 6px.
4. 정지 방지: 늘 1.00→1.03 + 줄 묶음이 지금 줄 쪽으로 아래 방향 0~34px 옮겨 감(이것 없으면 막대 한 줄만으론 U5 4% 못 넘어 7초). 머리글은 제자리. 편마다 seed로 가운데 칸 폭·막대 두께·옆 흐름 방향.

## ChapterAsk — 장 카드(2026-11-27, CC-1)
- 종이 결 위 기준 한 줄 · 장 질문 · 단서 칸 2~3개('?') · 식 한 줄. 알약·장 번호 없음. props {seed, q, top?, cells?, mark?, foot?, layout?: 'row'|'col', end}.
- 편 스크립트가 글자를 script.md와 assert(예: ep/CC-1/motion_preview/askprops.py). data.n('N장')은 띠링 감지용으로 두되 그리지 않는다.
- 반복 방지: seed가 들어오기(써지듯/찍기)를 바꾼다. 편마다 칸 수·식·세로 쌓기를 다르게.

## TileMap · StageLadder · RiseOver — 번호 칸 지도·단계 계단·선 넘는 점(2026-12-04, MD-1)
- **TileMap**: 번호만 있는 손그림 칸 세 줄(엇갈림, 실제 지형·남의 배치도 아님). props `seed·ids·unit·drawAt·steps[{at,ids,seq?,fill?('accent'|'gray'|'none'),arrow?('up'|'down'|'flat'),q?,tag?}]·big[{at,text,pre?,accent?}]`. steps는 차례로 덮어씀(seq=칸마다 늦게, 프레임). big이 있으면 지도는 왼쪽·큰 글은 오른쪽, 없으면 가운데. 화살표가 오면 번호가 왼쪽으로 비켜 남.
- **StageLadder**: 왼쪽 아래→오른쪽 위 먹선 계단. props `seed·steps[이름]·drawAt·under[{step,at}]·marks[{step,text,at,accent?}]·hi{from,to,at}`. 밑줄·표시·테두리가 올 때마다 카메라가 그 칸으로 1.10배 다가감(밑줄만이면 U5 11.5초였음).
- **RiseOver**: 칸마다 옛 값 점 → 기준선 → 가장 높던 점 동그라미 → 모두 새 값으로 올라감(옛 자리 빈 동그라미) → 선 넘은 점만 주황. props `seed·ids·unit·a·b·ymin·ymax·yticks·yname·dropAt·line{v,text,at}·top{i,text,at}·riseAt·over[{i,text}]·overAt`. 축이 0부터 아니면 물결 끊김 자동.
- 예: research/longform/ep/MD-1/motion_preview/md1motion.py(calc_out·script assert) → md1_motion.json · md1_render.py(Preview `MD1Part`). 본편은 MD1.tsx Mo에 part 'tiles'·'ladder'·'rise'로 붙임.
- 반복 방지: seed가 칸 크기·기울기·엇갈림·계단 흔들림을 바꾼다. 다른 편에선 줄 수(rows)·색 켜는 순서를 바꾼다.

## 시작 달 격자(MonthGrid) 쓰는 법 — '언제 샀든' 주제(시작 달 전부 세기, 2026-12-06 SN-1)
1. 재료: `seed·y0·cells('N'|'S' 문자열, 첫 해 1월부터)·monthLabel·yearEvery·steps[{at, mode: draw|light|fill|find|only|pair, dur?, text?, val?, pair?, pairText?}]·big[{at,text,pre,accent,count{to,from}}]`. 예: `research/longform/ep/SN-1/motion_preview/sn1grid.py`(calc.py res[10] 다시 돌려 calc_out·대본 assert).
2. 미리보기: `py -3.12 research/longform/ep/SN-1/motion_preview/sn1_render.py [open fill s27]`(renderlock 줄 섬, 0.5배·무음, 줄별 스틸·board·U5).
3. 규칙: 주황 = 대본이 정한 한 값('N')만 · 큰 글 count는 칠해진 칸 수를 따라 굴러 목표에 섬 · find·pair가 오면 큰 글은 비킨다 · 줄마다 카메라 한 걸음(다가가기+좌우 번갈아)으로 U5 8초 안.
4. 편마다 바뀜: seed로 칸 간격·기울기·동그라미·큰 글 높이. 칸 차례(해×월)는 바꾸지 않는다.

## DongMap · Flow3 — 자체 동 칸 지도·분기 흐름선(2026-12-09, BD-1)
- **DongMap**: 동 이름만 있는 손그림 칸(자리 = 대략 남북·동서 순서, 실제 지형·남의 지도 아님) + 칸 안 단지 점. props `seed·dongs[{name,c,r,w,h}]·dots[{d,g,k}]·heat{동번호:값}·drawAt·steps[{at,show('k0'|'drop'),seq?,dim?,gray?,fill?('cmp'),mark1?,heat?,hide?,grp?}]·open[{at,dong,text}]·big[{at,text,pre?,accent?,color?('teal')}]`. 점 k: 0 표본 · 1 빠진 중 비교 됨 · 2 빠진 중 내린 곳(파랑+아래 화살표) · 3 비교 안 됨(빈 점). g: 0 그 밖 · 1 1차 주황 · 2 2차 청록(TEAL = visual 판 색). heat는 진하기로 동 칠, open은 칸 안 큰 숫자+손 동그라미+카메라가 그 동 쪽으로 조금.
- **Flow3**: 세 줄 흐름선(분기 칸, 점은 칸 가운데) + 사건 세로줄 marks. steps `upto·hi(-1=셋 다)·from`(굵은 구간). windows `[{at,x0,x1,label,v[1차,그 밖]}]`이면 창 음영 + 오른쪽 막대 둘이 창 바뀔 때 높이가 넘어간다. 줄 끝 이름은 50px 이상 떼어 놓음.
- 재료·미리보기: `py -3.12 research/longform/ep/BD-1/motion_preview/bd1motion.py`(calc_1207e·k 다시 계산 → 대본·calc_out assert → bd1_motion.json) · `bd1_render.py [쓰임…]`(renderlock, 0.5배·무음, board_*.png·U5).
- 편마다 바뀜: seed로 칸 모양·기울기. 다른 지역에 쓰면 LAYOUT(동 자리)만 새로.
