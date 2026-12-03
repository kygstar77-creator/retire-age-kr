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
| A8 | watchdog·report | 빵꾸 메우기·부족분 보충 발행(대기 묶음을 칸 시각에 내보냄) | gen/watch.py:293 `fill` — daily.py가 watch를 부를 때 work/watchdog.py(--live면 메우기, 시험이면 --check). STOP_<매체>·상한·간격은 watchdog 안에서 그대로 | 부분(12/3) — 하루 한 번만 돈다. 칸 시각마다 부르는 예약은 사장님 몫(이식 작업은 예약을 만들지 않음) |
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
| A21 | report | 품질 검증 3편(facts 일치·표 숫자·AI 말) | gen/legacy/ops.py `postcheck`(옛 report 5단계 (a) 본문 숫자↔facts.txt·research.md (b) 표 이미지 숫자↔본문 (d) AI 말 4개, 오늘 발행 마지막 3편) ← gen/watch.py:324 `legacy_ops` | 부분(12/3) — (c) 표 글자 겹침은 눈 판정이라 안 함 |
| A22 | report | audit.py(근거 없는 규칙 실측) | gen/legacy/ops.py `audit` — registry.md에서 근거 종류 '근거 없음'·'자체'·빈칸이고 '뺌'이 아닌 줄을 매일 보고(12/3 15개) ← watch.py:324 | 메움(12/3) |
| A23 | report | 수요조사 갱신(kwvol·kwscan) | gen/topicfind/tfbuild.py:354 `build`(매일, searchad=kwvol) | 대신함 |
| A24 | report | 자가발전(MCP 찾기·정책 변경 확인·도구 수리) | 없음. LLM 판단이 필요한 일이다 | 빠짐 — LLM 판단(MCP 찾기·정책 변경 읽기)이라 코드로 옮기지 않음 |
| A25 | report | 로드맵 수익 줄(이번 달 목표 대비) | gen/legacy/ops.py `revenue` — roadmap.md 이번 달 목표(회의 줄 '(N만×d/n)' 있으면 그 값)·일할·실적 줄 ← watch.py:324 | 메움(12/3) |
| A26 | watchdog | 감시 결과 한 줄 기록 | gen/state/watch_<날짜>.json | 메움 |
| A27 | 둘 다 | 맥박 beat.py · 상황판 ArtifactData · today.md · decisions/log · lessons · playbook · backlog · 결재함 | — | 폐지 — LLM 회차를 관리하던 장치다. 기계는 state json과 보고 파일에 남긴다 |
| A28 | report | runs_today.json 보관 · 현황판 갱신 | — | 폐지 — 발행 기록은 카페 API·RSS·유튜브 API로 직접 잰다(A1~A3) |
| A29 | 둘 다 | git pull · 커밋 · 푸시 | 없음 | 폐지 — 동시에 도는 회차들이 인덱스를 공유해서 생긴 결함(firemap-concurrent-git)의 원인이었다. 기계 산출물은 커밋하지 않는다 |

## B. 롱폼 (youtube-loop · video-producer · editor · copywriter · visual-designer · motion-designer)

| # | 옛 작업 | 하던 일 | 새 기계 위치 | 상태 |
|---|---|---|---|---|
| B1 | loop | 주제 3갈래(배당·지수·부동산)만 | gen/topicfind/tfbuild.py:83 `classify` · gen/topics.py | 대신함 |
| B2 | loop·copy | 주제 고르기·검증(검색수·아웃라이어) | tfbuild.py:354 `build`(searchad·트렌드·Thompson) · gen/run.py:119 `s_topics` | 대신함 |
| B3 | loop | 재탕 확인(지난 편과 겹침) | topicfind/tfbuild.py:327 `allocate(past=)` + :355 `past_yt_titles` — 최근 topics.DAYS일 우리 롱폼 제목을 MMR 겹침 비교에 넣음(DIVERSITY 그대로, 새 문턱 없음) · tfbuild.py `recent_yt` · ytlong.py C5 | 메움(12/3) |
| B4 | loop | 경쟁 아웃라이어 분해 → 규칙 | gen/craft/craftloop.py `cycle`·`settle` · craft/outlier.py · craft/features.py 제목 3특징(C-27 글자 수·C-28 숫자·C-29 물음 끝) → yt_title 후보 | 부분 — 제목은 12/3 보탰다. 대본은 아직 첫 90초만 본다 |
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
| B20 | PD | 목소리 Chirp 3 HD·한결같음 | gen/run.py `s_voice` — lfvoice check 처방대로 retake --takes 3·--nat·pause_v 2를 최대 3바퀴(롱폼 담당이 넣음) | 대신함 |
| B21 | PD·motion | 렌더 한 번에 하나(renderlock, 75면 다음) | gen/run.py:303 `s_render` · shorts/make.py `render_cut` | 대신함 |
| B22 | PD | 렌더본 화면·소리 관문(실사·컷·쉿소리·음량) | ytlong.py gate · ytupload.py 관문 | 대신함 |
| B23 | PD | 대표 프레임 눈 검사 | gen/run.py:320 `s_viewer`(viewer.py) | 대신함 |
| B24 | PD | 경쟁 상위 3편 대비 점수표 | gen/legacy/rival.py `args(ep)` — 경쟁 목록(yt/cache/<편>/comp.json) 1위 id → viewer.py `--rival`. 붙일 곳: gen/run.py `s_viewer`(롱폼 담당 한 줄) | 부분 — 함수만 있음, run.py 한 줄 대기 |
| B25 | copy | 제목 검사(100자·숫자·BANNED·C-38·원문 숫자) | gen/yt/meta.py:147 `title_problems` · :170 `fact_check` | 대신함 |
| B26 | copy | 썸네일·제목에 결론 숫자 금지(C-36) | gen/yt/meta.py:170 `fact_check`(12/3에 C-36 판정 추가, 걸린 후보는 뺀다) | 메움(LLM 판정, LLM이 실패하면 통과) |
| B27 | copy·visual | 썸네일(꼴·폭·412/168) · 경쟁 5장 짝 비교 C-39 | gen/yt/thumb.py · meta.py `thumbs_c39` · yt/pair.py | 대신함 |
| B28 | copy | 썸네일 1초 시험(심사 3명) · 대비 3:1(C-13) | gen/yt/thumb.py:34 `contrast` — 글자 둘레 5px 평균 휘도 대 글자색 WCAG 대비, 3:1 미만이면 problems(meta.py가 그 후보를 뺀다). 시험: 테두리 있음 6.29~19.68:1, 테두리 0이면 1.76:1로 걸림 | 부분 — 대비 3:1(C-13)은 메움. 1초 시험(심사 3명)은 사람 몫 |
| B29 | copy | 공개 뒤 CTR이 낮으면 2위 제목으로 교체 · 썸네일 교체 | gen/yt/swap.py ← gen/watch.py:319 `swap` — E-19 공개 72시간 뒤, thumbpair.py title이 경쟁 상위 5 판에서 2번 다 이기면 meta_gen title_variants 다음 후보로 videos.update·다시 읽어 확인. E-20 7일 판정(노출 전·후 각 2,200 미만이면 '판단 못 함'). 썸네일 교체는 Studio(C-25) | 메움(12/3) |
| B30 | loop·PD | 설명란·태그·챕터·자막·재생목록·합성 표시 | gen/yt/meta.py `build` · `apply_after_upload` | 대신함(최종 화면·카드는 API 없음) |
| B31 | loop·PD | 예약 공개(11:30 칸 publishAt) | gen/yt/meta.py `slot_of`. G-편을 slots.json 롱폼 칸에 넣는 코드가 없다 | **빠짐(gate '예약 시각 없음')** |
| B32 | loop·PD | ytlong gate 통과 뒤 업로드·thumbnails.set·기록 | gen/run.py:353 `s_upload` → ytlong.py `up` | 대신함. 단 gate CLI가 막혀도 0을 내던 결함을 12/3에 고침(ytlong.py:411) |
| B33 | loop·PD | 유튜브 정지 스위치 STOP_youtube | ytlong.py:347(`up`) · ytupload.py:34(`upload`) | 메움(12/3) |
| B34 | PD | 첫 댓글 게시·고정 | gen/watch.py:302 `comment` — yt/out/<편>/first_comment.txt를 공개된 편에 work/ytcomment.py post(공개 확인·한 편 한 번·같은 문장 금지는 그 안에서). meta_gen 숫자 대조 실패면 안 담. 고정은 API 없음 | 메움(12/3) |
| B35 | loop·PD | 쿠팡 파트너스(4편 중 1편) | 관문만 있다(ytupload.py:36). 상품을 붙이는 코드가 없다 | 빠짐 — 쿠팡 상품 고르기는 수익화 담당 판단(관문만 ytupload.py:36) |
| B36 | loop·PD | 롱폼 1편 = 카페 긴 글 1편(짝 글·링크) | gen/legacy/pairs.py `pair_topics` — 최근 공개 롱폼 제목을 카페 주제 후보로. 붙일 곳: gen/cafe/daily.py(카페 담당 한 줄) | 부분 — 함수만 있음, cafe 한 줄 대기 |
| B37 | loop | 대본 비축 2편 | 없음 | 빠짐 |
| B38 | loop | 카페 운영 지표·경쟁 카페·대문·오픈채팅 점검 | gen/legacy/ops.py `cafeops` — cafecomments.todo(운영자가 안 답한 회원 글·댓글)·CafeGateInfo 멤버 수 ← watch.py:324 | 부분 — 운영 지표·답할 것 보고. 경쟁 카페·대문·오픈채팅 점검은 없다 |
| B39 | loop | 채널 꾸미기·주간 정책 갱신·월간 사업 점검·수익 진행표 | gen/legacy/ops.py `ypp` — 구독 1,000·12개월 롱폼 시청 4,000시간 진행(ytanalytics creatorContentType) ← watch.py:324 | 부분 — 수익 진행표만. 채널 꾸미기·정책 갱신은 LLM 판단 |
| B40 | editor | 공개 글 전수 점검 sweep · 사전(aitell_dict) 키우기 | gen/legacy/ops.py `postcheck` — 발행 뒤 표본 3편 재검(A21과 같음) | 부분 — 전수 sweep·사전 키우기는 없다 |
| B41 | editor | 제미나이 반론(second_opinion) | 없음 | 빠짐 — 제미나이 반론은 LLM 몫 |
| B42 | copy | 가상 인물 금지 | gen/legacy/cafecheck.py `persona_msgs`(옛 SKILL 10/21 가상 인물: '○○ 씨'·가상 부부·이름(나이)·나이+직업). 붙일 곳: gen/fix.py(롱폼 담당 한 줄)·cafe/gates.py `run`(카페 담당 한 줄). 지난 카페 묶음 153개에서 오탐 0 | 부분 — 함수만 있음, 두 곳 한 줄 대기 |
| B43 | motion | 편마다 새 모션 부품·반복 틀 피하기 | gen/legacy/motion.py `pick_comp` — 덮는 종류·props 같은 tsx끼리 지난 편 것을 빼고 optimize `yt_motion` Thompson(롱폼 대본 점수와 같은 실지표)이 고름. 붙일 곳: gen/screen.py `make_screen`(한 줄) | 부분 — 함수만 있음, screen.py 한 줄 대기 |
| B44 | visual | 채널 프로필·배너·쇼츠 표지 | 없음 | 빠짐 — 사람 몫(채널 화면은 그림 판단) |
| B45 | PD | 공개 3일 지난 재료 정리(vidclean) | work/pc_health.ps1:39 — Windows 'PC건강감시' 예약이 vidclean.py --apply를 돌린다(gen 밖) | 대신함 |
| B46 | loop | 사이트 빌드·배포 | 없음(gen 밖의 일) | 빠짐 — gen 밖(사이트 저장소 일) |

## C. 쇼츠 (video-producer · copywriter · visual-designer)

| # | 옛 작업 | 하던 일 | 새 기계 위치 | 상태 |
|---|---|---|---|---|
| C1 | PD | 롱폼 잘라 쇼츠 | gen/shorts/make.py:649 `auto` | 대신함(한 번에 1편) |
| C2 | PD | 쇼츠 관문(aitell·자리표시자·안전 영역·A-49·bgcheck·음량) | make.py:545 `gates` · ytupload.py `upload` | 대신함 |
| C3 | PD | 하루 1편 19:20 예약 + slots.json 칸 | make.py:599 `upload_stage` · :632 `slot_stage` | 대신함 |
| C4 | PD | 쇼츠 하루 한도(shortsdaily.gate) | 새 기계가 부르지 않는다 | 빠짐 — shorts 담당 몫. 12/3에는 정지 스위치만 길목(ytupload.py:34)에 넣었다 |
| C5 | copy | 쇼츠 제목 35자·숫자 1~2 | gen/legacy/shorts.py `title_check`(해시태그 빼고 35자 이하·숫자 1~2, video-producer SKILL 202행). 붙일 곳: gen/shorts/make.py `meta`(쇼츠 담당 한 줄) | 부분 — 함수만 있음, make.py 한 줄 대기 |
| C6 | copy·visual | 쇼츠마다 경쟁 5편 비교 compete.md | gen/legacy/shorts.py `compete` — 최근 30일 경쟁 쇼츠 상위 5편(조회·길이·제목, yt/cache에만), 5편 미만이면 만들지 않음. 붙일 곳: gen/shorts/make.py(한 줄) | 부분 — 숫자 부분만. '잘된 이유 3개'는 LLM 몫, make.py 한 줄 대기 |
| C7 | PD | 쇼츠 1편 = 카페 짧은 글 1편 | gen/legacy/pairs.py `pair_topics`·`video_line`(B36·D19와 같은 함수) | 부분 — 카페 한 줄 대기 |
| C8 | (감시) | 오늘 쇼츠가 실제로 올라갔나 | gen/watch.py:87(A3) | 메움 |

## D. 카페·블로그 (firemap-write · firemap-write-b)

| # | 옛 작업 | 하던 일 | 새 기계 위치 | 상태 |
|---|---|---|---|---|
| D1 | write | 주제·대상 고르기(검색수·트렌드·겹침 피하기) | gen/topicfind/tfbuild.py:319 `allocate` · :354 `build` | 대신함 |
| D2 | write | 새 자료조사·공식 API 숫자 | gen/legacy/research_src.py `add_sources` — finlife 주담대·전세대출 은행별 금리(중앙값은 파이어맵 계산 표시)·국토부 서울 구별 지난달 아파트 실거래. 붙일 곳: gen/cafe/storm.py `official_for`(카페 담당 한 줄) | 부분 — 함수만 있음. 뉴스는 아직 |
| D3 | write | 사실표 밖 숫자 빼기·교차검증 | gen/cafe/verify.py `verify` · pack.py | 대신함 |
| D4 | write | AI 티·읽기 검사·틀(aitell gate_pkg·readcheck) | gen/cafe/gates.py:9 `run` | 대신함 |
| D5 | write | 구어 아닌 말(aitell spoken) | gen/legacy/cafecheck.py `spoken_msgs`(aitell.spoken_check) · `check(pkg)`. 붙일 곳: gen/cafe/gates.py `run`(한 줄) | 부분 — 함수만 있음, gates.py 한 줄 대기 |
| D6 | write | 이미지·대표사진 정사각형·게시판·태그·면책·쿠팡 금지 | gen/cafe/pack.py · blog.py · naverpost.py `post_cafe`·`post_blog` | 대신함 |
| D7 | write·write-b | bench.md(경쟁 3편)·이해 시험·research.md·올리기 전 확인 | gen/cafe/pack.py `bench`·`understand`·`research_md` · gates.py | 대신함(만들 때). naverpost 발행 길목은 pending_block에서만 본다 |
| D8 | write | 블로그↔카페 같은 글 금지·같은 대상 하루 2번 금지 | elements.py `cross_dup` · naverpost.py:540 `same_subject_today` · :641 `already_up` | 대신함 |
| D9 | write | 하루 상한(카페 6·블로그 1)·간격 120분·jitter·새벽 블로그 금지 | naverpost.py:1089 `DAY_CAP` · :1141 `day_guard` · :1189 `rate_guard` · :1155 `jitter` · :828 | 대신함 |
| D10 | write | 카페 코너는 제 시각에(slot.txt) | gen/cafe/pack.py:301이 다음 날 칸 시각을 적는다(tfbuild.py:374). gen/cafe/daily.py:84 `publish`는 곧바로 naverpost를 부르고, naverpost.py:1396 `post_cafe`가 'early'로 거부한다. 칸 시각에 다시 내는 코드가 없다 | **빠짐(결함, cafe 담당)** — A7이 막힘으로 잡는다 |
| D11 | write | 대기 묶음을 오래된 순으로 발행 | gen/cafe/daily.py `slot_main` — 칸 시각에 대기 묶음을 내보내는 코드는 있다. A8 watch `fill`(watchdog)도 오래된 묶음부터 메운다 | 부분 — 칸 시각 예약이 없다(사장님 몫) |
| D12 | write | 발행 뒤 verify·BAD면 rewrite·장부 published | gen/watch.py:269(A14·A15) | 메움 |
| D13 | write | 로그인 확인·만료면 알림 | gen/watch.py:68 · naverpost.py:1957 | 메움 |
| D14 | write | STOP 스위치 | naverpost.py:1134 `stop_flag` · gen/cafe/daily.py:154 | 대신함 |
| D15 | write | 성과 규칙(textloop) | gen/cafe/feedback.py `cycle` → optimize | 대신함 |
| D16 | write | 편성 시리즈·형식 4종 로테이션 | gen/legacy/variants.py `form_for` — 옛 pick.py 형식 4종 중 '오늘 가장 덜 쓴 것' 안에서 optimize `cafe_form` Thompson(카페 조회 실지표)이 고름. 붙일 곳: gen/cafe/run.py(한 줄 `cafe_text`) | 부분 — 함수만 있음, cafe/run.py 한 줄 대기. 시리즈 편성표는 없다 |
| D17 | write | 제목 실측 모양(titlestudy) | gen/legacy/variants.py `title_end_for` — 명사 끝(titlerule.md) / 물음 끝을 optimize `cafe_title_end` Thompson이 고름(옛 실측이 시기마다 뒤집힘: 물음 1.74배→0.81배) | 부분 — 함수만 있음, cafe/run.py 한 줄 대기 |
| D18 | write | 끝 'AI 작성' 표기 빼기(10/11) | gen/cafe/pack.py가 넣는다(AI_NOTE) | 어긋남 — 12/3 근거로 넣는 쪽을 택했다. 사장님 판단이 필요하다 |
| D19 | write | 글마다 관련 유튜브 영상 한 줄·짝 글 | gen/legacy/pairs.py `video_line` — 글 제목과 주제 낱말이 겹치는 우리 공개 영상(롱폼 우선) 한 줄, 같은 영상 하루 3번까지(D-16). 붙일 곳: gen/cafe/pack.py(한 줄) | 부분 — 함수만 있음, pack.py 한 줄 대기 |
| D20 | write | 회원 댓글 답글 초안(cafecomments) | gen/legacy/ops.py `cafeops` — 답할 회원 글·댓글 수 보고 ← watch.py:324 | 부분 — 초안은 LLM 몫이라 안 씀 |
| D21 | write | 사진 비교 '못함'이면 다시 만들기 | pack.py가 판정만 한다 | 부분 |
| D22 | write | 칸 만들기(slotfill)·비축분 유지 | 없음 | 폐지 — 12/2 사장님이 slotfill 코드를 막음(firemap-org-content-only) |
| D23 | write | 발행 timeout 1800초 vs jitter(최대 52분)+잠금 15분+간격 25분 | gen/cafe/daily.py:92 `run_one(..., 1800)` | 결함(cafe 담당) — naverpost.py:1155의 주석이 바깥 timeout 60분 이상을 요구한다 |

## 셈

| 묶음 | 줄 | 대신함 | 메움(12/3) | 부분 | 빠짐 | 폐지 |
|---|---|---|---|---|---|---|
| A 감시·보고 | 29 | 1 | 21 | 3 | 1 | 3 |
| B 롱폼 | 46 | 17 | 5 | 9 | 15 | 0 |
| C 쇼츠 | 8 | 3 | 1 | 3 | 1 | 0 |
| D 카페·블로그 | 23 | 9 | 2 | 8 | 3 | 1 |
| 합계 | 106 | 30 | 29 | 23 | 20 | 4 |

- A6·B32는 '대신함'에 길목 수정을 더한 것이라 '메움'으로 셌다.
- D18(어긋남)과 D23(결함)은 '빠짐'으로 셌다. 셈은 상태 칸 첫 낱말로 했다(12/3 legacy 이식 뒤 다시 셈).
- 남은 빠짐 20칸: 롱폼 담당 몫 B7·B8·B9·B13~B18·B31·B37(12칸), shorts 담당 C4, cafe 담당 D10·D23, 사장님 판단 D18, LLM·사람 몫 A24·B41·B44, gen 밖 B46, 수익화 판단 B35.
- 부분 23칸 가운데 12칸(B24·B36·B42·B43·C5·C6·C7·D2·D5·D16·D17·D19)은 함수가 gen/legacy/에 있고 담당 파일에 한 줄만 붙이면 된다(아래).

## legacy 이식(12/3) — 담당 파일에 붙일 한 줄

| 붙일 곳 | 한 줄 | 줄 |
|---|---|---|
| gen/run.py `s_viewer` | viewer.py 인자 목록 끝에 `+ __import__('legacy.rival', fromlist=['x']).args(ep)` | B24 |
| gen/screen.py `make_screen` | `comp = __import__('legacy.motion', fromlist=['x']).pick_comp(os.path.basename(os.path.normpath(d)), allk)` | B43 |
| gen/fix.py(가상 인물 검사 곁) | `out += [('가상 인물 (옛 SKILL 10/21)', m) for m in __import__('legacy.cafecheck', fromlist=['x']).persona_msgs(open(md, encoding='utf-8').read())]` | B42 |
| gen/cafe/gates.py `run`(return 앞) | `add('legacy.cafecheck(구어·가상 인물)', __import__('legacy.cafecheck', fromlist=['x']).check(pkg))` | D5·B42 |
| gen/cafe/run.py(`instruction_for('cafe_post', …)` 바로 뒤) | `inst = (inst or '') + __import__('legacy.variants', fromlist=['x']).cafe_text(a.item)` | D16·D17 |
| gen/cafe/pack.py(본문 끝) | `__import__('legacy.pairs', fromlist=['x']).video_line(title)` 줄을 본문에 덧붙임 | D19 |
| gen/cafe/daily.py(주제 고른 뒤) | `items = __import__('legacy.pairs', fromlist=['x']).pair_topics() + items` | B36·C7 |
| gen/cafe/storm.py `official_for`(return 앞) | `__import__('legacy.research_src', fromlist=['x']).add_sources(o, text, item.get('scope'))` | D2 |
| gen/shorts/make.py `meta`(제목 정한 뒤) | `bad = __import__('legacy.shorts', fromlist=['x']).title_check(title)` → 있으면 RuntimeError | C5 |
| gen/shorts/make.py(재료 고른 직후) | `ok, why = __import__('legacy.shorts', fromlist=['x']).compete(name, query)` → not ok면 RuntimeError | C6 |

## 끄기 전에 — 옛 예약 작업

| 작업 | 지금 끄면 | 이유 |
|---|---|---|
| firemap-report | 꺼도 됨 | A10~A19가 watch.py에 있다. 단 daily.py가 하루 한 번 --live로 돌아야 한다 |
| firemap-watchdog | 아직 안 됨 | 로그인 감시(A4)는 대신한다. 칸 메우기(A8)는 12/3부터 watch `fill`이 하루 한 번 부른다 — 칸마다 부르려면 예약이 있어야 한다 |
| firemap-write · write-b | 아직 안 됨 | 새 기계가 만든 카페 묶음은 다음 날 칸 시각이라 바로 거부된다(D10). 지금은 이 둘(pending → cafe)만 칸 시각에 내보낸다 |
| firemap-youtube-loop · video-producer · editor · copywriter · visual-designer · motion-designer | 롱폼은 아직 안 됨 | 새 기계의 롱폼은 서명 2개(B13·B14)와 gate 파일 7종(B7·B8·B9·B15~B18), 예약 칸(B31)이 없어 공개까지 못 간다. 쇼츠는 새 기계로 됨(C1~C3) |
| (공통) | — | daily.py를 부르는 예약이 저장소에 없다. 기계를 하루 한 번 부르는 예약을 먼저 걸어야 한다 |
