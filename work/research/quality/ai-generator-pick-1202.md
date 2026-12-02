# 그대로 옮길 공개 AI 영상 생성기 고르기 (2026-12-02)

지시(사장님): "니 맘대로 뇌피셜로 짓지 말고, 이미 잘 만들어진 AI 생성기 논문·코드를 찾아 그대로 기계화해라."

방법:
- 저장소 정보(별·라이선스·마지막 푸시)는 GitHub API(api.github.com/repos/…)로, 파일 트리는 git/trees API로 확인했다. 아래 경로는 모두 12/2에 트리에서 직접 본 것이다.
- 핵심 프롬프트는 raw 파일을 열어 읽었다.
- 성능 숫자는 arXiv 본문(HTML)에서 가져왔다.
- 이 문서에는 남의 프롬프트 원문을 붙이지 않았다. 옮길 때 라이선스 고지를 함께 넣는다.

---

## 결론

**추천: TheoremExplainAgent(TIGER-AI-Lab, MIT, ACL 2025)를 뼈대로 그대로 옮긴다.**

후보 가운데 우리 형식(목소리 해설이 붙은 5~15분 롱폼, 코드로 그린 화면)과 같은 것은 이것 하나다. 단계별 프롬프트가 파일로 모두 공개돼 있고, 사람이 만든 영상과 같은 점수를 냈다는 측정 결과가 있다.

이유 세 줄:
1. 같은 형식이다. 기획 → 장면 스토리보드 → 기술 설계 → 해설(내레이션) → 코드 → 렌더·오류 재시도 → 영상+소리를 Gemini가 보고 고치는 단계까지, 5분 넘는 해설 영상을 만드는 파이프라인 전체가 공개돼 있다.
2. 측정됐다. 240개 주제, 자동 지표 5개로 쟀다. o3-mini 기준 성공률 93.8%, 종합 0.77로, 사람이 만든 Manim 영상(0.77)과 같다. 어느 자동 지표가 사람 평가와 맞고(시각 관련성 0.72) 어느 지표가 안 맞는지(내용 정확성 0.14, 흐름 0.16)도 공개했다.
3. MIT라 우리 공개 저장소에 그대로 복사해도 된다. 저작권 고지만 붙이면 된다.

단, 이 생성기들이 잰 것은 '이해(퀴즈)·화면 품질'이다. **유튜브 조회·시청 지속을 잰 생성기는 하나도 없다.** 썸네일·제목·도입 30초는 이 생성기가 해결하지 않는다. ai-pipeline-research-1202.md의 ①·④·⑤가 따로 필요하다.

---

## 후보 비교

### 1) TheoremExplainAgent (TEA) — 추천
- **품질 측정** (arXiv 2502.19400 v2, ACL 2025 main oral, https://arxiv.org/html/2502.19400v2)
  - 지표 5개
    - 정확성·깊이와 논리 흐름: GPT-4o가 자막(SRT)을 채점
    - 시각 관련성과 요소 배치: GPT-4o가 핵심 프레임을 채점
    - 시각 일관성: Gemini 2.0 Flash가 영상 조각을 채점
    - 종합 점수는 다섯 점수의 기하평균
  - 결과: o3-mini 성공률 93.8%·종합 0.77, GPT-4o 55.0%·0.78, Claude 3.5 Sonnet 2.1%·0.79. 사람이 만든 Manim 영상은 0.77이다.
  - 사람 평가와 자동 지표의 상관(Spearman)

    | 지표 | 상관 |
    |---|---|
    | 시각 관련성 | 0.72 (p=0.001) |
    | 요소 배치 | 0.42 (p=0.03) |
    | 정확성·깊이 | 0.14 |
    | 논리 흐름 | 0.16 |
    | 시각 일관성 | 0.17 |

    **LLM이 내용을 채점한 점수는 사람 판단과 거의 맞지 않는다.** 우리 검수 14개가 대부분 이 종류다.
  - 오류 재시도 효과: 재시도 0회일 때 성공률은 0~7%, 5회면 91~96%다.
  - RAG(Manim 문서 검색)는 o3-mini 성공률을 93.8%에서 82.1%로 오히려 낮췄다.
  - 영상과 소리를 보고 고치는 단계(visual self-reflection)는 코드와 프롬프트에 있다. 다만 논문에 효과 수치는 없다.
- **코드**: https://github.com/TIGER-AI-Lab/TheoremExplainAgent — MIT, 별 1,519, 마지막 푸시 2025-07-27. **상업 이용과 우리 공개 저장소 복사가 가능하다**(LICENSE 고지 유지).
- **단계 구조와 파일 경로**

  | 단계 | 파일 |
  |---|---|
  | 기획(장면 3~7개, 15분 미만, 장면마다 목적·이전 장면과의 연결) | `task_generator/prompts_raw/prompt_scene_plan.txt` |
  | 장면 스토리보드 | `task_generator/prompts_raw/prompt_scene_vision_storyboard.txt` |
  | 기술 설계 | `task_generator/prompts_raw/prompt_scene_technical_implementation.txt` |
  | 해설과 화면 타이밍 | `task_generator/prompts_raw/prompt_scene_animation_narration.txt` |
  | 교육 설계 기준 | `task_generator/prompts_raw/prompt_teaching_framework.txt` |
  | 기획 오케스트레이션(장면 병렬) | `src/core/video_planner.py` |
  | 코드 생성 | `task_generator/prompts_raw/prompt_code_generation.txt`, `src/core/code_generator.py` |
  | 오류 수정 | `task_generator/prompts_raw/prompt_fix_error.txt` |
  | 렌더와 재시도 루프 | `src/core/video_renderer.py` |
  | 영상+소리 시청 후 수정 | `task_generator/prompts_raw/prompt_visual_self_reflection.txt`, `prompt_visual_fix_error.txt`, `code_generator.py`의 `visual_self_reflection()`(mp4를 Gemini에 넣음) |
  | Gemini 영상 입력 | `mllm_tools/gemini.py` |
  | 자동 평가 | `evaluate.py`, `eval_suite/prompts_raw/text_eval_new.txt`·`image_eval.txt`·`video_eval_new.txt`, `eval_suite/video_utils.py` |
  | 목소리 | `src/utils/kokoro_voiceover.py`(영어 Kokoro) |
  | 실행 진입점 | `generate_video.py` (`--use_visual_fix_code` 옵션으로 영상 시청 수정을 켬) |

- **한국어 금융·부동산 롱폼에 맞추려면 바꿀 것**
  - 화면 엔진: Manim을 Remotion으로 바꾼다.
    - 기획·스토리보드·해설 프롬프트는 "Manim 객체" 표현만 우리 Remotion 부품 목록으로 바꾸면 된다.
    - 코드 생성과 오류 수정 프롬프트는 Manim 문법이 길게 박혀 있다(`prompt_manim_cheatsheet.txt` 등). 새로 써야 하는 유일한 큰 부분이다.
  - 목소리: Kokoro를 우리 Chirp 3 HD Charon(cloudtts.py)으로 바꾼다.
  - 내용 근거: TEA의 RAG는 Manim 문서 검색이다. 우리는 그 자리에 사실표(facts.txt)를 넣는다. 논문에서 RAG가 성공률을 낮췄으니 코드 생성 쪽 RAG는 끈다.
  - 주제 단위: '정리(theorem)'를 '시청자 질문 하나'로 바꾼다. 교육 기준 프롬프트에 권유 금지와 출처 표기 규칙을 더한다.
  - 평가: 5개 지표 중 사람과 맞는 시각 관련성·요소 배치만 관문으로 쓴다. 정확성·흐름 점수는 참고만 한다.

### 2) Code2Video — 부품만 가져온다
- **품질 측정** (arXiv 2510.01174, ICML 2026, https://arxiv.org/html/2510.01174v1)
  - 자동 평가: Claude Opus 4.1 판이 미적 87.9·퀴즈 86.0이고, 사람이 만든 3Blue1Brown은 99.7·97.1이다. Veo3 같은 화소 생성 모델은 9.0·2.5다.
  - 사람 실험(5그룹, 20주제)

    | 영상 | 미적 | 퀴즈 | 끝까지 볼 의향 | 순위 |
    |---|---|---|---|---|
    | Code2Video(Opus 4.1판) | 81.8 | 80.3 | 64.0 | 1.8 |
    | 3B1B | 96.5 | 78.8 | 36.2 | 1.2 |

  - 절제 실험(미적/퀴즈): 기획 제거 시 −40.9/−41.5, 비평 제거 시 −6.5/−21.3.
- **코드**: https://github.com/showlab/Code2Video — MIT, 별 2,474, 마지막 푸시 2026-11-17. 복사 가능.
- **단계 구조와 파일 경로**

  | 단계 | 파일 |
  |---|---|
  | 개요 | `prompts/stage1.py` |
  | 스토리보드(장면마다 화면 글줄 3~5개와 1:1 애니메이션) | `prompts/stage2.py` |
  | 코드 | `prompts/stage3.py` |
  | 렌더 영상을 Gemini가 보고 6×6 격자 좌표로 배치 문제 최대 3개 지적 → 코드 수정 | `prompts/stage4.py` |
  | 평가 | `prompts/stage5_eva.py`, `src/eval_AES.py`, `src/eval_TQ.py` |
  | 전체 루프(피드백 2회) | `src/agent.py` |
  | 부분 수정 | `src/scope_refine.py` |
  | 참고 이미지 | `src/external_assets.py` |

- **우리에게 맞나: 뼈대로는 아니다.**
  - 목소리 해설이 없다. 화면 왼쪽 글줄과 오른쪽 애니메이션 구조이고, 논문에 TTS 언급이 없다. 영상도 평균 2분이다.
  - 다만 **`prompts/stage4.py`의 격자 좌표 비평 방식은 TEA의 시청 후 수정 단계보다 구체적이다.** 차트·카드 겹침을 잡는 부품으로 붙인다.

### 3) Paper2Video (PaperTalker) — 평가 부품만 가져온다
- **품질 측정** (arXiv 2510.05096, NeurIPS 2025, 초록 기준): 사람이 만든 발표보다 퀴즈 정답률이 10% 높고, 사용자 평가는 비슷했다. 본문 표는 열지 않았다.
- **코드**: https://github.com/showlab/Paper2Video — MIT, 별 2,428, 마지막 푸시 2026-03-05. 복사 가능.
- **구조와 파일 경로**
  - 파이프라인: `src/pipeline.py`. LaTeX 논문 → Beamer 슬라이드 → 슬라이드별 1인칭 발표 대본(50단어 이하) → F5-TTS 음성 복제 → 커서 → 말하는 얼굴(hallo2, GPU).
  - 배치 고르기: `src/prompts/select_proposal.txt`. 후보 4장을 2×2로 붙여 VLM이 잘리지 않으면서 가장 큰 것을 고른다.
  - 평가: `src/evaluation/PresentArena.py`와 `src/evaluation/prompt/which_is_better.txt`. 영상 이해 모델이 두 영상을 보고 A/B를 고른다.
  - 퀴즈 평가: `src/evaluation/PresentQuiz/`
- **우리에게 맞나: 아니다.** 입력이 논문이고 대본이 학회 발표 말투이며, 얼굴 생성에 GPU가 필요하다. **`which_is_better.txt`(우리 영상 vs 같은 주제 경쟁 아웃라이어 쌍 비교)와 `select_proposal.txt`(차트 배치 후보 중 고르기)만 쓸 만하다.**

### 4) OpenMontage — 읽기만 하고 복사하지 않는다
- **품질 측정**: README에서 benchmark·evaluat·user study·human eval을 찾았지만 정량 평가는 없다.
- **코드**: https://github.com/OpenMontageInc/OpenMontage (calesthio에서 옮겨 감) — **AGPL-3.0**, 별 85,044, 마지막 푸시 2026-12-01.
  - 우리 저장소는 공개이고 라이선스가 없다. 파일을 복사하면 AGPL 의무(파생물 전체 AGPL 공개)가 붙는다. **복사하지 않고 개념만 쓴다.**
- **구조와 파일 경로**
  - 해설 영상 단계 지시문: `skills/pipelines/explainer/`의 idea·research·proposal·script·scene·asset·edit·compose·publish director와 executive-producer `.md`
  - 슬라이드쇼 위험 점수: `lib/slideshow_risk.py`
  - 약속 위반 검사: `lib/delivery_promise.py`
  - 장면 속도 검사: `lib/verify_scene_pacing.py`
  - 반복 검사: `lib/variation_checker.py`
  - 검수 지시문: `skills/meta/reviewer.md`
  - 경쟁 영상 분해: `skills/meta/video-reference-analyst.md`
  - 파이프라인 정의: `pipeline_defs/animated-explainer.yaml`
  - Remotion 조립: `remotion-composer/`
  - script-director.md는 HOOK(0~5초)→SETUP→BUILD('그래서/그런데' 연결)→CLIMAX→LANDING 구조를 쓴다.
- **우리에게 맞나**: 형식(Remotion·Chirp 내레이션)은 가장 가깝다. 하지만 측정 결과가 없고 라이선스가 막는다.

### 5) MoneyPrinterTurbo
- **품질 측정**: 없다.
- **코드**: https://github.com/harry0703/MoneyPrinterTurbo — MIT, 별 147,231, 마지막 푸시 2026-12-01.
- **구조**: 키워드 → 대본 → 스톡 영상 매칭 → TTS·자막·배경음 → FFmpeg. 검수 단계가 없고 쇼츠용이다(파일 트리는 열지 않음. 구조는 2026-08-03 제3자 글 기준).
- **우리에게 맞나**: 아니다. 우리 파이프라인이 이미 이보다 앞서 있다.

### 6) ShortGPT
- **품질 측정**: 없다.
- **코드**: https://github.com/RayVentura/ShortGPT — MIT, 별 8,235, 마지막 푸시 2025-02-10(사실상 멈춤).
- **우리에게 맞나**: 아니다. 쇼츠·틱톡 실험용 편집 엔진이다(트리는 열지 않음).

### 7) PresentAgent
- **코드**: https://github.com/AIGeeksGroup/PresentAgent — 별 146, **라이선스 없음**이라 복사할 수 없다.
- **품질 측정**: 확인 안 함.

---

## 옮길 순서와 파일 목록 (모두 MIT)

옮길 곳(제안): `work/video/vendor/tea/`(원본 그대로)와 `work/video/tea_kr/`(우리 판).

1. `TheoremExplainAgent/LICENSE` → `vendor/tea/LICENSE`. 저작권 고지를 유지하고, Code2Video·Paper2Video LICENSE도 같이 둔다.
2. 기획 4단 프롬프트를 그대로 복사하고, 우리 판에서 Manim을 Remotion 부품으로, theorem을 시청자 질문으로 바꾼다.
   - `task_generator/prompts_raw/prompt_scene_plan.txt`
   - `task_generator/prompts_raw/prompt_scene_vision_storyboard.txt`
   - `task_generator/prompts_raw/prompt_scene_technical_implementation.txt`
   - `task_generator/prompts_raw/prompt_scene_animation_narration.txt`
   - `task_generator/prompts_raw/prompt_teaching_framework.txt`
3. `src/core/video_planner.py`: 장면별 병렬 기획 흐름을 옮긴다. langfuse·RAG는 끄고, 사실표 주입을 넣는다.
4. `src/core/code_generator.py`와 `src/core/video_renderer.py`: 생성 → 렌더 → 오류 시 재시도 최대 5회(논문에서 성공률 0~7%를 91~96%로 올린 장치) 구조를 옮긴다. `prompt_code_generation.txt`·`prompt_fix_error.txt`는 Remotion용으로 다시 쓴다. 유일하게 새로 쓰는 부분이다.
5. 영상 시청 후 수정 단계를 옮긴다. 완성 장면 mp4를 Gemini에 넣고 겹침·잘림·말과 화면 어긋남을 지적받아 고친다.
   - `task_generator/prompts_raw/prompt_visual_self_reflection.txt`
   - `task_generator/prompts_raw/prompt_visual_fix_error.txt`
   - `mllm_tools/gemini.py`
6. Code2Video `prompts/stage4.py`(6×6 격자 좌표 배치 비평)와 `src/agent.py`의 `get_mllm_feedback`·`optimize_with_feedback`(피드백 2회 루프)를 5번 뒤에 붙인다. 차트·카드 좌표를 격자 이름으로 고르게 한다.
7. 평가를 옮긴다.
   - TEA `evaluate.py`와 `eval_suite/`: 시각 관련성·요소 배치 점수만 관문으로 쓴다.
   - Paper2Video `src/evaluation/PresentArena.py`와 `src/evaluation/prompt/which_is_better.txt`: 우리 완성본과 같은 주제 경쟁 아웃라이어 영상을 쌍 비교한다.
8. 목소리 `src/utils/kokoro_voiceover.py`는 옮기지 않는다. 같은 인터페이스로 cloudtts.py(Chirp 3 HD Charon)를 연결한다.

## 확인 안 한 것
- TEA의 영상 시청 후 수정 단계 효과 수치(논문에 없음)
- Paper2Video 본문 표
- MoneyPrinterTurbo·ShortGPT 파일 트리
- PresentAgent 평가
- 각 프롬프트를 한국어 금융 주제로 바꿨을 때의 실제 품질(시험 1편 필요)
