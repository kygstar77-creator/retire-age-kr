# SN-1 자료조사 — S&P500과 나스닥100, 아무 달에 사서 10년 묻었다면 (youtube-loop 2026-12-03 첫 판)
공개 칸 12/10 11:30 · 관문 12/9 11:30 · 축: 지수투자(사장님 11/19 범위 안) · 권유 없음(사라·팔라·비중 몇 대 몇 0)
근거 파일: calc.py → calc_out_1203.txt(모든 시작 달 5·10·15·20년, 원화, 분배 재투자, 시작 깊이별) · comments_q.py → raw/comments_q_1203.json · toc_compare.md(경쟁 17편+포화) · plan.md

**plan.md와 달라진 숫자**: 12/2 사전 계산(Yahoo, 1985-10부터)은 10년 374번 중 나스닥100 347번이었다. 1차인 FRED NASDAQ100은 1986-01부터라 본값은 **371번 중 344번(S&P500 27번)**. 제목 후보 '1985년부터 374번'은 '1986년부터 371번'으로 바꿔야 한다(copywriter 알림).

# 원문
확인일 2026-12-03(S1·S4 FRED 12/3 00:4x 내려받음 — NDX-1 올리기 전 확인 판 그대로 복사, S2·S5 Yahoo 12/2 16시, S3 Shiller 12/3 04:38)
- S1 FRED NASDAQ100 — 'NASDAQ 100 Index', 출처 NASDAQ OMX Group, 일별 종가, 가격지수(배당 빠짐) · 1986-01-02 ~ 2026-12-01 · 달마다 마지막 거래일 종가를 씀(491달, 1986-01~2026-11) · https://fred.stlouisfed.org/series/NASDAQ100 (raw/fred_NASDAQ100_1203.csv)
- S2 (2차) Yahoo Finance ^GSPC 월봉 종가(가격지수, 배당 빠짐) 1985-10~2026-11 · https://finance.yahoo.com/quote/%5EGSPC/history/ (내려받기 query1.finance.yahoo.com/v8/finance/chart/^GSPC?interval=1mo, loop/slot1210/yh_GSPC_1202.json) — S&P500 숫자의 본값. FRED SP500(https://fred.stlouisfed.org/series/SP500)은 12/3 04:4x 세 번 시간 초과로 못 받음(한계)
- S3 (2차 대조) Robert Shiller 'U.S. Stock Markets 1871-Present' ie_data.xls, S&P 종합지수 **월평균** 값 1871-01~2023-09 · http://www.econ.yale.edu/~shiller/data.htm (raw/shiller_ie_data.xls) — 월말이 아니라 월평균이라 값은 다르고, 승패가 같은지만 맞춰 봄
- S4 FRED DEXKOUS — 원/달러 현물(연준 H.10 뉴욕 정오 매입률) 일별 1981-04-13~2026-11-23 → 달마다 마지막 값 · https://fred.stlouisfed.org/series/DEXKOUS (raw/fred_DEXKOUS_1203.csv)
- S5 (2차) Yahoo Finance QQQ·SPY 월봉 '수정 종가'(분배금 재투자 반영) 1999-04~2026-11 · https://finance.yahoo.com/quote/QQQ/history/ · https://finance.yahoo.com/quote/SPY/history/ (loop/slot1210/yh_QQQ_1202.json·yh_SPY_1202.json) — 대조로 S1과 같은 기간 가격지수 승패가 갈리는지 셈
- S6 (우리 셈, S1·S2·S4 위) 규칙: 어느 달 말 종가에 1억을 넣고, 꼭 H년 뒤 같은 달 말 종가에 뺀다. 시작 달은 두 지수 다 값이 있는 1986-01부터, 10년이면 2016-11 시작까지(371번). 원화 = 달러 배수 × (끝 달 환율 ÷ 시작 달 환율). calc.py
- S7 Nasdaq 지수 공식 페이지 'NDX' 개요 — 'non-financial companies'(나스닥 상장 비금융 대형 100곳) · https://indexes.nasdaqomx.com/Index/Overview/NDX · 확인 2026-12-04(youtube-loop, 대본 1장 '은행 같은 금융 회사는 뺍니다' 근거)
- 대조: S1 월말과 Yahoo ^NDX 월봉 491달 — 차이 가운데 0.000%, 0.5% 넘는 달 12, 가장 큰 차이 1.68%(calc_out_1203 2행) · S2 대신 S3로 S&P500을 세면 10년 승패 333번 중 328번 같음

# 경쟁
같은 주제 상위 17편(toc_compare.md '# 경쟁 목차', 2026-12-02 조회·자막)
- 말한 것: 두 지수 정의·구성(7편)·과거 평균 수익률이나 한 구간 그래프(5편: 광화문금융러 '1985년 뒤 성과 그래프', 김짠부 2006~2026 적립 백테스트)·닷컴 −78~83%(5편)·비중 70/30·반반(6편)·패스트 엔트리 규칙 변경(3편)
- 빠뜨린 것: ① 모든 시작 달을 다 센 편 0 — 다 평균 하나나 한 시작점 ② S&P500이 이긴 시작 달이 언제 몰렸나 0 ③ 원화로 바꾸면 승패가 바뀌나 0 ④ 5·10·15·20년 들고 있는 길이별 승패 0
- 대표 1등: 경제학 노크 _SKxfsgob6U(조회÷구독 13.52) https://www.youtube.com/watch?v=_SKxfsgob6U · 조회 1등 멘토리 N981XRWp7vo(194만) https://www.youtube.com/watch?v=N981XRWp7vo

# 질문
실제 질문(유튜브 댓글 2026-12-03 받음 raw/comments_q_1203.json, 경쟁 8편 관련순 125줄) → 우리 답
| # | 질문(원문 요지) | 출처 | 우리 답 | 장 |
|---|---|---|---|---|
| Q1 | "둘 다 하기엔 자금이 모자라 하나만 가려는데 나스닥100만 가는 거 괜찮을까요?" | https://www.youtube.com/watch?v=s4ItDVofTLk&lc=UgzfchdOCl58e_hJlct4AaABAg | 권유는 안 함. 지난 숫자만: 1986~2016년 아무 달에 넣고 10년 둔 371번 중 나스닥100이 더 남긴 게 344번, S&P500이 27번. 10년 뒤 원금보다 줄어든 건 둘 다 28번(달러) — 나스닥100만 들고 가면 '덜 남는' 위험은 27번에 몰려 있었다 | 2장·3장 |
| Q2 | "미국 주식이 떨어진 상태에선 나스닥, 과열일 땐 S&P 사도 괜찮을까요?" | https://www.youtube.com/watch?v=3KvCF9px5-k&lc=UgzqCH7s1tI94foLKlZ4AaABAg | 시작 달에 나스닥100이 고점이었던 78번 중 S&P500이 이긴 건 12번 · 고점에서 30% 넘게 빠진 뒤 시작한 154번 중에도 3번은 S&P500이 이겼다(2001-01 시작: 이미 −41%였는데 10년 뒤 나스닥100 0.88배 vs S&P500 0.94배). '떨어졌으니 나스닥'이 늘 맞진 않았다 | 3장 |
| Q3 | "S&P보다 3.3% 높다는 계산은 시작 시점을 언제로 하느냐에 따라 크게 달라진다는 함정이 있다" | https://www.youtube.com/watch?v=3KvCF9px5-k&lc=Ugz5kYMFnkkKHXgLTOB4AaABAg | 맞는 지적 — 그래서 시작 달을 하나 고르지 않고 371개 다 셈. 10년 배수 가운데 나스닥100 3.78배·S&P500 2.40배, 가장 나쁜 시작(2000-02)은 0.43배 vs 0.81배 | 2장 |
| Q4 | "그냥 반반하는 건 어때요?" | https://www.youtube.com/watch?v=s4ItDVofTLk&lc=UgwTNWx6iURH5SWHv4R4AaABAg | 비중 권유는 안 함. 처음에 반씩 넣고 그대로 둔 10년 배수는 둘의 한가운데(산수) — 371번 가운데 3.07배, 원금보다 줄어든 건 28번(둘 각각과 같은 수) | 6장 |
| Q5 | "2015년에 둘 다 500씩 넣었더니 나스닥 510%, S&P 257%" | https://www.youtube.com/watch?v=_SKxfsgob6U&lc=UgzCpXWMhyIgwH7sulJ4AaABAg | 비슷한 때 우리 셈: 2015-10 말 → 2025-10 말 가격지수 1억이 5.56억 vs 3.29억, 원화로 6.97억 vs 4.12억(환율 1,140.5→1,428.4원). 2015년 시작은 12달 모두 나스닥100이 더 남김 — 이 10년은 371번 중 나스닥100 쪽으로 기운 해 | 2장·5장 |
| Q6 | "여러 개 분산보다 하나에 몰빵을 해야 복리 혜택을 더 보는 것 아닌가요?" | https://www.youtube.com/watch?v=_SKxfsgob6U&lc=Ugx0uiL9XYk3ZmRbSSl4AaABAg | 복리는 담는 개수와 상관없이 배수가 곱해지는 것 — 하나만 들어도 그 하나가 덜 오르면 덜 남는다. 지난 371번 중 '하나만'이 덜 남은 쪽이 된 횟수: 나스닥100만 27번, S&P500만 344번 | 6장 |
얼마나 자주: 125줄 중 '하나만·몰빵·반반·둘 다' 묻는 줄 6개, 시작 시점·과열 2개, 배당 ETF·SCHD 4개(이 편 밖 — CC-1·SQ-1 축), 계좌·ISA 5개(범위 밖).

# 우리만
원자료(S1·S2·S4)로 직접 센 새 숫자(경쟁 17편 0편)
- 10년 묻기 371번(1986-01~2016-11 시작): 나스닥100 더 남음 344번 · S&P500 27번(7.3%) · 배수 가운데 3.78배 vs 2.40배
- S&P500이 이긴 27번은 **한 덩어리** — 1998-11~2001-01 시작, 그 앞뒤로는 0번 · 2001-02 뒤 시작 190번은 전부 나스닥100
- 들고 있는 길이별 S&P500 이긴 몫: 5년 431번 중 44번(10.2%) → 10년 27번(7.3%) → 15년 311번 중 12번(3.9%, 1999-11~2000-10) → 20년 251번 중 1번(2000-02)
- 10년 뒤 원금보다 줄어든 시작: 달러로 나스닥100 28번·S&P500 28번(같음) · 원화로 29번·48번
- 원화로 바꿔도 승패가 뒤집힌 시작 달 0번 — 두 지수에 같은 환율을 곱하니까(5·10·15·20년 모두 0)
- 분배 재투자(QQQ·SPY 수정 종가) 10년 212번 중 QQQ 189번·SPY 23번 — 같은 시작 달 가격지수 승패와 다른 건 1번

# 왜
- S&P500이 이긴 27번이 1998-11~2001-01에 몰린 이유(원문 S1·S2에 있는 것만): 그 10년 안에 나스닥100이 월말 기준 고점(2000-03 4,397.84)에서 2002-09 832.52까지 −81.1% 빠졌고, 같은 때 S&P500은 월말 기준 가장 깊은 하락이 −46.3%(2000-08 1,517.68 → 2002-09 815.28)였다. 덜 빠진 쪽이 10년 끝에 더 남았다. **거품이 왜 생겼나·어떤 회사가 망했나는 S1·S2에 없다 → 말하지 않는다**(한계)
- 원화로 승패가 안 뒤집히는 이유(산수): 원화 배수 = 달러 배수 × 환율 배수. 같은 달에 사고 같은 달에 팔면 환율 배수가 둘에 똑같이 곱해져 크기 순서는 그대로다. 바뀌는 건 '원금보다 줄었나' — 환율이 내린 10년(예: 환율이 높던 1997-12~1998-09 시작 — calc_out 달러 이익·원화 손해 목록)엔 둘 다 덜 남는다
- 오래 둘수록 S&P500 이긴 몫이 줄어든 이유: 1986~2026년 이 자료에선 나스닥100 배수가 더 컸고(10년 가운데 3.78 vs 2.40), 닷컴 하락처럼 나스닥100이 크게 진 구간도 15·20년 창에선 뒤의 상승에 덮였다. 앞으로도 그런지는 자료에 없다
- 들고 있는 길이별 손해 횟수가 달러로 같은(28·28) 것은 우연에 가깝다 — 손해 본 시작 달이 서로 다르다(나스닥100 최악 2000-02, S&P500 최악 1999-02 0.59배)

# 그래서
- 할 일(확인·셈, 권유 없음): ① 내가 처음 산 달을 371개 표에 놓아 본다 — 그 달 시작이 S&P500 이긴 27번(1998-11~2001-01) 안인가 ② 원화 ETF로 산 사람은 지수 배수에 '산 달 환율 → 판 달 환율'을 곱해 본다 — 승패는 그대로지만 원금 회복은 달라진다 ③ 국내 상장 ETF라면 운용사 화면의 기준가로 내 배수를 센다(지수와 다름: 보수·환전·분배)
- '나스닥100만·반반·7대3'은 말하지 않는다 — 371번의 승패와 손해 횟수만 보여 주고 고르는 건 시청자

# 누구라면
- 10년 안에 쓸 돈(5년쯤 뒤 필요): 5년 묻기에선 S&P500 이긴 몫 10.2%(431번 중 44번), 원금보다 줄어든 건 나스닥100 53번·S&P500 83번(달러) — 짧을수록 '어느 쪽이 덜 남나'보다 '원금 아래로 끝나나'가 더 자주 나왔다
- 15년 넘게 둘 돈: 15년 311번 중 S&P500 이긴 건 12번, 원금보다 줄어든 건 나스닥100 1번(2000-03 시작 0.99배)·S&P500 0번
- 원화로 사는 사람: 승패는 같고 원금 회복만 환율 따라 — 10년 원화 손해 나스닥100 29번·S&P500 48번
- 이미 고점 근처에서 산 사람: 고점 시작 78번 중 S&P500 이긴 건 12번

# 함정
- 가격지수 vs 내 계좌: S1·S2는 배당 빠진 가격지수 — S&P500이 배당을 더 주니 배당 넣으면 차이가 줄 수 있다. 분배 재투자(S5)로 세도 10년 212번 중 승패가 바뀐 건 1번이었다(1999-04 뒤만 셀 수 있음)
- '평균 수익률' 함정: 평균이나 한 시작점으로 보면 27번 같은 덩어리가 안 보인다. 같은 '10년'도 시작 달 하나 차이로 결과가 갈린다(2001-01 시작 S&P500 이김 · 2001-02 시작부터 190번 연속 나스닥100)
- 나스닥100 편입 규칙이 2026년에 바뀌었다(경쟁 5·8·11편 — 원문 대조 전, 확인 필요) — 지난 40년 지수와 앞으로의 지수가 같은 규칙이 아니다
- 2001-02 뒤 190번 연속은 '앞으로도'가 아니다 — 1998-11~2001-01 같은 덩어리가 언제 올지는 이 자료가 말해 주지 않는다

# 한계
- S&P500 1차(S&P 다우존스 지수 원문·FRED SP500): 12/3 04:4x FRED SP500 세 번 시간 초과 → Yahoo(2차) 본값 + Shiller 월평균(2차) 대조. 올리기 전 확인 때 FRED SP500(최근 10년치)을 다시 받아 2016~2026 겹치는 달을 대조한다
- 두 지수 상위 10종목 겹침(6장): 운용사 보유 종목 원문(인베스코 QQQ·SSGA SPY) 아직 안 받음 — 확인 안 함, 받기 전엔 대본에 숫자 안 넣음
- 패스트 엔트리 등 2026년 편입 규칙 변경: 나스닥 공식 발표 원문 대조 전 — 확인 안 함
- 원화 셈은 H.10(뉴욕 정오) 월말 값 — 서울 매매기준율(ECOS)과 몇 시간 차, NDX-1에서 같은 날 차이 가운데 0.36%
- 닷컴 하락의 이유·회사 이름: 원문에 없음 → 말하지 않음
- 기준일: 지수 2026-11 말 종가(S1 11/28, S2 11월 월봉) · 환율 2026-11-23(H.10 주간 공표) — 10년 창의 마지막 시작 달은 2016-11, 끝 달 2026-11

# 대조
대본 v1 전(2026-12-03) — 대본 값 칸은 대본 쓴 뒤 채움. 지금은 원값 ↔ 쓸 말 초안
| 원문 | 원값 | 대본 값 | 출처 |
|---|---|---|---|
| 10년 묻기 승패 | 371번(1986-01~2016-11 시작) 중 나스닥100 344 · S&P500 27(7.3%) | 말 '371번 중 27번' | S6 · S1 https://fred.stlouisfed.org/series/NASDAQ100 · S2 2차 https://finance.yahoo.com/quote/%5EGSPC/history/ · S3 http://www.econ.yale.edu/~shiller/data.htm |
| 10년 배수 가운데 | 나스닥100 3.78배 · S&P500 2.40배 | 말 '네 배 가까이'·'두 배 반쯤' | S6 · S1 https://fred.stlouisfed.org/series/NASDAQ100 · S2 2차 https://finance.yahoo.com/quote/%5EGSPC/history/ · S3 http://www.econ.yale.edu/~shiller/data.htm |
| S&P500 이긴 덩어리 | 1998-11~2001-01 시작(27달 연속) · 2001-02 뒤 190번 0 | 말 '1998년 말부터 2001년 1월까지' | S6 · S1 https://fred.stlouisfed.org/series/NASDAQ100 · S2 2차 https://finance.yahoo.com/quote/%5EGSPC/history/ · S3 http://www.econ.yale.edu/~shiller/data.htm |
| 길이별 S&P500 이긴 몫 | 5년 44/431(10.2%) · 15년 12/311(3.9%) · 20년 1/251(2000-02) | 말 '열 번에 한 번 → 스무 번에 한 번 아래 → 한 번' | S6 · S1 https://fred.stlouisfed.org/series/NASDAQ100 · S2 2차 https://finance.yahoo.com/quote/%5EGSPC/history/ · S3 http://www.econ.yale.edu/~shiller/data.htm |
| 가장 나쁜 10년 시작 | 나스닥100 2000-02 0.43배(그때 S&P500 0.81배) · S&P500 1999-02 0.59배 | 말 '1억이 4천만원대' · 자막 원값 | S6 · S1 https://fred.stlouisfed.org/series/NASDAQ100 · S2 2차 https://finance.yahoo.com/quote/%5EGSPC/history/ · S3 http://www.econ.yale.edu/~shiller/data.htm |
| 10년 손해 횟수 | 달러 28·28 · 원화 29·48 | 말 '둘 다 스물여덟 번' · 자막 원값 | S6 · S1 https://fred.stlouisfed.org/series/NASDAQ100 · S2 2차 https://finance.yahoo.com/quote/%5EGSPC/history/ · S4 https://fred.stlouisfed.org/series/DEXKOUS |
| 원화 승패 뒤집힘 | 5·10·15·20년 모두 0 | 말 '한 번도 안 뒤집혔다' | S6 · S4 https://fred.stlouisfed.org/series/DEXKOUS · S2 2차 https://finance.yahoo.com/quote/%5EGSPC/history/ · S1 https://fred.stlouisfed.org/series/NASDAQ100 |
| 닷컴 하락 깊이(월말) | 나스닥100 2000-03 4,397.84 → 2002-09 832.52(−81.1%) · S&P500 2000-08 1,517.68 → 2002-09 815.28(−46.3%) | 말 '80% 넘게'·'절반 가까이' · 자막 원값 | S1 https://fred.stlouisfed.org/series/NASDAQ100 · S2 2차 https://finance.yahoo.com/quote/%5EGSPC/history/ · S3 http://www.econ.yale.edu/~shiller/data.htm |
| 시작 깊이별 | 고점 시작 78번 중 S&P500 12 · −30% 넘게 빠진 뒤 154번 중 3 · 2001-01(−41.0%) 시작 0.88 vs 0.94 | 말 '78번 중 12번' · 자막 원값 | S6 · S1 https://fred.stlouisfed.org/series/NASDAQ100 · S2 2차 https://finance.yahoo.com/quote/%5EGSPC/history/ · S3 http://www.econ.yale.edu/~shiller/data.htm |
| 최근 10년 예 | 2016-11 → 2026-11 1억 → 5.63억 vs 3.34억 · 원화 6.43 vs 3.82(1,175.9 → 1,343.1원) | 말 '5억 6천만원쯤' · 자막 원값 | S6 · S1 https://fred.stlouisfed.org/series/NASDAQ100 · S2 2차 https://finance.yahoo.com/quote/%5EGSPC/history/ · S4 https://fred.stlouisfed.org/series/DEXKOUS |
| 분배 재투자 대조 | QQQ vs SPY 10년 212번 중 QQQ 189 · SPY 23 · 가격지수와 다른 것 1 | 말 '배당을 넣어도 거의 같다' | S5 2차 https://finance.yahoo.com/quote/QQQ/history/ · https://finance.yahoo.com/quote/SPY/history/ |
| 반반 그대로 10년 | 가운데 3.07배 · 손해 28번 | 말 '둘 사이' · 자막 원값 | S6 · S1 https://fred.stlouisfed.org/series/NASDAQ100 · S2 2차 https://finance.yahoo.com/quote/%5EGSPC/history/ · S3 http://www.econ.yale.edu/~shiller/data.htm |

# 올리기 전 확인
- 2026-12-09 00:49 firemap-youtube-loop · 공개 2026-12-10 11:30(관문 기한 12/9 11:30) · raw/pre1209/fetch.py로 원문 다시 받음 → calc.py 같은 식(raw/pre1209/calc_pre.py)으로 다시 셈 → raw/pre1209/calc_out_1209.txt, calc_out_1203.txt와 diff
- 다시 연 원문(대조 칸 출처):
  - S1 https://fred.stlouisfed.org/series/NASDAQ100 — FRED API(realtime 2026-12-08)로 다시 받음 · 1986-01~2026-11 월말 491달 그대로 · 2026-11-30 27,065.43 그대로 · Yahoo ^NDX 대조(차이 가운데 0.000%·최대 1.68%·0.5% 넘는 달 12) 그대로
  - S2 https://finance.yahoo.com/quote/%5EGSPC/history/ — 월봉 1985-10~2026-12 다시 받음 · 5·10·15·20년 승패·배수·손해 횟수·덩어리·시작 깊이별·반반·2016-11→2026-11 예시 줄이 1203 판과 한 글자도 안 다름
  - https://fred.stlouisfed.org/series/SP500 — 12/3엔 시간 초과(한계 칸)였는데 이번엔 API로 받음 · 2016-01~2026-11 월말 120달 Yahoo ^GSPC와 최대 차 0.000% · 2026-11-30 7,344.73 = Yahoo 11월 월봉 7,344.73 → S2 본값이 1차와 같다는 대조가 생김
  - S3 http://www.econ.yale.edu/~shiller/data.htm — 열림(200) · 대조 일치 10년 328/333 그대로
  - S4 https://fred.stlouisfed.org/series/DEXKOUS — 다시 받음 · 마지막 값 여전히 2026-11-23 1,343.12(12/8 기준 새 값 안 올라옴) · 원화 손해 29·48·승패 뒤집힘 0 그대로
  - S5 https://finance.yahoo.com/quote/QQQ/history/ · https://finance.yahoo.com/quote/SPY/history/ — 새로 받은 월봉이 1999-03(QQQ 상장 3/10, 한 달 다 안 찬 달)부터 와서 10년 213번·SPY 24로 셈이 하나 늘었음 → 대본 자막 창 '1999-04 ~ 2016-11'로 잘라 다시 셈: 212번·QQQ 189·SPY 23·가운데 3.76·2.37·가격지수와 다른 것 1 — 그대로
- 기준일: 지수 2026-11 월말 종가(NASDAQ100·S&P500 2026-11-30 미국 장 마감) · 원/달러 2026-11-23(연준 H.10 정오 매입률, FRED 12/8 기준 마지막 값) · QQQ·SPY 수정 종가 2026-11 월봉(12/9 00:4x 받음)
- 바뀐 것: 없음 — 대본 말·자막 숫자 0곳 바뀜, 다시 녹음·렌더 없음 · 12/3 조사 뒤 끼인 공표(release_calendar) 없음 · 덧붙은 것은 FRED SP500 1차 대조 하나(한계 칸 'FRED SP500 못 받음'이 풀림)
- 새로 찾은 것: 12월 들어 나스닥100 12/3 27,610.99 → 12/7 26,454.18(−4.2%), S&P500 7,405.98 → 7,222.54 — 대본은 11월 말에서 끊어 세고 '지금 사라' 말이 없어 고칠 곳 없음 · 나스닥100 연말 종목 교체(해마다 12월) 발표는 아직 확인 안 함 — 대본에 교체 규칙·종목 말 없음(한계 칸 그대로)
