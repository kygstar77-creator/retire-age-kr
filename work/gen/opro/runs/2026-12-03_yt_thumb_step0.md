# OPRO step 0 — yt_thumb (2026-12-03T04:26+09:00)

최적화 LLM 호출: [('opro0_0', 'codex', 12), ('opro0_1', 'codex', 14), ('opro0_2', 'codex', 12), ('opro0_3', 'codex', 10), ('opro0_4', 'codex', 12), ('opro0_5', 'codex', 12), ('opro0_6', 'codex', 10), ('opro0_7', 'codex', 14)]

## 점수가 붙은 지시문(메타 프롬프트에 들어간 것)

- score 4 · step -1 · ""

## 새 지시문(판정기 사전 채점 → 상위 2개만 실측 줄, 나머지는 reserve)

1. 제목의 핵심 숫자와 가장 궁금한 결과를 골라, 한국어 썸네일 문구를 2~3줄로 써라. 한눈에 읽히게 짧고 구체적으로 쓰고, 호기심을 만드는 대비나 질문을 활용하되 제목에 없는 사실이나 과장된 수치는 넣지 마라.
2. 제목에서 가장 궁금증을 자아내는 숫자·비교·결과를 골라 자연스러운 한국어로 짧고 크게 읽히게 써라. 제목을 그대로 반복하거나 근거 없는 주장을 보태지 말고, 핵심을 살리는 1~3줄의 썸네일 문구만 출력하라.
3. 제목의 핵심 사실을 바탕으로, 한국 시청자가 한눈에 읽을 수 있는 썸네일 문구를 작성하라. 구체적인 숫자와 의외의 대비로 궁금증을 만들되, 제목에 없는 사실이나 과장된 결론은 넣지 말고 짧은 1~3줄로 제시하라.
4. 영상 제목의 핵심 사실과 시청자가 궁금해할 결과를 뽑아, 한국어 썸네일 문구를 작성하라. 짧고 한눈에 읽히게 숫자·비교·반전 중 가장 강한 요소를 앞세우고, 제목을 그대로 반복하거나 근거 없는 과장은 피하라. 위쪽 짧은 문구와 큰 문구를 구분해 제시하라.
5. 제목의 핵심을 살려 한국어 유튜브 썸네일 문구를 작성하라. 모바일에서 바로 읽히도록 짧고 구체적인 표현과 숫자·비교·결과를 우선하고, 궁금증은 만들되 영상의 답을 전부 공개하지 말라. 제목에 없는 사실이나 과장된 주장은 쓰지 말고, ‘위쪽 한 줄 / 크게 보일 문구’ 형식으로 제안하라.
6. 영상 제목에서 가장 구체적인 숫자와 시청자의 궁금증을 골라, 사실을 과장하거나 새로 지어내지 말고 한국어 썸네일 문구로 압축하라. 핵심 문구는 짧고 한눈에 읽히게 쓰고, 필요하면 위쪽 보조 문구와 큰 글씨 문구를 구분하라. 제목을 그대로 반복하기보다 “내 경우엔 얼마?”, “몇 번째?”처럼 결과를 확인하고 싶게 만들어라. 설명이나 여러 안 없이 문구만 출력하라.
7. 영상 제목에서 가장 궁금증을 부르는 구체적 숫자·비교·결과를 하나 골라 한국어 썸네일 문구로 써라. 핵심을 먼저 보여 주고, 필요하면 짧은 보조 문구로 맥락이나 반전을 더하라. 한눈에 읽히게 간결하게 쓰되 제목을 그대로 되풀이하거나 근거 없는 과장·결론은 넣지 마라.
8. 한국어 썸네일 문구를 작성하라. 제목에서 가장 눈에 띄는 숫자·비교·결과를 골라 제목을 그대로 되풀이하지 말고, 짧은 윗줄과 핵심을 강조하는 큰 문구 1~2줄로 호기심을 만들어라. 제목에 없는 사실이나 수치는 덧붙이지 말고, 문구만 출력하라.

## 건너뛴 것(OPRO 거르기)


## 메타 프롬프트(그대로)

```
Your task is to generate the instruction <INS>. Below are some previous instructions with their scores. The score ranges from 0 to 100.

text:

score:
4


Below are some problems.

Problem:
Write the thumbnail text (top line / big lines) for our Korean longform video titled "금 1천만원어치, 내가 산 날에 따라 지금 얼마 남았을까?".
<INS>

Our output and its measured result (no ground truth answer exists):
Our thumbnail text: "1월 고점에 샀다면 -33.7%". Measured: thumbnail-impression click-through rate 8.3% over 36 impressions.

Problem:
Write the thumbnail text (top line / big lines) for our Korean longform video titled "광명 아파트 서울보다 비싸다? 15억은 2019년 뒤 지은 단지 이야기였다".
<INS>

Our output and its measured result (no ground truth answer exists):
Our thumbnail text: "광명 아파트 15억이라던데, 실거래 세어 보니 / 서울 25개 구 중 / 17곳이 광명보다 비쌌다". Measured: thumbnail-impression click-through rate 8.3% over 1509 impressions.

Problem:
Write the thumbnail text (top line / big lines) for our Korean longform video titled "연봉 실수령액, 연봉 5천이면 통장엔 월 357만원… 직장인 100명 중 몇 번째일까".
<INS>

Our output and its measured result (no ground truth answer exists):
Our thumbnail text: "2024년 국세청 직장인 전체 연봉 순위 / 연봉 5천은 100명 중 / 위에서 33명 안에". Measured: thumbnail-impression click-through rate 6.7% over 2110 impressions.


Generate an instruction that is different from all the instructions <INS> above, and has a higher score than all the instructions <INS> above. The instruction should begin with <INS> and end with </INS>. The instruction should be concise, effective, and generally applicable to all problems above.
```
