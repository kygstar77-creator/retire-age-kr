# OPRO step 0 — yt_title (2026-12-03T04:22+09:00)

최적화 LLM 호출: [('opro0_0', 'codex', 15), ('opro0_1', 'codex', 10), ('opro0_2', 'codex', 11), ('opro0_3', 'codex', 10), ('opro0_4', 'codex', 12), ('opro0_5', 'codex', 11), ('opro0_6', 'codex', 14), ('opro0_7', 'codex', 13)]

## 점수가 붙은 지시문(메타 프롬프트에 들어간 것)

- score 4 · step -1 · ""

## 새 지시문(판정기 사전 채점 → 상위 2개만 실측 줄, 나머지는 reserve)

1. 한국어 제목은 시청자가 궁금해할 핵심 질문이나 의외의 비교를 앞세우고, 답을 보여 주는 구체적 수치나 결과를 담아 주세요. 영상의 계산 기준과 범위를 지키고, 투자·부동산 판단을 부추기거나 근거보다 강하게 단정하지 마세요.
2. Write a concise Korean YouTube title that turns the most surprising, decision-relevant finding into a clear question or contrast. Use one concrete figure or comparison to spark curiosity, but avoid unsupported claims, investment advice, and cramming in every detail.
3. Write a concise Korean YouTube title that pairs the most surprising verified result with the question or contrast viewers will want explained. Use a concrete number when it sharpens the hook, and avoid claims the video doesn’t support.
4. 제목은 핵심 비교에서 생기는 궁금증을 짧은 질문으로 만들고, 구체적인 대상이나 기간을 덧붙여 답을 확인하고 싶게 하세요. 수치와 결론은 영상 내용에 충실하게 쓰고, 매수 신호나 확정적 예측처럼 과장하지 마세요.
5. Write one Korean YouTube title that leads with the viewer’s most compelling question or surprising finding, then promises a concrete answer from the video. Use a specific hook, but avoid cramming in figures or implying conclusions the evidence does not support.
6. 핵심 숫자와 의외의 비교를 앞세워 궁금증을 만드는 한국어 제목을 쓰세요. 세부 조건은 덜어내되 영상의 실제 결과를 과장하거나 투자·매수 신호처럼 표현하지 마세요.
7. 한국어 제목은 영상의 핵심 질문이나 예상 밖의 대비를 앞세우고, 답을 궁금하게 만드는 구체적 수치 하나를 덧붙이세요. 세부 내용을 나열하거나 근거보다 과장하지 마세요.
8. 한국어 제목 하나만 작성하라. 영상의 핵심에서 가장 의외의 결과나 선명한 대조를 골라 앞세우고, 시청자가 이유나 의미를 궁금해하도록 구체적인 숫자와 자연스러운 질문·반전 표현을 활용하라. 사실을 과장하거나 투자·매수 신호로 오해하게 만들지 말고, 세부 내용을 나열하지 마라.

## 건너뛴 것(OPRO 거르기)


## 메타 프롬프트(그대로)

```
Your task is to generate the instruction <INS>. Below are some previous instructions with their scores. The score ranges from 0 to 100.

text:

score:
4


Below are some problems.

Problem:
Write the YouTube title for our Korean longform video. What the video covers: 삼성전자 주가는 10월 8일 262,000원에서 수요일 10월 14일 232,000원으로 사흘 −11.45%, 100주 평가액은 300만원 줄었습니다. 회사가 8월 24일~10월 6일에 15조원어치 산 자사주 평균값(1주 263,823원, 수수료 제외)보다 12.06% 낮은 값이에요. 회사가 산 값과 견줬을 뿐, 싸다는 뜻이나 바닥·매수 신호는 아니에요. 지나간 종가로 한 계산이고, 투자 권유가 아닙니다.
<INS>

Our output and its measured result (no ground truth answer exists):
Our title: "삼성전자 주가 수요일 종가, 회사가 15조원에 산 자사주 평균값보다 12% 낮았다". Measured: thumbnail-impression click-through rate 3.4% over 29 impressions.

Problem:
Write the YouTube title for our Korean longform video. What the video covers: 송도동 아파트 84㎡대 실거래를 같은 잣대(중간 가격)로 세어 보니, 고점 1년(2021년 7월~2022년 6월) 9억에서 2026년 7~10월 7억 4천만원, 고점의 82%예요. 단지 33곳은 70~97%였고, 가장 낮았던 1년보다는 10% 높아요. '반값'·'6~70%'라는 말이 어디서 나왔는지, 전세는 매매의 몇 %인지도 국토교통부 원자료로 셌습니다.
<INS>

Our output and its measured result (no ground truth answer exists):
Our title: "송도 아파트 84㎡, 실거래 전부 세어 보니 지금 값은 고점의 82%". Measured: thumbnail-impression click-through rate 3.1% over 254 impressions.

Problem:
Write the YouTube title for our Korean longform video. What the video covers: 나스닥100(QQQ)과 SCHD를 섞는 비율별로 2011년 10월 말 1억을 15년 굴려 보면(달러·분배 재투자·해마다 비율 맞춤) SCHD만 6.77억, 반반 10.10억, 나스닥100만 13.56억이었고, 가장 크게 빠진 폭은 −21.5%·−24.0%·−32.6%였어요. 최근 5년으로 자르면 반반이 나스닥100만을 거의 따라왔고, 원화로 다시 세면 환율 몫이 더해졌어요. 미국 상품을 직접 샀을 때와 국내 상장 상품을 샀을 때의 세금 차이까지 한국은행·법제처 원문으로 셌습니다.
<INS>

Our output and its measured result (no ground truth answer exists):
Our title: "나스닥100에 SCHD를 섞으면 덜 떨어질까? 섞는 비율별 실제 결과". Measured: thumbnail-impression click-through rate 5.3% over 2297 impressions.


Generate an instruction that is different from all the instructions <INS> above, and has a higher score than all the instructions <INS> above. The instruction should begin with <INS> and end with </INS>. The instruction should be concise, effective, and generally applicable to all problems above.
```
