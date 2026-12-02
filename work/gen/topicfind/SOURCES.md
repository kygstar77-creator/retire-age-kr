# gen/topicfind 출처·약관 (2026-12-03)

코드가 새로 정한 숫자 규칙은 없다. 상수와 방법은 아래 출처에서 가져왔다. 코드는 내려받거나 실행하지 않았다. 문서를 읽고 옮기기만 했다.

## 1. 쓴 방법

| # | 갈래 | 방법 | 출처(URL) | 라이선스·약관 | 옮긴 값 |
|---|---|---|---|---|---|
| 1 | related | 씨앗에서 연관 키워드를 넓힌다. 힌트는 씨앗과 성과가 좋았던 편의 검색어(눈덩이 확장) | 네이버 검색광고 API `/keywordstool` — https://naver.github.io/searchad-apidoc/ · https://github.com/naver/searchad-apidoc | 광고주 API다. 약관 원문은 광고관리 화면의 'API 사용 관리' 신청 단계에서만 보인다(공개 문서 없음). 이미 kwvol.py로 쓰고 있다. 숫자는 내부 판단에만 쓰고 재배포하지 않는다 | hintKeywords 최대 5개, 공백 없음(kwvol.py) |
| 2 | kei | KEI = 인기² ÷ 경쟁 | Sumantra Roy의 KEI. 정의와 세 공리: https://emmbiz.blogspot.com/2007/08/kei-detailed-explanation.html · 경쟁 자리에 입찰 경쟁 계수를 쓰는 변형: https://www.webceo.com/blog/?p=1233 · https://growthrocks.com/glossary/kei-keyword-efficiency-index/ | 공식(식)이다 | 경쟁 = 네이버 블로그 문서 수(Roy 원형 '경쟁 페이지 수'). API HUB 키가 없으면 검색광고 plAvgDepth(WebCEO 변형) |
| 3 | trend | 앞 기간 대비 증가율(Rising) | Google 트렌드 도움말 '관련 검색어' — https://support.google.com/trends/answer/4355000 ("이전 기간 대비 증가율", 5000% 넘으면 Breakout) | 정의만 가져왔다 | 지난주 ÷ 그 전주(주 단위, 같은 길이의 앞 기간) |
| 3a | trend 데이터 | 네이버 데이터랩 검색어 트렌드 | https://api.ncloud-docs.com/docs/naver-api-hub-search-trend · https://guide.ncloud-docs.com/docs/apihub-overview | NAVER API 서비스 이용약관(API HUB, 2026-06-25 시행) 7.3 ③은 허용 범위를 넘는 복제·저장(캐시 포함)·가공을 금지한다. 그래서 원자료(ratio)는 저장하지 않고 비율 하나만 그날 결과에 남긴다. 한시 무료, 월 5만 건 | keywordGroups 최대 5, timeUnit=week |
| 3b | kei 문서 수 | 네이버 블로그 검색 `total` | https://api.ncloud-docs.com/docs/naver-api-hub-search-blog | 위와 같은 약관. 검색 API 특약(2026-09-07, 메모리 firemap-data-legal: AI 입력 금지)에 따라 이 값은 LLM에 넣지 않는다. 숫자 비교에만 쓴다 | display=1, total만 |
| 4 | season | 공식 일정에서 나오는 주제 | `work/calendar.json`(일정마다 src: 법 조문·기관 공고) · S&P 500 분기 리밸런싱(3·6·9·12월 셋째 금요일): https://www.indexologyblog.com/2025/06/23/quarterly-changes-may-not-be-constant/ · 나스닥100 연례 재구성(12월 셋째 금요일, 12월 초 발표): https://www.nasdaq.com/articles/global-indexes/2025-nasdaq-100-reconstitution-and-performance-highlights · 코스피200 정기변경(6·12월 선물옵션 만기 다음 날 적용): https://news.bizwatch.co.kr/article/market/2026/11/17/0015 · 한국부동산원 주간 아파트 가격동향(매주 목요일 14시): https://news.mtn.co.kr/news-detail/2026070216402568427 | 사실(일정)만 가져왔다 | 정기 일정의 lead = calendar.json lead 중앙값(데이터에서 꺼냄) |
| 5 | popular | 유튜브 인기 차트 제목 → 범위 안 검색어 | YouTube Data API videos.list `chart=mostPopular`, `regionCode=KR` — https://developers.google.com/youtube/v3/docs/videos/list (1단위) | YouTube API Services Developer Policies — https://developers.google.com/youtube/terms/developer-policies : III.E.4 30일 안에 지우거나 새로 받아야 한다. 제목을 저장하지 않는다. LLM이 뽑은 검색어만 남긴다. 새 지표도 만들지 않는다(III.E.4.h) | maxResults=50 |
| 6 | outlier | 남의 조회÷구독 10배 영상(1of10·vidIQ 방식) 제목 → 검색어 | `work/research/quality/ai-pipeline-research-1202.md` ④ · topics.py STRONG_X=10 | 배수는 topics.py가 이미 계산한다(아래 '주의' 참고) | 배수 순 |
| 7 | 범위 판정·제목→검색어 | LLM 분류 | `gen/codexllm.py ask()` 먼저(12/3 지시), 실패하면 `gen/gemini.py` | ChatGPT 구독(Codex 헤드리스) · Gemini 키 | 예시 = 12/2까지 손으로 정한 topics.QUERIES 9개. 제목에 없는 낱말이 끼면 버린다(한글 문구 원칙) |
| 8 | 다양성 | MMR(Maximal Marginal Relevance) | Carbonell & Goldstein, SIGIR 1998, "The use of MMR, diversity-based reranking…" · 구현 KeyBERT `keybert/_mmr.py`·`_model.py` — https://github.com/MaartenGr/KeyBERT | MIT(© 2020 Maarten P. Grootendorst) | diversity = 0.5(extract_keywords 기본값). 임베딩 대신 글자 2-gram 코사인을 쓴다(모델을 받지 않으려고) |
| 9 | 비중 | Thompson sampling(정규-정규 켤레) | Russo 외, "A Tutorial on Thompson Sampling" arXiv 1707.02038 7절 — `gen/optimize.py` _post 그대로 | 논문 | 사전분포 = 우리 같은 매체 글 log 조회 ÷ 중앙값의 평균·분산(optimize.observations 카페 갈래 꼴) |
| 10 | 여러 칸 | 병렬 Thompson — 칸마다 따로 뽑기 | Kandasamy 외, "Parallelised Bayesian Optimisation via Thompson Sampling", AISTATS 2018 — https://proceedings.mlr.press/v84/kandasamy18a.html · arXiv 1705.09236 | 논문 | 칸마다 신호·범위 사후분포에서 한 번씩 뽑기 |
| 11 | 되먹임 | 성과를 신호별로 record | `gen/optimize.py record()` · 롱폼 `gen/learn/<편>.json views`(retention.py) · 카페 readCount(optimize._cafe_list, 사흘 지난 글) | — | — |

## 2. 약관·robots 때문에 쓰지 않은 것

| 대상 | 이유 | 확인한 곳 |
|---|---|---|
| 네이버 자동완성 자모·알파벳 확장(ac.search.naver.com) | robots.txt가 `User-agent: * / Disallow: /`다. stockwants.py가 쓰고 있지만 새로 붙이지 않는다 | https://ac.search.naver.com/robots.txt (12/3 curl) |
| 네이버 블로그 탭 경쟁(kwcomp.fresh — search.naver.com 긁기) | search.naver.com·m.search.naver.com robots.txt가 `Disallow: /`다. 문서 수는 공식 블로그 검색 API(`total`)로 바꿨다 | https://search.naver.com/robots.txt |
| 유튜브 자동완성(suggestqueries `ds=yt`) | 유튜브 약관은 허락 없는 자동 수단 접근을 금지한다(메모리 firemap-data-legal). 공식 API에는 자동완성이 없다 | YouTube ToS |
| pytrends(Google 트렌드 비공식 내부 주소) | 공개 API가 아니다. 구글 약관은 Google이 제공하지 않는 방법의 자동 접근을 금지한다. 공식 Google Trends API(alpha)는 신청해서 받아야 한다 | https://developers.google.com/search/apis/trends |
| 네이버 데이터랩·블로그 검색(API HUB) — **코드는 있고 키가 없다** | 개발자센터 신규 발급은 2026-07-31에 끝났다. NAVER API HUB 가입(NCP 계정·약관 동의)은 사장님이 할 일이다. 받은 키를 `Documents\naver_apihub.txt`(CLIENT_ID=… / CLIENT_SECRET=…)에 넣으면 trend 갈래와 kei 문서 수가 바로 켜진다 | https://guide.ncloud-docs.com/docs/apihub-overview |

## 3. 주의(다른 직원 몫)

- topics.py가 계산하는 '조회÷구독' 배수는 남의 채널 API 데이터로 만든 파생 지표다. 개발자 정책 III.E.4.h("API 데이터로 새 지표를 만들지 않는다")와 III.E.2(소유자가 다른 채널 데이터를 합치지 않는다)에 걸릴 수 있다. III.L은 분석 용도로 감사를 받은 개발자만 따로 신청할 수 있게 해 둔다(2026-06-01부터). 이 모듈은 배수를 새로 만들지 않고 큐에 있는 값의 순서만 쓴다. topics.py를 계속 쓸지는 사장님 판단이 필요하다.

## 4. 확인 안 한 것

- 정기 일정은 휴장일 때문에 당겨지는 날을 계산하지 않는다. 코스피200 만기일은 공휴일이면 앞당겨진다.
- SCHD 기초지수(Dow Jones U.S. Dividend 100)의 연례 재구성 날짜는 원문으로 확인하지 못했다. 그래서 넣지 않았다.
- 블로그 글별 조회수를 공개로 읽을 곳이 없다. topic_blog 갈래는 record()로 넣을 때만 배운다.
