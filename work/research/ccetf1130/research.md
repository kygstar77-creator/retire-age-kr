# ccetf1130 자료조사 (카페 12/1 22:40 배당 칸 TBD-배당) — 커버드콜 ETF 10년 성적표, QYLD와 QQQ (계산 사례형 form 2)

## 상태 (11/30 16:4x write-b)
- 11/30 16:4x write-b 회차: 야후·글로벌엑스·SSGA·네이버 원자료 받기 · calc.py(11/27 미국 종가) · 경쟁 5편 · 질문 4개 · 조각·그림·검사·이해 시험·editgate
- 발행 회차(12/1 22:1x): 12/1 22:40(한국)은 미국 12/1 장 열기 전이라 11/30(미국) 종가가 마지막 — 야후 다시 받아 calc.py 돌리고 숫자가 바뀌면 조각·그림 고침(10년 끝값은 하루치라 수백만원 안쪽 움직임), 이 칸 날짜 갱신

## 검증
- 수요: kwvol 11/30 — 커버드콜 9,910 · 커버드콜ETF 8,140 · QYLD 1,260 · 자동완성 'qyld 단점'·'qyld분배금'·'qyld jepq jepi 차이'(raw/ac_qyld.json) · '커버드콜 etf' 자동완성은 국내 상품뿐(raw/ac_커버드콜_etf.json)
- 범위: 사장님 11/19 ① 배당·배당ETF — 커버드콜 ETF는 분배(월배당) ETF라 안
- 우리 실측: JEPI·JEPQ·QQQI·DIVO 낱개 글은 있었고, 커버드콜 묶음 10년 실제 결과 글은 없음 · 12/1 10:10 hidiv(VYM·HDV·SPYD)와 상품 안 겹침 · 2주 안 제목 뼈대 '○○ 10년 성적표' 안 씀
- 경쟁: toprank '커버드콜 ETF' 블로그 상위 8(toprank.txt) — 4 yunnai04 '1억 넣으면 매달 190만 원? 1년 결과' · 8 invest_check '총수익으로 비교' · 2 hn0327 '분배율 함정 계산' — 전부 1년 또는 가정 계산, 실제 10년 1억원 꺼내 쓰기·다시 사기 끝값을 센 글 0편

## 원문
- S1 글로벌엑스 QYLD 상품 페이지 — 설정일 12/11/2013 · 총보수 0.60% · 11/27/2026 시장가 $16.51 · 분배 매월 · 'Covered call writing can limit the upside potential' · 'Distributions may contain return of capital' · 10/31/2026 연평균(시장가) 1년 15.70·3년 15.77·5년 7.78·10년 9.65%, 11/30 받음(raw/gx_qyld.txt): https://www.globalxetfs.com/funds/qyld/
- S2 글로벌엑스 XYLD 상품 페이지 — 설정일 06/21/2013 · 총보수 0.60% · 10/31/2026 연평균(시장가) 10년 8.59%, 11/30 받음(raw/gx_xyld.txt): https://www.globalxetfs.com/funds/xyld/
- S3 SSGA SPY 상품 페이지 — 10/31/2026 연평균(시장가) 10년 15.29% · 총보수 0.0945%, 11/30 받음(raw/ssga_spy.html): https://www.ssga.com/us/en/intermediary/etfs/spdr-sp-500-etf-trust-spy
- S4 (2차①) 야후 파이낸스 chart API QYLD·XYLD·QQQ·SPY·JEPI 일별 종가·분배 events(배당락일), ~2026-11-27 종가, 11/30 받음(raw/*.json): https://query1.finance.yahoo.com/v8/finance/chart/QYLD · https://query1.finance.yahoo.com/v8/finance/chart/QQQ · https://query1.finance.yahoo.com/v8/finance/chart/XYLD · https://query1.finance.yahoo.com/v8/finance/chart/SPY
- S5 (2차②) 네이버페이 증권 해외 종가 11/27 — QQQ 650.99 · SPY 728.32 · QYLD 16.51 · XYLD 38.83 = S4 같음(raw/nv_*.json): https://api.stock.naver.com/stock/QQQ.O/price · https://api.stock.naver.com/stock/QYLD.O/price
- S6 S4로 직접 계산(calc.py → calc_out.txt, mkimg.py 같은 규칙 assert) — 같은 방법 연평균이 S1·S2·S3 공시와 0.1%p 안(QYLD 10년 9.59 vs 9.65 · XYLD 8.59 vs 8.59 · SPY 15.34 vs 15.29)

## 우리만 (calc_out.txt, 2016-12-01 종가에 1억원 → 2026-12-01 종가 — 12/2 다시 계산, 달러·세전)
- 꺼내 쓰기: QYLD 분배 1억 286만 + 주식 7,554만 = 1억 7,840만 · QQQ 5억 9,782만 · XYLD 1억 7,595만 · SPY 3억 6,444만
- 다시 사기: QYLD 2억 3,429만 · XYLD 2억 1,545만 · QQQ 6억 2,088만 · SPY 3억 9,440만
- QYLD 1주 연간 분배 2018 2.65 → 2021 2.85(최대) → 2025 2.04달러(-23%) · 주가 22.12 → 16.71(-24.5%)
- 2022 가격: QYLD -28.6 · QQQ -33.7 · XYLD -22.4 · SPY -19.9 → 커버드콜이 늘 덜 빠진 건 아님
- 최근 3년 다시 사기: QYLD 1억 4,109만 · QQQ 1억 7,473만

## 질문
- Q1 QYLD로 월 100만원 받을 수 있나(지식iN 'JEPI와 QYLD, 100만 원 월배당 가능?'): https://kin.naver.com/qna/detail.naver?dirId=40102&docId=485565634 → 우리 답: 최근 1년 분배율 12.90%면 1억원어치에 한 달 107만원쯤(세전), 다만 10년 동안 1주 분배는 2018년보다 23% 줄었음
- Q2 QYLD 장기로 보면 어떤가(지식iN 'QYLD Q주식 관하여 궁금합니다' — '장기적으로보았을때'): https://kin.naver.com/qna/detail.naver?dirId=40102&docId=482293404 → 우리 답: 10년 꺼내 쓰기 1억 7,840만 vs QQQ 5억 9,782만, 남은 주식 7,554만원어치
- Q3 하락장(닷컴버블) 오면 커버드콜은 어떻게 되나(지식iN 'qqqi나 jepq같은 월배당 커버드콜'): https://kin.naver.com/qna/detail.naver?dirId=40102&docId=495523536 → 우리 답: 2022년 가격 QYLD -28.6% vs QQQ -33.7%, XYLD -22.4% vs SPY -19.9% — 덜 빠진 해도 더 빠진 해도 있음(닷컴버블 때는 상품이 없어 못 셈)
- Q4 QYLD 단점·분배금(네이버 자동완성 'qyld 단점'·'qyld분배금'): https://ac.search.naver.com/nx/ac?q=qyld&st=100&r_format=json → 우리 답: 오르는 폭이 막힐 수 있음(S1 문구) · 분배에 원금 반환이 섞일 수 있음(S1) · 1주 분배 2.85 → 2.04달러
- (원 기록 raw/kin_QYLD.html · raw/kin_커버드콜_ETF_원금.html)

## 왜
- 왜 QYLD 끝값이 QQQ보다 훨씬 적나: S1이 '콜옵션 매도는 오르는 폭을 막을 수 있다'고 적음 — 나스닥100이 많이 오른 10년이라 그 차이가 큼. 이 문장 넘는 이유는 단정 안 함
- 왜 분배를 많이 받고도 주식이 줄었나: 주가 22.12 → 16.71(-24.5%) · S1 '분배에 원금 반환이 섞일 수 있다'
- 왜 1주 분배가 줄었나: 분배는 주가에 비례해 매기는 꼴이라 주가가 내리면 같이 줄어듦 — 2021 최대는 그해 변동성이 커 옵션값이 컸을 수 있으나 원문 확인 안 함 → 안 씀
- 왜 달러·세전: 환율·세금(미국 원천 15%·국내 과세)은 사람마다 달라 빼고 ※로 밝힘

## 그래서
- 커버드콜 ETF를 볼 때: 분배율만 말고 같은 기간 '받은 분배 + 남은 주식' 합 · 1주 분배가 늘었나 줄었나 · 하락장 해마다 결과 — 숫자만, 권유 없음

## 누구라면
- 분배금을 생활비로 쓰는 사람: 10년 받은 분배 1억 286만원, 남은 주식 7,554만원
- 분배금을 다시 사는 사람: QYLD 2억 3,429만 vs QQQ 6억 2,088만
- 최근 3년에 시작한 사람: 1억 4,109만 vs 1억 7,473만 — 차이가 줄어듦

## 함정
- 분배율 12.74% = 1년에 12.74% 번 것으로 여기기 — 주가가 24.5% 내렸음
- 커버드콜이면 하락장에 늘 덜 빠진다고 여기기 — 2022년 XYLD는 SPY보다 더 빠짐
- 한 달 106만원이 10년 내내 나온다고 여기기 — 1주 분배가 2018년보다 23% 줄었음

## 한계
- 2016-11-28 종가에 소수 주까지 산 것으로 침(실제는 1주 단위·매매 수수료 뺌) · 분배는 배당락일 종가로 다시 삼(실제 지급일은 며칠 뒤)
- 달러 기준이라 환율 변화 뺌 · 세금 뺌(미국 원천징수·국내 과세) — 실제 손에 쥔 돈은 더 적음
- 시작일을 바꾸면 금액 달라짐 · 11/27 이후 값 바뀜 · 2017년 QYLD 분배는 야후 기록 11번이라 연간 막대에서 뺌
- 닷컴버블(2000년) 때는 QYLD가 없어(설정 2013) 못 셈

## 대조
| 글 값 | 원문 값 | 출처 |
|---|---|---|
| QYLD 꺼내 쓰기 받은 분배 1억 286만 · 남은 주식 7,554만 · 합 1억 7,840만원 | 10,286 · 7,554 · 17,840만 | S6 calc_out.txt 'QYLD 현금' · 종가 S4 https://query1.finance.yahoo.com/v8/finance/chart/QYLD |
| QQQ 5억 9,782만원 = 분배 1,758만 + 주식 5억 8,025만 | 59,782 · 1,758 · 58,025만 | S6 calc_out.txt · S4 https://query1.finance.yahoo.com/v8/finance/chart/QQQ |
| 다시 사기 QYLD 2억 3,429만 · XYLD 2억 1,545만 · QQQ 6억 2,088만 · SPY 3억 9,440만 / 꺼내 쓰기 XYLD 1억 7,595만 · SPY 3억 6,444만 | 23,429·21,545·62,088·39,440 / 17,595·36,444 | S6 calc_out.txt |
| 연평균이 공시와 0.1%p 안 | QYLD 9.59 vs 9.65 · XYLD 8.59 vs 8.59 · SPY 15.34 vs 15.29 | S1 https://www.globalxetfs.com/funds/qyld/ · S2 https://www.globalxetfs.com/funds/xyld/ · S3 https://www.ssga.com/us/en/intermediary/etfs/spdr-sp-500-etf-trust-spy |
| 2016년 12월 1일 · 올해 12월 1일 종가 | 22.12 · 16.71 | S4 · S5 https://api.stock.naver.com/stock/QYLD.O/price |
| 22.12달러 → 16.71달러, 24.5% | -24.5% | S6 calc_out.txt · S5 네이버 12/1 종가 16.71 |
| 1주 분배 2018 2.65 · 2021 2.85 · 2025 2.04달러, 23% 적음 | 2.650 · 2.851 · 2.041 · -23.0% | S6 calc_out.txt · S4 dividends events |
| 2022년 QYLD -28.6 · QQQ -33.7 · XYLD -22.4 · SPY -19.9% | 같음 | S6 calc_out.txt |
| 최근 3년 QYLD 1억 4,109만 · QQQ 1억 7,473만 | 14,109 · 17,473 | S6 calc_out.txt |
| 최근 1년 2.13달러 ÷ 16.71 = 12.74%, 1억 1년 약 1,274만·한 달 106만쯤 | 2.129 · 12.74% | S6 calc_out.txt · S1 분배 기록 |
| 총보수 0.60% · 설정일 2013년 12월 11일 | 0.60% · 12/11/2013 | S1 https://www.globalxetfs.com/funds/qyld/ · S2 https://www.globalxetfs.com/funds/xyld/ |
| 오르는 폭이 막힐 수 있음 · 원금 일부 돌려주는 돈 섞일 수 있음 | 'limit the upside potential' · 'may contain return of capital' | S1 https://www.globalxetfs.com/funds/qyld/ |
| 콜옵션을 팔아 받은 돈으로 매달 분배 | buy-write · 분배 매월 | S1 https://www.globalxetfs.com/funds/qyld/ |

# 올리기 전 확인
- 확인일: 2026-12-02 15:3x (firemap-write) — 발행 12/2 18:40 칸, 같은 날
- 기준일: 2026-12-01 미국 종가(12/2 한국 오후 = 미국 12/2 장 전)
- 다시 연 주소: https://query1.finance.yahoo.com/v8/finance/chart/QYLD · https://query1.finance.yahoo.com/v8/finance/chart/QQQ · https://query1.finance.yahoo.com/v8/finance/chart/XYLD · https://query1.finance.yahoo.com/v8/finance/chart/SPY · https://query1.finance.yahoo.com/v8/finance/chart/JEPI · https://api.stock.naver.com/stock/QYLD.O/price · https://api.stock.naver.com/stock/QQQ.O/price · https://www.globalxetfs.com/funds/qyld/ · https://www.globalxetfs.com/funds/xyld/ · https://www.ssga.com/us/en/intermediary/etfs/spdr-sp-500-etf-trust-spy · https://ac.search.naver.com/nx/ac?q=qyld&st=100&r_format=json
- 바뀐 것: 기준일 11/27 → 12/1 종가(QYLD 16.51→16.71·QQQ 650.99→670.01). 10년 꺼내 쓰기 QYLD 1억 7,489만→1억 7,840만·QQQ 5억 6,634만→5억 9,782만, 분배율 12.90%→12.74%(한 달 107만→106만), 10년 시작일도 2016-12-01로 옮김. 앞 판은 pkg_1127/·calc_out_1127.txt
- 새로 찾은 것: fetch.py period2가 2026-11-29(1796000000)에 막혀 11/30 뒤 종가를 못 받고 있었음 → 고침 · 11/23 뒤 QYLD 새 분배 없음(12월 분배는 하순)
- 조사 뒤 공표: data/release_calendar.json 해당 없음
## 경쟁 (bench.md — toprank '커버드콜 ETF' 블로그 상위 8, 본문 5편)
- 4 yunnai04 '1억 넣으면 매달 190만 원? 1년 결과' · 2 hn0327 분배율 10·15·20% 함정 계산 · 8 invest_check 총수익 비교 · 1 wnshgks425 하락장 방어형 · 7 skyplus10 국내 커버드콜 총정리 — 10년 실제 1억원 꺼내 쓰기·다시 사기 끝값·1주 분배 줄어든 폭 0편
