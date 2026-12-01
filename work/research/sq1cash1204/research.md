# sq1cash1204 자료조사 (카페 12/4 22:40 후보 — 쇼츠 sq1s_cash(BTrsntColWc, 12/4 19:20 예약) 짝 글, firemap-write 12/1 15:1x 회차, video-producer 10:56 [요청] ②) — 배당·지수 ETF 현금흐름, 계산 사례형 form 2

## 검증
- 수요: toprank 'SCHD 1억 배당금' 블로그 탭 상위 8편 중 2편이 12/1 당일, 6편이 2주 안(toprank.txt, 12/1 15:2x) — 지금 많이 쓰는 주제
- 경쟁에서 터진 증거: 배투모(cafeId 31050378) 주간 인기 '이번달부터 커버드콜로만 생활해보기'(bench_raw/baetumo_weekly.json) — 분배금으로 생활비 각도가 카페에서 반응
- 우리 실측: 짝 쇼츠 sq1s_cash(BTrsntColWc) 질문 '1억이면 한 해 분배금은?' — 이 글이 그 답 · 같은 SQ-1 짝 글 #501(11/28 '나스닥100 SCHD 섞는 비율별 결과')은 총수익 각도라 겹치지 않음
- 칸: 12/4 22:40(slot.txt 2026-12-04 22, PD 칸 후보) · 범위(배당ETF·지수ETF) 안

## 원문
- S1 야후 파이낸스 chart API SCHD·QQQ 10년 일봉(분할 반영 종가·분배 이벤트) 2026-12-01 받음(fetch.py, raw/*_yahoo_10y.json): https://query1.finance.yahoo.com/v8/finance/chart/SCHD · https://query1.finance.yahoo.com/v8/finance/chart/QQQ
- S2 나스닥 배당 API QQQ(배당락·지급일·금액 다섯째 자리) 2026-12-01 받음(raw/QQQ_nasdaq_div.json): https://api.nasdaq.com/api/quote/QQQ/dividends?assetclass=etf
- S3 SCHD 최근 4회 금액(2차) — team_12 블로그 https://blog.naver.com/team_12/224465840591 · topdividendetfs https://topdividendetfs.com/schd-q3-2026-dividend-announced.html (슈왑 공식 https://www.schwabassetmanagement.com/products/schd 는 12/1 403)
- S4 직접 계산 calc.py → calc_out_1201.txt(야후), calc2.py → calc2_out_1201.txt(정밀 값) · 그림 mkimg.py가 calc2_out에서 읽음
- S5 한미 조세조약 배당 원천징수 15% — IRS Tax Treaty Tables: https://www.irs.gov/individuals/international-taxpayers/tax-treaty-tables
- S6 소득세법 제14조(금융소득 2천만원 넘으면 종합과세): https://www.law.go.kr/법령/소득세법/제14조
- S7 짝 쇼츠 https://youtu.be/BTrsntColWc(12/4 19:20 예약) · 롱폼 SQ-1 https://youtu.be/qXwnz1RbLRk · 쇼츠 계산 cardshorts/sq1s_cash/calc_cash_out_1201.txt

## 경쟁
- toprank 'SCHD 1억 배당금' 블로그 상위 8(12/1, toprank.txt) 중 본문 4편(bench_raw/, bench_fetch.py). bench.md·compare.md

## 질문
1. SCHD 1억 넣으면 1년에 얼마 받나 — https://blog.naver.com/bykimo/224483010684 ('SCHD 1억 투자하면 월 배당금 얼마?') → 답: 세전 약 297만원, 15% 뗀 어림 253만원
2. SCHD QQQ 반반이면 분배금은 — https://youtu.be/BTrsntColWc (짝 쇼츠 질문 '1억이면 한 해 분배금은?') → 답: 약 172만원, SCHD만의 절반 조금 넘음
3. 배당으로 월 100만원 받으려면 얼마 필요 — https://blog.naver.com/awesome_416/224496039913 ('SCHD 배당금 월 100만 원 받으려면 얼마가 필요할까?') → 답: 세전 기준 SCHD 약 4억·반반 약 7억·QQQ 25억 넘음
4. 반반으로 사면 매달 받나 — https://blog.naver.com/namiteum_/224495408877 ('배당 주기 분기배당 (3·6·9·12월)') → 답: 둘 다 3·6·9·12월, 섞어도 매달 아님

## 왜
- 왜 최근 4회 합 ÷ 종가로 보나: 분기마다 금액이 달라(0.2525~0.2782) 한 번 값 ×4는 흔들림 — 쇼츠·롱폼과 같은 식(S4·S7)
- 왜 지금 분배율이 5년 전과 비슷한가: 1주 분배금과 주가가 같은 5년 비슷하게 늘었음(같은 날 11/30 기준 최근 1년: SCHD 분배 +42%·주가 +40%, QQQ +75%·+67%)(S1·S2, calc3_out_1201.txt)
- 왜 미국 15%가 먼저 빠지나: 한미 조세조약 배당 원천징수율(S5)

## 그래서
- 내 금액은 파이어 계산기 '배당으로 파이어'에 배당 자산·배당수익률을 넣어 셈(src/components/firemap/DividendLifeCalc.jsx 입력 칸 확인)
- 금융소득 1년 2천만원 넘으면 종합과세 대상 — 월 100만원 목표면 이 선을 봐야 함(S6)

## 누구라면
- 지금 1억으로 시작하는 사람: SCHD 297만·반반 172만·QQQ 47만원(세전)
- 5년 전(2021-11) 이미 산 사람: 산 값 대비 SCHD 4.16%·QQQ 0.79% — 지금 사는 사람보다 높음
- 월 100만원이 목표인 사람: SCHD만으로도 약 4억, 반반은 약 7억

## 함정
- 반반이면 매달 받는다고 생각하기 쉬움 — 둘 다 분기, 지급 달 합쳐 여섯 달(본문 c01) · 교차검증(Gemini 12/1)이 '3·6·9·12월 지급'은 QQQ에 틀리다고 잡음 → 배당락 달 아닌 지급 달로 고침
- 미국 15%를 빼야 손에 들어오는 돈(본문 c01·c03)
- 야후 분배 값은 셋째 자리 반올림이라 합이 1.0550 — 정밀 1.0541과 1만원 차이(facts, 쇼츠는 298만원)

## 한계
- 환율은 살 때·받을 때 같다고 놓음 — 실제 원화는 지급일 환율로 달라짐
- 앞으로 분배금은 모름 — 지난 4회 값 기준
- SCHD 정밀 금액은 슈왑 공식 페이지가 막혀 2차 두 곳 — 두 곳 값 같음
- SCHD 연도별 1주 분배 합은 야후 반올림 값(2021 0.75·2025 1.047)이라 +40%는 '약'
- 건보료·종합과세 때 실제 추가 세액은 따로 셈하지 않음 — 사람마다 다른 소득에 달림

## 대조
| 글 값 | 원문 값 | 출처 |
|---|---|---|
| SCHD만 1억 약 297만원 | 1.0541$ ÷ 35.44$ = 2.97% → 297만원 | S1·S3·S4 calc2_out_1201.txt · https://blog.naver.com/team_12/224465840591 · https://topdividendetfs.com/schd-q3-2026-dividend-announced.html (2차) |
| QQQ만 1억 약 47만원 | 3.09182$ ÷ 658.15$ = 0.47% → 47만원 | S1·S2 calc2_out_1201.txt |
| 반반 약 172만원, 한 달 14만원 정도 | 반반 172만원 · 달로 14.4만 | S4 calc2_out_1201.txt |
| 한 달 25만원·4만원 정도 | 달로 24.8만 · 3.9만 | S4 calc2_out_1201.txt |
| 15% 뗀 SCHD 253·반반 146·QQQ 40만원 | 15% 뗀 253만 · 146만 · 40만 | S4·S5 calc2_out_1201.txt · https://www.irs.gov/individuals/international-taxpayers/tax-treaty-tables |
| 11월 30일 미국 종가 | SCHD 2026-11-30 35.44$ · QQQ 658.15$ | S1 calc_out_1201.txt |
| 1년에 네 번, SCHD 3·6·9·12월·QQQ 3·7·10·12월 지급, 반반 여섯 달 | QQQ 지급 12/31·3/27·7/10·10/8 · SCHD 지급 12/15·3/30·6/29·9/28 | S2 https://api.nasdaq.com/api/quote/QQQ/dividends?assetclass=etf · S3 https://blog.naver.com/team_12/224465840591 · https://topdividendetfs.com/schd-q3-2026-dividend-announced.html (2차) |
| 미국 15% 빼면 한 달 85만원 | 100만 × 0.85 | S5 https://www.irs.gov/individuals/international-taxpayers/tax-treaty-tables |
| SCHD 작년 12월 0.2782달러, 올해 6월 0.2525달러 | 0.2782(12/10 배당락) · 0.2525(6/24) | S3 https://blog.naver.com/team_12/224465840591 · https://topdividendetfs.com/schd-q3-2026-dividend-announced.html (2차) |
| 1주 분배금 5년(11/30 기준 최근 1년) SCHD 약 42%, QQQ 약 75% | SCHD 0.744→1.055 +41.8% · QQQ 1.7667→3.0918 +75.0% | S1·S2 calc3_out_1201.txt (2차 이해 시험 3/3 '기간 다름' 지적으로 2021→2025 연도 합에서 바꿈) |
| 주가 SCHD 약 40%, QQQ 약 67% | 25.31→35.44 +40.0% · 393.82→658.15 +67.1% | S1 calc2_out_1201.txt |
| 2021년 11월 말 산 값 대비 SCHD 4.16%, QQQ 0.79% / 지금 2.97%·0.47% | 4.16% · 0.79% / 2.97% · 0.47% | S1·S2·S4 calc2_out_1201.txt |
| 월 100만원 SCHD 약 4억·반반 약 7억·QQQ 25억 넘음 | 4.03억 · 6.97억 · 25.5억 | S4 calc2_out_1201.txt |
| 미국 15%가 국내 14%보다 높아 보통 더 떼지 않음 | 제129조①2호 배당소득 14% · 제57조 외국납부세액공제 | S6 https://www.law.go.kr/법령/소득세법/제129조 · https://www.law.go.kr/법령/소득세법/제57조 |
| 한 달 100만원 = 1년 1,200만원, 2천만원에 못 미침 | 100 × 12 = 1,200 < 2,000 | S6 https://www.law.go.kr/법령/소득세법/제14조 |
| 금융소득 1년 2천만원 넘으면 종합과세 | 소득세법 제14조 ③ 이자·배당 합계 2천만원 이하 분리과세 | S6 https://www.law.go.kr/법령/소득세법/제14조 |

# 올리기 전 확인
- 2026-12-01 15:3x firemap-write(조사·작성 날) — 발행 날(12/4) 회차가 calc.py·calc2.py를 12/3 미국 종가로 다시(fetch.py 다시), 숫자 바뀌면 c0*·facts·대조·mkimg 고치고 재서명 · SCHD 12월 분배(배당락 12/9 예정, 2차) 선언됐으면 최근 4회가 바뀌는지 확인(12/10 전이면 그대로) · 쇼츠 BTrsntColWc 공개(12/4 19:20) oEmbed 200 확인 뒤 발행
- 다시 연 주소: 발행 회차가 적음
- 기준일: 2026-11-30 미국 종가
- 바뀐 것: 처음 작성 — 쇼츠(야후 반올림 1.0550 → 298만원)보다 정밀 값 1.0541 → 297만원
- 새로 찾은 것: 1주 분배금 5년 SCHD +42%·QQQ +75%인데 주가도 +40%·+67%라 지금 분배율은 그대로, 5년 전 산 값 대비 4.16%·0.79%, 월 100만원 필요액(영상에 없음)
- 조사 뒤 공표: SCHD 12월 분배 선언(12월 초, 2차 배당락 12/9) — 발행 날 확인
