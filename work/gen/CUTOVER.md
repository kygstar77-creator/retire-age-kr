# 옛 LLM 직원 → 새 기계(work/gen/daily.py) 대조표 — 2026-12-03

옛 직원 10명의 지시문(`~/.claude/scheduled-tasks/<id>/SKILL.md`)을 다 읽고 실제로 하던 일만 뽑았다.
글로만 된 원칙은 뺐다. 경로는 `work/` 기준이고, 줄 번호는 12/3 커밋 시점 기준이다.

**상태 칸의 뜻**

- **대신함**: 새 기계가 같은 일을 코드로 한다.
- **메움**: 12/3에 이번에 코드로 채웠다. 대부분 `gen/watch.py`이고, daily.py의 마지막 단계 '재기·감시 보고'다.
- **부분**: 일부만 한다. 빠진 부분을 적었다.
- **빠짐**: 대신하는 코드가 없다.
- **폐지**: LLM 직원을 굴리려고 있던 일이다. 기계에는 필요 없다. 이유를 적었다.

롱폼·쇼츠·카페 칸 가운데 `gen/run.py`·`fix.py`·`shorts/*`·`cafe/*` 안의 빈칸은 다른 직원이 고치는 중이다. 여기서는 위치와 상태만 적었다.

## A. 감시·보고 (firemap-watchdog · firemap-report)

| # | 옛 작업 | 하던 일 | 새 기계 위치 | 상태 |
|---|---|---|---|---|
| A1 | watchdog | 카페 발행 빵꾸 감시(칸 시각 + 50분, E-21) | gen/watch.py:136 `naver` — 카페 API로 오늘 우리 글 수를 재고, 지난 칸 수와 비교 | 메움 |
| A2 | watchdog | 블로그 발행 감시 | gen/watch.py:136 `naver` — RSS `published_today`. STOP_blog가 있으면 판단하지 않는다 | 메움 |
| A3 | (요청) | 유튜브 롱폼·쇼츠가 오늘 실제로 올라갔나 | gen/watch.py:87 `youtube` — 채널 업로드 목록 API를 쓴다. 예약은 공개일로 센다. 180초 이하는 쇼츠다. 목표는 slots.json의 cadence·long_every_days·long_anchor | 메움 |
| A4 | watchdog | 로그인 만료 감지(쿠키가 아니라 글쓰기 화면을 연다) | gen/watch.py:68 `login` → naverpost.py:1936 `check` | 메움 |
| A5 | watchdog | 글쓰기 401(IP check) 감지 | naverpost.py:607 `auth_fail_seen`(check가 '로그인됨'을 취소한다) + gen/watch.py:68(6시간 안 표식) | 메움 |
| A6 | report | 로그인 막힘을 텔레그램으로 알림 | naverpost.py:615 `alert_login`. 발행·verify 길목에서도 부른다: naverpost.py:1957 | 메움(길목 알림 추가) |
| A7 | watchdog | 재고(대기 묶음) 세기, 올릴 수 있는데 안 나간 묶음 | gen/watch.py:167 `pending` → `naverpost.py pending` | 메움 |
| A8 | watchdog·report | 빵꾸 메우기·부족분 보충 발행(대기 묶음을 칸 시각에 내보냄) | 코드는 있다: `work/watchdog.py`(메우기 모드). 하지만 새 기계가 부르지 않는다. daily.py는 하루 한 번이라 6칸 시각을 못 맞춘다 | **빠짐** — 칸 시각마다 도는 예약이 필요하다(아래 '끄기 전에' 참고) |
| A9 | watchdog | 멈춘 회차 찾기(beat.py list) | gen/watch.py:54 `stages` — 오늘 daily_<날짜>.json의 막힌 단계와 어제 기록 유무를 본다 | 부분 — daily.py 자체가 안 돌면 이 단계도 안 돈다. 기계 밖 예약이 필요하다 |
| A10 | report | perf.py 12(블로그 색인·카페 조회) 매일 | gen/watch.py:202 `measure` — 오늘 기록이 없을 때만 돌린다. STOP_blog면 건너뛴다(새 글 표본이 없다) | 메움 |
| A11 | report | visitors.py(블로그 방문) 매일 | gen/watch.py:202 `measure` | 메움 |
| A12 | report | 어뷰징 브레이크(mature 색인율 50% 아래 또는 방문 3일 연속 감소) | gen/watch.py:237 `brake` — live면 research/STOP_blog를 만든다. 로그인 막힘·401·대조군 실패·어제 글이 아닌 표본이면 판단하지 않는다 | 메움(보고 문장 → 코드) |
| A13 | report | 얼어붙은 지표 감시(같은 값 이틀) | gen/watch.py:225 `metric` → gen/state/metrics.json. 대상: yt_views_sum, cafe_read_sum50, blog_visitors_total, blog_mature. 구독자 수는 참고로만 본다 | 메움 |
| A14 | report | 오늘 발행 글 실물 대조(verify today) | gen/watch.py:269 `verify` → naverpost.py:1768 `verify_published`(+ :1805 장부 published) | 메움 |
| A15 | report | verify BAD인 카페 글을 같은 번호에 rewrite | gen/watch.py:269(live만) → `naverpost.py rewrite`(:1699 저장 확인) | 메움 |
| A16 | report | 카페 멤버공개 글을 전체공개로 | gen/watch.py:185 `members`(live면 `naverpost.py public`, 회원 자료는 cafe_members.txt로 건너뜀) | 메움 |
| A17 | report | 카페 유입 한 줄(cafeinflow --append) | gen/watch.py:202 `measure`(live만 --append) | 메움 |
| A18 | report | 보고문 파일 + 텔레그램 전송(tgreport sendfile, '전송 완료' 확인) | gen/watch.py:290 `report` → research/reports/<날짜>_gen.txt, live면 `tgreport.py sendfile` | 메움 |
| A19 | report | 기계 단계별 막힘을 보고에 | gen/watch.py:54 `stages` | 메움 |
| A20 | report | 유튜브 비공개로만 쌓인 영상(privacy 기본값 사고) | gen/watch.py:87 — 오늘 올렸는데 예약 없는 비공개를 막힘으로 본다 | 메움 |
| A21 | report | 품질 검증 3편(facts 일치·표 숫자·AI 말) | 만들 때: gen/cafe/gates.py:9 `run`, verify.py(SAFE·RARR). 발행 뒤 표본 재검은 없다 | 부분 |
| A22 | report | audit.py(근거 없는 규칙 실측) | 없음 | 빠짐 |
| A23 | report | 수요조사 갱신(kwvol·kwscan) | gen/topicfind/tfbuild.py:354 `build`(매일, searchad=kwvol) | 대신함 |
| A24 | report | 자가발전(MCP 찾기·정책 변경 확인·도구 수리) | 없음. LLM 판단이 필요한 일이다 | 빠짐 |
| A25 | report | 로드맵 수익 줄(이번 달 목표 대비) | 없음 | 빠짐 |
| A26 | watchdog | 감시 결과 한 줄 기록 | gen/state/watch_<날짜>.json | 메움 |
| A27 | 둘 다 | 맥박 beat.py · 상황판 ArtifactData · today.md · decisions/log · lessons · playbook · backlog · 결재함 | — | 폐지 — LLM 회차를 관리하던 장치다. 기계는 state json과 보고 파일에 남긴다 |
| A28 | report | runs_today.json 보관 · 현황판 갱신 | — | 폐지 — 발행 기록은 카페 API·RSS·유튜브 API로 직접 잰다(A1~A3) |
| A29 | 둘 다 | git pull · 커밋 · 푸시 | 없음 | 폐지 — 동시에 도는 회차들이 인덱스를 공유해서 생긴 결함(firemap-concurrent-git)의 원인이었다. 기계 산출물은 커밋하지 않는다 |

## B. 롱폼 (youtube-loop · video-producer · editor · copywriter · visual-designer · motion-designer)

| # | 옛 작업 | 하던 일 | 새 기계 위치 | 상태 |
|---|---|---|---|---|
| B1 | loop | 주제 3갈래(배당·지수·부동산)만 | gen/topicfind/tfbuild.py:83 `classify` · gen/topics.py | 대신함 |
| B2 | loop·copy | 주제 고르기·검증(검색수·아웃라이어) | tfbuild.py:354 `build`(searchad·트렌드·Thompson) · gen/run.py:119 `s_topics` | 대신함 |
| B3 | loop | 재탕 확인(지난 편과 겹침) | tfbuild.py:341 `recent_yt` · ytlong.py C5 | 부분 — 질문 겹침 비교가 없다 |
| B4 | loop | 경쟁 아웃라이어 분해 → 규칙 | gen/craft/craftloop.py `cycle`·:52 `settle` · craft/outlier.py | 부분 — 첫 90초만 본다 |
| B5 | loop | 실험 판정 → 규칙 승격·되돌림 | gen/optimize.py `cycle`·`decide` | 대신함 |
| B6 | loop | 성과 재기(조회·지속률·CTR) | gen/yt/feedback.py:158 `sync` · gen/retention.py | 대신함 |
| B7 | loop | 편마다 analysis.md · toc_compare · compare 3줄 | 생성 코드 없음. ytlong.py gate가 요구한다 | **빠짐(롱폼 업로드가 막힘)** |
| B8 | loop·PD | research.md 8칸 + 올리기 전 다시 확인 | 롱폼은 생성 코드 없음(카페만 gen/cafe/pack.py) | **빠짐(gate 막힘)** |
| B9 | PD·motion | shot_plan.md(경쟁 장면 4편 이상) | 없음. gen/screen.py `pick_comp`가 기존 틀을 고른다 | **빠짐(gate 막힘)** |
| B10 | 모두 | 대본 숫자를 사실표와 기계 대조 | gen/fix.py `checks`(scriptnum) | 대신함 |
| B11 | editor | AI 티·말 습관(aitell script) | gen/fix.py `checks` ① | 대신함 |
| B12 | editor·copy | 첫 문장 인사 금지(C-37), 답은 2분 안 | gen/fix.py · craft/scriptcheck.py | 대신함 |
| B13 | editor | 대본 편집 서명 script.md.edit.json | 만들지 않는다. lfvoice가 막는다(gen/run.py:279 `s_voice`) | **빠짐(녹음 단계 멈춤)** |
| B14 | editor | 화면 글자 서명(lfrender text → stamp) | 만들지 않는다(gen/run.py:253 `s_screen`은 글자 파일만 씀) | **빠짐(렌더 멈춤)** |
| B15 | editor·copy | 심사 3명 평균 7점 → review.md | 없음. ytlong.py gate가 요구한다 | **빠짐(gate 막힘)** |
| B16 | editor | 이해 시험 understand_test.md | viewer.py 퀴즈(참고)만 있다(gen/run.py:320 `s_viewer`) | **빠짐(gate 막힘)** |
| B17 | PD | 경쟁 1등보다 나은 점(bench_check.md) | 없음. NDX-1 gate가 이 칸으로 막혔다(실측) | **빠짐(gate 막힘)** |
| B18 | loop·PD | §5.2 판단 5문항 answers | 만들지 않는다(gen/run.py:331 `s_meta`의 docstring) | **빠짐(gate 막힘)** |
| B19 | PD | 화면 만들기(변화·출처) | gen/screen.py `make_screen` · gen/run.py:253 | 대신함(기존 틀을 다시 씀) |
| B20 | PD | 목소리 Chirp 3 HD·한결같음 | gen/run.py:279 `s_voice`(make+check) | 부분 — retake가 없다 |
| B21 | PD·motion | 렌더 한 번에 하나(renderlock, 75면 다음) | gen/run.py:303 `s_render` · shorts/make.py `render_cut` | 대신함 |
| B22 | PD | 렌더본 화면·소리 관문(실사·컷·쉿소리·음량) | ytlong.py gate · ytupload.py 관문 | 대신함 |
| B23 | PD | 대표 프레임 눈 검사 | gen/run.py:320 `s_viewer`(viewer.py) | 대신함 |
| B24 | PD | 경쟁 상위 3편 대비 점수표 | viewer.py `--rival`이 있지만 run.py가 붙이지 않는다 | 빠짐 |
| B25 | copy | 제목 검사(100자·숫자·BANNED·C-38·원문 숫자) | gen/yt/meta.py:147 `title_problems` · :170 `fact_check` | 대신함 |
| B26 | copy | 썸네일·제목에 결론 숫자 금지(C-36) | gen/yt/meta.py:170 `fact_check`(12/3에 C-36 판정 추가, 걸린 후보는 뺀다) | 메움(LLM 판정, LLM이 실패하면 통과) |
| B27 | copy·visual | 썸네일(꼴·폭·412/168) · 경쟁 5장 짝 비교 C-39 | gen/yt/thumb.py · meta.py `thumbs_c39` · yt/pair.py | 대신함 |
| B28 | copy | 썸네일 1초 시험(심사 3명) · 대비 3:1(C-13) | 없음 | 빠짐 |
| B29 | copy | 공개 뒤 CTR이 낮으면 2위 제목으로 교체 · 썸네일 교체 | 없음(A/B는 Studio 수동, COVERAGE.md) | 빠짐 |
| B30 | loop·PD | 설명란·태그·챕터·자막·재생목록·합성 표시 | gen/yt/meta.py `build` · `apply_after_upload` | 대신함(최종 화면·카드는 API 없음) |
| B31 | loop·PD | 예약 공개(11:30 칸 publishAt) | gen/yt/meta.py `slot_of`. G-편을 slots.json 롱폼 칸에 넣는 코드가 없다 | **빠짐(gate '예약 시각 없음')** |
| B32 | loop·PD | ytlong gate 통과 뒤 업로드·thumbnails.set·기록 | gen/run.py:353 `s_upload` → ytlong.py `up` | 대신함. 단 gate CLI가 막혀도 0을 내던 결함을 12/3에 고침(ytlong.py:411) |
| B33 | loop·PD | 유튜브 정지 스위치 STOP_youtube | ytlong.py:347(`up`) · ytupload.py:34(`upload`) | 메움(12/3) |
| B34 | PD | 첫 댓글 게시·고정 | 글만 쓴다(meta.py `gen_first_comment`). 게시 호출이 없다 | 빠짐 |
| B35 | loop·PD | 쿠팡 파트너스(4편 중 1편) | 관문만 있다(ytupload.py:36). 상품을 붙이는 코드가 없다 | 빠짐 |
| B36 | loop·PD | 롱폼 1편 = 카페 긴 글 1편(짝 글·링크) | 없음. 카페 주제를 따로 고른다 | 빠짐 |
| B37 | loop | 대본 비축 2편 | 없음 | 빠짐 |
| B38 | loop | 카페 운영 지표·경쟁 카페·대문·오픈채팅 점검 | 없음 | 빠짐 |
| B39 | loop | 채널 꾸미기·주간 정책 갱신·월간 사업 점검·수익 진행표 | 없음 | 빠짐(LLM 판단) |
| B40 | editor | 공개 글 전수 점검 sweep · 사전(aitell_dict) 키우기 | 없음 | 빠짐 |
| B41 | editor | 제미나이 반론(second_opinion) | 없음 | 빠짐 |
| B42 | copy | 가상 인물 금지 | 사실표 밖 인물 발언만 잡는다(gen/fix.py) | 부분 |
| B43 | motion | 편마다 새 모션 부품·반복 틀 피하기 | gen/screen.py `pick_comp`가 늘 가장 최근 tsx를 고른다 | 빠짐 |
| B44 | visual | 채널 프로필·배너·쇼츠 표지 | 없음 | 빠짐 |
| B45 | PD | 공개 3일 지난 재료 정리(vidclean) | 새 기계가 부르지 않는다 | 빠짐 |
| B46 | loop | 사이트 빌드·배포 | 없음(gen 밖의 일) | 빠짐 |

## C. 쇼츠 (video-producer · copywriter · visual-designer)

| # | 옛 작업 | 하던 일 | 새 기계 위치 | 상태 |
|---|---|---|---|---|
| C1 | PD | 롱폼 잘라 쇼츠 | gen/shorts/make.py:649 `auto` | 대신함(한 번에 1편) |
| C2 | PD | 쇼츠 관문(aitell·자리표시자·안전 영역·A-49·bgcheck·음량) | make.py:545 `gates` · ytupload.py `upload` | 대신함 |
| C3 | PD | 하루 1편 19:20 예약 + slots.json 칸 | make.py:599 `upload_stage` · :632 `slot_stage` | 대신함 |
| C4 | PD | 쇼츠 하루 한도(shortsdaily.gate) | 새 기계가 부르지 않는다 | 빠짐 — shorts 담당 몫. 12/3에는 정지 스위치만 길목(ytupload.py:34)에 넣었다 |
| C5 | copy | 쇼츠 제목 35자·숫자 1~2 | make.py `meta`(질문 + #shorts) | 부분 — 길이 검사가 없다 |
| C6 | copy·visual | 쇼츠마다 경쟁 5편 비교 compete.md | 없음 | 빠짐 |
| C7 | PD | 쇼츠 1편 = 카페 짧은 글 1편 | 없음 | 빠짐 |
| C8 | (감시) | 오늘 쇼츠가 실제로 올라갔나 | gen/watch.py:87(A3) | 메움 |

## D. 카페·블로그 (firemap-write · firemap-write-b)

| # | 옛 작업 | 하던 일 | 새 기계 위치 | 상태 |
|---|---|---|---|---|
| D1 | write | 주제·대상 고르기(검색수·트렌드·겹침 피하기) | gen/topicfind/tfbuild.py:319 `allocate` · :354 `build` | 대신함 |
| D2 | write | 새 자료조사·공식 API 숫자 | gen/cafe/storm.py `research` · gen/cafe/rm.py | 부분 — finlife·국토부 실거래·뉴스가 없다 |
| D3 | write | 사실표 밖 숫자 빼기·교차검증 | gen/cafe/verify.py `verify` · pack.py | 대신함 |
| D4 | write | AI 티·읽기 검사·틀(aitell gate_pkg·readcheck) | gen/cafe/gates.py:9 `run` | 대신함 |
| D5 | write | 구어 아닌 말(aitell spoken) | gate에 안 들어간다 | 빠짐 |
| D6 | write | 이미지·대표사진 정사각형·게시판·태그·면책·쿠팡 금지 | gen/cafe/pack.py · blog.py · naverpost.py `post_cafe`·`post_blog` | 대신함 |
| D7 | write·write-b | bench.md(경쟁 3편)·이해 시험·research.md·올리기 전 확인 | gen/cafe/pack.py `bench`·`understand`·`research_md` · gates.py | 대신함(만들 때). naverpost 발행 길목은 pending_block에서만 본다 |
| D8 | write | 블로그↔카페 같은 글 금지·같은 대상 하루 2번 금지 | elements.py `cross_dup` · naverpost.py:540 `same_subject_today` · :641 `already_up` | 대신함 |
| D9 | write | 하루 상한(카페 6·블로그 1)·간격 120분·jitter·새벽 블로그 금지 | naverpost.py:1089 `DAY_CAP` · :1141 `day_guard` · :1189 `rate_guard` · :1155 `jitter` · :828 | 대신함 |
| D10 | write | 카페 코너는 제 시각에(slot.txt) | gen/cafe/pack.py:301이 다음 날 칸 시각을 적는다(tfbuild.py:374). gen/cafe/daily.py:84 `publish`는 곧바로 naverpost를 부르고, naverpost.py:1396 `post_cafe`가 'early'로 거부한다. 칸 시각에 다시 내는 코드가 없다 | **빠짐(결함, cafe 담당)** — A7이 막힘으로 잡는다 |
| D11 | write | 대기 묶음을 오래된 순으로 발행 | 없음(A8과 같다) | **빠짐** |
| D12 | write | 발행 뒤 verify·BAD면 rewrite·장부 published | gen/watch.py:269(A14·A15) | 메움 |
| D13 | write | 로그인 확인·만료면 알림 | gen/watch.py:68 · naverpost.py:1957 | 메움 |
| D14 | write | STOP 스위치 | naverpost.py:1134 `stop_flag` · gen/cafe/daily.py:154 | 대신함 |
| D15 | write | 성과 규칙(textloop) | gen/cafe/feedback.py `cycle` → optimize | 대신함 |
| D16 | write | 편성 시리즈·형식 4종 로테이션 | tfbuild Thompson+MMR | 부분 — 시리즈·형식이 없다 |
| D17 | write | 제목 실측 모양(titlestudy) | gen/cafe/run.py 후보 5개 | 부분 |
| D18 | write | 끝 'AI 작성' 표기 빼기(10/11) | gen/cafe/pack.py가 넣는다(AI_NOTE) | 어긋남 — 12/3 근거로 넣는 쪽을 택했다. 사장님 판단이 필요하다 |
| D19 | write | 글마다 관련 유튜브 영상 한 줄·짝 글 | 없음 | 빠짐 |
| D20 | write | 회원 댓글 답글 초안(cafecomments) | 없음 | 빠짐 |
| D21 | write | 사진 비교 '못함'이면 다시 만들기 | pack.py가 판정만 한다 | 부분 |
| D22 | write | 칸 만들기(slotfill)·비축분 유지 | 없음 | 빠짐 |
| D23 | write | 발행 timeout 1800초 vs jitter(최대 52분)+잠금 15분+간격 25분 | gen/cafe/daily.py:92 `run_one(..., 1800)` | 결함(cafe 담당) — naverpost.py:1155의 주석이 바깥 timeout 60분 이상을 요구한다 |

## 셈

| 묶음 | 줄 | 대신함 | 메움(12/3) | 부분 | 빠짐 | 폐지 |
|---|---|---|---|---|---|---|
| A 감시·보고 | 29 | 1 | 19 | 3 | 3 | 3 |
| B 롱폼 | 46 | 14 | 2 | 7 | 23 | 0 |
| C 쇼츠 | 8 | 3 | 1 | 1 | 3 | 0 |
| D 카페·블로그 | 23 | 10 | 2 | 5 | 6 | 0 |
| 합계 | 106 | 28 | 24 | 16 | 35 | 3 |

- A6·B32는 '대신함'에 길목 수정을 더한 것이라 '메움'으로 셌다.
- D18(어긋남)과 D23(결함)은 '빠짐'으로 셌다.
- 남은 빠짐 35칸 가운데 롱폼 업로드를 실제로 막는 것은 B7·B8·B9·B13~B18·B31, 10칸이다. 모두 gen/run.py 담당 몫이다.

## 끄기 전에 — 옛 예약 작업

| 작업 | 지금 끄면 | 이유 |
|---|---|---|
| firemap-report | 꺼도 됨 | A10~A19가 watch.py에 있다. 단 daily.py가 하루 한 번 --live로 돌아야 한다 |
| firemap-watchdog | 아직 안 됨 | 로그인 감시(A4)는 대신한다. 그런데 칸 시각 메우기(A8)는 work/watchdog.py를 칸마다 부르는 예약이 있어야 한다 |
| firemap-write · write-b | 아직 안 됨 | 새 기계가 만든 카페 묶음은 다음 날 칸 시각이라 바로 거부된다(D10). 지금은 이 둘(pending → cafe)만 칸 시각에 내보낸다 |
| firemap-youtube-loop · video-producer · editor · copywriter · visual-designer · motion-designer | 롱폼은 아직 안 됨 | 새 기계의 롱폼은 서명 2개(B13·B14)와 gate 파일 7종(B7·B8·B9·B15~B18), 예약 칸(B31)이 없어 공개까지 못 간다. 쇼츠는 새 기계로 됨(C1~C3) |
| (공통) | — | daily.py를 부르는 예약이 저장소에 없다. 기계를 하루 한 번 부르는 예약을 먼저 걸어야 한다 |
