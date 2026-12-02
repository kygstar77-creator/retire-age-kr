# 사람 손 없이 유튜브 롱폼·쇼츠를 만드는 공개 시스템 전수 비교 (2026-12-02)

목적: 하나를 골라 오는 것이 아니라 단계별로 전부 놓고, 단계마다 근거가 가장 강한 것을 고른다.
이전 문서: ai-generator-pick-1202.md(TEA 고른 이유), ai-pipeline-research-1202.md(빈칸 5개). 이 문서는 그 둘을 대신하지 않고 범위를 넓힌다.

조사 방법
- 별·라이선스·마지막 푸시: GitHub 검색 API(12/2 23시대 KST 조회). 라이선스는 GitHub 표기, 표기가 없으면 "표기 없음".
- 논문 숫자: arXiv 본문(HTML) 또는 초록에서 직접 읽은 것만. 표 번호를 같이 적었다. 표 번호를 못 본 것은 "번호 확인 안 함".
- README 내용: 저장소 첫 화면을 열어 읽었다. 코드는 내려받거나 실행하지 않았다.
- 경쟁 영상 대본·자막은 넣지 않았다.

조사한 수: 63개(생성기 저장소 27 · 논문 시스템 11 · 평가·예측 9 · 한국어 음성 15 · 유료 1). 숫자까지 확인한 것은 각 항목에 적었다.

단계 이름(10개): 주제 · 조사 · 기획 · 대본 · 화면 · 음성 · 자막 · 편집(쇼츠 추출 포함) · 평가 · 개선

---

## 1. 결론 — 단계별 1위

| 단계 | 1위 | 근거 숫자(원문) | 2위·참고 | 우리 지금 |
|---|---|---|---|---|
| 주제 | **해당 없음** — 주제 선택을 측정한 공개 시스템이 없다 | 63개 중 주제 단계 효과를 잰 곳 0 | AI-Video-Factory·OpenMontage·cinecode에 아이디어 단계는 있으나 측정 없음 | topics.py(경쟁 아웃라이어 클릭 제목) 유지 |
| 조사 | **Code2Video 외부 자료(External Database)** | 빼면 미적 79.0→68.1(−10.9), 퀴즈 82.0→52.0(−30.0) (절제 표, 번호 확인 안 함) | TEA RAG는 반대 결과: o3-mini 성공률 93.8%→82.1%(Table 1). 단 이것은 Manim 문서 검색이라 내용 근거와 다르다 | fix.facts_for 자리만 있음(없으면 빈 사실표) → **약함** |
| 기획 | **Code2Video 기획자(Planner)** — 효과 크기가 가장 큼 | 빼면 미적 −40.9, 퀴즈 −41.5 (절제 표) | TEA 장면 계획(우리가 이미 옮김), Preacher P-CoT(Table 2 정확 4.70) | plan.py(TEA) 유지 |
| 대본 | **TheoremExplainAgent 해설 단계** | 240주제, 종합 0.77로 사람 Manim 영상 0.77과 같음(Table 2), o3-mini 성공률 93.8%(Table 1) | PresentAgent 퀴즈 0.64 vs 사람 0.56(Table 3, 문서 5개뿐) | script.py(TEA)+fix 루프 유지 |
| 화면 | **Code2Video** (코드로 그리기 + 6×6 시각 앵커 + 부분 수정) | 미적 평균: 코드 LLM 단독 34.2 → Code2Video(GPT-4.1) 79.0, Claude Opus 4.1판 87.9(Table 1). 앵커 빼면 −9.8/−26.8. 사람 실험 끝까지 볼 의향 64.0 vs 3B1B 36.2(Table 8) | PaperTalker 배치 후보 고르기(Table 5 디자인 2.73→2.85), 화소 생성 모델 Veo3는 미적 9.0(Table 1) | **자리만 있음** → 가장 큰 빈칸 |
| 음성 | **현행 Chirp 3 HD 유지**(사장님 결정, 업그레이드 금지). 공개 모델 중 한국어 수치 1위는 Qwen3-TTS | Qwen3-TTS 한국어 WER 1.741(README 표), CosyVoice3-1.5B+DiffRO 한국어 CER 4.01(arXiv 2505.17589 Table 5). Chirp 3 HD 한국어 공개 수치는 확인 안 함 | 측정 도구: KOMOS 한국어 MOS 예측 SRCC 0.900 vs UTMOS v2 0.767 | lfvoice(Chirp)+check+readback |
| 자막 | **WhisperX**(단어 시각) | 일괄 추론 12배 빠름(초록, INTERSPEECH 2023). 단어 분할 정밀도 숫자는 초록에 없음(확인 안 함) | video-talkcraft 정렬 중앙값 20~40ms(작성자 자체 측정, 중국어·영어 110초 1건) | lfvoice가 Whisper large-v3-turbo로 받아쓰기 대조 — 유지 |
| 편집·쇼츠 추출 | **HIVE**(장면 점수 + 시작·끝 고르기 + 가지치기) | 시작·끝 고르기 빼면 훅률 0.71→0.28, 하이라이트 빼면 시청 비율 0.89→0.62(Table 2) | AI-Youtube-Shorts-Generator(바이럴 기준 8개로 0~100점, 측정 없음) | PD가 롱폼을 자름(기준 코드 확인 안 함) |
| 평가 | **Code2Video 비평가(렌더본을 VLM이 봄)** + **TEA의 "믿을 지표" 표** | 비평가 빼면 −6.5/−21.3(절제 표). 사람과 맞는 자동 지표는 시각 관련성 ρ=0.72뿐, 내용 정확성 0.14·흐름 0.16(TEA Table 4). 소리+화면 Spearman 0.71 vs 화면만 0.62(arXiv 2512.21402 Table 4) | PresentArena 쌍 비교(Paper2Video), VideoScore Spearman 77.1(초록) | lfrender screen_gate(같은 화면 시간·겹침, 화소 계산)만. **영상을 보는 검수 없음** |
| 개선 | **해당 없음** — 유튜브 지속률로 스스로 고친 공개 시스템이 없다 | 63개 중 0 | VideoAgent 텍스트 경사 최적화(조립 성공 87~95%, 초록) — 편집 도구 조립용 | retention.py(곡선→문장)+optimize.py(OPRO) 유지 |

### 지금 생성기(work/gen)에서 바꾸거나 더할 단계

| 순위 | 단계 | 지금 | 바꿀·더할 것 | 근거 | 옮길 곳(MIT만) |
|---|---|---|---|---|---|
| 1 | 화면 | run.py s_screen이 "자리만 있음"에서 멈춤 | 장면 JSON → 부품 배치를 6×6 격자 이름으로 고르게 함(좌표 짓기 금지) → 렌더 → 오류는 해당 장면만 고침 → 장면 병렬 | Code2Video Table 1(34.2→79.0), 앵커 −9.8/−26.8, 병렬 없으면 5.6배·부분 수정 없으면 2.8배 느림(효율 절제 표) | showlab/Code2Video `prompts/stage4.py`, `src/scope_refine.py`, `src/agent.py` |
| 2 | 평가(렌더 후) | 화소 계산 관문(정지 ≤기준초·겹침 0) | 렌더본 mp4를 **소리째** VLM에 넣어 겹침·잘림·말과 화면 어긋남을 최대 3개 지적 → 그 장면만 고침, 2회. 점수 관문은 시각 관련성·배치만 | 비평가 −6.5/−21.3, TEA Table 4(0.72·0.42만 유효), 소리 포함 0.71 vs 0.62 | Code2Video `prompts/stage4.py`, TEA `prompt_visual_self_reflection.txt`(gen/tea에 이미 원문 있음) |
| 3 | 조사 | fix.facts_for — 없으면 빈 사실표 | 장면마다 출처 붙은 사실 묶음을 먼저 만들고 기획·대본이 그것만 쓰게 함 | 외부 자료 빼면 퀴즈 −30.0(Code2Video 절제 표) | Code2Video `src/external_assets.py`(이미지용 — 우리는 숫자·출처 표로 바꿈) |
| 4 | 쇼츠 추출 | PD가 롱폼을 잘라 예약 | 롱폼 장면마다 점수 → 시작 문장·끝 문장 후보를 따로 고름 → 군더더기 장면 삭제 | HIVE Table 2(훅률 0.71 vs 0.28) | HIVE 코드 공개 여부 확인 안 함 → 방식만. 구현은 AI-Youtube-Shorts-Generator(MIT) `shorts_generator/highlights.py` 구조 참고 |
| 5 | 음성 측정 | check(속도·음높이)·readback(숫자 받아쓰기) | KOMOS로 문장별 MOS 예측을 기록만(관문 아님). 목소리는 바꾸지 않는다 | KOMOS SRCC 0.900(초록) | upskyy/komos(MIT, 별 18) |

바꾸지 않을 단계: 주제(topics.py)·기획(plan.py)·대본(script.py+fix.py)·자막(Whisper 대조)·개선(retention+OPRO). 공개 시스템 가운데 이보다 근거가 센 것이 없다.

---

## 2. 공개 생성기 저장소 (27개)

열: 링크 · 라이선스 · 별 · 마지막 푸시 · 맡는 단계 · 측정 결과 · 우리 조건(한국어/금융 해설/무료/Remotion·파이썬/렌더 PC 1대)

### 2-1. 쇼츠·스톡 영상 조립형

1. **MoneyPrinterTurbo** https://github.com/harry0703/MoneyPrinterTurbo — MIT · 147,236 · 2026-12-01
   - 단계: 주제→대본→스톡 영상 매칭→음성·자막·배경음→FFmpeg.
   - 측정: 없음.
   - 우리: 스톡 영상 위주라 차트·숫자 해설에 안 맞음. 쇼츠 전용.
2. **MoneyPrinter** https://github.com/FujiwaraChoki/MoneyPrinter — MIT · 14,274 · 2026-03-26
   - MoviePy로 쇼츠 자동 제작. 측정 없음. 우리: 해당 없음.
3. **MoneyPrinterV2** https://github.com/FujiwaraChoki/MoneyPrinterV2 — **AGPL-3.0** · 32,652 · 2026-09-15
   - README: 쇼츠 자동화(CRON 예약), 트위터·제휴 홍보 포함. 음성은 KittenTTS로 보임(감사 문구 기준). 측정 없음.
   - 우리: AGPL이라 복사 불가, 개념도 새로울 것 없음.
4. **ShortGPT** https://github.com/RayVentura/ShortGPT — MIT · 8,235 · 2025-02-10(사실상 멈춤)
   - 편집 엔진 + 기억(TinyDB). 측정 없음.
5. **short-video-maker** https://github.com/gyoridavid/short-video-maker — MIT · 1,535 · **보관(archived)** · 푸시 2026-12-01
   - Remotion 기반 쇼츠를 MCP·REST로 만듦. 측정 없음. 보관 상태라 고르지 않음.

### 2-2. 긴 영상 → 쇼츠 추출·자막

6. **AI-Youtube-Shorts-Generator** https://github.com/Anil-matcha/AI-Youtube-Shorts-Generator — MIT · 6,680 · 2026-11-30
   - 과제에 적힌 SamurAIGPT 이름으로는 검색 결과 없음. 같은 이름 저장소가 이것.
   - 단계: Whisper(faster-whisper 로컬 또는 API) 받아쓰기 → LLM이 내용 종류·밀도 분류 → 바이럴 기준 8개(훅·감정 고점·강한 의견·폭로·갈등·인용할 문장·이야기 고점·실용 가치)로 구간마다 0~100점 → 50% 넘게 겹치면 높은 쪽만 → 상위 N개 → OpenCV 얼굴 추적 9:16 자르기.
   - 30분 넘는 영상은 20분 조각(60초 겹침).
   - 측정: 없음. 자막 입히기는 README에 없음.
   - 우리: 얼굴 자르기는 불필요(우리 화면은 Remotion). **점수 기준·겹침 제거 구조만 쓸 만함.**
7. **ClipsAI** https://github.com/ClipsAI/clipsai — MIT · 731 · 2024-01-17
   - WhisperX 단어 시각 + 대본에서 구간 찾기(알고리즘 README에 없음) + Pyannote 화자 추적 자르기. 측정 없음. 2년 가까이 멈춤.
8. **FunClip** https://github.com/modelscope/FunClip — MIT · 6,665 · 2026-12-02
   - FunASR 받아쓰기·자막 + LLM 보조 자르기, Gradio. 중국어 중심. 측정 확인 안 함.
9. **auto-subtitle** https://github.com/m1guelpf/auto-subtitle — MIT · 2,304 · 2024-07-12
   - Whisper 자막 생성 후 FFmpeg로 입힘. 측정 없음.
10. **WhisperX** https://github.com/m-bain/whisperX — BSD-2 · 26,413 · 2026-11-21
    - 단어 단위 시각·화자 분리. arXiv 2303.00747(INTERSPEECH 2023): 일괄 추론 12배 빠름. 단어 분할 정확도 숫자는 초록에 없음(본문 확인 안 함).
    - 우리: 이미 Whisper large-v3-turbo로 받아쓰기 대조 중. 자막 시각을 더 정밀히 해야 할 때만.

### 2-3. 해설·내레이션 영상 생성기 (우리 형식과 가까운 것)

11. **OpenMontage** https://github.com/OpenMontageInc/OpenMontage — **AGPL-3.0** · 85,054 · 2026-12-01
    - 리서치→제안→대본→장면→소재→편집→조립, Remotion 기본. 슬라이드쇼 위험 점수·약속 위반 검사·사람 승인 5곳(이전 문서 기준).
    - 측정: 없음. AGPL이라 개념만.
12. **video-shotcraft** https://github.com/Vincentwei1021/video-shotcraft — Apache-2.0 · 24,204 · 2026-12-02
    - 제품 홍보 영상용 Remotion 스킬(샷 레시피 124개). 해설 영상 아님. README 본문 안 읽음.
13. **video-talkcraft** https://github.com/Vincentwei1021/video-talkcraft — README 기준 **PolyForm Noncommercial 1.0.0**(상업 이용은 작성자 허락 필요) · 2,651 · 2026-12-02
    - 내레이션 해설 영상. Remotion, 장면 병렬 렌더.
    - 단어 시각 맞추기: FireRedASR2-CTC(sherpa-onnx) 기본, faster-whisper 대안.
    - '슬라이드쇼 금지' 7층: 장면마다 느린 밀기·당기기 카메라 1개, 전환 6종. 멈춘 화면은 자동 검출.
    - 관문: 화면 건강(정지 구간·떨림) + 효과음 에너지 + 대표 프레임 묶음으로 독립 검수 1회(최대 3회), 납품 때 음량 정규화.
    - 측정(작성자 자체): 110초 중·영 혼합 정렬 중앙값 20~40ms, 최악 200ms. 201초 세로 영상 렌더 13분→9분, 검수 토큰 약 16만→4만.
    - 한국어: 언급 없음. 우리: 비상업 라이선스라 복사 불가(유튜브 수익 채널). **"장면마다 카메라 움직임 1개" 규칙과 대표 프레임 묶음 검수는 개념으로 참고.**
14. **anything2explainer** https://github.com/Vincentwei1021/anything2explainer — README 기준 **PolyForm Noncommercial 1.0.0** · 3,810 · 2026-12-02
    - 9단계: Remotion 뼈대 → **출처 붙은 사실 조사** → 내레이션·프레임 단위 시간표 → 샷 스토리보드 → 겹침 요소 → 시험판 → 샷 병렬 제작 → 렌더+프레임 지표 → QC·수정.
    - 사람 확인 4곳(길이·언어, 내레이션, 음성 엔진, 30초 미리보기). 장(챕터)마다 QC 에이전트가 렌더 프레임을 기준표로 검사.
    - 음성: 중국어 edge-tts, 영어 Kokoro. 한국어 없음. 측정 숫자 없음.
15. **cinecode** https://github.com/sarpstar/cinecode — MIT · 3,321 · 2026-11-12
    - 긴 영상 모드: 인터뷰→로드맵→대본→스타일 프레임→애니매틱→렌더·소리. 렌더는 three.js/Canvas + 헤드리스 크롬(Remotion 아님).
    - 관문: 첫 프레임부터 움직임, 훅 측정, −14 LUFS, 장면별 음량·선명도·가독성·반복 검사, 독립 에이전트가 초안을 '처음 보는 눈'으로 검수.
    - 측정: 단계 수·소요 추정뿐. Windows 전체 시험 안 됨(README). 한국어 언급 없음.
16. **AI-Video-Factory** https://github.com/ersinkoc/AI-Video-Factory — MIT · 820 · 2026-11-29
    - 조사→대본(사람 승인)→캐릭터·그림(승인)→내레이션·단어 시각→샷 계획→그림→클립→타임라인·음악→프레임 검사→미리보기 승인→렌더→쇼츠.
    - **프레임 검사: 샷마다 기준표로 10점 만점, 8점 미만은 다시 계획(최대 3회)**. 8점은 설계 목표이지 측정값 아님. Remotion 렌더.
    - 한국어 없음(10개 언어). 측정 숫자 없음.
17. **agent-video-toolkit** https://github.com/digitalsamba/agent-video-toolkit — MIT · 2,934 · 2026-12-01
    - 대본→소재→장면 검토(Remotion Studio 대표 프레임 묶음 비평)→디자인→음성(Qwen3-TTS 등)→미리보기→렌더. qc.py가 렌더 전후 음량·효과음 위치 검사.
    - 측정: 90초 영상 0.33달러(작성자). 한국어 언급 없음.
18. **video-podcast-maker** https://github.com/Agents365-ai/video-podcast-maker — MIT · 1,741 · 2026-11-29
    - 저장소 설명 기준: 주제→4K 내레이션 영상, edge-tts·Azure, Remotion. README 본문 안 읽음, 측정 확인 안 함.
19. **explainroo** https://github.com/vincentsch/explainroo — MIT · 1,559 · 2026-11-30
    - 저장소 설명 기준: Kokoro 음성 + Whisper 단어 시각 + 캔버스 렌더. README 본문 안 읽음.
20. **vox-director** https://github.com/Alisa0808/vox-director — MIT · 3,358 · 2026-10-05
    - 저장소 설명 기준: Vox식 종이 콜라주 해설, Atlas Cloud(유료 생성) + FFmpeg. README 본문 안 읽음.
21. **NarratoAI** https://github.com/linyqh/NarratoAI — MIT · 12,003 · 2026-10-24
    - 기존 영상(영화·드라마) 위에 해설을 얹어 편집. 프레임 추출→VLM 분석→해설 대본→음성(IndexTTS 등)→자막(Fun-ASR)→자동 편집. 측정 없음. 중국어 중심.
    - 우리: 남의 영상 재편집이라 해당 없음.
22. **podcastfy** https://github.com/souzatharsis/podcastfy — Apache-2.0 · 6,877 · 2026-05-04
    - 웹·PDF·유튜브 → 대화 대본 → 다화자 음성(OpenAI·Google·ElevenLabs·Edge). 저장소 안 paper.pdf 있음(안 읽음). 한국어 명시 없음. 측정 확인 안 함.
23. **open-notebooklm**(gabrielchua) — 검색 결과 없음. 별·라이선스 **확인 안 함**.
24. **rea-video** https://github.com/JuneYaooo/rea-video — Apache-2.0 · 15,593 · 2026-12-02
    - 남의 영상을 샷 단위로 분해(촬영/AI 생성/코드 제작 판정 + 다시 만드는 법) → VIDEO.md.
    - 측정(README): 샷 경계 재현율 95%·정밀도 94%(손 표시 9개 클립). '어떻게 만들었나' 판정 98.3~99.6%(도구만), 재인코딩 영상 88.6%→Gemini 추가 99.6%.
    - 우리: 생성기가 아니라 **경쟁 아웃라이어 화면 분해용**. 대본·자막 원문은 우리 문서에 옮기지 않는다는 조건 아래서만.
25. **ViMax** https://github.com/HKUDS/ViMax — MIT · 13,092 · 2026-11-27 · 논문 arXiv 2606.07649
    - 감독·작가·제작·생성기 일체형 장편 생성(서사 RAG, 인물·배경 상태 추적, VLM 감시). 초록에 수치 없음. 화소 생성 모델 기반이라 렌더 PC 1대·무료 조건과 안 맞음.
26. **VideoAgent**(HKUDS) https://github.com/HKUDS/VideoAgent — MIT · 2,185 · 2026-11-27 · arXiv 2606.23327
    - 편집 에이전트 30개 넘게를 의도 해석 + 텍스트 경사 그래프 최적화로 조립. 초록: 조립 성공 87~95%, API 비용 약 60% 감소, 6개 분야 사람 평가가 사람 제작보다 4% 낮음.
    - 우리: 편집 도구 조립용. 해설 생성 단계는 확인 안 함.
27. **Remotion** https://github.com/remotion-dev/remotion — GitHub 표기 NOASSERTION(자체 라이선스, 조건 확인 안 함) · 77,221 · 2026-12-02
    - 이미 쓰는 렌더 엔진. 비교 대상이 아니라 바탕.

---

## 3. 논문 시스템 (11개)

28. **TheoremExplainAgent(TEA)** arXiv 2502.19400(ACL 2025) · https://github.com/TIGER-AI-Lab/TheoremExplainAgent — MIT · 1,519 · 2025-07-27
    - 단계: 기획·스토리보드·기술 설계·해설·코드·렌더 재시도·시청 후 수정·평가.
    - Table 1 성공률: o3-mini 93.8%(+RAG 82.1%), GPT-4o 55.0%(+RAG 45.8%), Claude 3.5 Sonnet 2.1%(+RAG 14.6%), Gemini 2.0 Flash 14.6%(+RAG 20.4%).
    - Table 2 종합: o3-mini 0.77, GPT-4o 0.78, Claude 3.5 0.79, 사람 Manim 0.77.
    - Table 3 재시도(o3-mini): 0회 0~7% → 5회 91~96%.
    - Table 4 사람과 상관(Spearman): 시각 관련성 0.72, 배치 0.42, 정확성 0.14, 흐름 0.16, 시각 일관성 0.17.
    - 길이: 약 5분(그림 6 설명), 본문 다른 곳은 최대 10분 — 원문끼리 다름.
    - 우리: 이미 plan.py·script.py·fix.py로 옮김.
29. **Code2Video** arXiv 2510.01174(ICML 2026) · https://github.com/showlab/Code2Video — MIT · 2,474 · 2026-11-17
    - 단계: 기획자→코더(Manim)→비평가(렌더본을 VLM이 보고 6×6 격자로 지적)→부분 수정.
    - Table 1 미적 평균/퀴즈: 3B1B 99.7/97.1, Veo3 9.0/2.5, 코드 LLM 단독(GPT-4.1) 34.2/37.0, Code2Video GPT-4.1 79.0/82.0, Claude Opus 4.1 87.9/86.0. 주제당 13.8~16.8분.
    - Table 8 사람 실험: Code2Video(Opus 4.1) 미적 81.8·퀴즈 80.3·끝까지 볼 의향 64.0·순위 1.8, 3B1B 96.5·78.8·36.2·1.2. 영상 길이 2.0분 vs 16.9분이라 의향 숫자는 길이 차이를 탄다.
    - 절제(번호 확인 안 함): 기획자 −40.9/−41.5, 외부 자료 −10.9/−30.0, 시각 앵커 −9.8/−26.8, 비평가 −6.5/−21.3.
    - 효율 절제: 병렬 없으면 15.4분→86.6분, 부분 수정 없으면 42.9분.
    - 우리: 목소리 해설이 없고 평균 2분. **화면·비평 부품의 근거로는 1위.**
30. **Paper2Video(PaperTalker)** arXiv 2510.05096 · https://github.com/showlab/Paper2Video — MIT · 2,428 · 2026-03-05
    - Table 2(열 이름 추출이 깨져 위치로 읽음): PresentArena 사람 제작 50.0%, PaperTalker 17.0%, PresentAgent 2.0%. IP Memory PaperTalker 50.0%. 평균 길이 사람 375초, PaperTalker 234초.
    - Table 3 비용: PaperTalker 62K 토큰·48.1분·0.001달러(병렬 없으면 287.2분).
    - Table 4 커서: 위치 QA 0.084→0.633.
    - Table 5 슬라이드(1~5점): PaperTalker 디자인 2.85(트리 탐색 빼면 2.73), 사람 2.85.
    - 음성 F5-TTS, 얼굴 Hallo2(GPU).
    - 우리: 얼굴·논문 입력은 불필요. **PresentArena 쌍 비교(우리 영상 vs 경쟁 영상)만 평가 부품 후보.**
31. **PresentAgent** arXiv 2507.04036(EMNLP 2025 Demo) · https://github.com/AIGeeksGroup/PresentAgent — **라이선스 표기 없음** · 146 · 2026-05-15
    - 단계: 개요 분할→슬라이드→구어체 해설→MegaTTS3→FFmpeg.
    - Table 3(문서 5개): 퀴즈 사람 0.56, Claude 3.7·GPT-4o-mini 0.64. 영상 평균 사람 4.47, GPT-4o-mini 4.67. 음성 평균 사람 4.80, 최고 4.60.
    - 표본 5개, 본문은 30쌍이라 적어 원문끼리 다름. 복사 불가.
32. **Preacher** arXiv 2508.09632(ICCV 2025) — 코드 저장소 확인 안 함
    - 단계: 요약→형식→점진적 CoT 장면 계획→글 반성(승인/거절)→영상 생성→영상 반성→소리 맞춰 이어 붙임. 음성 CosyVoice2.
    - Table 1(40편): GPT 평가 정확 4.50·전문성 4.63, 사람 평가 4.80·4.78. Table 2 장면 계획 정확 4.70.
    - 한 편에 한 시간 넘게(원문). 화소 생성 모델(Luma·Wan·Tavus) 섞음 → 무료·PC 1대 조건과 안 맞음.
33. **MovieAgent** arXiv 2503.07314 · https://github.com/showlab/MovieAgent — 라이선스 표기 없음 · 382 · 2025-03-26
    - 감독·작가·스토리보드·장소 담당 에이전트. 초록에 수치 없음(본문 표 확인 안 함). 영화 생성용.
34. **AutoDirector** arXiv 2408.11564 — 다감각 구성(긴 샷·효과·음악·더빙·립싱크) 작업을 병렬 일정으로 돌림. 수치 확인 안 함. 코드 확인 안 함.
35. **VideoGen-of-Thought** arXiv 2412.02259 · https://github.com/DuNGEOnmassster/VideoGen-of-Thought — BSD-3 · 67 · 2025-09-22
    - 한 문장 → 여러 샷. 초록: 샷 안 얼굴 일관성 +20.4%, 스타일 일관성 +17.4%, 손 조정 10배 적음. 화소 생성용.
36. **Mora** arXiv 2403.13248 · https://github.com/lichao-sun/Mora — 라이선스 표기 없음 · 1,589 · 2024-10-10
    - 초록: VBench 영상 품질 0.800 vs Sora 0.797. 화소 생성용.
37. **DreamFactory** arXiv 2408.11788 — 감독·아트 디렉터 역할 에이전트 + 키프레임 반복. 지표(장면 간 얼굴 거리·스타일 일관성) 제안. 코드 공개 여부 확인 안 함. 화소 생성용.
38. **HIVE** arXiv 2507.02790(EMNLP 2025 Industry) — 코드 공개 여부 확인 안 함
    - 긴 드라마 → 짧은 광고 클립. 인물·대사·장면 이해 → LLM 장면 점수(하이라이트) → 시작·끝 후보 열거 → 군더더기 삭제.
    - Table 2(DramaAD 1,353편): HIVE 시청 비율 0.89·훅률 0.71·긴장률 0.73, 사람 0.93·0.87·0.91, 끝까지 한 번에(End2End) 0.82~0.88·0.62~0.64.
    - 절제: 하이라이트 빼면 시청 비율 0.62, 시작·끝 고르기 빼면 훅률 0.28, 삭제 빼면 0.69.
    - 우리: **쇼츠 추출 단계 1위 근거.** 드라마 데이터라 금융 해설로 옮길 때 숫자는 그대로 기대하지 않는다.

---

## 4. 평가·시청 예측 (9개)

39. **VBench** arXiv 2311.17982(CVPR 2024) · https://github.com/Vchitect/VBench — Apache-2.0 · 1,865 · 2026-08-21
    - 화소 생성 영상 16개 차원(인물 일관성·움직임 부드러움·깜박임 등). 사람 일치 수치는 초록에 없음(확인 안 함). 우리 코드 렌더 화면에는 해당 차원이 거의 없음.
40. **VideoScore / VideoScore2** arXiv 2406.15252(EMNLP 2024) · https://github.com/TIGER-AI-Lab/VideoScore — MIT · 314 · 2025-12-04 / VideoScore2 MIT · 62 · 2026-09-14
    - 초록: 사람 평가와 Spearman 77.1(VideoFeedback-test), 이전 지표보다 약 50점 높음. 데이터 3.76만 편(생성 모델 11개). 생성 영상용. VideoScore2 수치 확인 안 함.
41. **PresentArena** (Paper2Video 안) — VLM이 두 영상을 보고 A/B 선택. 숫자는 30번 항목.
42. **TEA 평가 묶음** — 28번 Table 4. "LLM이 내용을 채점한 점수는 사람과 안 맞는다"는 가장 직접적인 근거.
43. **SnapUGC 참여도** arXiv 2410.00289(ECCV 2024) · https://github.com/dasongli1/SnapUGC_Engagement — 라이선스 표기 없음 · 28
    - 스냅챗 짧은 영상 9만 편, 지표는 정규화 평균 시청 비율(NAWP)·5초 넘게 볼 확률(ECR). 초록: 기존 화질 점수(MOS)는 참여도와 강하게 맞지 않음. 수치 없음.
44. **LMM 참여도 예측** arXiv 2508.02516
    - Table 1(SnapUGC 테스트): VideoLLaMA2(소리 포함) SROCC 0.691, Qwen2.5-VL(화면만) 0.665, 기준선 0.587~0.657. Table 5 대회 1위 0.710.
    - 소리 효과는 모델이 달라서 분리되지 않음(원문에 소리 뺀 절제 없음).
45. **에듀테인먼트 쇼츠 평가** arXiv 2512.21402
    - 유튜브 쇼츠 1.1만 편(90초 미만). 지표가 좋아요·조회 조합이라 원문 안에서도 설명이 다름. 지속률 아님.
    - 4.1절: XGBoost Spearman 0.71, R² 0.61, 쌍 순위 정확 76.3%. Table 4: 소리+화면 0.71, 화면만 0.62, 소리만 0.59.
    - Table 5 중요 요인: 소리 에너지 변화 12.4%, 화면 변화·움직임 10.7%, 말 대비 9.1%, 장면 전환 빈도 7.6%.
46. **유튜브 인플루언서 영상 참여** arXiv 2012.12311
    - 초록: 말한 내용(글)이 화면·소리보다 참여 예측에 중요. 첫 30초 소리(브랜드 언급·음악)가 댓글 감정과 연관. 수치 없음.
47. **KOMOS** arXiv 2610.15353 · https://github.com/upskyy/komos — MIT · 18 · 2026-10-14
    - 한국어 음성 MOS 예측. 1,000문장·29명·5,000 평가. 초록: SRCC 0.900, UTMOS v1 0.703, v2 0.767.
    - 모델 가중치 라이선스는 확인 안 함(코드 MIT).

**지속률 곡선 자체를 예측하는 공개 논문은 찾지 못했다**(검색 2회). 가장 가까운 것이 44·45(쇼츠 한 숫자 예측).

---

## 5. 한국어 음성 (15개)

| # | 모델 | 링크 · 라이선스 · 별 · 마지막 푸시 | 한국어 | 근거 숫자 | 우리 조건 |
|---|---|---|---|---|---|
| 48 | **Chirp 3 HD(현행)** | Google Cloud, 유료 API(무료 한도 안에서 사용 중) | 지원 | 한국어 공개 벤치마크 **확인 안 함** | 사장님 결정으로 유지 |
| 49 | Qwen3-TTS | https://github.com/QwenLM/Qwen3-TTS · Apache-2.0 · 14,828 · 2026-03-17 | 지원(10개 언어) | README 표: 한국어 WER 12Hz-0.6B 1.741, 1.7B 1.755, MiniMax 1.747, ElevenLabs 1.865. 말로 감정·속도 지시(1.7B) | GPU 필요 여부 확인 안 함 |
| 50 | CosyVoice 3 | https://github.com/QwenAudio/CosyVoice · Apache-2.0 · 24,598 · 2026-05-25 | 지원 | arXiv 2505.17589 Table 5 한국어 CER: CosyVoice2 19.7, 3-0.5B 12.8, 3-1.5B 5.69, +DiffRO 4.01 | 1.5B, GPU 권장(확인 안 함) |
| 51 | Supertonic 3 | https://github.com/supertone-oss-archive/supertonic · 코드 MIT, 가중치 OpenRAIL-M · 13,762 · **보관** · 2026-09-09 | 지원(31개 언어) | 약 9,900만 매개변수, CPU 구동. 한국어 CER 숫자는 그림에만 있어 확인 안 함. 감정은 `<laugh>`·`<sigh>` 태그뿐 | CPU라 PC 1대에 맞음 |
| 52 | MeloTTS | https://github.com/myshell-ai/MeloTTS · MIT · 7,739 · 2024-12-24 | 지원 | 수치 확인 안 함 | CPU 가능(README 확인 안 함) |
| 53 | GPT-SoVITS | https://github.com/bilibili/GPT-SoVITS · MIT · 64,368 · 2026-11-11 | CV3-Eval Table 5에서는 한국어 미지원 표기. 이후 지원 여부 확인 안 함 | — | 음성 복제용 |
| 54 | F5-TTS | https://github.com/SWivid/F5-TTS · MIT · 15,710 · 2026-11-26 | 기본 모델 한국어 미지원(CV3 Table 5) | CoreaSpeech가 F5 기반으로 한국어 학습 | — |
| 55 | Fish Speech | https://github.com/fishaudio/fish-speech · Other · 33,964 · 2026-11-14 | 확인 안 함 | — | 라이선스 조건 확인 안 함 |
| 56 | Coqui TTS(XTTS) | https://github.com/coqui-ai/TTS · MPL-2.0 · 46,294 · 2024-08-16 | 확인 안 함 | — | 회사 종료 후 멈춤 |
| 57 | Zonos | https://github.com/Zyphra/Zonos · Apache-2.0 · 7,254 · 2025-03-05 | 확인 안 함 | — | — |
| 58 | VibeVoice | https://github.com/microsoft/VibeVoice · MIT · 57,674 · 2026-10-08 | 확인 안 함 | — | — |
| 59 | Higgs Audio | https://github.com/boson-ai/higgs-audio · Apache-2.0 · 8,397 · 2026-06-05 | 확인 안 함 | — | — |
| 60 | IndexTTS | https://github.com/index-tts/index-tts · Other · 25,388 · 2026-09-29 | 확인 안 함 | — | NarratoAI가 씀 |
| 61 | Chatterbox | https://github.com/resemble-ai/chatterbox · MIT · 28,354 · 2026-11-04 | 확인 안 함 | — | — |
| 62 | Expressive-FastSpeech2 | https://github.com/keonlee9420/Expressive-FastSpeech2 · 라이선스·푸시 확인 안 함 · 322 | 한국어 감정 TTS(설명 기준) | 수치 확인 안 함 | 옛 구조 |

참고 자료
- CoreaSpeech(NeurIPS 2025 D&B): 한국어 TTS 벤치마크(깨끗·잡음·**숫자** 묶음) 공개. 모델별 숫자는 확인 안 함. 금융 해설은 숫자 읽기가 핵심이라, 목소리를 비교할 일이 생기면 이 숫자 묶음 + KOMOS + 우리 readback으로 잰다.
- tts-bench(https://github.com/5uck1ess/tts-bench, 별 511): 로컬 TTS 55종 속도·청취 비교. 한국어 결과 확인 안 함.

음성 결론: 목소리를 바꿀 근거는 없다. Chirp 3 HD는 공개 수치가 없어 비교 자체가 안 된다. 바꿀지는 사장님만 정한다. 할 수 있는 것은 KOMOS로 현행 목소리를 재 두는 것까지다.

---

## 6. 유료 서비스 (설계 공개 자료가 있는 것만)

63. **Higgsfield** — 자체 DoP 모델은 카메라 움직임을 프리셋 버튼으로 고정하고, 확산 모델 뒤에 카메라·렌즈·조명 구성을 강화학습으로 다듬었다고 공개(https://higgsfield.ai/blog/Introducing-Higgsfield-DoP-preview, 이전 문서 ai-pipeline-research-1202.md 5절에서 확인).
   - 방식의 요점: 사용자가 카메라를 글로 설명하지 못하게 하고, 검증된 촬영 문법을 목록에서 고르게 한다. Code2Video의 6×6 앵커(좌표를 짓지 못하게 격자에서 고름), video-talkcraft의 "장면마다 카메라 움직임 1개"와 같은 생각이다.
   - 정량 평가는 공개 자료에서 확인 안 함.
- OpusClip·Vidyo·Klap 같은 쇼츠 추출 유료 서비스의 설계 문서는 확인 안 함.

---

## 7. 단계별 표 — 누가 어느 단계를 맡고 측정했나

○ = 단계 있음(측정 없음), ● = 단계 있고 원문 숫자로 효과 측정, 빈칸 = 없음

| 시스템 | 주제 | 조사 | 기획 | 대본 | 화면 | 음성 | 자막 | 편집·추출 | 평가 | 개선 |
|---|---|---|---|---|---|---|---|---|---|---|
| TEA | | ●(RAG, 역효과) | ○ | ● | ○ | ○ | | | ● | ●(재시도) |
| Code2Video | | ● | ● | ○ | ● | | | | ● | ●(비평 2회) |
| Paper2Video | | | ○ | ○ | ●(트리 탐색) | ○ | ○ | | ● | |
| PresentAgent | | | ○ | ● | ○ | ○ | | | ● | |
| Preacher | | | ● | ○ | ○ | ○ | | | ○ | ○ |
| HIVE | | | | | | | | ● | ● | |
| OpenMontage | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | |
| anything2explainer | | ○ | ○ | ○ | ○ | ○ | ○ | | ○ | |
| video-talkcraft | | | | | ○ | ○ | ●(작성자) | | ○ | |
| AI-Video-Factory | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | ○ | |
| cinecode | ○ | ○ | ○ | ○ | ○ | ○ | | | ○ | |
| agent-video-toolkit | | | | ○ | ○ | ○ | | | ○ | |
| AI-Youtube-Shorts-Generator | | | | | | | ○ | ○ | | |
| MoneyPrinterTurbo | ○ | | | ○ | ○ | ○ | ○ | | | |
| VideoAgent(HKUDS) | | | ○ | | | | | ● | ● | ●(텍스트 경사) |
| **우리 work/gen** | ○(아웃라이어) | 자리만 | ○(TEA) | ○(TEA+관문 루프) | **자리만** | ○(Chirp+readback) | ○(Whisper) | ○(PD 수작업 기준) | ○(화소 관문) | ○(곡선+OPRO) |

읽는 법: 단계마다 ●가 붙은 것 중 효과가 가장 큰 것을 1절 1위로 골랐다. ●가 하나도 없는 단계(주제·개선)는 "해당 없음"이다.

---

## 확인 안 한 것
- Code2Video 절제·효율 표의 표 번호
- Paper2Video Table 2 열 이름(추출이 깨져 위치로 읽음), 사람 평가 수치(그림에만 있음)
- MovieAgent·AutoDirector·DreamFactory·ViMax 본문 표
- VBench 사람 일치 수치, VideoScore2 수치
- HIVE·Preacher·DreamFactory 코드 공개 여부
- WhisperX 단어 분할 정확도 숫자
- Chirp 3 HD 한국어 벤치마크, Supertonic 3 한국어 CER(그림에만 있음), CoreaSpeech 모델별 숫자
- Fish Speech·XTTS·Zonos·VibeVoice·Higgs Audio·IndexTTS·Chatterbox의 한국어 지원
- vox-director·explainroo·video-podcast-maker·video-shotcraft README 본문
- open-notebooklm(gabrielchua) 저장소 존재 여부
- 우리 렌더 PC에 GPU가 있는지(음성·VLM 로컬 실행 가능 여부가 달라짐)
- 쇼츠 PD가 롱폼을 자를 때 쓰는 기준 코드
