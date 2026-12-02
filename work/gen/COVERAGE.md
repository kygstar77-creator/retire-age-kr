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
