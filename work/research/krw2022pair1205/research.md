# krw2022pair1205 자료조사 (카페 12/5 후보 — 쇼츠 sq1s_krw2022(yTsN-R1vHec, 12/5 19:20 예약) 짝 글, firemap-write 12/2 06:1x 회차, video-producer 12/2 03:30 [요청]) — 지수 ETF·환율, 통계·기록형 form 4

## 검증
- 수요: kwvol 12/2 '환노출환헤지' 월 160(PC 50·모바일 110) · '나스닥환헤지' 15 · toprank '나스닥100 환헤지 환노출' 상위 8편 중 2편이 12/2 당일·5편이 4주 안 — 지금 쓰이는 주제
- 경쟁에서 터진 증거: bennie87 '연금저축으로 매달 사는데 계좌는 마이너스, 범인은 달러환율' 댓글 9(상위 8편 중 최다, bench_raw)
- 우리 실측: 짝 쇼츠 이해 시험 9명이 남긴 궁금증 3개(PD 12/2 03:30 [요청]) — 이 글이 그 답 · #505(12/1, 올해 구간)와 기간이 겹치지 않음
- 칸: slot.txt 2026-12-05 22(쇼츠 19:20 공개 뒤, 회의 배정 전 비축) · 범위(지수 ETF) 안

## 원문
- S1 한국은행 ECOS 731Y001 원/달러 매매기준율 일별 2026-12-02 받음: https://ecos.bok.or.kr/api/StatisticSearch/(키)/json/kr/1/5000/731Y001/D/20111001/20261202/0000001 · 통계 화면 https://ecos.bok.or.kr/
- S2 야후 파이낸스 chart API 월봉(분배 반영 수정종가) 2026-12-02: https://query1.finance.yahoo.com/v8/finance/chart/QQQ · https://query1.finance.yahoo.com/v8/finance/chart/133690.KS · https://query1.finance.yahoo.com/v8/finance/chart/304940.KS
- S3 네이버 증권 월봉 종가(대조) 2026-12-02: https://api.finance.naver.com/siseJson.naver?symbol=133690&requestType=1&startTime=20211201&endTime=20230131&timeframe=month · https://api.finance.naver.com/siseJson.naver?symbol=304940&requestType=1&startTime=20211201&endTime=20230131&timeframe=month
- S4 직접 계산 calc.py → calc_out_1202.txt · calc_1202.json(그림 mkimg.py가 읽음)
- S5 짝 쇼츠 https://youtu.be/yTsN-R1vHec(12/5 19:20 예약) · 롱폼 SQ-1 https://youtu.be/qXwnz1RbLRk · 쇼츠 숫자 원본 longform/ep/SQ-1/calc_krw_out_1120.txt(2022 0% 원화 -27.9%·달러 -32.6% — 이 글과 같음)
- S6 상품 이름·운용사: TIGER 미국나스닥100(미래에셋자산운용) https://investments.miraeasset.com/tigeretf/ko/product/search/detail/index.do?ksdFund=KR7133690008 · KODEX 미국나스닥100선물(H)(삼성자산운용) https://www.samsungfund.com/etf/product/view.do?id=2ETF52

## 경쟁
- toprank '나스닥100 환헤지 환노출' 블로그 상위 8(12/2, toprank.txt) 중 본문 4편(bench_raw/, bench_fetch.py). bench.md·compare.md

## 질문
1. 환율이 내리면 원화로는 더 빠지나 — https://blog.naver.com/bennie87/224474322331 ('나스닥100은 플러스인데 계좌는 마이너스, 범인은 달러환율') → 답: 15번 중 환율 내린 6번 모두 원화가 덜 올랐지만 그해 나스닥100은 달러로 올라 '더 빠진' 해는 없음, 올해는 달러 +6.3%·원화 -0.6%
2. 국내 상장 환헤지(H)·환노출도 같은가 — https://blog.naver.com/healthy_life_365/224478632289 ('원화 강세엔 (H)가 나을까?') · https://blog.naver.com/cndtlr1221/224498041532 ('갈아타도 될까?') → 답: 2022년엔 환노출 -30.5%·환헤지 -36.4%
3. 2022년 뒤 언제 회복했나 — https://youtu.be/yTsN-R1vHec (짝 쇼츠 이해 시험 9명 공통 궁금증 ③, PD 12/2 [요청]) → 답: 원화 QQQ·환노출 2023년 6월, 달러 2023년 12월, 환헤지 2024년 2월

## 왜
- 왜 2022년 원화로 덜 빠졌나: 그해 월말 매매기준율 1,185.5→1,267.3원(+6.9%) — 달러 자산을 원화로 세면 환율 오른 만큼 더해짐(S1·S4)
- 왜 환헤지형이 그해 더 빠졌나: 환율 오른 몫을 막아 두는 구조라 +6.9%를 못 받음(S6 상품명 '(H)'). 달러 QQQ보다 3.8%p 더 빠진 부분은 원문(운용사)에 항목별 숫자가 없어 '못 찾았다'고 씀
- 왜 TIGER가 원화 QQQ보다 2.6%p 더 빠졌나: 끝값 날짜가 다름(국내 12/29·미국 12/30, S3·S1) — 나머지를 나누는 원자료 없음

## 그래서
- 지금 들고 있는 상품 이름에 (H)가 붙었는지 증권사 앱 종목명에서 확인 — 환율이 오르면 (H)는 그 몫을 못 받고, 내리면 덜 잃음(2022·2026 숫자)
- 원화로 회복 시점을 볼 때 달러 차트만 보면 반년~8개월 늦게 셈(6번 사실)

## 누구라면
- 2021년 말 미국 QQQ를 직접 산 사람: 원화로 -27.9%, 2023년 6월 회복
- 국내 환노출형(TIGER)으로 산 사람: -30.5%, 2023년 6월 회복
- 국내 환헤지형(H)으로 산 사람: -36.4%, 2024년 2월 회복, 지금 +41%

## 함정
- '환헤지면 하락장에서 안전'으로 읽기 쉬움 — 2022년엔 환율이 올라 환헤지가 오히려 더 빠짐
- 달러 차트로 회복을 셈하면 원화 투자자 체감과 반년 어긋남

## 한계
- 월말 값만 씀 — 달 중간 최저점은 더 깊음
- 세금·환전 수수료·환전 스프레드 빼지 않음
- KODEX(H)는 선물형 304940 — 현물형 (H) 449190은 2022년 12월 상장이라 2022년을 못 셈
- 환헤지 비용 크기는 운용사 자료에서 항목별로 못 찾음
- 지난 값이지 앞으로 환율·지수는 모름

## 대조
| 글 값 | 원문 값 | 출처 |
|---|---|---|
| 1억 → 7,210만원쯤 | 1억 × (1-0.279) | S4 calc_out_1202.txt · S1 · S2 https://query1.finance.yahoo.com/v8/finance/chart/QQQ |
| 달러 32.6% · 원화 27.9% 빠짐 | -32.6% · -27.9% | S2 https://query1.finance.yahoo.com/v8/finance/chart/QQQ · S1 · S4 |
| 환율 1,185원 → 1,267원, 6.9% | 20211231 1,185.5 · 20221230 1,267.3 · +6.9% | S1 https://ecos.bok.or.kr/ |
| 환노출 TIGER 30.5% · 환헤지 KODEX(H) 36.4% 내림 | -30.5% · -36.4% (야후·네이버 같음) | S2 https://query1.finance.yahoo.com/v8/finance/chart/133690.KS · S3 https://api.finance.naver.com/siseJson.naver?symbol=133690&requestType=1&startTime=20211201&endTime=20230131&timeframe=month |
| 원화 QQQ보다 8.5%p · 달러 QQQ보다 3.8%p 더 | -36.4 vs -27.9 · -32.6 | S4 calc_out_1202.txt · S3 https://api.finance.naver.com/siseJson.naver?symbol=304940&requestType=1&startTime=20211201&endTime=20230131&timeframe=month |
| TIGER 원화 QQQ보다 2.6%p · 12/29·12/30 | -30.5 vs -27.9 · 네이버 20221229 · ECOS 20221230 | S3 · S1 https://ecos.bok.or.kr/ |
| 회복 2023년 6월·2023년 12월·2024년 2월 | calc '회복 (2023,6)·(2023,12)·(2024,2)' | S4 calc_out_1202.txt · S2 https://query1.finance.yahoo.com/v8/finance/chart/304940.KS |
| 넣은 돈이 원화 QQQ 약 1.9배, 환헤지 약 1.4배 | +90.5% → 1.905배 · +41.3% → 1.413배 | S4 calc_out_1202.txt · S2 |
| 15번 중 환율 내린 해 6번, 모두 원화 낮음, 6번 모두 달러로 오름, 원화로 빠진 해는 2026(11월까지) 한 번 | 2012·2013·2017·2020·2025·2026 · 원화 +9.7·+34.6·+17.6·+39.5·+17.9·-0.6% | S4 calc_out_1202.txt · S1 https://ecos.bok.or.kr/ |
| 2017 달러 32.7% · 원화 17.6% | +32.7% · +17.6% | S4 · S2 |
| 올해 달러 6.3% · 환율 6.5% 내림 · 원화 0.6% 빠짐 | +6.3% · 1,434.9→1,341.1 · -0.6% | S4 · S1 https://ecos.bok.or.kr/ |
| 2018·2022 두 해 환율 올라 2018 원화로 오름·2022 덜 빠짐 | 2018 -0.1%→+4.2% · 2022 -32.6%→-27.9% | S4 calc_out_1202.txt · S1 |
| 2023에도 환율 올라 원화 반년 먼저 회복 | 2023 +1.7% · 2023-06 vs 2023-12 | S4 · S1 https://ecos.bok.or.kr/ |

# 올리기 전 확인
- 2026-12-02 06:4x firemap-write(조사·작성 날) — 발행 날(12/5) 회차가 fetch.py·calc.py 다시(2026 11월까지 줄과 '지금 약 90%·41%'는 기준일을 11/30에 묶어 둠 — 12월 값이 생겨도 calc의 last를 (2026,11)로 고정해 다시 셈), 숫자 바뀌면 c0*·facts·대조·mkimg 고치고 재서명 · 쇼츠 yTsN-R1vHec 공개(12/5 19:20) oEmbed 200 확인 뒤 발행
- 다시 연 주소: 발행 회차가 적음
- 기준일: 2026-11-30 월말 종가·매매기준율
- 바뀐 것: 처음 작성
- 새로 찾은 것: 국내 상장 2022년 환노출 -30.5%·환헤지 -36.4%, 회복 달 4갈래, 15년 해마다 환율 내린 6번(영상에 없음)
- 조사 뒤 공표: 12월 말 매매기준율(12/31) — 이 글 기준일 밖
