# LEV-1 자료조사 (youtube-loop 2026-12-08 · 06시 2판: 8칸 채움, S4·S5 1차 = 금융위 2026-01-30 보도자료)
# 원문
- S1 나스닥100 일봉 1985-10-01~2026-11-27(Yahoo ^NDX https://finance.yahoo.com/quote/%5ENDX/history/ , **2차**) · loop/slot1216/yh_NDX_1208.json
- S9 나스닥100 일봉 1986-01-02~2026-12-04 FRED NASDAQ100(원 자료 NASDAQ OMX Group, **2차 둘째 출처**) https://fred.stlouisfed.org/series/NASDAQ100 · loop/slot1216/fred_NASDAQ100_1208.json(API 받음 2026-12-08) — Yahoo와 같은 날 10,305일 중 0.1% 넘게 다른 날 433일(대부분 1986~1990, 최대 2.44%) · 같은 기간으로 다시 센 값 loop/slot1216/fred_xcheck_out_1208.txt
- S2 TQQQ·QLD·QQQ 일봉(Yahoo https://finance.yahoo.com/quote/TQQQ/history/ , 2차) — 운용사 ProShares 기준가 원문 대조 필요 · yh_TQQQ/QLD/QQQ_1208.json
- S8 Nasdaq 공식 시세 https://www.nasdaq.com/market-activity/etf/tqqq/historical · https://www.nasdaq.com/market-activity/etf/qld/historical — 2016-12-05~2026-11-27 2,509일 Yahoo 종가와 차 최대 0.014%(loop/slot1216/nasdaq_xcheck_out_1208.txt, 확인 2026-12-08), 2016-12 앞은 없음
- S3 보유 기간별 비율 계산 loop/slot1216/hold_win.py → hold_win_out_1208.txt(확인 2026-12-08)
- S4 해외 레버리지 ETP 사전교육 1시간 — **1차** 금융위 보도자료 2026-01-30 '국내-해외상장 ETF 간 비대칭 규제 해소를 위한 자본시장법 시행령 및 규정 개정 예고' 비교표 '해외 사전교육 1시간(’25.12 시행)' https://www.fsc.go.kr/no010101/86178 (확인 2026-12-08) · 시행일 '2025-12-15 0시 거래분부터'·기존 거래자 제외는 **2차 2곳**: https://news.bizwatch.co.kr/article/market/2025/11/17/0025 · https://www.khan.co.kr/article/202511161310001/ — 1차(금감원 보도자료) 확인 필요
- S5 해외상장 레버리지 ETF·ETN 기본예탁금 1천만원(국내상장과 같게, **신규 투자자부터**) — **1차** 같은 보도자료 https://www.fsc.go.kr/no010101/86178 (2026-01-30, 입법예고 — 예고기간 1/30~3/11, 확인 2026-12-08) · 실제 시행일 '2026-05-22'는 **2차 1곳뿐** https://www.heraldk.com/article/2026051918101764619 → 대본엔 날짜 말하지 않음, 올리기 전 확인에서 최종 개정 보도자료(2026년 5월) 찾기
- S7 단일종목 레버리지(국내·해외상장) 신규 매수 기본예탁금 '현재 1천만원'·7/31부터 현금 3천만원 — 1차 https://www.fsc.go.kr/no010101/87403 (2026-07-24) — S5가 실제로 시행 중이라는 간접 근거(같은 1천만원 틀), 지수 레버리지 시행일 자체는 아님
- S6 단일종목 레버리지 기본예탁금 현금 3,000만 원 조기 시행 2026-07-31(금융위 보도자료 2026-07-24, 1차 https://www.fsc.go.kr/no010101/87403 목록 — 글 번호 확인 필요) — 이 편 상품(지수 레버리지)엔 해당 안 됨, 헷갈림 막는 한 줄로만
# 한계
- 2010년 앞 3배·2배는 실제 상품이 없어 다시 만든 값(비용은 2010~2026 평균 연 2.42%·1.22%로 맞춤 — 금리 높던 때 더 컸을 것, 확인 안 함).
- 보유 기간별 비율의 시작일들은 서로 겹침 → '확률' 아님, '시작한 날 가운데 몇 %'.
- 환율·세금 빼고 달러 기준.
- 둘째 출처: ^NDX는 Yahoo(S1)·FRED(S9) 두 곳(12/8 08시대 맞춤) — 1986~1990 종가가 하루 0.1~2.4% 갈리는 날이 있어, 3배로 키우면 '20년 들고 원금 밑' 비율이 24%↔29%로 갈림 → 대본은 두 값 모두 맞는 '넷에 하나 넘게'로만. 나머지 비율은 두 출처 차 2%p 안. TQQQ·QLD 2010-02~2016-11은 Yahoo 하나뿐(실제 배수 238·87은 끝값 비율이라 S8 2016-12 뒤 구간과 이어 맞음).

# 질문
- 3배를 그냥 매일 만원씩 사서 잊고 살면? (좋아요 8) https://www.youtube.com/watch?v=UQMywPrAb9c&lc=UgzCZBe2E2j-Z6DgDQt4AaABAg → 뺌(적립은 이번 편 밖, toc '기대하는 장' 적립식 줄) — 끝 장에 '다음 편 후보'로만
- 과거 우상향 백테스트가 앞으로도 맞을까요? (좋아요 6) https://www.youtube.com/watch?v=2wQLUV69QwI&lc=UgzNFW03IczxNoFzhNd4AaABAg → 우리 4장: 1985년부터 세면 10년 37%·20년 74% 시작일에서 3배<1배, 2010년 뒤만 세면 10년 0% — '어느 구간을 보느냐'가 답을 바꾼다(S3)
- 우상향 전제면 다 쉽다, 안 좋은 시기도 넣어 보정한 사람은 왜 없나? (좋아요 5) https://www.youtube.com/watch?v=g10Y6ZA7rng&lc=UgyEVsXBrCR2tcgsE-Z4AaABAg → 우리 3·4장: 2000-03 꼭대기 시작 3배 0.29배(26년 본전 못 옴), 1985년부터 매일 시작 전부(S3)
- 2000년 3월 꼭대기에서 TQQQ를 샀다면 평균 단가는? (좋아요 4) https://www.youtube.com/watch?v=d2_oRUcx5Uo&lc=UgwRgwZTEDPS4fn_Psp4AaABAg → 우리 3장: 한 번에 넣은 경우만(1배 5.83·2배 3.5·3배 0.29, calib_out_1208)
- QLD 2배 80%·TQQQ 20% 섞는 건? / 2배가 낫나 3배가 낫나 (좋아요 5) https://www.youtube.com/watch?v=g10Y6ZA7rng&lc=Ugwe0x7b2X9zVrK4oQp4AaABAg → 비중 권고는 안 함. 5장 '3배<2배 시작일 비율'(10년 52%·20년 79%)만
- QLD 장기투자는 매도 없이 가나요? (좋아요 5) https://www.youtube.com/watch?v=CI1exzslFRo&lc=Ugy4CM7Nrx72vKjtljt4AaABAg → 이번 편 전제(한 번 사서 안 판다)로 답 — 판단 권유 없음

# 왜
- 3배가 오래 들수록 1배에 지는 시작일이 늘어나는 이유: 하루 수익률을 매일 3배로 맞추기 때문에 오르내림이 반복되면 같은 자리로 돌아와도 줄어든다(음의 복리) + 운용 비용·차입 비용(맞춘 연 2.42%). 원문(운용사 설명서) 문장 대조는 **확인 안 함** — 숫자 예(+10%·-10%)로만 보여 줌
- 1985년부터와 2010년 뒤가 다른 이유: 2010년 뒤 표본에는 닷컴 붕괴(2000~2002 1배 최저 17.5%)가 없다(S1, calib_out 8행)
- 2021-11 고점 시작에서 2배(1.84)가 3배(1.58)·1배(1.61)보다 높은 이유: 2022년 하락 뒤 2023~2024 반등이 길었는데 3배는 바닥(18.6%)이 너무 깊어서 — 원인 분해는 계산 안 함(한계)

# 그래서
- 사기 전 제도상 할 일: 해외 레버리지 ETF·ETN은 사전교육 1시간(금투협 학습 시스템, S4) · 새로 사는 사람은 기본예탁금 1천만원(S5, 시행일은 올리기 전 확인)
- 계산 손잡이: '얼마나 올랐나'보다 '언제부터 들고 있었나'를 먼저 정해 보고, 그 시작일이 꼭대기 근처였다면 3배는 26년 본전 못 온 길도 있다(2000-03) — 투자 권유 없이 '보는 순서'만
- 2배·3배 상품 이름은 화면에만, '사라·팔라' 없음

# 누구라면
- 한 번에 큰돈(목돈)을 넣는 사람: 시작일 위험이 그대로 — 3·4장 숫자가 그대로 해당
- 매달 나눠 넣는 사람: 이 편 계산(한 번에 넣기)과 다름 — 적립 결과는 이번 편에서 답하지 않는다고 말함(경쟁 5·8·9·12번이 다룸)
- 이미 2010년 뒤부터 들고 있는 사람: 2010년 뒤 표본 숫자(10년 0%)가 그 사람 경험, 앞으로도 같을지는 알 수 없음(S3 한계)

# 함정
- '16년 238배'는 시작일 하나(2010-02-11, 상장일)의 숫자 — 2000-03에 같은 구조였다면 0.29배(S1·S3 다시 만든 값)
- '오래 들면 무조건 이긴다'는 2010년 뒤 표본에서만 맞아 보인다(1985~ 20년 74% 시작일에서 3배<1배)
- 원금 밑: 20년 들고 있어도 3배는 시작일 24%에서 원금보다 적었음(1배 0%) — hold_win_out 20년 줄

# 대조
| 원문 | 원값 | 대본 값(예정) | 출처 |
|---|---|---|---|
| S2 TQQQ 2010-02-11~2026-11-27 배수(2차, 2016-12 뒤는 S8와 맞음) | 238.1 | 238배쯤 | S2 S8 Yahoo yh_TQQQ_1208.json · https://finance.yahoo.com/quote/TQQQ/history/ |
| S2 QLD 같은 기간 배수(2차, 2016-12 뒤는 S8와 맞음) | 87.4 | 87배쯤 | S2 S8 · https://finance.yahoo.com/quote/QLD/history/ |
| S2 QQQ 수정 종가(배당 다시 넣음) 2010-02-11~2026-11-27 배수(2차, 12/9 심사 뒤 다시 셈 — 37.82→650.99) · TQQQ÷QQQ | 17.2 · 13.8 | 17배쯤 · 열네 배쯤 | S2 Yahoo yh_QQQ_1208.json · https://finance.yahoo.com/quote/QQQ/history/ |
| S2 2021-11-19 시작 실제 수정 종가(2차, 12/9 심사 2차 뒤 real2021.py) — 최저 QQQ 64.9%·QLD 36.3%·TQQQ 18.3% · 지금 QQQ 1.66·QLD 1.57·TQQQ 1.16 · 본전 QQQ 2023-12-13·TQQQ 2024-12-04 (다시 만든 3배 1.58과 다름 → 대본은 실제 값) | 64.9 · 36.3 · 18.3 · 1.66 · 1.57 · 1.16 | 셋에 둘·다섯에 하나도 안·1.7배쯤·1.2배쯤·2년 넘게·3년 | S2 Yahoo yh_QQQ/QLD/TQQQ_1208.json · loop/slot1216/real2021_out_1209.txt · https://finance.yahoo.com/quote/TQQQ/history/ |
| S2 2010-02-11 뒤 시작일 실제 수정 종가(3차, 12/9 심사 3차 뒤 real_hold.py) — 3배<1배 1년 24.1%·3년 15.6%·5년 3.4%·10년 0.0% · 2배<1배 19.5%·8.3%·0.3%·0.0% · 10년 표본 1,711 (다시 만든 값 23.0·11.8·2.1·0.0과 같은 방향) | 24.1 · 15.6 · 3.4 · 0.0 | 열 번에 두세 번 · 1,711 | S2 Yahoo yh_QQQ/QLD/TQQQ_1208.json · loop/slot1216/real_hold_out_1209.txt |
| S3(S1 2차로 셈) 1985~ 10년 3배<1배 | 37.4% (S9로 39.6%) | 열에 네 번쯤 | S3 hold_win_out_1208.txt (S1 계산) · S9 https://fred.stlouisfed.org/series/NASDAQ100 fred_xcheck_out_1208.txt |
| S3(S1 2차로 셈) 1985~ 20년 3배<1배 | 73.6% (S9로 73.8%) | 넷에 셋쯤 | S3 · S9 https://fred.stlouisfed.org/series/NASDAQ100 |
| S3(S1·S2 2차로 셈) 2010~ 10년 3배<1배 | 0.0% (S9도 0.0%) | 한 번도 없음 | S3 · S9 https://fred.stlouisfed.org/series/NASDAQ100 |
| S3(S1 2차로 셈) 20년 3배 원금 밑 | 23.9% (S9로 29.4% — 두 출처가 갈림) | 23.9%(말, Yahoo) · 29.4%는 자막(FRED) — 12/18 고침: 예전 '넷에 하나 넘게'(25% 넘음)는 Yahoo 23.9%와 안 맞음 | S3 · S9 https://fred.stlouisfed.org/series/NASDAQ100 |
| S3(S1 2차로 셈) 2000-03-10 시작 3배 지금 배수 | 0.29 (S9 12/4까지 0.26) | 3분의 1도 안 됨 · 30%도 안 됨 | S3 calib_out_1208.txt 10행 · S9 https://fred.stlouisfed.org/series/NASDAQ100 |
| S3(S1 2차로 셈) 2021-11-19 시작 1배·2배·3배 | 1.61·1.84·1.58 (S9 12/4까지 1.62·1.86·1.60) | 1.6배·1.8배·1.6배 | S3 calib_out 14~16행 · S9 https://fred.stlouisfed.org/series/NASDAQ100 |
| S4 해외 레버리지 사전교육 | 1시간('25.12 시행) | 1시간 | https://www.fsc.go.kr/no010101/86178 |
| S5 해외상장 레버리지 기본예탁금 | 1천만원(신규 투자자부터) | 1천만원, 처음 사는 사람 | https://www.fsc.go.kr/no010101/86178 |
| S1 2010-02-11~2026-11-27 나스닥100 지수 배수(배당 뺌) | 15.1 (S9 15.1) | 15배쯤 | S1 pre_calc_out_1208.txt 3행 · S9 https://fred.stlouisfed.org/series/NASDAQ100 fred_xcheck_out_1208.txt |
| S3(S1 2차로 셈) 맞춘 연 추가 비용 3배·2배 | 2.42%·1.22% | 2.4%쯤·1.2%쯤 | S3 calib_out_1208.txt 3·4행 · S2 · S9 https://fred.stlouisfed.org/series/NASDAQ100 fred_xcheck_out_1208.txt |
| S3(S1 2차로 셈) 2000-03-10 시작 1배 최저·본전·지금 | 17.5%·2015-07-16·5.83 (S9 17.5%·2015-07-16·5.86) | 18%쯤·15년 뒤·6배쯤 | S3 calib_out 8행 · S9 https://fred.stlouisfed.org/series/NASDAQ100 fred_xcheck_out_1208.txt |
| S3(S1 2차로 셈) 2000-03-10 시작 2배 본전·지금 | 2020-08-24·3.5 (S9 2020-08-26·3.36) | 20년 넘게·3.5배쯤 | S3 calib_out 9행 · S9 https://fred.stlouisfed.org/series/NASDAQ100 fred_xcheck_out_1208.txt |
| S3(S1 2차로 셈) 2000-03-10 시작 3배 최저 | 0.0%(2009-03-09) (S9 같음) | 거의 0 | S3 calib_out 10행 · S9 https://fred.stlouisfed.org/series/NASDAQ100 fred_xcheck_out_1208.txt |
| S3(S1 2차로 셈) 2021-11-19 시작 최저 1배·3배 | 64.4%·18.6% (S9 같음) | 64%쯤·19%쯤 | S3 calib_out 14·16행 · S9 https://fred.stlouisfed.org/series/NASDAQ100 fred_xcheck_out_1208.txt |
| S3(S1 2차로 셈) 2007-10-31 시작 지금 1배·3배 | 11.94·49.98 (S9 12.01·50.72) | 12배쯤·50배쯤 | S3 calib_out 11·13행 · S9 https://fred.stlouisfed.org/series/NASDAQ100 fred_xcheck_out_1208.txt |
| S3(S1 2차로 셈) 1985~ 1년·5년 3배<1배 | 30.2%·33.4% | 열에 셋쯤·셋에 하나쯤 | S3 hold_win_out 1·3행 · S9 https://fred.stlouisfed.org/series/NASDAQ100 fred_xcheck_out_1208.txt |
| S3(S1·S2 2차로 셈) 2010~ 1년·5년 3배<1배 | 23.0%·2.1% (S9 23.1%·2.1%) | 넷에 하나쯤·백에 둘쯤 | S3 hold_win_out · S9 https://fred.stlouisfed.org/series/NASDAQ100 fred_xcheck_out_1208.txt |
| S1 1985~ 최대 낙폭 1배·2배·3배 | -82.9%·-98.6%·-100.0% (S9 -82.9%·-98.7%·-100.0%) | 83%쯤·99%쯤·사실상 전부 | S1 pre_calc_out 7~9행 · S9 https://fred.stlouisfed.org/series/NASDAQ100 fred_xcheck_out_1208.txt |
| S3(S1 2차로 셈) 10년·20년 3배<2배 | 52.2%·78.9% (S9 52.6%·79.6%) | 절반쯤·다섯에 넷쯤 | S3 hold_win_out 10년·20년 줄 · S9 https://fred.stlouisfed.org/series/NASDAQ100 fred_xcheck_out_1208.txt |
| S3(S1 2차로 셈) 20년 1배 원금 밑 | 0.0% (S9 0.0%) | 한 번도 없음 | S3 hold_win_out 20년 줄 · S9 https://fred.stlouisfed.org/series/NASDAQ100 fred_xcheck_out_1208.txt |
| S3(S1 2차로 셈) 1999-03-10 시작 지금 1배·2배·3배, 3배 본전 | 13.11·15.39·2.21, 2021-07-02 (S9 13.19·14.81·1.94, 2021-08-30) | 13배쯤·15배쯤·2배쯤, 22년쯤 | S3 calib_out 5~7행 · S9 https://fred.stlouisfed.org/series/NASDAQ100 fred_xcheck_out_1208.txt |
| S3(S1 2차로 셈) 2021-11-19 시작 3배 본전 | 2024-06-17 (S9 같음) | 2024년 6월 | S3 calib_out 16행 · S9 https://fred.stlouisfed.org/series/NASDAQ100 fred_xcheck_out_1208.txt |
| S2 QLD 87.4배 → TQQQ 238.1배 사이 | 2.72배 | 2.7배쯤 | S2 S8 (238.1÷87.4) · https://www.nasdaq.com/market-activity/etf/tqqq/historical |
| S3(S1 2차로 셈) 1985~ 15년 3배<1배 | 58.5% | 절반을 넘음 | S3 hold_win_out 15년 줄 · S9 https://fred.stlouisfed.org/series/NASDAQ100 fred_xcheck_out_1208.txt |
| S3(S1·S2 2차로 셈) 2010~ 3년 3배<1배 | 11.8% (S9 11.8%) | 열에 하나쯤 | S3 hold_win_out · S9 https://fred.stlouisfed.org/series/NASDAQ100 fred_xcheck_out_1208.txt |
| S1 최대 낙폭 1배 −82.9%를 1억원에 대입 | 1억×0.171=1,710만원 | 1,700만원쯤 | S1 pre_calc_out 7행 · S9 https://fred.stlouisfed.org/series/NASDAQ100 fred_xcheck_out_1208.txt |
| S2 실제 TQQQ 최대 낙폭(2021-11-19 → 2022-12-28) | −81.7% | 82%쯤 | S2 loop/slot1216/tqqq_mdd_out_1208.txt · S8 https://www.nasdaq.com/market-activity/etf/tqqq/historical (2016-12 뒤 종가 차 최대 0.014%) |
| S7 단일종목 레버리지 신규 매수 기본예탁금(현금) | 3,000만원(2026-07-31 조기 시행) | 3천만원 | https://www.fsc.go.kr/no010101/87403 |

# 수요(③-1, kwvol 2026-12-08 06시) — 각도 낱말
- QLD 69,500 · TQQQ 55,700 · 레버리지ETF 4,250 · **TQQQ장기투자 890** · 나스닥레버리지 320 · 나스닥3배 200 · 레버리지장기투자 15 · TQQQ음의복리 10
- 판단: '장기투자' 각도 낱말(890)은 머리 낱말(TQQQ 55,700·QLD 69,500)의 1/10 아래 → 제목·썸네일 앞은 **TQQQ·QLD 이름**, '오래 들고 있으면'은 뒤로. 음의 복리(10)는 1장 설명으로만, 제목에 안 씀.

# 산수 예(대본 1장 — 식 그대로, 출처 필요 없음)
- 하루 +10%·−10%: 1배 1.1×0.9=0.99(−1%) · 3배 첫날 +30%·다음 날 −30% → 1.3×0.7=0.91(−9%)
- 사흘 내리 +10%: 1배 1.1³=1.331(+33.1%) · 3배 1.3³=2.197(+119.7%, 120%쯤) · 1배의 세 배 99% < 120%

# 같은 값 단위만 바꿈(12/18 대본 v2 — 말에서 '배'를 '원금의 %'로)
- S3 2000-03-10 시작 3배 지금 0.29배 = 원금의 29% (calib_out_1208.txt 10행)
- S1 2010-02-11~2026-11-27 지수 하루 등락 그대로 3배·2배(비용 빼기 전) 304.4배·91.5배 (pre_calc_out_1208.txt 4·5행) — 실제 TQQQ 238.1배·QLD 87.4배와의 차이가 맞춘 연 비용 2.42%·1.22%
- S1 1985-10~ 나스닥100 최대 낙폭 −82.9% → 1억 원이 1,710만 원(1억×(1−0.829), pre_calc_out_1208.txt)
