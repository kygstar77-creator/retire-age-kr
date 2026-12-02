# 대본 잘 쓰는 법 — 출처 목록 (2026-12-03)

규칙은 지어내지 않는다. 아래 출처의 수치나 우리 실측에서만 가져온다.
- 번호는 features.py, scriptcheck.py, outlier.py 주석에서 쓰는 번호와 같다.
- "코드" 칸은 실제로 검사로 들어간 곳을 적는다. "안 함"은 이유를 함께 적는다.
- 이미 정리된 조사는 다시 적지 않는다: work/research/quality/survey-text-1202.md, survey-video-1202.md, survey-improve-1202.md. 그 문서에서 가져다 쓴 것만 맨 끝에 참조로 남긴다.
- 모든 페이지는 직접 열어서 읽었다. 내려받거나 실행한 것은 없다. PDF는 r.jina.ai를 거쳐 본문을 읽었다.

## A. 유튜브 공식 자료

| # | 출처 · URL | 근거 수치·정의 | 코드 |
|---|---|---|---|
| A1 | Key moments for audience retention — https://support.google.com/youtube/answer/9314415 | Intro는 30초 뒤에도 남아 있는 비율이다. typical retention은 길이가 비슷한 최신 영상 10편과 비교한다. top moment가 뒤쪽에 있으면 앞으로 당기라고 한다. | scriptcheck 문항 `answer_early`와 `promise_kept`의 근거. features `WINDOW=90`은 인트로 30초를 덮는 구간이다. |
| A2 | 동영상 챕터 — https://support.google.com/youtube/answer/9884579 | 첫 타임스탬프는 00:00이다. 오름차순으로 3개 이상이어야 한다. 챕터마다 10초 이상이어야 한다. | scriptcheck 결정 검사: 장(##)이 3개 이상이고 각 장이 10초 이상인지 본다. 시간은 우리 목소리 속도로 잰다. features `chapters`도 같은 조건을 쓴다. |
| A3 | 쇼츠 길이 — https://support.google.com/youtube/answer/15424877 | 2024-10-15부터 3분까지 쇼츠로 분류된다. 1분을 넘는 쇼츠에 Content ID가 걸리면 전 세계에서 차단된다. | outlier `SHORT_MAX_SEC=180`. |
| A3b | 조회수 집계 — https://blog.youtube/inside-youtube/engaged-views-youtube-explained/ (2026-08-19) · https://support.google.com/youtube/answer/2991785 | 2026-08-24부터 모든 형식에서 첫 프레임부터 조회 1회로 센다. CTR, 지속률, YPP 자격은 engaged view 기준 그대로다. | outlier는 공개 조회수(viewCount)를 쓴다. 이 숫자는 같은 채널 안에서만 비교하므로 집계 방식 변화가 위·아래 비교에 똑같이 들어간다. |
| A4 | 추천 시스템 — https://blog.youtube/inside-youtube/on-youtubes-recommendation-system/ (2021) | 만족도 설문 4~5점만 "valued watchtime"으로 센다. 시청 시간 신호를 도입한 직후 조회수가 20% 줄었다. | scriptcheck 문항 `promise_kept`(관문): 제목의 질문에 대한 구체적인 답이 대본에 있는가. |
| A5 | 첫 15초 — https://blog.youtube/creator-and-artist-stories/youtube-creator-playbook-tips-first-15 (2011) · 훅 4가지 — https://blog.youtube/creator-and-artist-stories/four-tips-to-hook-your-viewers-on/ (2014) | 무엇에 관한 영상인지 일찍 말하고, 브랜딩은 뒤로 미룬다. ① 질문으로 시작한다. ③ 무엇을 볼지 5초 안에 말한다. ④ 콜드 오픈으로 시작한다. 수치 근거는 없다. | scriptcheck: 15초 안에 인사가 있으면 관문에 걸린다. 첫 5초에 제목 낱말이 하나도 없으면 관문에 걸린다. features `first_question`, `greet_15s`, `topic_5s`는 통계에 넣어 효과를 잰다. |

## B. 논문

| # | 출처 · URL · 라이선스 | 근거 수치 | 코드 |
|---|---|---|---|
| B6 | Guo, Kim, Rubin (2014) L@S, doi:10.1145/2556325.2566239 — https://www.cs.rochester.edu/hci/pubs/pdfs/edX-MOOC-video-production-and-engagement_LAS-2014.pdf | 시청 세션 690만 개, 영상 862개. 참여 시간 중앙값은 길이와 상관없이 최대 6분이다. 문제 시도율은 길이 순으로 56→48→43→41→31%다. 말 속도는 48~254wpm(평균 156)이고 빠를수록 참여가 높았다(최대 약 2배). | scriptcheck 참고 줄에 추정 길이를 보여 준다. 길이는 사장님이 정하므로 관문이 아니다. features `chars_per_sec`, `dur_min`은 통계에 들어간다. wpm은 영어 기준이라 한국어에 그대로 쓰지 않는다. |
| B7 | Kim et al. (2014) L@S — https://iis.seas.harvard.edu/papers/kim14video.pdf | 평균 이탈 55.2%이고 그중 36.6%가 처음 3% 안에서 나간다. 5분 영상 이탈 53%, 20분 영상 71%(R²=0.55). 상호작용 피크의 61%에 화면 전환이 있다. | features `cuts_per_min`(통계). 길이는 참고 줄에 보여 준다. |
| B8 | Toubia, Berger, Eliashberg (2021) PNAS 118(26) — https://pmc.ncbi.nlm.nih.gov/articles/PMC8256009/ | 영화·TV는 speed 효과가 +0.048, +0.072다. 논문은 −0.125(1 표준편차에 인용 −12%)다. 비공식 구현은 github.com/smoorjani/word_embedding_measures(라이선스 표시 없음). | 안 함. 대본 전체 임베딩이 필요하고 금융 해설이 오락형인지 정보형인지 방향이 정해지지 않았다. 경쟁 받아쓰기는 90초분만 있다. |
| B9 | Berger, Kim, Meyer (2021) JCR 48(2), doi:10.1093/jcr/ucab010 — https://faculty.wharton.upenn.edu/wp-content/uploads/2016/11/Emotional-Volatility-1.pdf | 감정 변동성 1단위마다 계속 읽을 오즈 +4.23%(기사 3.2만 건). 다큐멘터리에서는 유의하지 않았다(p=.13). | 안 함. 정보형에서 유의하지 않았고 한국어 감정 사전이 없다. |
| B10 | Mayer (2023) 멀티미디어 원칙 — https://www.unh.edu/teaching-learning-resource-hub/sites/default/files/media/2023-06/itow-research-based-principles-for-designing-multimedia-instruction-mayer.pdf | 일관성 18/19 d=0.86, 신호 26/28 d=0.70, 분절 7/7 d=0.67, 개인화(대화체) 13/15 d=1.00, 중복 8/12 d=0.10, 목소리(사람>기계) 6/7 d=0.74. | scriptcheck 참고 문항 `coherence`, `signaling`, `personalization`. features `you_per_min`, `sent_chars`. 목소리 원칙은 TTS에 불리한 근거라 적어만 둔다. 목소리는 사장님이 정한다. |
| B11 | 훅·첫 몇 초: Kim 2014(B7) · arXiv 2603.22663 (쇼츠 100편) · arXiv 2504.03107 | 시청 세션의 약 70%가 길이의 20%를 넘기기 전에 끝났다. "스킵 대부분이 첫 5초"라는 말은 그림에만 있어 수치는 확인하지 않았다. | features `t_first_number`, `topic_5s`(통계). 고정 초 기준은 만들지 않았다. |
| B12 | Kang et al. (2009) Psych Sci 20(8) — https://www.cmu.edu/dietrich/sds/docs/loewenstein/WickCandleLearning.pdf | 호기심은 정답 확신도 P≈.50에서 최대다(r=.44). 호기심이 높으면 회상이 좋아졌다(d=1.11). | features `questions_per_min`, `first_question`(통계). |
| B13 | Tanveer et al. (2018) CHI — https://www.cs.rochester.edu/hci/pubs/pdfs/TED.pdf · 코드 https://github.com/go2chayan/TEDTalk_Analytics (수정 MIT) | TED 2,007편. 감정 궤적이 평평하면 "Longwinded" 평가가 늘었다(p=4.3e-12). | 안 함. 영어 톤 분석기(IBM Watson)를 쓰며 한국어 대응 도구가 없다. |
| — | 2611.04091 · Self-Refine (survey-improve-1202.md에서 가져옴) | 한국어 부정·예외 문항은 판정 불일치가 5.6배였다. 구체적 피드백 43.2 대 일반 피드백 31.2. | scriptcheck 문항은 모두 긍정문으로 쓰고, 걸린 줄 번호를 함께 받는다. |

## C. 통계 방법 (outlier.py)

| # | 출처 | 쓰는 곳 |
|---|---|---|
| C14 | Benjamini & Hochberg (1995) JRSS B 57(1), doi:10.1111/j.2517-6161.1995.tb02031.x · 절차는 https://en.wikipedia.org/wiki/False_discovery_rate 에서 확인 | 특징 여러 개를 한꺼번에 시험하므로 BH로 보정한다. q < 0.05인 것만 후보가 된다. |
| C15 | Romano et al. (2006) Cliff's δ 기준 — https://search.r-project.org/CRAN/refmans/effsize/html/cliff.delta.html (R effsize, GPL-2) | \|δ\| < 0.147이면 효과 없음으로 보고 후보에서 뺀다(`DELTA_MIN`). |
| C16 | 아웃라이어 배수: vidIQ https://support.vidiq.com/en/articles/9660010-outliers · 1of10 https://1of10.com/blog/viral-youtube-video-ideas-outlier-method/ · Vamos https://intercom.help/getvamos/en/articles/16934858-the-outlier-score | 배수 = 조회수 ÷ 같은 채널 최근 20편의 중앙값. 기준에서 그 영상 자신은 뺀다. 10편 이상인 채널만 쓴다. 채널마다 위 3편과 아래 3편을 뽑고(극단 집단), 채널 안에서만 라벨을 섞는 층화 순열검정(1만 회)을 돌린다. 이렇게 해야 채널 크기 차이가 섞이지 않는다. |

## D. 오픈소스 대본 생성기 프롬프트

D17~D19의 규칙은 실측 근거가 없는 경험칙이다. 그래서 관문에 넣지 않았다.

| # | 저장소 · 라이선스 | 규칙 | 코드 |
|---|---|---|---|
| D17 | https://github.com/harry0703/MoneyPrinterTurbo (MIT) app/services/llm.py · FujiwaraChoki/MoneyPrinter (MIT) | 바로 본론으로 들어간다("welcome to this video" 금지). 라벨이나 마크다운 없이 말할 대본만 쓴다. | 안 함. A5(인사 15초 금지)와 우리 C-37이 같은 일을 이미 근거와 함께 한다. |
| D18 | https://github.com/RayVentura/ShortGPT (MIT) | 훅 한 줄로 시작한다. 50초 이하·약 140단어. 교훈으로 끝내지 않는다. | 안 함(근거 없음). |
| D19 | https://github.com/SamurAIGPT/AI-Youtube-Shorts-Generator (MIT) | 45~90초. 처음 3초 안에 훅을 둔다. 문장 중간에서 자르지 않는다. | 안 함(저자 경험칙). |

## 학습 루프 (craftloop.py)

1. outlier.py가 특징 12개(features.FEATURES)를 경쟁 채널의 위·아래 영상에서 재서 비교한다. 받아쓰기는 Gemini가 처음 90초 클립을 보고 만들며 cache/에만 둔다(커밋하지 않음).
2. q < 0.05이고 |δ| ≥ 0.147인 특징만 rules.json `candidates`(CRAFT-*)에 넣는다. 근거 수치와 check 칸(잘된 쪽 중앙값)을 함께 넣는다.
3. craftloop.py seed가 후보 문장을 optimize.py 갈래로 세운다. 롱폼은 longform_script, 쇼츠는 shorts_pick으로 가고 reserve 맨 앞에 넣는다.
4. retention.py가 우리 영상의 left_at_30s를 재서 optimize.decide에 넘긴다. P ≥ 0.9이면 craftloop.py settle이 후보를 `rules`로 올린다. 그러면 plan.rules_text가 다음 편 프롬프트에 넣고, scriptcheck가 관문으로 쓴다. P ≤ 0.1이면 `rejected`로 보낸다.

## 확인 안 함 · 한계

- 금융 해설 영상을 직접 잰 대본 연구는 찾지 못했다.
- "쇼츠는 첫 1~2초"와 "3초 후 65%" 같은 말은 출처 없는 글에만 있었다.
- VLEngagement(https://arxiv.org/abs/2006.00592, 코드 github.com/sahanbull/context-agnostic-engagement, 라이선스 표시 없음)는 특징 중요도 수치를 확인하지 못했다(PDF 403).
