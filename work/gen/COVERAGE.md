# 유튜브 요소 자동화 대조표 — 2026-12-03

요소 목록은 직접 짓지 않고 아래 네 출처의 항목을 합쳐 만들었다.

1. YouTube Data API v3 쓰기 가능 필드: videos.insert/update, thumbnails.set, captions.insert, playlistItems.insert.
2. Studio 업로드 도움말([answer/57407](https://support.google.com/youtube/answer/57407))의 세부정보·더보기·동영상 요소·검사·공개 범위 항목.
3. TubeBuddy·vidIQ 공개 기능 목록.
4. 오픈소스 메타데이터 생성기(autoshow·TubeCatalog).

방법과 라이선스는 `work/gen/yt/SOURCE.txt`에 있다.

**자동화 여부 칸의 뜻**

- **자동**: 사람 손 없이 코드가 값을 만들고 넣는다.
- **자동(생성)·수동(적용)**: 값은 코드가 만들지만 YouTube에 공개 API가 없어 Studio에서 사람이 넣는다.
- **해당 없음**: 우리 영상에 쓸 일이 없어 기본값을 그대로 둔다. 근거 칸에 이유를 적었다.
- **다른 직원 담당**: 영상 본편(롱폼 대본·화면·렌더 `gen/run.py`·`screen.py`·`pipeline.py`)과 쇼츠(`gen/shorts/`).

**스스로 나아지는 신호 칸**

- 그 요소가 무엇으로 다음 편에 반영되는지 적었다. 비어 있으면 되먹임이 없다는 뜻이다.
- 갈래 고르기는 `optimize`의 yt_title·yt_thumb로 한다. OPRO가 제안하고, 실측 클릭률로 Thompson 배정과 판정을 한다.

| # | 요소 | 출처 URL | 우리 코드(파일:함수) | 자동화 여부 | 무엇을 베꼈나 | 스스로 나아지는 신호 |
|---|---|---|---|---|---|---|
| 1 | 제목 snippet.title | developers.google.com/youtube/v3/docs/videos · TubeBuddy Title Generator · vidIQ Title Generator | gen/yt/meta.py:gen_titles · title_problems | 자동 | LOLA(2406.02611): LLM 후보 + 밴딧. 검사는 ytlong.gate와 같은 값(100자·숫자 4개부터 막음·BANNED·aitell) + 원문에 없는 숫자 금지 + C-38 첫 마디(시청자 조건·떠도는 말, '세어 보니' 열기 금지, title_problems·c38_problem) + 대본 사실 대조(fact_check) | 실측 노출 클릭률(Reporting API reach) → optimize yt_title Thompson·OPRO 새 지시문 |
| 2 | 제목·썸네일 A/B 테스트 후보 | support.google.com/youtube/answer/16391400 · TubeBuddy A/B Testing | gen/yt/meta.py:build → test_compare | 자동(생성)·수동(적용) | 최대 3개(도움말). 갈래마다 후보를 하나씩 둔다 | 걸린 쪽을 feedback.reattribute가 제목 글자·썸네일 aHash로 찾아 그 갈래에 점수를 준다 |
| 3 | 썸네일 이미지 thumbnails.set | developers.google.com/youtube/v3/docs/thumbnails/set · answer/72431 · TubeBuddy Thumbnail Generator · vidIQ Thumbnail Maker | gen/yt/thumb.py:render · meta.py:gen_thumbs·thumbs_c39 · gen/yt/pair.py:c39 (설정 호출은 ytlong.up 그대로) | 자동 | 우리 꼴 make_cc1·thumb_base 그대로. registry C-02·C-13·C-35를 코드로 잰다. 잘림·겹침 검사. C-39: 같은 주제 경쟁 조회 상위 5(Data API search·videos, 캐시만) 옆에서 우리 후보 vs 경쟁 1위를 thumbpair 판·물음으로 자리 바꿔 2번 — 2번 다 이긴 후보만 남김(codexllm 그림 심사) | 실측 클릭률 → optimize yt_thumb |
| 4 | 썸네일 미리보기(피드·검색 크기) | TubeBuddy Thumbnail Preview | gen/yt/thumb.py:render (_412·_168 png) | 자동 | 작은 크기 사본 | — |
| 5 | 설명 snippet.description | videos 문서(5,000바이트) · vidIQ Description Generator | gen/yt/meta.py:build · gen_first2 · sources · credits | 자동 | 들어가는 것: 첫 두 문장(LLM, 숫자 대조), 권유 아님 줄(disclaim), 첫 5줄 카페, utm, 챕터, 출처, 스톡 출처, AI 음성 줄, 해시태그. 모두 ytlong.gate 항목 | 첫 두 문장은 OPRO 예시(exemplars_yt에 desc2)로 들어간다. 따로 된 갈래는 없다 |
| 6 | 챕터(설명 속 타임스탬프) | answer/9884579 · TubeBuddy Chapter Editor | gen/yt/meta.py:chapter_list | 자동 | 0:00 시작·3개 이상·10초 이상(도움말). 시각은 렌더 입력 strip.starts에서 가져온다 | — |
| 7 | 자동 챕터 | answer/57407 | (쓰지 않음) | 해당 없음 | 수동 챕터가 있으면 자동 챕터보다 우선한다(answer/9884579) | — |
| 8 | 태그 snippet.tags | videos 문서(합 500자) · answer/146402 · TubeBuddy Keyword Explorer · vidIQ Keywords | gen/yt/meta.py:tag_candidates · naver_volume | 자동 | LLM 검색어 + 지난 편 실제 YT 검색어. 순서는 네이버 월 검색수를 쓴다. 유튜브 검색량 API가 없어서 쓰는 약한 대체 신호다 | feedback.sync가 편마다 실제 들어온 유튜브 검색어(Analytics YT_SEARCH)를 저장하고, 같은 축 다음 편 후보가 된다 |
| 9 | 해시태그 | answer/6390658 · 같은 검색 상위 경쟁 영상의 실제 해시태그(Data API) | gen/yt/meta.py:pick_hashtags · pair.py:hashtag_stats | 자동 | 도움말: 띄어쓰기 금지·직접 관련된 것만·많을수록 관련성 떨어짐·60개 넘으면 무시. 경쟁 실측: 쓰는 영상 비율·개수 중앙값·자리(제목/설명)·자기 채널 이름 태그 비율을 그대로 따르고, 경쟁이 실제 쓴 해시태그 중 우리 대본·자료에 나오는 말만 많이 쓴 순서로 | 편마다 같은 주제 경쟁을 새로 재서 따른다 |
| 10 | 카테고리 categoryId | videos 문서 | meta.py:build (27) = ytlong.up | 자동 | 기존 ytlong 값 | — |
| 11 | 언어 defaultLanguage·defaultAudioLanguage | videos 문서 · answer/57407 '언어' | meta.py:build = ytlong.up | 자동 | ko | — |
| 12 | 공개 범위·예약 status.privacyStatus·publishAt | videos 문서 · answer/57407 | meta.py:build (slots.json 칸) = ytlong.up | 자동 | private + publishAt(UTC) | 시각은 사장님이 정한 칸(slots.json)을 쓴다. 바꾸지 않는다 |
| 13 | 시청자층(아동용) selfDeclaredMadeForKids | videos 문서 · answer/57407 | meta.py:build = ytlong.up | 자동 | False | — |
| 14 | 연령 제한 | answer/57407 | — | 해당 없음 | 제한 없음(기본). 배당·지수·부동산 자료 영상이라 연령 제한 대상이 아니다 | — |
| 15 | 변경·합성 콘텐츠 containsSyntheticMedia | videos 문서 · answer/14328491 | meta.py:build = ytlong.up | 자동 | True 고정(지시) | — |
| 16 | 유료 프로모션 paidProductPlacementDetails | videos 문서 · answer/57407 '브랜디드 콘텐츠' | meta.py:build = ytlong.up | 자동 | 쿠팡 링크나 meta paid가 있으면 표시 | — |
| 17 | 녹화 날짜 recordingDetails.recordingDate | videos 문서 · answer/57407 | gen/yt/meta.py:build (voice.json 녹음일 최댓값) | 자동 | — | — |
| 18 | 녹화 위치 | answer/57407 | — | 해당 없음 | 촬영 장소가 없는 자료 영상이다. API recordingDetails.location은 videos 문서에 'deprecated'로 적혀 있다 | — |
| 19 | 라이선스·퍼가기·통계 공개 license·embeddable·publicStatsViewable | videos 문서 · answer/57407 | meta.py:build = ytlong.up | 자동 | youtube·True·True | — |
| 20 | 번역 localizations(en) | videos 문서 · TubeBuddy Auto Translator | gen/yt/meta.py:gen_en | 자동 | LLM 번역 후 챕터 시각·링크가 같은지 검사 | — |
| 21 | 자막 captions.insert | developers.google.com/youtube/v3/docs/captions/insert · answer/57407 '자막' | gen/yt/meta.py:captions · apply_after_upload | 자동(파일 생성) · 호출은 apply_after_upload(기본 dry-run) | cdown/srt(MIT) 시각 형식·블록 틀. 시각은 retention.timeline(렌더 입력 줄 frames) | — |
| 22 | 재생목록 playlistItems.insert | playlistItems/insert 문서 · answer/57407 | gen/yt/meta.py:playlists · apply_after_upload | 자동(지수·부동산) · 배당은 목록 없음 | link-plan-1125.md 축별 목록 | — |
| 23 | 최종 화면 | answer/6388789 · TubeBuddy End Screen Editor | gen/yt/meta.py:endscreen | 자동(생성)·수동(적용) | link-plan-1125.md '같은 축 최다 조회 편' 규칙으로 영상을 고른다. 공개 API가 없다 | 조회수가 바뀌면 다음 편 고르는 결과도 바뀐다 |
| 24 | 카드 | answer/6140493 · TubeBuddy Bulk Card | — | 수동(없음) | API가 없고 저장소에 카드 규칙도 없다. 지어내지 않았다 | — |
| 25 | 첫 댓글 | (채널 운영 관행, 기존 ytcomment.py) | gen/yt/meta.py:gen_first_comment → ytcomment.py post | 자동(생성) · 게시는 ytcomment.py(공개 뒤) | 대본에 없는 원값 하나 + 출처. 보상 유도 금지 | — |
| 26 | 댓글 고정 | answer/57407 '댓글' | — | 수동 | commentThreads·comments API에 고정 기능이 없다(ytcomment.py 주석) | — |
| 27 | 댓글·평가 설정, 댓글 검토 | answer/57407 · TubeBuddy Comment Management | — | 수동 | 공개 API가 없다(videos 자원에 칸 없음) | — |
| 28 | 수익 창출·광고 적합성 | answer/57407 | — | 수동 | 공개 API가 없다(Studio 설문) | — |
| 29 | 쇼츠 리믹스 허용 | answer/57407 | — | 수동 | 공개 API가 없다 | — |
| 30 | 추천 장소 | answer/57407 | — | 해당 없음 | 장소가 없는 영상이다 | — |
| 31 | 저작권·초상 검사 | answer/57407 '검사' | — | 해당 없음(YouTube가 자동) | 업로드하면 YouTube가 돌린다 | — |
| 32 | 구독자 알림 notifySubscribers | videos.insert 매개변수 | ytlong.up(기본 True) | 자동(기본값) | — | — |
| 33 | 키워드 조사 | TubeBuddy Keyword Explorer · vidIQ Keywords | gen/yt/meta.py:tag_candidates · work/kwvol.py | 자동 | 네이버 검색광고 월 검색수 + YT 실제 검색어 | 8번과 같다 |
| 34 | 업로드 전 점검(Best Practice Audit·Optimize) | TubeBuddy Best Practice Audit · vidIQ Optimize | gen/yt/meta.py:build → checks · ytlong.gate | 자동 | — | — |
| 35 | 클릭률·지속률 분석 | TubeBuddy Retention Analyzer · vidIQ Channel Audit | gen/yt/feedback.py:ctr_all · avg_view_pct · gen/retention.py | 자동 | Reporting API reach csv. Analytics impressions 지표는 2026-12-03 실측에서 400이 나왔다 | optimize.collect·decide |
| 36 | 올릴 시각(Best Time to Post) | vidIQ Best Time to Post | research/slots.json | 해당 없음(사장님 결정) | 빈도와 시각은 사장님만 정한다(기억 longform-daily) | — |
| 37 | 렌더 영상 파일 videos.insert media_body | videos.insert 문서 | ytlong.up | 다른 직원 담당 | — | — |
| 38 | 롱폼 대본·화면·렌더 | — | gen/run.py · screen.py · pipeline.py | 다른 직원 담당 | | |
| 39 | 쇼츠 전부(자르기·제목·커버·관련 영상 링크) | answer/57407 '관련 동영상' | gen/shorts/ · ytupload.py | 다른 직원 담당 | | |

## 세는 법

롱폼 유튜브 요소는 1~37번이고 38·39번은 뺐다. 그중 해당 없음 6개를 빼면 31개가 남는다.

- **코드가 값을 만드는 것: 26개.** 자동이거나 자동(생성)이다.
- **사람 손이 남는 것: 5개.** 아래 표와 같다.

| # | 요소 | 남는 이유 |
|---|---|---|
| 24 | 카드 | API가 없고 규칙 근거도 없다 |
| 26 | 댓글 고정 | API가 없다 |
| 27 | 댓글·평가 설정 | API가 없다 |
| 28 | 수익 창출·광고 적합성 | API가 없다 |
| 29 | 쇼츠 리믹스 허용 | API가 없다 |

2·23번은 값은 코드가 만들지만 Studio에 넣는 일은 사람이 한다.

## 주제·키워드

이 절은 `gen/topicfind`(12/3)가 맡는다. 방법·출처·약관은 `gen/topicfind/SOURCES.md`에 있다.

| 요소 | 자동화 | 스스로 나아지는 신호 |
|---|---|---|
| 유튜브 검색어(topics.py QUERIES) | 자동. 씨앗은 범위 이름 3개뿐이고, 검색어는 매일 6개 신호(연관어·KEI·데이터랩·공식 일정·인기 차트·아웃라이어)에서 Thompson과 MMR로 고른다 | 롱폼 조회(learn views)를 검색어를 낸 신호별로 `optimize.record`(opro/topic_yt.json)에 넣는다 |
| 카페 주제(out/cafe_topics.json) | 자동. `argv`가 cafe/run.py 인자다 | 카페 조회(사흘 지난 글)를 opro/topic_cafe.json에 넣는다 |
| 블로그 주제(out/blog_topics.json) | 자동. rank 순서대로 쓴다 | 글별 조회 출처가 없어 record()로 넣을 때만 배운다 |
| 데이터랩 추세·블로그 문서 수 | 코드는 있다. NAVER API HUB 키가 없어 꺼져 있다(사람 손: 가입·키 저장) | — |

## 블로그·카페

이 절은 `gen/cafe`(12/3)가 맡는다. 요소 목록은 네이버 공식 글(검색 블로그·도움말·서치어드바이저), 사장님 지시, 논문·공개 저장소(WritingBench·CheckEval·OmniThink·STORM·SAFE·Self-Refine·naver-blog-automation)에서 모았다. 표는 `py -3.12 work/gen/cafe/elements.py --coverage`가 만든다.
방법과 라이선스는 `gen/writingbench/SOURCE.txt`·`gen/omnithink/SOURCE.txt`·`gen/storm/SOURCE.txt`·`gen/safe/SOURCE.txt`에 있다. 하루치 입구는 `gen/cafe/daily.py`다. 기본은 dry다. `--live`는 만들어 대기 자리에 두기만 한다. 칸 시각 발행과 빈칸 메우기는 `--slot --live`가 naverpost 관문을 그대로 거쳐서 한다.

| # | 요소 | 매체 | 출처 URL | 우리 코드(파일:함수) | 자동화 여부 | 무엇을 베꼈나 | 스스로 나아지는 신호 |
|---|---|---|---|---|---|---|---|
| 1 | 제목 길이 100자 이하 | 블로그 | https://help.naver.com/service/5593/contents/15514 | elements.py:title_len | 자동 | 도움말 숫자 100자 그대로 | — |
| 2 | 제목이 본문을 대표(제목의 숫자·낱말이 본문에 있다) | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=220736004033 · https://searchadvisor.naver.com/guide/content-basic | elements.py:title_in_body · readcheck.title_kw_in_body | 자동 | 제목 숫자는 본문에 그대로 있어야 한다(코드), 낱말은 readcheck 기존 검사 | 제목 지시문은 optimize cafe_post·blog_post 갈래로 바뀐다 |
| 3 | 제목에 같은 키워드 2회 이상 반복 금지 | 둘 다 | https://searchadvisor.naver.com/guide/markup-content · https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=224335446939 | elements.py:title_repeat | 자동 | "2회 이상" 그대로 | — |
| 4 | 제목 장식 특수문자 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=220736004033 | elements.py:title_special | 자동 | "과도한 특수문자" — 개수 기준은 공식에 없어 장식 기호(★♥【】 등)가 하나라도 있으면 지적 | — |
| 5 | 낚시 제목(제목과 내용 불일치) | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=224335446939 · https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=222147478268 | checklist.py(WritingBench 기준·예/아니오 항목) | 자동 | 질의 요구 줄로 넣어 LLM 채점 | checklist 점수 기록 |
| 6 | 제목 후보 생성·고르기 | 둘 다 | work/gen/cafe/run.py 기존 | run.py:main ⑥ · blog.py:title | 자동 | 후보 5개 → 숫자 공식 원문 대조(pack.ask_lines) | optimize 지시문(cafe_post·blog_post)이 제목 요청 뒤에 붙는다 |
| 7 | 같은 제목 반복 | 둘 다 | https://searchadvisor.naver.com/guide/content-basic · github.com/0x8905/naver-blog-automation nblog/gate.py(MIT) | elements.py:title_dup | 자동 | nblog gate "같은 제목이 이미 큐에 있음" — 우리 지난 묶음 제목과 같으면 지적 | — |
| 8 | 키워드 과다 삽입 | 둘 다 | https://help.naver.com/service/5626/contents/22928 · https://help.naver.com/service/5626/contents/22945 | elements.py:kw_stuff | 자동 | 공식 % 기준 없음 → 주제어가 1,000자당 나온 횟수를 우리 발행 글 최댓값과 견줌 | 발행 글이 쌓이면 기준 분포도 바뀐다 |
| 9 | 맥락 없는 키워드 나열 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=224296857688 | checklist.py | 자동 | 질의 요구 줄 | checklist 점수 기록 |
| 10 | 숨김 텍스트 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=224335446939 · https://help.naver.com/service/5626/contents/22928 | elements.py:hidden | 자동 | 보이지 않는 글자(폭 없는 공백 등)를 찾는다 | — |
| 11 | 독자·목적(TPO) | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=224305800678 | storm_ko.ADD_READER · checklist.build_query | 자동 | 독자(50대 전후)·목적을 질의에 적는다 | — |
| 12 | 소제목·문단 나누기·짧은 문장 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=224296857688 · https://searchadvisor.naver.com/guide/content-basic · github.com/0x8905/naver-blog-automation nblog/gate.py(MIT) | elements.py:subheads · readcheck | 자동 | nblog "H2 소제목 없음" → 카페 "## ", 블로그 "■" | — |
| 13 | 절차·비교·사례 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=224305800678 | checklist.py | 자동 | 질의 요구 줄 | checklist 점수 기록 |
| 14 | "모은 정보에는 ~이 없다" 같은 빈 약속·자료 얘기 | 둘 다 | 사장님 12/3 지시(사람이 읽고 걸리는 것: 깨진 약속·AI 티) · samdivstorm1205v2 손 읽기 12/3: "모은 정보에는 … 없으므로" 2곳 | elements.py:no_info | 자동 | 글쓴이가 모은 자료를 말하는 문장(모은 정보·자료에는 … 없) 정규식 | Self-Refine 지적 |
| 15 | 이름 없는 2차 출처("일부 자료는", "알려져") | 둘 다 | 사장님 12/2 "사실·숫자는 공식 원문에서만" · samdivstorm1205v2 손 읽기 12/3: "일부 자료는 … 특별 배당으로 소개" | elements.py:hearsay | 자동 | 이름 없는 출처 말(일부 자료·일부 보도·알려져·전해) 정규식 | Self-Refine 지적 |
| 16 | 같은 사실(숫자)을 여러 번 다시 말함 | 둘 다 | 순돌이 12/3 지시 "같은 사실을 2번 넘게 다시 말하면 걸리도록, 사실표 키나 숫자 단위로" · samdivstorm1205v2 손 읽기 12/3: 15.4% ×3 · 5,347원 누적 ×3 | elements.py:fact_repeat · pack.code_fix ③ | 자동 | 원·% 붙은 값을 문단 단위로 셈(한눈에 정리 뺌), 3문단부터 숫자를 잃지 않는 문장 지움 | Self-Refine 지적 |
| 17 | 같은 맺음꼴 반복("~해 보세요"·"~하는 편이 좋아요") | 둘 다 | aitell.py 같은 문장 꼬리 두 어절 ×3(기존 기준) · samdivstorm1205v2 손 읽기 12/3: "확인해 보세요" ×3 | elements.py:closing_repeat · pack.code_fix ④ | 자동 | aitell 꼬리 두 어절 ×3에서 앞 어절은 끝 음절만 봄, 세 번째부터 숫자를 잃지 않는 문장 지움 | Self-Refine 지적 |
| 18 | 해마다 흐름에서 사이 해 건너뜀 | 둘 다 | checklist 점검 "연도별 흐름에서 중간 연도를 건너뛰지 않는가" 12/3 아니오 · samdivstorm1205v2 손 읽기 12/3: 2019 빠짐 · 2020→2023 | elements.py:year_gap · pack.code_fix ② | 자동 | facts.txt 해마다 줄 기준, 건너뛰면 그 줄 값 그대로 목록 | Self-Refine 지적 |
| 19 | 합계·누계를 말하면 더한 값도 다 쓰기 | 둘 다 | 사장님 12/3 지시(깨진 약속) · samdivstorm1205v2 손 읽기 12/3: 1~3분기 누계 5,347원인데 2분기 374원이 본문에 없음 | checklist.py(요구 줄 → 점검 항목) | 자동 | 질의 요구 줄 | checklist 지적 → Self-Refine |
| 20 | 첫 문단이 글 소개(메타 설명)로 끝나지 않기 | 둘 다 | arXiv 2503.05244 부록 C.6("An introduction or overview that does not truly complete the query is a failed response") · work/selfcheck.py SELF_TALK | elements.py:meta_lead · checklist.py | 자동 | C.6 채점 규칙 + SELF_TALK 말 목록 | checklist 지적 → Self-Refine |
| 21 | 어미(문체) 일관 | 둘 다 | 사장님 12/3 지시("어미가 섞인 것") · 기억 owner: 카페 합쇼·해요 / 블로그 평어체 · work/selfcheck.py TARGET | elements.py:register | 자동 | 절마다 합쇼·해요·평어 비율이 우리 발행 글 절 비율 범위(실측)를 벗어나면 지적 | 발행 글이 쌓이면 범위가 바뀐다 |
| 22 | 표 내용은 검색에 안 잡힘 → 글로도 | 둘 다 | https://help.naver.com/service/5593/contents/15520 · https://help.naver.com/service/5593/contents/15537 · https://help.naver.com/service/5622/contents/15278 | elements.py:table_text | 자동 | 표 안 숫자가 표 밖 글에도 있는지 | — |
| 23 | 그림 정보를 글로도 쓰기 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=224296857688 · https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=224305800678 | elements.py:img_text · pack.images(img_text.json) | 자동 | 표지·그림 숫자가 본문에 있는지 | — |
| 24 | 관련 없는·재사용 그림 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=224296857688 · https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=220754140850 | elements.py:img_reuse | 자동 | 지난 묶음 그림과 바이트 해시가 같으면 지적 | — |
| 25 | 대표사진 | 둘 다 | https://help.naver.com/service/5593/contents/15524 · https://help.naver.com/service/5622/contents/15338 | pack.cover · gates 대표사진 정사각형 | 자동(기존) | — | — |
| 26 | 캡션이 제목 반복 금지 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=220736004033 | — | 해당 없음 | 우리 묶음은 캡션을 달지 않는다(order.txt 꼴) | — |
| 27 | 그림 대체텍스트(alt) | 둘 다 | https://searchadvisor.naver.com/guide/content-basic | — | 수동 | 서치어드바이저(웹 문서) 안내뿐, 스마트에디터 ONE·카페 도움말에 alt 입력 칸 안내 없음(조사 확인 범위) | — |
| 28 | 출처·원문 표기 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=224296857688 · https://help.naver.com/service/5593/contents/15532 · https://help.naver.com/service/5622/contents/15251 | pack.write_pkg · blog.write_pkg · elements.py:source_line | 자동 | 출처는 이름으로(본문 맨 주소는 링크 카드 깨짐 — readcheck) | — |
| 29 | 공식 출처 인용·숫자 원문 대조 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=224296857688 · 사장님 12/2 "숫자는 원문 출처 없으면 쓰지 않는다" | storm.official_for · verify.verify(SAFE·RARR) · pack.keep_checked | 자동(기존) | — | — |
| 30 | 출처 없는 인과 주장 | 둘 다 | 사장님 12/3 지시 · SAFE(arXiv 2403.18802) rate | checklist.py:causal | 자동 | 인과 표지가 든 문장을 공식 원문만 지식으로 SAFE 판정 | checklist 지적 → Self-Refine |
| 31 | 블로그 태그 30개 이하 | 블로그 | https://help.naver.com/service/5593/contents/15541 | blog.py:tags · elements.py:tags | 자동 | 30 그대로(naverpost도 [:30]) | — |
| 32 | 태그가 글을 요약 | 블로그 | https://help.naver.com/service/5593/contents/15425 | blog.py:tags · elements.py:tags | 자동 | 태그 후보 중 본문에 있는 말만, 월 검색수(kwvol) 순 | kwvol 검색수가 바뀌면 고르는 태그도 바뀐다 |
| 33 | 카페 태그 | 카페 | https://help.naver.com/service/5622/contents/12240 | elements.py:cafe_no_tags | 자동 | 입력 불가(2026-12-02 공지) → 태그 줄을 안 쓴다 | — |
| 34 | 주제 일관성 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=224296857688 · https://searchadvisor.naver.com/guide/content-basic | aitell.scope_check · checklist.build_query | 자동(기존) | 배당·지수·부동산만(사장님 11/19) | — |
| 35 | 블로그 카테고리 | 블로그 | https://help.naver.com/service/5593/contents/15233 · https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=220760111725 | blog.py:category | 자동 | 지난 블로그 묶음 중 제목이 가까운 글의 카테고리 다수결 | — |
| 36 | 카페 게시판 | 카페 | https://help.naver.com/service/5622/contents/15705 · https://help.naver.com/service/5622/contents/15683 | run.py --board | 자동(기존 인자) | — | — |
| 37 | 카페 말머리·글 양식 | 카페 | https://help.naver.com/service/5622/contents/15706 | — | 해당 없음 | 우리 카페 게시판은 말머리·양식을 쓰지 않는다(order.txt 꼴) | — |
| 38 | 공개·검색 허용 | 둘 다 | https://help.naver.com/service/5593/contents/15420 · https://help.naver.com/service/5622/contents/15212 | naverpost 전체공개 선택 | 자동(기존) | — | — |
| 39 | 예약 발행·발행 시각 | 둘 다 | https://help.naver.com/service/5593/contents/15428 | research/slots.json · naverpost | 사장님 결정 | 빈도·시각은 사장님만(기억) | — |
| 40 | 고정 간격·하루 상한(숫자 비공개) | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=220760111725 · https://help.naver.com/service/5593/contents/20795 · https://help.naver.com/service/5622/contents/855 | naverpost DAY_CAP | 자동(기존) | 블로그 1·카페 6(사장님) | — |
| 41 | 템플릿 대량 생산·자기 중복 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=224335446939 · https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=221570404745 | elements.py:self_dup | 자동 | 지난 같은 매체 묶음과 12자 조각 겹침 — 기준은 발행 글끼리 겹침 최댓값(실측) | — |
| 42 | 충분한 길이 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=223367781299 · github.com/0x8905/naver-blog-automation nblog/gate.py(MIT) | checklist.py · pack.bench(경쟁 글 글자 수) | 자동 | 공식 숫자 없음 → 질의 요구 줄 + 경쟁 글 글자 수 비교(기존 bench) | checklist 점수 기록 |
| 43 | 외부 링크 과다·같은 링크 반복·죽은 링크 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=224296857688 · https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=220748087250 · https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=221849996116 | elements.py:links | 자동 | 같은 주소 2번 이상 지적, 주소마다 응답 확인 | — |
| 44 | 그림 링크 고지 | 둘 다 | https://help.naver.com/service/5626/contents/22928 | — | 해당 없음 | 그림에 링크를 걸지 않는다 | — |
| 45 | 협찬·제휴 고지 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=224296857688 · https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=222115575681 · https://help.naver.com/service/5626/contents/22928 · github.com/0x8905/naver-blog-automation nblog/gate.py(MIT) | elements.py:affiliate | 자동 | nblog "제휴 고지문구 없음" — 쿠팡 등 제휴 주소가 있으면 고지 줄 필수 | — |
| 46 | 내돈내산 컴포넌트 | 블로그 | https://help.naver.com/service/5593/contents/22399 | — | 해당 없음 | 상품 후기 글이 아니다 | — |
| 47 | 생성형 AI 사용 고지 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=223367781299 · work/selfcheck.py 197행 | elements.py:ai_notice · pack.write_pkg · blog.write_pkg | 자동 | "생성형 AI를 활용했다면 해당 사실을 문서에 명시할 것을 권고" — 블로그 지난 고지 줄 꼴 | — |
| 48 | AI 자기소개·허용 외 문자 | 둘 다 | github.com/0x8905/naver-blog-automation nblog/gate.py(MIT) | elements.py:ai_leak | 자동 | AI_LEAK·FOREIGN 정규식 그대로 | — |
| 49 | 기계적으로 만든 티 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=221570404745 | aitell.gate_pkg · checklist.py | 자동(기존) | — | aitell 점수 |
| 50 | 블로그↔카페 같은 글 금지 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=221387860477 · https://help.naver.com/service/5593/contents/9564 · https://help.naver.com/service/5626/contents/11951 · 기억 blog-noindex 9/29 12자 조각 실측 0.00 | elements.py:cross_dup | 자동 | 12자 조각 겹침(출처·고지 줄 뺌), 발행 글 실측 0.00이 기준 | — |
| 51 | 지난 글 갱신 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=224296857688 · https://help.naver.com/service/5626/contents/22929 | 카페: work/cafeedit.py(naverpost edit·editimg, 기존) · 블로그: 없음 | 수동 | 카페는 적용 코드(cafeedit.py — editor 통과 표시 edit-ok 뒤 --apply)가 있지만 갱신할 글 고르기·새 원고 만들기는 이 생성기에 안 이어졌고, 적용은 로그인 편집기라 이번 지시(로그인·발행 금지)로 시험 못 함. 블로그 글 고치기 코드는 없음 | — |
| 52 | 틀린 정보·전화번호·개인정보 | 둘 다 | https://m.blog.naver.com/PostView.naver?blogId=naver_search&logNo=224335446939 · https://help.naver.com/service/5626/contents/22928 | verify.verify · elements.py:pii | 자동 | 전화번호·주민번호 꼴 정규식 | — |
| 53 | 투자 권유 아님 | 둘 다 | 사장님 지시 · work/disclaim.py | pack.DISCLAIM · editgate.disclaim_check | 자동(기존) | — | — |
| 54 | 마무리(한눈에 정리·기준일·출처) | 둘 다 | work/research/samdiv1103·jamwon1001 지난 묶음 꼴 | pack.write_pkg · blog.write_pkg | 자동 | 공식 마무리 꼴은 없음 → 지난 묶음 꼴 | — |
| 55 | 질의별 기준 5개 채점(글 잘 쓰기) | 둘 다 | arXiv 2503.05244 · github.com/X-PLUG/WritingBench(Apache-2.0) | checklist.py | 자동 | 부록 C.5 기준 만들기·C.6 채점 프롬프트 한국어판, 기준마다 따로 채점 후 평균 | checklist.json 점수 → optimize record extra |
| 56 | 예/아니오 점검 항목 | 둘 다 | CheckEval arXiv 2611.04091 | checklist.py:items | 자동 | 기준을 긍정문 예/아니오 항목으로 쪼갠다(부정문은 불일치 5.6배) | 못 지킨 항목 → Self-Refine |
| 57 | 개요 넓히기 | 둘 다 | arXiv 2501.09751 · github.com/zjunlp/OmniThink(MIT) | omnithink.py · run.py ②-2 · blog.py ② | 자동 | MindMap(GenConcept·ExtendConcept, depth 2) → PolishPageOutline | — |
| 58 | 지적받은 곳 고치기 | 둘 다 | Self-Refine arXiv 2303.17651 | pack.refine · run.py ⑧ · blog.py | 자동 | — | 관문·checklist 지적 |
| 59 | 성과 되먹임(카페 조회·댓글, 블로그 공감·댓글·색인) | 둘 다 | https://help.naver.com/service/5622/contents/21851 · https://help.naver.com/service/5622/contents/5064 · https://help.naver.com/service/5626/contents/22924 | feedback.py → optimize.record·decide · daily.py(매일 cycle, --slot 발행 뒤 optimize.link) | 자동 | 카페 ArticleListV2dot1(readCount·commentCount), 블로그 공개 post-list(sympathyCnt·commentCnt) | Thompson 배정·OPRO 새 지시문 |
| 60 | 하루치 지휘(주제 → 카페판·블로그판 → 관문 → 발행) | 둘 다 | work/gen/daily.py 단계 표(12/3) · work/gen/topicfind/out/cafe_topics.json·blog_topics.json | daily.py:main(만들기·대기) · daily.py:slot_main(--slot 칸 발행·빈칸 메우기) | 자동 | topicfind argv를 run.py에 그대로, 칸 시각은 옛 firemap-write(-b) 지시문에서 옮긴 SLOTS, 발행은 naverpost.py 관문 그대로(강제 인자 없음), 메우기는 work/watchdog.py 순서 | 시간 예산 = 지난 기록의 한 편 최대 소요 |
| 61 | 블로그 글별 조회수·검색 유입 | 블로그 | 기억 "조회수·유입경로는 공개 안 됨" | — | 수동 | 글별 조회·유입은 로그인한 통계 화면에만 있다(공개 API 없음), 로그인 금지 | — |

### 세는 법

요소 61개 중 해당 없음·사장님 결정 5개를 빼면 56개가 남는다.

- **코드가 하는 것: 53개.** 자동·자동(기존)·자동(기존 인자)이다.
- **사람 손이 남는 것: 3개.** 아래 표와 같다.

| 요소 | 남는 이유 |
|---|---|
| 그림 대체텍스트(alt) | 서치어드바이저(웹 문서) 안내뿐, 스마트에디터 ONE·카페 도움말에 alt 입력 칸 안내 없음(조사 확인 범위) |
| 지난 글 갱신 | 카페는 적용 코드(cafeedit.py — editor 통과 표시 edit-ok 뒤 --apply)가 있지만 갱신할 글 고르기·새 원고 만들기는 이 생성기에 안 이어졌고, 적용은 로그인 편집기라 이번 지시(로그인·발행 금지)로 시험 못 함. 블로그 글 고치기 코드는 없음 |
| 블로그 글별 조회수·검색 유입 | 글별 조회·유입은 로그인한 통계 화면에만 있다(공개 API 없음), 로그인 금지 |
