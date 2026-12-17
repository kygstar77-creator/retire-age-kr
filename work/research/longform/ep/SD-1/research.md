# SD-1 자료조사 (youtube-loop 2026-12-08 16시 · 8칸 첫 판) — SCHD 주가, 달러로 본 결과와 원화 계좌 결과
각도·목차: ep/SD-1/toc_compare.md · 계산: loop/slot1218/ (pre_calc·krw_calc·schwab_xcheck) · 편 칸 12/18 11:30(관문 12/17 11:30)

# 원문
- S1 SCHD 운용사 원문 — Schwab Asset Management 상품 화면 https://www.schwabassetmanagement.com/products/schd (**1차**, 확인 2026-12-08): 설정일 2011-10-20 · 총보수 0.060% · 기초지수 Dow Jones U.S. Dividend 100 Index · 거래소 NYSE Arca · NAV 2026-12-07 35.46달러 · 프리미엄/할인 0.00%(12/07) · 분배수익률(TTM, 10/31 기준) 2.95% · SEC Yield(30일, 12/04) 3.10%
- S2 SCHD 분배 내역 — 같은 화면 'Distributions' Export Data CSV(**1차**, 2016-12~2026-09 40번, 확인 2026-12-08) · loop/slot1218/schwab_SCHD_dist_1208.csv · 해마다 3·6·9·12월 4번(월배당 아님) · 2026년 12월 분배는 12/8 현재 CSV에 없음
- S3 SCHD 일봉·배당(Yahoo https://finance.yahoo.com/quote/SCHD/history/ , **2차**, 분할 조정값) · loop/slot1218/yh_SCHD_1208.json(2011-10-20~2026-12-07 3,804일) — S2와 대조: 2016-12 뒤 40번 모두 1% 안(해마다 합 차 0.001달러 안, schwab_xcheck_out_1208.txt) · 12/07 종가 35.47 ↔ S1 NAV 35.46 · 2011~2016-11 배당 20번은 S3 하나뿐
- S4 원/달러 매매기준율 일별 — 한국은행 ECOS 통계 731Y001(주요국 통화의 대원화 환율) 원/미국달러(**1차**) https://ecos.bok.or.kr/ · loop/slot1218/ecos_usdkrw_1208.json(2011-01-03~2026-12-08 3,932일, API 받음 2026-12-08) · 최고 2026-07-02 1,554.4원 · 12/08 1,315.2원
- S5′ 12/17 다시 셈(12월 분배 12/9 배당락 0.28달러 뒤, 끝날 2026-12-16 고정): loop/slot1230/ — yh_SCHD_1217.json(2011-10-20~2026-12-16 3,811일, 배당 61번) · ecos_usdkrw_1217.json(~2026-12-17 3,939일, 12/16 1,335.7원) · *_out_1217.txt. 15년·10년·3년 통계는 거의 그대로, 2026 줄·7/2·2025 시작만 크게 바뀜. 2026 '두 번째로 많이 깎은 해'는 달러-원화 차 8.5%p vs 2012 8.1%p(아슬). Schwab 기준가 12/16 대조는 확인 안 함(curl 400).
- S5 시작일별 결과 계산 loop/slot1218/pre_calc.py → pre_calc_out_1208.txt(달러) · krw_calc.py → krw_calc_out_1208.txt(원화 = S3 종가·배당 × S4 그날 환율, 확인 2026-12-08)

# 질문
- 슈드는 애초에 시세차익용이 아니지 않나? 길게 보고 배당받는 목적 아닌가 (좋아요 23) https://www.youtube.com/watch?v=-HgmZvx5G40&lc=UgxsKlT2TfR9CtN8MGB4AaABAg → 우리 6장: 10년 들고 있던 시작일 중앙값 가격만 +124.6% vs 배당 다시 넣음 +207.2% — 배당 몫을 숫자로 가름(S5)
- 환율 800원 간다고 생각하면 지금 사면 안 되지? (좋아요 17) https://www.youtube.com/watch?v=AKV7ZfGORDg&lc=UgzJZofMYVDeCkwLoZh4AaABAg → 우리 4·5장: 환율 앞날은 말하지 않음. 지난 15년 해마다 환율이 결과를 얼마나 바꿨는지만(2024 +14.0% 덕, 2026 -8.2% 탓)
- 슈드는 월배당이 아닌데 그냥 12로 나눠서 말하는 건가요? (좋아요 13) https://www.youtube.com/watch?v=4kfsV5kHmkc&lc=UgyMjncaCd-SeiIMCzF4AaABAg → 우리 6장 한 줄: 분배는 해마다 3·6·9·12월 4번(S2 1차)
- 원화는 믿음이 안 가서 15.4% 세금 내도 달러로 모은다, 방향이 맞나요? (좋아요 6) https://www.youtube.com/watch?v=CXeFr-gSypY&lc=UgwSg-NW6fOlFgcV_NF4AaABAg → 우리 3장: 같은 시작일을 달러로 세면 1년 손해 12.7%, 원화로 세면 3.9% — 지난 15년은 원화가 약해진 몫이 손해를 줄임. 방향 판단(권유)은 안 함
- 환율도 떨어지고 슈드도 떨어진 지금 안 살 이유가 있나? (좋아요 3) https://www.youtube.com/watch?v=ZYatUkqCZ8M&lc=Ugy1Dlst1gtcbUZ1j_54AaABAg → 우리 5장 반대편: 환율 꼭대기(7/2)에 산 날은 달러 +4.0%인데 원화 -10.6%(12/16까지) — '환율이 내려간 뒤 산 날'의 앞날은 말하지 않음, 지난 셈만
- 목돈을 한 번에 넣는 건 불안한데 얼마 기간 나눠 사야 하나요? (좋아요 4) https://www.youtube.com/watch?v=AKV7ZfGORDg&lc=UgzvN_pQXN9Ew6sJDxl4AaABAg → 이번 편은 한 번에 넣은 경우만 셈(나눠 사기는 답하지 않는다고 말함 — 한계)

# 왜
- 같은 SCHD인데 원화 계좌 결과가 다른 이유: 원화 결과 = 달러 결과 × (판 날 환율 ÷ 산 날 환율). 상장일 2011-10-20 1,137.7원 → 2026-12-16 1,335.7원으로 올라(원화 약세) 오래 들수록 원화 쪽이 더 컸다(S4·S5).
- 2026년엔 반대인 이유: 2026-01-02 1,434.9원 → 12/16 1,335.7원(-6.9%) — 달러 +23.5%가 원화 +15.0%로 줄었다(S5 krw_calc_out_1217 2026 줄).
- 2023~2025 가격이 제자리였던 이유: 원문(운용사)에 이유 문장 없음 — 편입 기업·금리 해석은 말하지 않고 가격 숫자만(S3: 2023 +0.9%·2024 +6.9%·2025 +0.6%).
- 배당을 다시 넣으면 차이가 커지는 이유: 분배가 해마다 늘었다(분할 조정 합 2017 0.449 → 2025 1.048달러, S2 1차) — 늘어난 이유는 원문 없음, 말하지 않음.

# 그래서
- 내 계좌 결과를 볼 때: 증권사 화면의 '원화 수익률'과 '달러 수익률'을 둘 다 본다 — 산 날 환율이 기록돼 있으니(매수 내역) 두 값의 차가 곧 환율 몫(S4 셈 방식). 투자 권유 없이 '보는 순서'만.
- 분배 일정: 3·6·9·12월 — 배당을 다시 넣었는지 받아 썼는지가 결과를 가른다(S2·S5).
- 사라·팔라·환전하라 없음. 상품 이름은 SCHD 하나, 국내 상장판(TIGER 등)은 CC-1(12/12)로 넘김.

# 누구라면
- 달러로 사서 달러로 들고 있는 사람: 2장 숫자(달러) 그대로 — 1년 손해 12.7%·3년 0.1%(배당 다시 넣음)
- 원화를 바꿔 사서 언젠가 원화로 바꿀 사람: 3장 숫자(원화) — 1년 손해 3.9%·3년 0% · 단 2026년처럼 환율이 내려간 해엔 원화 쪽이 덜 오름
- 환율 높을 때(2024~2026) 산 사람: 5장 — 7/2 시작은 달러 +4.0% vs 원화 -10.6%(12/16까지)
- 배당을 받아 쓰는 사람: 가격만 줄(10년 중앙 +124.8%) 쪽에 가깝다 — 받은 배당은 따로 남음

# 함정
- '2026년 SCHD +23.5%'(12/16까지)는 달러·배당 다시 넣은 값 — 원화로 바꿔 산 쪽은 +15.0%(2026-01-02 시작, S5)
- '아무 때나 사도 1년이면 대부분 플러스'는 달러 얘기만이 아니라 원화로도 맞았지만, 그건 지난 15년 원화가 약해진 덕이 섞인 값 — 환율 꼭대기에 산 날(7/2)은 원화로 손해
- 10년 들고 손해 0%는 시작일이 2011-10~2016-12 사이뿐인 표본(1,299일) — 앞날 보장 아님
- 분배를 12로 나눠 '월 얼마'로 말하는 계산은 실제 지급(분기 4번)과 다름(S2)

# 한계
- 원화 결과는 그날 매매기준율로 바꾼 값 — 실제 환전 수수료·증권사 우대 환율은 빼지 않음(확인 안 함).
- 배당소득 원천징수 15% 뗀 값(krw_calc '세후' 4.5%·+269.0%)은 근사 — 세율 1차 원문(한미 조세조약 배당 조항) 대조 **확인 안 함** → 대본 전 원문 찾기 전까지 말에서 '세후' 숫자는 쓰지 않음. 세금 단독 장 없음(11/19 범위).
- 2011-10~2016-11 배당 20번은 Yahoo(S3) 하나뿐 — 운용사 CSV(S2)가 2016-12부터만 내줌.
- 2024-10 3대1 분할: S2 금액 단위가 그때부터 3분의 1(2024-09 0.7545 → 12월 0.2645)인 것과 S3 분할 조정이 맞음 — 분할 보도자료 원문은 확인 안 함.
- 시작일들은 서로 겹침 → '확률'이 아니라 '시작한 날 가운데 몇 %'.
- 한 번에 넣은 경우만 셈(나눠 사기·적립 결과는 이번 편 밖).
- 2026년 12월 분배(아마 12월 둘째 주 배당락)는 12/8 현재 없음 → 올리기 전 확인에서 넣고 2026 숫자 다시 셈.

# 대조
| 원문 | 원값 | 대본 값(예정) | 출처 |
|---|---|---|---|
| S1 설정일 | 2011-10-20 | 2011년 10월 | https://www.schwabassetmanagement.com/products/schd |
| S1 총보수 | 0.060% | 0.06% | https://www.schwabassetmanagement.com/products/schd |
| S2 분배 횟수 | 해마다 4번(3·6·9·12월) | 1년에 네 번 | S2 https://www.schwabassetmanagement.com/products/schd schwab_SCHD_dist_1208.csv |
| S2 분배 합(분할 조정) 2017 → 2025 | 0.449 → 1.048달러 | 2.3배쯤 | S2 schwab_xcheck_out_1208.txt · https://www.schwabassetmanagement.com/products/schd |
| S3(2차) 해마다 가격 2023·2024·2025 | +0.9%·+6.9%·+0.6% | 3년 합쳐 9%쯤 | S3 https://finance.yahoo.com/quote/SCHD/history/ pre_calc_out_1208.txt · S1 NAV 12/07 35.46 대조 |
| S3(2차) 2026 가격·배당 넣음(1/2~12/16, 12/9 배당락 반영) | +19.6%·+23.5% | 20% 정도·23% 넘게 | S3 slot1230/pre_calc_out_1217.txt · S1 https://www.schwabassetmanagement.com/products/schd |
| S3(2차) 종가 최고·끝날 | 2026-11-04 36.21 → 12/16 33.17(-8.4%) | 11월 초 최고, 한 달 반 만에 8% 넘게 아래 | S3 https://finance.yahoo.com/quote/SCHD/history/ · S1 NAV 35.46 |
| S5 달러 배당 넣음 1년 손해 | 12.7%(3,553일) | 여덟에 하나쯤 | S5 krw_calc_out_1208.txt · S3 · S2 |
| S5 달러 배당 넣음 3년 손해 | 0.1% | 거의 없음 | S5 krw_calc_out_1208.txt · S3 · S2 |
| S5 원화 배당 넣음 1년 손해 | 3.9% | 스물다섯에 하나쯤 | S5 krw_calc_out_1208.txt · S4 https://ecos.bok.or.kr/ |
| S5 원화 배당 넣음 3년 손해 | 0.0% | 한 번도 없음 | S5 krw_calc_out_1208.txt · S4 https://ecos.bok.or.kr/ |
| S5 10년 중앙 달러 가격만·배당 넣음 | +124.8%·+207.8% | 2.2배쯤·3배쯤 | S5 slot1230/pre_calc_out_1217.txt · S2 https://www.schwabassetmanagement.com/products/schd |
| S5 10년 중앙 원화 배당 넣음 | +286.9% | 3.9배쯤 | S5 slot1230/krw_calc_out_1217.txt · S4 https://ecos.bok.or.kr/ |
| S4 환율 최고 | 2026-07-02 1,554.4원 | 1,554원 | S4 https://ecos.bok.or.kr/ ecos_usdkrw_1208.json |
| S5 7/2 시작 달러·원화(배당 넣음, ~12/16) | +4.0%·-10.6% | 4%·10% 넘게 손해 | S5 slot1230/krw_calc_out_1217.txt · S4 https://ecos.bok.or.kr/ |
| S5 2026-01-02 시작 원화 배당 넣음(~12/16) | +15.0%(환율 1,434.9 → 1,335.7, -6.9%) | 15% 정도 | S5 slot1230/krw_calc_out_1217.txt · S4 https://ecos.bok.or.kr/ |
| S5 2024 해마다 달러·환율·원화 | +10.8%·+14.0%·+26.4% | 11%·14%·26% | S5 krw_calc_out_1208.txt · S4 https://ecos.bok.or.kr/ |
| S5 2025-01-02 시작 달러·원화(~12/16) | +30.6%·+18.7% | 31%·19% | S5 slot1230/krw_calc_out_1217.txt · S4 https://ecos.bok.or.kr/ |
| S4 상장일 2011-10-20 → 2026-12-16 환율(계산 끝날과 같게, 12/17 editor 반려 ①) | 1,137.7원 → 1,335.7원 | 1,140원쯤 → 1,336원 정도 | S4 https://ecos.bok.or.kr/ slot1230/ecos_usdkrw_1217.json |
| S5 2023-01-03→2025-12-31 달러 가격만·달러 배당 넣음·원화 배당 넣음 | +9.1%·+22.0%·+37.9% | 9%쯤·22%쯤·38% 가까이 | S5 slot1218/sd1_extra_out_1208.txt · S3 https://finance.yahoo.com/quote/SCHD/history/ · S4 https://ecos.bok.or.kr/ |
| S5 원화 가격만 1년 손해 | 10.1% | 열에 하나쯤 | S5 krw_calc_out_1208.txt · S4 https://ecos.bok.or.kr/ |
| S4·S5 2012~2026 환율 오른 해·내린 해 | 9·6 | 아홉 번·여섯 번 | S5 sd1_extra_out_1208.txt · S4 https://ecos.bok.or.kr/ |
| S5 2017 달러·환율·원화 | +20.2%·-11.3%·+6.6% | 20%·7%쯤 | S5 krw_calc_out_1208.txt · S4 https://ecos.bok.or.kr/ |
| S5 7/2 시작 원화 가격만(~12/16) | -12.0% | 자막만 | S5 slot1230/krw_calc_out_1217.txt · S4 https://ecos.bok.or.kr/ |
| S5 2022 달러·환율·원화 | -3.2%·+6.9%·+3.4% | 3%쯤 손해·7%쯤·3%쯤 남음 | S5 krw_calc_out_1208.txt · S4 https://ecos.bok.or.kr/ |
| S5 2018 달러·환율·원화 | -5.9%·+4.4%·-1.7% | 6%쯤 잃음·2% 안쪽 손해 | S5 krw_calc_out_1208.txt · S4 https://ecos.bok.or.kr/ |
| S5 1년 셈 산 날 수 | 3,553일 | 3,500일이 넘게 | S5 krw_calc_out_1208.txt · S3 https://finance.yahoo.com/quote/SCHD/history/ |
| 다른 분석 '아무 날 샀다면 1년 플러스'(2차, 똑재TV) | 87% | 87%쯤 — 우리 S5 손해 12.7%(=플러스 87.3%)와 같음 | 2차 https://www.youtube.com/watch?v=-HgmZvx5G40&t=455 · S3 https://finance.yahoo.com/quote/SCHD/history/ · S5 krw_calc_out_1208.txt |
| S5 10년 보유 표본 | 1,299일(2011-10~2016-12 시작) | 자막만 | S5 slot1230/krw_calc_out_1217.txt · S3 https://finance.yahoo.com/quote/SCHD/history/ |

# 수요(③-1, kwvol 2026-12-08 12시 slot1218/kw_1208.txt) — 각도 낱말
- 머리: SCHD 43,300 · SCHD주가 9,590 · SCHD배당금 4,920 → 제목 앞 'SCHD 주가'
- 각도 낱말 'SCHD환율'·'SCHD원화' 10 → 제목 앞에 두지 않음(1/10 아래), 환율은 방법(3~5장)에만
- 댓글 질문(위 # 질문) 6개 중 환율·원화 셋(좋아요 17·6·3) — 각도의 실제 질문 근거
