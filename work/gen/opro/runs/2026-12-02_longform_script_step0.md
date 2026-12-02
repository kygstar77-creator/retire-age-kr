# OPRO step 0 — longform_script (2026-12-02T23:51+09:00)

최적화 LLM 호출: [('opro0_0', 'gemini-3.5-flash-lite', 13), ('opro0_1', 'gemini-3.5-flash-lite', 12), ('opro0_2', 'gemini-3.5-flash-lite', 12), ('opro0_3', 'gemini-3.5-flash-lite', 12), ('opro0_4', 'gemini-3.5-flash-lite', 16), ('opro0_5', 'gemini-3.5-flash-lite', 13), ('opro0_6', 'gemini-3.5-flash-lite', 17), ('opro0_7', 'gemini-3.5-flash-lite', 13)]

## 점수가 붙은 지시문(메타 프롬프트에 들어간 것)

- score 66 · step -1 · ""

## 새 지시문(후보 줄, 앞에서부터 한 편씩 현재 지시문과 번갈아 씀)

1. Write a high-retention Korean YouTube opening narration script (first 30 seconds) based on the provided video title, using a conversational tone, immediate hooks with concrete numbers, and no generic greeting intro to minimize early drop-offs.
2. Write a high-retention, hook-optimized Korean YouTube narration script (first 30 seconds) for the video titled "{title}". Use conversational, data-driven phrasing that immediately addresses the viewer's curiosity and avoids generic channel introductions at the very start.
3. Write a high-retention Korean YouTube narration script focused on the first 30 seconds for the video titled "{title}", using a conversational tone, posing immediate questions to the viewer, and revealing data-driven insights progressively to minimize drop-offs.
4. Write a high-retention Korean YouTube narration script for the opening 30 seconds of a video titled "[Title]", starting directly with an engaging hook question or surprising data point without a generic channel introduction, and using concise, conversational sentences.
5. Write a hook-optimized Korean YouTube narration script (first 30s focused on retention and lowering drop-offs) for a video titled "{title}".
6. Write a high-retention Korean YouTube narration script for the first 30 seconds of the video titled "[TITLE]", starting directly with an engaging hook without a channel greeting to minimize early drop-offs.
7. Write a high-retention Korean YouTube opening narration script (first 30 seconds) for the video titled "{title}", starting directly with a compelling hook question or core data point without a standard channel greeting.
8. Write a high-retention Korean YouTube narration script focused on the first 30 seconds for the video titled "{title}", using a conversational tone and a hook-driven structure that immediately addresses the viewer's core question.

## 건너뛴 것(OPRO 거르기)


## 메타 프롬프트(그대로)

```
Your task is to generate the instruction <INS>. Below are some previous instructions with their scores. The score ranges from 0 to 100.

text:

score:
66


Below are some problems.

Problem:
Write the Korean narration script for our YouTube video titled "광명 아파트 서울보다 비싸다? 15억은 2019년 뒤 지은 단지 이야기였다".
<INS>

Our output and its measured result (no ground truth answer exists):
Opening narration (first 30 s):
- 안녕하세요, 파이어맵입니다. 오늘은 광명 아파트 실거래가 이야기입니다.
- 광명 84㎡를 서울 스물다섯 개 구와 한 줄로 세우면, 몇 번째일까요?
- 관악구에서 전세로 살며, 모은 돈에 대출까지 합쳐 9억 안쪽으로 집을 알아보는 분이라면 이게 궁금하실 거예요.
- 답부터 말하면, 광명까지 넣은 스물여섯 곳 가운데 비싼 순으로 18번째였습니다. 중간보다 아래예요.
- 광명이 서울보다 비싸다는 말과는 꽤 다르죠. 그런데 그 말이 아주 틀린 것도 아니었어요.
- 철산동 84㎡ 거래를 전부 모았어요.
- 가운데 값이 9억 안쪽인 단지가 몇 곳인지, 그리고 오래된 단지가 새 단지보다 비쌌던 곳이 어디인지는 뒤에서 하나씩 짚을게요.
Measured: 57% of viewers still watching at 30 s (418 views, average view 38.7%). Biggest drops: 0:00~0:05 -22%p on "안녕하세요, 파이어맵입니다. 오늘은 광명 아파트 실거래가 이야기입니다."; 0:25~0:31 -8%p on "광명이 서울보다 비싸다는 말과는 꽤 다르죠. 그런데 그 말이 아주 틀린 것도 아니었어요."; 1:58~2:03 -4%p on "거래가 적으면 몇 건에 값이 크게 흔들려서, 조심해서 보셔야 해요."

Problem:
Write the Korean narration script for our YouTube video titled "연봉 실수령액, 연봉 5천이면 통장엔 월 357만원… 직장인 100명 중 몇 번째일까".
<INS>

Our output and its measured result (no ground truth answer exists):
Opening narration (first 30 s):
- 안녕하세요, 파이어맵입니다. 오늘은 연봉 실수령액 이야기입니다.
- 연봉 5천이면, 통장에는 한 달에 얼마가 들어올까요?
- 답은 357만원쯤입니다.
- 그럼 우리나라 직장인 백 명을 줄 세우면, 이 연봉은 몇 번째 정도일까요?
- 앞에서 서른세 명 안에 들어요.
- 상위 33% 안쪽이라는 뜻이에요.
- 오늘은 연봉이 천만원 올라도 통장이 가장 덜 느는 구간을 찾아봅니다.
- 처음 보시는 분을 위해, 먼저 '연봉'이 어떤 돈인지부터요.
- 이런 댓글이 있었어요. 연봉이 기본급인지, 상여금을 넣는지, 원천징수에 찍힌 금액인지.
Measured: 69% of viewers still watching at 30 s (652 views, average view 31.3%). Biggest drops: 0:16~0:22 -11%p on "상위 33% 안쪽이라는 뜻이에요."; 0:00~0:05 -10%p on "안녕하세요, 파이어맵입니다. 오늘은 연봉 실수령액 이야기입니다."; 0:27~0:33 -10%p on "이런 댓글이 있었어요. 연봉이 기본급인지, 상여금을 넣는지, 원천징수에 찍힌 금액인지."

Problem:
Write the Korean narration script for our YouTube video titled "나스닥100에 SCHD를 섞으면 덜 떨어질까? 섞는 비율별 실제 결과".
<INS>

Our output and its measured result (no ground truth answer exists):
Opening narration (first 30 s):
- 15년 전에 1억을 넣었다면, 나스닥100과 SCHD 중 어디가 얼마나 더 불어났을까요?
- 먼저 환율은 빼고 달러로만 셀게요.
- 그러면 SCHD에만 넣은 1억은 7억 가까이 됐어요.
- 나스닥100에만 넣었다면 13억이 넘었고요.
- 반씩 나눠 넣었다면 그 사이, 10억 정도였습니다.
- 그런데 5년 전에 넣었다면, 반반과 나스닥100에만 넣은 쪽의 차이가 거의 사라집니다.
- 원화로 다시 세면, 나스닥100에만 넣은 1억은 16억이 넘어요.
- 반반은 12억쯤이고요, 둘 다 환율이 오른 몫까지 들어간 값이에요.
- 세금을 떼면 또 달라지고요.
Measured: 63% of viewers still watching at 30 s (596 views, average view 33.9%). Biggest drops: 0:04~0:09 -9%p on "먼저 환율은 빼고 달러로만 셀게요."; 0:19~0:24 -7%p on "그런데 5년 전에 넣었다면, 반반과 나스닥100에만 넣은 쪽의 차이가 거의 사라집니다."; 0:39~0:44 -6%p on "끝까지 보시면, 같은 1억이라도 미국 상품을 직접 샀느냐, 국내 상장 상품을 샀느냐에 따라 3억 넘게 갈린 경우도 숫자로 보실 수 있어요."


Generate an instruction that is different from all the instructions <INS> above, and has a higher score than all the instructions <INS> above. The instruction should begin with <INS> and end with </INS>. The instruction should be concise, effective, and generally applicable to all problems above.
```
