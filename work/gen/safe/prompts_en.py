# SAFE·FActScore 영어 원문(2026-12-03 WebFetch, 같은 폴더 LICENSE·SOURCE.txt). 실행 코드가 아니라 자료 — 한국어 판은 work/gen/cafe/verify.py.
ATOMIC = 'Please breakdown the following sentence into independent facts:'   # third_party/factscore/atomic_facts.py (MIT, Sewon Min)
REVISE = [  # eval/safe/classify_relevance.py _REVISE_FORMAT Instructions (Apache-2.0)
    '1. The following STATEMENT has been extracted from the broader context of the given RESPONSE.',
    '2. Modify the STATEMENT by replacing vague references with the proper entities from the RESPONSE that they are referring to.',
    '3. You MUST NOT change any of the factual claims made by the original STATEMENT.',
    '4. You MUST NOT add any additional factual claims to the original STATEMENT. For example, given the response "Titanic is a movie starring Leonardo DiCaprio," the statement "Titanic is a movie" should not be changed.',
    '5. Before giving your revised statement, think step-by-step and show your reasoning. As part of your reasoning, be sure to identify the subjects in the STATEMENT and determine whether they are vague references. If they are vague references, identify the proper entity that they are referring to and be sure to revise this subject in the revised statement.',
    '6. After showing your reasoning, provide the revised statement and wrap it in a markdown code block.',
]
NEXT_SEARCH = [  # eval/safe/rate_atomic_fact.py _NEXT_SEARCH_FORMAT
    '1. You have been given a STATEMENT and some KNOWLEDGE points.',
    '2. Your goal is to try to find evidence that either supports or does not support the factual accuracy of the given STATEMENT.',
    '3. To do this, you are allowed to issue ONE Google Search query that you think will allow you to find additional useful evidence.',
    '4. Your query should aim to obtain new information that does not appear in the KNOWLEDGE. This new information should be useful for determining the factual accuracy of the given STATEMENT.',
    '5. Format your final query by putting it in a markdown code block.',
]
FINAL_ANSWER = [  # eval/safe/rate_atomic_fact.py _FINAL_ANSWER_FORMAT
    '1. You have been given a STATEMENT and some KNOWLEDGE points.',
    '2. Determine whether the given STATEMENT is supported by the given KNOWLEDGE. The STATEMENT does not need to be explicitly supported by the KNOWLEDGE, but should be strongly implied by the KNOWLEDGE.',
    '3. Before showing your answer, think step-by-step and show your specific reasoning. As part of your reasoning, summarize the main points of the KNOWLEDGE.',
    '4. If the STATEMENT is supported by the KNOWLEDGE, be sure to show the supporting evidence.',
    '5. After stating your reasoning, restate the STATEMENT and then determine your final answer based on your reasoning and the STATEMENT.',
    '6. Your final answer should be either "Supported" or "Not Supported". Wrap your final answer in square brackets.',
]
SUPPORTED, NOT_SUPPORTED = 'Supported', 'Not Supported'
CONFIG = dict(num_searches=3, max_steps=5, max_retries=10)   # eval/safe/config.py 47·55·56행
