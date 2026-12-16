# SP-1 자료조사 (작성 중 — 1차 값 첫 확보 2026-12-17 08:57, youtube-loop)
## 원문 (부분)
- S1 미래에셋 TIGER 상품 화면 기준가 수익률 곡선(prdct-profit-list.ajax) — https://investments.miraeasset.com/tigeretf/ko/product/search/detail/index.do?ksdFund=KR7360750004 · 받은 값 official_out.txt (스크립트 official_fetch.py)
  - 360750 TIGER 미국S&P500: 2021-12-16→2026-12-15 nav +76.42% · 시장가(prc) +66.44% · 지수(jisu) +68.71%
  - 360750 3년(2023-12-18→2026-12-15): nav +57.42% · prc +53.03% · jisu +53.74%
- S2 같은 곳 448290 TIGER 미국S&P500(H) https://investments.miraeasset.com/tigeretf/ko/product/search/detail/index.do?ksdFund=KR7448290007 — 3년: nav +42.78% · prc +41.12% · jisu +48.28%
## 한계
- nav 곡선이 분배금을 다시 넣은 값인지 화면 설명 **확인 안 함**(지수보다 높아 그렇게 보일 뿐). 확인 전엔 대본에 쓰지 않음.
- KODEX(379800·449180): 삼성 사이트가 09:0x부터 403 — 다시 두드리지 않음. 다음: 금융투자협회 전자공시(dis.kofia.or.kr) 기준가.
- ACE(360200): papi.aceetf.co.kr/api/funds/{펀드코드}/performance 에 yy5ErnRt 있음 — 쓴 코드 K55101D39442 는 틀림(404), 상품 목록에서 맞는 코드부터. RISE(379780): kbam.co.kr, 확인 안 함.
- 금융위 증권상품시세 API(data.go.kr getETFPriceInfo)는 우리 키로 400 '서비스 없음' — 활용신청 안 된 것으로 보임(확인 안 함).
## 멈춤 판정 (slot1222_compare.md, 기한 12/11 — 작업 멈춤으로 지남)
- **보류**: 운용사 2곳 이상의 1차 값이 있어야 환노출끼리 차이를 셀 수 있음. 지금은 TIGER 1곳. 판정 기한 12/19 18:00, 못 하면 12/26 칸은 DV-1로 바꿈.
