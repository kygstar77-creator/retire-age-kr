# 영상 데이터 그래픽 토큰 초안 (12/18)

기존 화면 코드(src/ui, work/video/src)는 아직 바꾸지 않았다. 견본: build_samples.py → a_bd1_after.png, b_lev1_after.png.
뼈대는 BBC bbplot(`bbc_style()` 코드에 숫자가 공개됨)이고, 글은 Datawrapper 규칙, 색 수는 Reuters 규칙, 막대 0 시작은 FT Visual Vocabulary를 따른다.
남의 로고·고유 글꼴(BBC Reith, Econ Sans, FT Metric/Financier)·브랜드 색(Econ Red #E3120B, FT paper #FFF1E5)은 쓰지 않는다. 가져오는 것은 규칙뿐이다.

## 1. 화면 틀 (1920×1080)

| 토큰 | 값 | 근거 |
|---|---|---|
| frame.bg | `#ffffff` 한 장. 카드·그림자·둥근 모서리 없음 | bbplot `panel.background = element_blank()`. 크림 바탕(#F4F1EA 계열)은 Anthropic frontend-design 스킬이 'AI 기본값'으로 꼽음 |
| frame.margin.x | 120 (좌우) | 견본 실측. 글·축·출처를 모두 x=120에 맞춘다 |
| frame.mark | 왼쪽 위 72×10 주황 띠, y=92 | Economist 차트의 왼쪽 위 사각 표시를 우리 색으로 바꿈 |
| frame.title | x=120, 기준선 y=196 | bbplot: 제목은 왼쪽 정렬 |
| frame.subtitle | 기준선 y=252 | bbplot 부제 여백 `margin(9,0,9,0)` |
| frame.plot | y 330~800 | 제목 밑 빈칸 없이 그래프가 화면 폭을 다 쓴다. 800 아래는 롱폼 자막 상자(y 865~960)를 비운다(12/18 BD-1 스틸) |
| frame.source | 왼쪽 x=120, 기준선 y=1030. 오른쪽 끝에 '파이어맵' | Economist: 출처 왼쪽 아래. Datawrapper: 출처·정의는 그림 밑 작고 회색으로 |

쓰지 않는 것: 제목 위 꼬리표 글자('3장 · …'), 제목 밑 가는 선, 바닥 가는 선, 알약 칩.

## 2. 글자 단계 (Pretendard, SIL OFL)

| 토큰 | px / 굵기 / 색 | 쓰임 |
|---|---|---|
| type.title | 60 / 700 / ink | 결론 한 문장. 숫자를 넣어도 된다 |
| type.subtitle | 30 / 400 / tx2 | 무엇을 쟀나, 단위, 기간 |
| type.label.strong | 34 / 700 / ink | 막대 이름·선 끝 이름 앞 숫자 |
| type.value.hl | 48 / 800 / acc | 강조 계열의 값 하나 |
| type.axis | 24 / 500 / tx2 | 눈금 글자, 계열 이름 |
| type.note | 24 / 500 / tx3 | 주석 |
| type.source | 22 / 400 / tx3 | 출처 줄 |

- 비율은 bbplot 제목:부제:축 = 28:22:18을 영상용으로 키웠다(제목만 2.5배, 나머지는 1.25배·1배).
- Datawrapper: 이름표·주석 크기는 두 가지까지(24 회색, 34 검정 굵게).
- 200px짜리 큰 숫자는 쓰지 않는다. 핵심 숫자는 제목 안과 그래프 위 이름표로 한 번씩만.
- 글자를 돌리지 않는다(Reuters·Datawrapper). 길면 가로 막대로 바꾼다.
- 가운데 정렬 금지. 모두 왼쪽 정렬(Datawrapper).

## 3. 색 (화면당 4개까지)

| 토큰 | 값 | 쓰임 |
|---|---|---|
| ink | `#1a1a1a` | 제목, 0 기준선, 강조 아닌 값 |
| tx2 | `#5c5c5c` | 부제, 축 글자 |
| tx3 | `#8c8c8c` | 주석, 출처 |
| grid | `#e1e1e1` | 격자 (bbplot `#cbcbcb`보다 한 단계 옅게: 흰 바탕 영상 압축 대비) |
| shade | `#f0f0f0` | 구간 음영(계산값 구간 등) |
| acc | `#ff5a00` | 파이어맵 주황. 화면당 계열 하나, 값 하나만 |
| g1 | `#4d4d4d` | 비교 계열 1 (진회색) |
| g2 | `#b4b4b4` | 비교 계열 2 (연회색) |
| up / down | `#f04452` / `#3182f6` | 오름·내림이 뜻일 때만(한국 관례). 주황과 한 화면에 같이 쓰지 않는다 |

- Reuters: 3색 넘으면 줄인다. 계열이 셋이면 주황 1 + 회색 2.
- Datawrapper: 하나만 색, 나머지는 회색.

## 4. 그래프 부품

| 토큰 | 값 | 근거 |
|---|---|---|
| grid.dir | 한 방향만. 선 그래프는 가로, 가로 막대는 세로 | bbplot: `panel.grid.major.y` 만 켜고 x·minor는 끔 |
| grid.width | 1.5px | 견본 |
| axis.line / ticks | 없음. 0 기준선만 ink 2px | bbplot `axis.line = axis.ticks = element_blank()` |
| axis.label.pos | 선 그래프 y값은 그래프 왼쪽 밖, 오른쪽 맞춤. 가로 막대 눈금은 위쪽 | 선 끝 오른쪽에 이름표를 둘 자리를 비우려고 Economist식 오른쪽 축은 쓰지 않음 |
| axis.unit | 맨 위 눈금에만 단위(`6배`, `25%`) | Reuters: 축에 단위를 붙인다 |
| bar.radius | 0 (각진 막대) | 둥근 막대·회색 트랙은 앱 진행 막대 모양 |
| bar.zero | 막대는 반드시 0에서 시작 | FT Visual Vocabulary(크기 비교) |
| bar.thick / gap | 96 / 94 (두 줄일 때) | 견본 |
| line.width | 강조 5px, 비교 3px | 견본 |
| legend | 없음. 선 끝·막대 끝에 바로 이름표 | Datawrapper·bbplot(범례 제목·배경 없음) |
| ref.line | 원금 같은 기준값은 tx2 점선(9 그리고 7 비움) + 왼쪽 굵은 이름 | 견본 |
| note | 점 하나 + 가는 tx3 지시선 1.5px + 24px 글 한 줄 | Datawrapper: 눈에 걸리는 곳·음영은 설명을 붙인다 |
| number.format | 소수 자릿수는 한 화면 안에서 같은 값끼리 맞춘다. 원 값을 바꾸지 않는다 | Reuters: 반올림 단위를 섞지 않는다 |

## 5. 글 규칙 (화면 글자)

- 제목 = 결론 문장, 부제 = 정확한 정의(Datawrapper).
- 이어 붙일 때 가운뎃점(A · B · C) 대신 쉼표나 마침표. 가운뎃점 연결은 frontend-design 스킬이 AI 티로 꼽는다.
- 금지 말(기존 규칙 그대로): 쯤·정도·가까이, 합치면·나눠 보면·셌다.

## 6. 움직임 (아직 견본 없음)

- 슈카월드 실측(12/18, '생존매수' 편 7분·15분·22분 장면): 흰 슬라이드에 빨간 질문형 제목, 엑셀 기본형 막대, 설명 중 빨간 펜으로 밑줄·체크를 그때그때 그린다. 이 '손으로 긋는 표시'가 사람이 만든 티를 낸다.
- 우리 쪽 옮기기 안: 주석 지시선과 원금 점선을 말하는 순간에 그려 넣는다(선이 늘어나는 움직임 0.4초). 칸마다 위로 떠오르며 나타나는 기본 움직임은 쓰지 않는다.
