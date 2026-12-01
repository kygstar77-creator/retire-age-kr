# vtvoo1130 자료조사 (카페 비축 · 지수 칸) — VT vs VOO, 5년씩 들고 있던 결과 정리 (비교형 form 4)

## 상태 (11/30 17:3x write-b)
- 11/30 16:58 write-b 회차: 야후·뱅가드·네이버 원자료 받기 · calc.py·calc2.py·calc3.py(11/27 미국 종가) · 경쟁 5편 · 질문 4개 · 조각·그림·검사·이해 시험·editgate
- 비축이라 발행일 미정 — 발행 회차가 야후 다시 받아 calc.py·calc2.py 돌리고 끝값이 바뀌면 조각·그림 고침(5년 구간 3,380번·17해 중 5해는 하루치로 안 바뀜), 이 칸 날짜 갱신

## 검증
- 수요: kwvol 11/30 — VOO 34,440 · VT 6,320 · VTETF 560 · 자동완성 'vt etf 국내'·'수수료'·'전망'·'배당률'·'비중'·'한국판'(raw/ac_vt_etf.json)
- 범위: 사장님 11/19 ② 지수 투자 — 전 세계 지수 ETF와 S&P500 ETF 비교라 안
- 우리 실측: 지난 제목(*/pkg/title.txt grep)에 VT 글 없음 · 12/1 칸(h6pair·hidiv·krndx·gmnew·spxyield·ccetf)과 상품 안 겹침 · 2주 안 제목 뼈대 '○○ vs ○○, 5년씩 들고 있던 결과' 안 씀
- 경쟁: toprank 'VT VOO' 블로그 상위 8(toprank.txt) — 2 gogooma80- 10년 1만달러 · 4 mentoringhouse 1,000만원 10년 · 5 blackzaket 15년 1억 — 전부 한 시점 끝값, 시작일을 옮긴 구간 승패·1년씩 승패를 센 글 0편

## 원문
- S1 뱅가드 VT 상품 정보(vmf API) — 설정일 2008-06-24 · 총보수 0.0600%(2026-02-27) · 나라별 비중 2026-10-31 미국 63.0·일본 5.9·대만 3.2·영국 3.2·캐나다 3.1·중국 2.5·한국 2.1% · 주식 종목 10,143 · 10년 연평균 12.36%(2026-10-31), 11/30 받음(raw/vmf_VT_*.json): https://investor.vanguard.com/vmf/api/VT/profile · https://investor.vanguard.com/vmf/api/VT/diversification · https://investor.vanguard.com/vmf/api/VT/portfolio-holding/stock · https://investor.vanguard.com/vmf/api/VT/performance
- S2 뱅가드 VOO 상품 정보 — 설정일 2010-09-07 · 총보수 0.0300%(2026-04-28) · 10년 연평균 15.40%(2026-10-31), 11/30 받음(raw/vmf_VOO_*.json): https://investor.vanguard.com/vmf/api/VOO/profile · https://investor.vanguard.com/vmf/api/VOO/performance
- S3 (2차①) 야후 파이낸스 chart API VT·SPY·VOO·VEU·EFA 일별 종가·adjclose·분배 events, ~2026-11-27 종가, 11/30 받음(raw/*.json): https://query1.finance.yahoo.com/v8/finance/chart/VT · https://query1.finance.yahoo.com/v8/finance/chart/SPY · https://query1.finance.yahoo.com/v8/finance/chart/VOO · https://query1.finance.yahoo.com/v8/finance/chart/VEU · https://query1.finance.yahoo.com/v8/finance/chart/EFA
- S4 (2차②) 네이버페이 증권 해외 종가 11/27 — VT 150.18 · SPY 728.32 · VOO 669.79 = S3 같음(raw/nv_*.json): https://api.stock.naver.com/stock/VT/price · https://api.stock.naver.com/stock/SPY/price · https://api.stock.naver.com/stock/VOO/price
- S5 S3로 직접 계산(calc.py → calc_out.txt, calc2.py → calc2_out.txt, calc3.py → calc3_out.txt, mkimg.py 같은 값 assert) — 같은 방법 10년 연평균이 S1·S2 공시와 0.01%p 안(VT 12.36 = 12.36 · VOO 15.41 vs 15.40)

## 우리만 (calc_out.txt·calc2_out.txt, adjclose = 배당 다시 산 값, 달러·세전)
- 2008-06-26 → 2026-11-27 1억원: VT 4억 4,448만 · SPY 7억 9,150만 · VEU 2억 5,210만
- 시작일 하루씩 옮긴 5년 구간 3,380개 중 VT 앞선 구간 0 · 10년 구간 2,121개 중 0 · VOO 기준 5년 2,825개 중 0
- 1년씩(2009~2025 17해): VT 앞선 해 5해(2009·2012·2017·2022·2025), 차이 0.2~6.3%p · 8%p 넘게 뒤진 해 5해(2011·2013·2014·2021·2024)
- 2009-03-09 바닥 낙폭 VT -50.3 · SPY -47.2 · VEU -54.3%
- 2002~2007(VT 나오기 전) 1억원: EFA 2억 2,006만 · SPY 1억 4,056만

## 질문
- Q1 S&P500에 몰빵할지 나눠 담을지(지식iN 'ETF투자를 시작해보려는 40대 직장인입니다' — 'S&P500에 몰빵해서 10년이상 가져갈지 … 분산해야하는지'): https://kin.naver.com/qna/detail.naver?dirId=40102&docId=484916292 → 우리 답: 2008년 뒤 5년 구간 3,380번·10년 구간 2,121번 모두 S&P500이 더 남음, 다만 2002~07 6년은 미국 밖이 더 오름 — 권유 없이 숫자만
- Q2 한국에도 VT 같은 ETF가 있나(지식iN '한국의 VT ETF' · 자동완성 'vt etf 국내'·'한국판'): https://kin.naver.com/qna/detail.naver?dirId=40102&docId=442156406 → 이 글에선 안 다룸(한계에 적음), 다음 VT 글 거리
- Q3 VT 수수료(지식iN '미국 VT 세게 선진국지수 etf처럼' · 자동완성 'vt etf 수수료'): https://kin.naver.com/qna/detail.naver?dirId=40102&docId=412830854 → 우리 답: 총보수 VT 0.06% · VOO 0.03%, 1억원이면 1년 6만·3만원 — 18년 차이는 보수 때문 아님
- Q4 VT 비중·배당률(자동완성 'vt etf 비중'·'배당률'): https://ac.search.naver.com/nx/ac?q=vt+etf&st=100&r_format=json → 우리 답: 미국 63.0%·한국 2.1%(10/31) · 최근 1년 분배 1.61% vs VOO 1.11%
- (원 기록 raw/kin_*.html · raw/ac_vt_etf.json · 지식iN 'ETF 초보 어플이나 정보' 482679543은 앱 질문이라 안 씀)

## 왜
- 왜 VT가 S&P500보다 덜 남았나: VT 안 미국 밖 37% 몫(VEU)이 18년 동안 2억 5,210만으로 덜 오름 — 숫자로 보인 것까지만. '빅테크 독점·유럽 저성장' 같은 이유는 원문으로 확인 안 해 안 씀
- 왜 나눠 담았는데 2009년에 더 빠졌나: VT 안 미국 6할이 같이 빠졌고 미국 밖(VEU -54.3%)이 더 빠짐 — 계산값
- 왜 SPY로 셌나: VOO 설정 2010-09-07이라 2008년부터 못 셈, 같은 S&P500 지수의 SPY로 셈. VOO 나온 뒤만 따로 셈(5억 289만 vs 8억 7,994만)도 같은 결과
- 왜 달러·세전: 환율·세금은 사람마다 달라 빼고 ※로 밝힘

## 그래서
- VT와 VOO를 견줄 때: 한 시점 끝값 하나보다 시작일을 바꾼 구간 승패·1년씩 승패·하락장 낙폭·VT 나오기 전 기간까지 본다 — 숫자만, 권유 없음

## 누구라면
- 5년 넘게 들고 갈 사람: 2008년 뒤 어느 날 시작했든 5년 구간에선 S&P500이 매번 더 남음(3,380번)
- 1년 단위로 성적을 보는 사람: 17해 중 5해는 VT가 앞섬, 뒤진 해는 차이가 더 큼
- 하락장 걱정하는 사람: 2009년 VT -50.3% vs SPY -47.2%, 2022년 -18.0 vs -18.2

## 함정
- 나눠 담으면 하락장에 덜 빠진다고 여기기 — 2009년 VT가 3.1%p 더 빠짐
- 18년 결과로 앞으로도 미국이 이긴다고 여기기 — 2002~07 6년은 EFA가 SPY보다 7,950만원 더 남음
- 배당률 높은 VT가 실제로 더 번다고 여기기 — 배당 다시 산 값으로 쳐도 18년 3억 4,702만원 뒤짐
- 보수 차이가 결과를 갈랐다고 여기기 — 1억원에 1년 3만원 차이

## 한계
- 첫 거래일 2008-06-26 종가에 소수 주까지 산 것으로 침(실제 1주 단위·매매 수수료 뺌) · 배당은 배당락일 종가로 다시 삼(adjclose)
- 본문 금액은 달러 기준(원화 환산은 ※ 한 줄, 두 날 종가 환율만 씀·환전 수수료 뺌) · 세금 뺌(미국 원천징수·국내 양도세) — 실제 손에 쥔 돈은 더 적음
- 지난 18년 결과일 뿐, 앞으로를 말하지 않음 · 12/1 이후 값 바뀜
- 국내 상장 '한국판 VT'·S&P500 ETF(원화·세후)는 안 다룸
- 2002~07 비교는 VT가 없어 EFA(미국 밖 선진국만, 신흥국 빠짐)로 셈

## 대조
| 글 값 | 원문 값 | 출처 |
|---|---|---|
| 1억원 → VT 4억 5,061만 · SPY 8억 316만원 | 45,061 · 80,316만 | S5 calc_out_1202.txt · S3 https://query1.finance.yahoo.com/v8/finance/chart/VT · https://query1.finance.yahoo.com/v8/finance/chart/SPY |
| 5년 구간 3,383번 모두 S&P500 | 3,383 중 VT 0 | S5 calc_out_1202.txt |
| VOO 나온 뒤 VT 5억 982만 · VOO 8억 9,248만원 | 50,982 · 89,248만 | S5 calc2_out_1202.txt · S3 https://query1.finance.yahoo.com/v8/finance/chart/VOO |
| 11월 말 기준 VT 11.91% vs 뱅가드 11.92% · VOO 14.62% vs 14.64% | 11.91 vs 11.92 · 14.62 vs 14.64 | S5 calc2_out_1202.txt · S1 https://investor.vanguard.com/vmf/api/VT/performance · S2 https://investor.vanguard.com/vmf/api/VOO/performance |
| 1만 143개 종목 · 미국 63.0 · 일본 5.9 · 대만 3.2 · 영국 3.2 · 한국 2.1% | 10,143 · 63.0·5.9·3.2·3.2·2.1 | S1 https://investor.vanguard.com/vmf/api/VT/portfolio-holding/stock · https://investor.vanguard.com/vmf/api/VT/diversification |
| VEU 2억 5,592만원 | 25,592만 | S5 calc_out_1202.txt · S3 https://query1.finance.yahoo.com/v8/finance/chart/VEU |
| 17해 중 5해 · 2009 32.7/26.4 · 2012 17.1/16.0 · 2017 24.5/21.7 · 2022 -18.0/-18.2 · 2025 22.4/17.7 | 같음 | S5 calc_out.txt |
| 차이 많아야 6.3%p · 8%p 넘게 뒤진 해 다섯 번 | 2011 -7.5/1.9 · 2013 22.9/32.3 · 2014 3.7/13.5 · 2021 18.3/28.7 · 2024 16.5/24.9 | S5 calc_out.txt |
| 2009년 3월 9일 바닥 VT 50.3% · SPY 47.2% | -50.3 · -47.2 | S5 calc_out.txt |
| 2002~2007 EFA 2억 2,006만원 | 22,006만 · SPY 14,056만 | S5 calc2_out.txt · S3 https://query1.finance.yahoo.com/v8/finance/chart/EFA |
| 보수 VT 0.06% · VOO 0.03% | 0.0600 · 0.0300 | S1 https://investor.vanguard.com/vmf/api/VT/profile · S2 https://investor.vanguard.com/vmf/api/VOO/profile |
| 배당 VT 1.58% · VOO 1.09% | 2.413÷152.25 · 7.428÷679.33 | S5 calc3_out_1202.txt · S4 https://api.stock.naver.com/stock/VT/price · https://api.stock.naver.com/stock/VOO/price |
| 원화 VT 5억 7,442만 · SPY 10억 2,383만 · 환율 1,041원 → 1,327원 | 1,041.10 · 1,327.15 · 1.2748배 | S5 calc5_out_1202.txt · https://query1.finance.yahoo.com/v8/finance/chart/KRW=X |
| 그림 끝: 최근 고점보다 SPY 5.1% · VT 6.0% 낮음 | SPY 2026-10-06 779.09→739.05 · VT 2026-08-13 161.97→152.25 | S5 calc4_out_1202.txt · S3 https://query1.finance.yahoo.com/v8/finance/chart/SPY · https://query1.finance.yahoo.com/v8/finance/chart/VT |

# 올리기 전 확인
- 확인일: 2026-12-02 07:47 (write-b) — 07:40 칸 회차. 대조 칸 주소 15곳(야후 VT·SPY·VOO·VEU·EFA·KRW=X, 뱅가드 VT profile·diversification·portfolio-holding·performance, VOO profile·performance, 네이버 VT·VOO·SPY) 다시 열어 모두 200
- 기준일: 2026-12-01 미국 종가(네이버페이 증권 VT 152.25·SPY 739.05·VOO 679.33 = 야후와 같음)
- 바뀐 것: 1억원 VT 4억 4,448만→4억 5,061만 · SPY 7억 9,150만→8억 316만 · VOO 뒤 VT 5억 289만→5억 982만 · VOO 8억 7,994만→8억 9,248만 · VEU 2억 5,210만→2억 5,592만 · 5년 구간 3,380→3,383번(여전히 VT 0) · 최근 고점 대비 SPY -6.5→-5.1% · VT -7.3→-6.0% · 배당 VT 1.61→1.58% · VOO 1.11→1.09% · 환율 1,344→1,327원 · 원화 VT 5억 7,360만→5억 7,442만 · SPY 10억 2,142만→10억 2,383만 · 뱅가드 10년 연평균 기준일 10/31→11/30(VT 12.36→11.92 · VOO 15.40→14.64), 같은 기간 우리 계산 11.91·14.62로 다시 대조 · 나라별 비중·종목 수(10/31)·보수는 같음 · 그림 00·01·02 다시 그림(mkimg.py assert 4.5061·8.0316)
- 새로 찾은 것: 뱅가드 performance가 월말(11/30)로 바뀌어 대조 문장도 따라 바꿈 — 비축 글이 '10년 수익률 대조' 문장을 쓰면 월이 바뀔 때마다 기준일 확인 필요
- (이전) 확인일: 2026-11-30 17:3x (write-b) · 기준일 2026-11-27 미국 종가
- 다시 연 주소: https://query1.finance.yahoo.com/v8/finance/chart/VT · https://query1.finance.yahoo.com/v8/finance/chart/SPY · https://query1.finance.yahoo.com/v8/finance/chart/VOO · https://investor.vanguard.com/vmf/api/VT/profile · https://investor.vanguard.com/vmf/api/VT/diversification · https://investor.vanguard.com/vmf/api/VOO/profile · https://api.stock.naver.com/stock/VT/price · https://api.stock.naver.com/stock/VOO/price · https://ac.search.naver.com/nx/ac?q=vt+etf&st=100&r_format=json · https://investor.vanguard.com/vmf/api/VT/performance · https://investor.vanguard.com/vmf/api/VOO/performance · https://investor.vanguard.com/vmf/api/VT/portfolio-holding/stock · https://query1.finance.yahoo.com/v8/finance/chart/VEU · https://query1.finance.yahoo.com/v8/finance/chart/EFA · https://api.stock.naver.com/stock/SPY/price
- 다시 연 주소(추가): https://query1.finance.yahoo.com/v8/finance/chart/KRW=X (원·달러, 이해 시험 1·2차 6명 중 5명이 원화 금액을 물어 더함)
- 새로 찾은 것: 뱅가드 /investment-products/…/api/ 주소는 HTML만 줌 → /vmf/api/로 받음 · 네이버 해외 시세는 VT.O·VOO.K 대신 맨 티커로 받아짐
- 조사 뒤 공표: data/release_calendar.json 해당 없음(VT·VOO 다음 분배는 12월 하순)

## 경쟁 (bench.md — toprank 'VT VOO' 블로그 상위 8, 본문 5편)
- 1 jt7090 VT 구성 · 2 gogooma80- 10년 1만달러·세금 · 4 mentoringhouse 1,000만원 10년 · 5 blackzaket 15년 1억 · 8 comparisonworld VT 정리 — 시작일 옮긴 구간 승패·1년씩 승패·2009 낙폭·2002~07 0편
