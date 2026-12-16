# STORM(Stanford OVAL, MIT — work/gen/storm/LICENSE·SOURCE.txt) storm_wiki 네 단계를 한국어 카페 정보글용으로 옮긴 것.
#   §3.1 관점 찾기(persona_generator.py) → §3.2 관점별 질문-답 대화(knowledge_curation.py) → §3.3 개요(outline_generation.py)
#   → §3.4 절별 작성(article_generation.py) → 다듬기(article_polish.py). 단계 순서는 engine.py run() 390·401·419·439행 그대로.
# 프롬프트: 영어 원문은 work/gen/storm/signatures.py(출처 줄 포함). 아래 KO는 그 원문을 줄 단위로 옮긴 것이고,
#   원문과 뜻이 달라진 곳은 KO_WHY에 (원문 낱말 → 바꾼 말, 이유)로 적었다. 적히지 않은 문장은 뜻을 바꾸지 않고 옮긴 것.
# 기본값은 engine.py STORMWikiRunnerArguments 그대로(SIG.ENGINE_DEFAULTS): 대화 3턴·관점 3개(+기본 관점)·턴마다 검색어 3개·검색 결과 3개·절마다 3개.
import concurrent.futures, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'storm')); sys.path.insert(0, HERE)
import signatures as S
from llm import llm
import rm as RMmod

D = S.ENGINE_DEFAULTS
STOP_KO = '도와주셔서 정말 고맙습니다!'

# ───────── 프롬프트(영어 원문 → 한국어) ─────────
KO = {
    'GenPersona': {
        'doc': ("'{topic}'에 대한 충실한 네이버 카페 정보글을 함께 쓸 필자 여러 명을 골라야 합니다. "
                "각 필자는 이 주제와 관련된 서로 다른 관점·역할·소속을 대표합니다. "
                "관련 주제의 다른 글 목차를 참고해도 됩니다. 필자마다 무엇에 집중할지 설명을 붙이세요.\n"
                "다음 꼴로 답하세요: 1. 필자 1 짧은 요약: 설명\n2. 필자 2 짧은 요약: 설명\n..."),
        'topic': '관심 주제:', 'examples': '참고할 관련 글 목차:\n'},
    'AskQuestionWithPersona': {
        'doc': ("당신은 경험 많은 네이버 카페 정보글 필자이고 특정 글을 쓰려 합니다. "
                "정보글 필자라는 정체성 외에, 이 주제를 조사할 때 특별히 집중하는 점이 있습니다.\n"
                "지금 전문가와 대화하며 정보를 얻고 있습니다. 더 쓸모 있는 정보를 얻도록 좋은 질문을 하세요.\n"
                f"더 물을 것이 없으면 \"{STOP_KO}\"라고 말해 대화를 끝내세요.\n"
                "한 번에 질문 하나만 하고, 이미 물은 것은 다시 묻지 마세요. 질문은 쓰려는 주제와 관련 있어야 합니다."),
        'topic': '쓰려는 주제: ', 'persona': '정보글 필자라는 것 말고 당신의 관점: ', 'conv': '대화 기록:\n'},
    'AskQuestion': {
        'doc': ("당신은 경험 많은 네이버 카페 정보글 필자입니다. 쓰려는 주제의 정보를 얻으려고 전문가와 대화하고 있습니다. "
                "주제와 관련해 더 쓸모 있는 정보를 얻도록 좋은 질문을 하세요.\n"
                f"더 물을 것이 없으면 \"{STOP_KO}\"라고 말해 대화를 끝내세요.\n"
                "한 번에 질문 하나만 하고, 이미 물은 것은 다시 묻지 마세요. 질문은 쓰려는 주제와 관련 있어야 합니다."),
        'topic': '쓰려는 주제: ', 'conv': '대화 기록:\n'},
    'QuestionToQuery': {
        'doc': ("네이버 검색으로 질문에 답하려 합니다. 검색창에 무엇을 입력하겠습니까?\n"
                "쓸 검색어를 다음 꼴로 적으세요:\n- 검색어 1\n- 검색어 2\n...\n- 검색어 n"),
        'topic': '이야기하는 주제: ', 'question': '답하려는 질문: '},
    'AnswerQuestion': {
        'doc': ("당신은 정보를 잘 다루는 전문가입니다. 당신이 아는 주제로 네이버 카페 정보글을 쓰려는 필자와 대화하고 있습니다. "
                "관련 정보를 모았고, 이제 그 정보로 답을 만듭니다.\n"
                "답은 되도록 많은 정보를 담되, 모든 문장이 모은 정보로 뒷받침되게 하세요. "
                "[모은 정보]가 [주제]나 [질문]과 바로 관련 없으면, 있는 정보로 가장 관련 있는 답을 하세요. "
                "알맞은 답을 만들 수 없으면 “있는 정보로는 이 질문에 답할 수 없습니다”라고 답하고 한계나 빈틈을 설명하세요."),
        'topic': '이야기하는 주제:', 'conv': '질문:\n', 'info': '모은 정보:\n',
        'answer': '이제 답하세요. (되도록 여러 출처를 쓰고, 지어내지 마세요.)\n'},
    'WritePageOutline': {
        'doc': ("네이버 카페 정보글의 개요를 쓰세요.\n다음 꼴로 쓰세요:\n"
                "1. \"# 제목\"은 절 제목, \"## 제목\"은 소절 제목, \"### 제목\"은 그 아래 제목을 나타냅니다.\n"
                "2. 다른 정보는 넣지 마세요.\n3. 주제 이름 자체는 개요에 넣지 마세요."),
        'topic': '쓰려는 주제: ', 'outline': '네이버 카페 정보글 개요를 쓰세요:\n'},
    'WritePageOutlineFromConv': {
        'doc': ("네이버 카페 정보글의 개요를 고치세요. 일반 정보를 다룬 초안 개요가 이미 있습니다. "
                "이제 정보를 찾는 대화에서 배운 것을 바탕으로 개요를 더 알차게 고치려 합니다.\n다음 꼴로 쓰세요:\n"
                "1. \"# 제목\"은 절 제목, \"## 제목\"은 소절 제목, \"### 제목\"은 그 아래 제목을 나타냅니다.\n"
                "2. 다른 정보는 넣지 마세요.\n3. 주제 이름 자체는 개요에 넣지 마세요."),
        'topic': '쓰려는 주제: ', 'conv': '대화 기록:\n', 'old_outline': '지금 개요:\n',
        'outline': '네이버 카페 정보글 개요를 쓰세요(\"# 제목\"은 절 제목, \"## 제목\"은 소절 제목, ...):\n'},
    'WriteSection': {
        'doc': ("모은 정보를 바탕으로 네이버 카페 정보글의 한 절을 쓰세요.\n\n다음 꼴로 쓰세요:\n"
                "1. \"# 제목\"은 절 제목, \"## 제목\"은 소절 제목, \"### 제목\"은 그 아래 제목을 나타냅니다.\n"
                "2. 문장 안에 [1], [2], ..., [n]을 쓰세요(예: \"서울은 대한민국의 수도입니다.[1][3]\"). "
                "끝에 참고 자료·출처 절을 따로 넣을 필요는 없습니다."),
        'info': '모은 정보:\n', 'topic': '글의 주제: ', 'section': '써야 할 절: ',
        'output': '알맞은 인용 번호를 문장 안에 달아 절을 쓰세요(# 절 제목으로 시작하세요. 글 제목을 넣거나 다른 절을 쓰지 마세요):\n'},
    'WriteLeadSection': {
        'doc': ("주어진 네이버 카페 정보글의 첫머리(리드)를 다음 지침대로 쓰세요:\n"
                "1. 첫머리만 읽어도 글의 주제를 간결하게 알 수 있어야 합니다. 주제가 무엇인지 밝히고, 맥락을 잡고, 왜 알 만한지 설명하고, "
                "가장 중요한 점을 요약하세요. 눈에 띄는 논란이 있으면 그것도 넣으세요.\n"
                "2. 첫머리는 간결하게, 잘 짜인 문단 네 개 이하로 쓰세요.\n"
                "3. 첫머리도 알맞게 출처를 다세요. 필요한 곳에 문장 안 인용 번호를 다세요(예: \"서울은 대한민국의 수도입니다.[1][3]\")."),
        'topic': '글의 주제: ', 'draft_page': '초안:\n', 'lead_section': '첫머리를 쓰세요:\n'},
    'PolishPage': {
        'doc': ("당신은 글에서 되풀이된 정보를 찾아 지우는 데 능한 충실한 편집자입니다. 글에 되풀이가 없게 하세요. "
                "되풀이가 아닌 부분은 지우지 않습니다. 문장 안 인용 번호와 글 구조(\"#\", \"##\" 등)는 알맞게 그대로 둡니다. "
                "다음 글에 이 일을 하세요."),
        'draft_page': '초안 글:\n', 'page': '고친 글:\n'},
}
KO_WHY = [
    ('Wikipedia page/editor/writer', '네이버 카페 정보글/필자', '대상 매체가 네이버 카페(파이어맵 카페 정보글)'),
    ('Google search', '네이버 검색', '검색기를 네이버 공개 검색으로 바꿈(rm.py) — 유료 검색 API 금지'),
    ('FindRelatedTopic(LLM이 관련 위키 주소 추천) + get_wiki_page_title_and_toc', '네이버 통합검색 상위 블로그 글의 제목·첫 문단(rm.blog_post)',
     'LLM이 네이버 주소를 지어내면 못 연다 — 실제 검색 결과 주소만 쓴다'),
    ('Thank you so much for your help!', STOP_KO, '한국어 대화라 멈춤 말도 한국어(영어 원문 말도 같이 받아 준다)'),
    ('"The capital of the United States is Washington, D.C.[1][3]."', '"서울은 대한민국의 수도입니다.[1][3]"', '보기 문장만 한국어'),
    ('dspy.Predict 템플릿', 'docstring + 필드 prefix를 줄로 이어 붙인 글', 'dspy를 설치·실행하지 않는다(외부 저장소 실행 금지)'),
    ('StormInformationTable 임베딩 유사도(SentenceTransformer)', 'rm.overlap 글자 두 개 묶음 겹침', '외부 모델 내려받기 금지'),
]
# STORM에 없는데 덧붙인 줄(이유가 STORM 밖이라 따로 둠) — 원문 프롬프트 뒤에 붙인다.
ADD_READER = ('독자: 네이버 카페에서 배당·지수·부동산 투자 정보를 찾는 50대 전후 독자. 쉬운 말로, 한 문장에 사실 하나. 한국어로 쓰세요.'
              )  # 근거: naverpost.py understand_block('경제 모르는 58세' 심사관) · aitell.py scope_check('50대 전후 퇴직·노후') · 사장님 11/19 주제 범위
ADD_NUM = ('숫자(금액·비율·날짜)는 모은 정보에 적힌 값을 그대로만 쓰세요. 직접 계산하거나 반올림해 새 숫자를 만들지 마세요. '
           '모은 정보에 없는 숫자는 쓰지 마세요. 숫자가 든 문장을 세 줄 넘게 잇지 말고, 날짜·금액 나열은 결론 한 줄로 줄이세요.')  # 뒷부분 근거: work/readcheck 지적 '숫자가 많은 문장이 네 줄 연달아 — 표로 빼거나 결론만 남긴다'(12/3 시험)  # 근거: 사장님 12/2 지시 '숫자는 원문 출처 없으면 쓰지 않는다' — pack.verify_numbers가 코드로 다시 본다
# 12/17 사장님 "카페 글도 이 기준으로 바꿔" — research/longform/loop/RULES.md 5-1 '원론 금지·중급 이상만' ①~⑧,
#   근거 reports/시장 수요 주제 조사.md 3-1(용어 질문 1,442개 중 18개)·6절(깊은 분석은 첫머리에 결과 숫자, 용어 설명 없음)·9절(기준일·가정·반례·조건, 추임새 없음).
#   코드 검사는 elements.py term_def·lead_number·basis_date·legal_ad·filler(checklist → Self-Refine)가 한다. 이 줄은 처음부터 그렇게 쓰게 하는 지시.
ADD_SRC = ('모은 정보 번호 옆 "(공식 원문)" 조각의 숫자만 쓰세요. "(2차 글)" 조각의 숫자(금액·비율·날짜)는 본문에 옮기지 마세요 — 공식 원문에 없는 숫자가 든 문장은 검증에서 통째로 빠집니다.')   # 12/17 노도강 시험(write_sections 주석)
ADD_MID = ('독자는 이미 투자 중인 사람입니다. 용어·개념을 풀어 설명하는 문단과 "~이란 ~을 말합니다" 같은 정의 문장은 쓰지 마세요. '
           '첫 문단 첫 문장부터 결과 숫자(모은 정보의 값)를 주세요. 숫자가 어느 날짜 기준인지(기준일)와 계산 가정(금액·기간·세율 등)을 문장으로 밝히세요. '
           '결론에는 그 결론에 불리한 숫자나 경우(반례)를 하나 함께 쓰고, "이런 조건이면 이런 결과였다"처럼 조건을 붙여 끝내세요. '
           '사라·팔라는 권유, 목표가, 수익 약속은 쓰지 마세요. 사람 말투를 흉내 내는 추임새·더듬는 말은 넣지 마세요.')
ADD_MID_OUTLINE = ('개요에 "~란 무엇인가", "기본 개념", "용어 정리", "초보 가이드" 같은 설명 절을 넣지 마세요. '
                   '절은 계산 결과·비교·조건별 결과·반례처럼 이미 투자 중인 독자가 다음 결정을 내릴 때 막히는 것으로 짜세요.')
# 주제별 요구(RULES.md 5-1 ③·④·⑦·⑧). 값은 모은 정보에 있을 때만 — 없으면 그 항목을 쓰지도, '없다'고 말하지도 않는다(elements.no_info와 맞춤)
MID_TOPIC = [
    (r'배당|분배금|커버드콜|SCHD|JEPQ|JEPI|월배당', '배당은 수익률 하나로 끝내지 마세요. 모은 정보에 값이 있으면 세후 수령액, 건강보험료·금융소득종합과세(2천만원) 영향, '
     '분배금을 포함한 총수익, 배당 지속성(배당성향·배당 줄인 이력)까지 쓰세요. 값이 없는 항목은 쓰지 말고 없다고 말하지도 마세요.'),
    (r'부동산|아파트|실거래|전세|집값|재건축|주담대|DSR|청약|급지|갈아타', '부동산은 모은 정보에 현행 정책(대출 LTV·DSR, 토지거래허가, 취득·보유·양도세, 재건축 규제) 원문이 있으면 '
     '그 원문 기준으로 쓰고 발표만 된 정책은 "발표안"이라고 구분하세요. 지역은 같은 생활권 2~3곳을 같은 지표(거래량, 전고점 대비 하락률, 전세 차이, 옆 단지와의 가격 차)로 나란히 비교하세요. '
     '지금 나와 있는 매물의 호가·조건은 쓰지 말고 이미 거래된 실거래만 쓰세요. 단지 순위를 매기거나 사라고 하지 마세요.'),
    (r'주식|저평가|가치\s?함정|PER|PBR|종목|삼성전자', '주식이 싸 보이면 왜 싼지 따져 가치 함정인지 점검하세요: 이익이 줄어든 원인이 일시적인지 구조적인지, 일회성 이익, '
     '부채, 지배구조(주주환원). 모은 정보에 있는 값으로만 쓰고, 이 판단이 틀리는 조건을 하나 밝히세요.'),
]
# 12/17 사장님: "카페에 글 쓸 때 내용에 쓸데없는 출처 같은 걸 넣어서 지저분하게 쓰지 마." (카페·블로그 모두)
#   실제 예 work/research/helio1203/pkg: c00 결과 숫자 뒤 '자료는 국토교통부… 12월 2일에 내려받아… 직거래는 뺐어요', c01 용어·방법 절, c06 끝 출처·안내 다섯 줄.
#   출처는 pack.footer가 글 맨 끝 한 줄('기준일 … · 출처 …')로 붙이고, elements.source_clutter가 본문에 남은 출처·방법 말을 잡는다.
ADD_CLEAN = ('본문에는 숫자와 그 해석만 쓰세요. 자료를 어디서 어떻게 받았는지(출처 이름, "자료는 ~", "~에서 내려받아"), 무엇을 뺐는지, 용어 뜻은 쓰지 마세요. '
             '"출처", "자료:", "※", 인터넷 주소도 본문에 쓰지 마세요 — 출처는 글 맨 끝 한 줄에 코드가 붙입니다. '
             '결론을 바꿀 수 있는 한계만 한 문장으로 쓰세요(예: "11월 계약은 아직 덜 신고돼 바뀔 수 있습니다", "거래가 2건뿐입니다").')
def mid(topic):
    """ADD_MID + ADD_CLEAN + 주제에 걸린 주제별 요구 줄 — run.py·blog.py가 지시문(extra) 뒤에 붙인다."""
    return '\n'.join([ADD_MID, ADD_CLEAN] + [t for pat, t in MID_TOPIC if re.search(pat, topic or '')])


# dspy.Predict(Signature)(**fields) 대신 프롬프트는 모두 '한국어 docstring + 덧붙인 줄 + 빈 줄 + 필드마다 prefix+값 + 출력 prefix' 꼴로 이어 붙인다.


def limit_words(s, n):
    """utils.py ArticleTextProcessing.limit_word_count_preserve_newline — 줄을 지키며 낱말 n개까지."""
    out, c = [], 0
    for line in s.split('\n'):
        w = line.split()
        if c + len(w) > n:
            out.append(' '.join(w[:n - c])); break
        out.append(line); c += len(w)
    return '\n'.join(out).strip()


def remove_citations(s):
    return re.sub(S.CITE_RE, '', s)


# ───────── §3.1 관점 찾기 ─────────
def personas(topic, related):
    """persona_generator.py CreateWriterWithPersona + StormPersonaGenerator.generate_persona(max_num_persona=3, 기본 관점 앞에)."""
    examples = '\n\n'.join(f"제목: {r['title']}\n" + '\n'.join('  - ' + p[:70] for p in r['paras'][:6]) for r in related) or 'N/A'
    out = llm('\n'.join([KO['GenPersona']['doc'].format(topic=topic), ADD_READER, '', KO['GenPersona']['topic'] + topic,
                         KO['GenPersona']['examples'] + examples, '필자 목록:']), 'GenPersona')
    ps = []
    for ln in out.split('\n'):
        m = re.search(S.PERSONA_RE, ln)
        if m: ps.append(m.group(1).strip().strip('*'))
    default = '기본 사실 필자: 주제의 기본 사실을 넓게 다루는 데 집중하는 필자.'   # = S.DEFAULT_PERSONA
    return [default] + ps[:D['max_perspective']]


# ───────── §3.2 관점별 질문-답 대화 ─────────
def conv_history(turns):
    """knowledge_curation.py WikiWriter.forward 103~114행: 최근 4턴만 답을 보이고(인용 번호 뺌) 그 전은 질문만, 2,500낱말."""
    c = []
    for t in turns[:-4]: c.append(f"나: {t['q']}\n전문가: 자리가 모자라 답은 줄입니다.")
    for t in turns[-4:]: c.append(f"나: {t['q']}\n전문가: {remove_citations(t['a'])}")
    c = limit_words('\n'.join(c).strip(), S.WORDS['conv_history'])
    return c or 'N/A'


def expert(topic, question, rm):
    """knowledge_curation.py TopicExpert.forward 199~235행."""
    qo = llm(
        '\n'.join([KO['QuestionToQuery']['doc'], '', KO['QuestionToQuery']['topic'] + topic, KO['QuestionToQuery']['question'] + question, '검색어:']), 'QuestionToQuery')
    queries = [q.replace('-', ' ').strip().strip('"').strip() for q in qo.split('\n')]   # 202~207행: '-' 빼고 공백·따옴표 벗김
    queries = [q for q in queries if q and not q.endswith(':')][:D['max_search_queries_per_turn']]
    results = rm.forward(queries)
    if not results: return queries, [], '정보를 찾지 못했습니다. 다른 질문을 해 주세요.'   # = S.NO_INFO
    info = ''
    for n, r in enumerate(results):
        info += '\n'.join(f'[{n + 1}]: {s}' for s in r['snippets'][:1])
        info += '\n\n'
    info = limit_words(info, S.WORDS['expert_info'])
    try:
        a = llm('\n'.join([KO['AnswerQuestion']['doc'], ADD_NUM, '', KO['AnswerQuestion']['topic'] + topic,
                           KO['AnswerQuestion']['conv'] + question, KO['AnswerQuestion']['info'] + info, KO['AnswerQuestion']['answer']]), 'AnswerQuestion')
    except Exception:
        a = '이 질문에는 답할 수 없습니다. 다른 질문을 해 주세요.'   # = S.NO_ANSWER
    return queries, results, a.strip()


def converse(topic, persona, rm):
    """knowledge_curation.py ConvSimulator.forward: max_turn번 묻고 답한다. 빈 질문이나 멈춤 말이면 끝."""
    turns = []
    for _ in range(D['max_conv_turn']):
        k = KO['AskQuestionWithPersona'] if persona else KO['AskQuestion']
        p = [k['doc'], ADD_READER, '', k['topic'] + topic] + ([k['persona'] + persona] if persona else []) + [k['conv'] + conv_history(turns), '질문:']
        q = llm('\n'.join(p), 'AskQuestion').strip()
        if not q: break
        if q.startswith(STOP_KO) or q.startswith(S.STOP_PHRASE): break
        queries, results, a = expert(topic, q, rm)
        turns.append({'q': q, 'a': a, 'queries': queries, 'results': results})
    return turns


def curate(topic, ps, rm, threads=4):
    """StormKnowledgeCurationModule.research: 관점마다 대화를 동시에 돌린다(max_thread_num 10 — Gemini 429 때문에 4로 줄임)."""
    with concurrent.futures.ThreadPoolExecutor(min(threads, D['max_thread_num'])) as ex:
        return list(zip(ps, ex.map(lambda p: converse(topic, p, rm), ps)))


# ───────── §3.3 개요 ─────────
def clean_outline(s):
    """utils.py clean_up_outline 요지: '#' 줄만 남기고 참고·각주·외부 링크·요약 절과 [..]을 뺀다."""
    out = []
    for ln in s.split('\n'):
        ln = ln.strip()
        if not ln.startswith('#'): continue
        if re.search(r'참고|출처|각주|외부 링크|관련 글|함께 보면', ln): continue
        out.append(re.sub(r'\[.*?\]', '', ln).strip())
    return '\n'.join(out)


def outline(topic, convs):
    """outline_generation.py WriteOutline.forward: 주제만으로 초안 → 대화로 고친 개요. 둘 다 돌려준다(engine.py는 초안도 저장)."""
    draft = clean_outline(llm('\n'.join([KO['WritePageOutline']['doc'], ADD_READER, ADD_MID_OUTLINE, '', KO['WritePageOutline']['topic'] + topic,
                                         KO['WritePageOutline']['outline']]), 'WritePageOutline'))
    dlg = [t for _, ts in convs for t in ts if '쓰려는 주제' not in t['q'] and '쓰려는 주제' not in t['a']]   # 원문: 'topic you'가 든 턴은 뺀다
    conv = '\n'.join(f"정보글 필자: {t['q']}\n전문가: {t['a']}" for t in dlg)
    conv = limit_words(remove_citations(conv), S.WORDS['outline_conv'])
    k = KO['WritePageOutlineFromConv']
    final = clean_outline(llm('\n'.join([k['doc'], ADD_READER, ADD_MID_OUTLINE, '', k['topic'] + topic, k['conv'] + conv, k['old_outline'] + draft, k['outline']]),
                              'WritePageOutlineFromConv'))
    return draft, final


# ───────── §3.4 절별 작성 ─────────
def info_table(convs):
    """StormInformationTable: 대화에서 나온 검색 결과를 주소+제목으로 묶어 한 표로(조각은 합침)."""
    tab, idx = [], {}
    for _, ts in convs:
        for t in ts:
            for r in t['results']:
                key = r['url'] + '|' + r['title']
                if key not in idx:
                    idx[key] = len(tab); tab.append(dict(r, snippets=list(r['snippets'])))
    return tab


def retrieve(tab, queries, k):
    """StormInformationTable.retrieve_information: 검색어마다 가장 가까운 조각 k개(임베딩 대신 rm.overlap). 공식 원문 값 표 문서는 늘 맨 앞에
    (이유: 숫자는 공식 원문에서만 — 사장님 12/2 지시. STORM 원문에는 없는 덧붙임)."""
    pick = []
    for q in queries:
        sc = sorted(((RMmod.overlap(q, r['title'] + ' ' + r['snippets'][0]), i) for i, r in enumerate(tab)), reverse=True)
        for s, i in sc[:k]:
            if s > 0 and i not in pick: pick.append(i)
    for i, r in enumerate(tab):
        if r.get('kind') == '계산' and i not in pick: pick.insert(0, i)   # 공식 원문 값을 모은 표 문서(rm.OfficialRM '계산')
    return pick


SKIP_SEC = re.compile(r'^(들어가며|서론|머리말|도입|결론|맺음|마치며|요약|정리)')   # article_generation.py 96~103행: introduction·conclusion·summary 절은 건너뜀


def clean_section(text):
    """utils.py clean_up_section: 빈 줄 빼기, '요약하면/결론적으로'로 시작하는 줄과 요약·결론 소절 빼기, 끝이 덜 끝난 문장 자르기."""
    out, skip = [], False
    for ln in text.split('\n'):
        s = ln.strip()
        if not s: continue
        if s.startswith('#'):
            skip = bool(re.search(r'요약|결론|정리', s)) and s.startswith('##')
            if not skip: out.append(s)
            continue
        if skip or re.match(r'(요약하면|결론적으로|종합하면|정리하면)', s): continue
        if not re.search(r'[.!?다요]\s*(\[\d+\])*\s*$', s):   # remove_uncompleted_sentences_with_citations 요지
            m = list(re.finditer(r'[.!?](\s*\[\d+\])*', s))
            if not m: continue
            s = s[:m[-1].end()]
        out.append(s)
    return '\n'.join(out)


# AgentWrite(LongWriter, Apache-2.0 — work/gen/agentwrite/LICENSE·SOURCE.txt) agentwrite/prompts/write.txt 한국어 판.
#   12/3 지휘자: 절을 병렬로 쓰면 품질 91.6→88.9(LongWriter 표 2) → STORM 절별 작성을 차례로 바꾸고 '이미 쓴 글 전체'를 넣는다.
AGENTWRITE = ('당신은 뛰어난 글쓰기 도우미입니다. 원래 글쓰기 지시와 제가 계획한 글쓰기 단계를 드립니다. 제가 이미 쓴 글도 드립니다. '
              '글쓰기 지시, 글쓰기 단계, 이미 쓴 글을 바탕으로 다음 문단을 이어 쓰도록 도와주세요.\n\n'
              '글쓰기 지시:\n$INST$\n\n글쓰기 단계:\n$PLAN$\n\n이미 쓴 글:\n$TEXT$\n\n'
              '원래 글쓰기 지시, 글쓰기 단계, 이미 쓴 글을 아울러 이제 $STEP$을(를) 이어 쓰세요. 필요하면 맨 앞에 작은 소제목을 붙여도 됩니다. '
              '쓴 문단만 내놓고 이미 쓴 글을 되풀이하지 마세요. 아직 쓰는 중인 글이므로 열린 결말이나 다른 수사적 장치는 빼세요.')


def write_sections(topic, outl, tab, extra=''):   # extra: 덧붙일 지시 줄(cafe/run.py — optimize 지시문). 없으면 원래와 같다
    """article_generation.py StormArticleGenerationModule: 첫째 단계 절마다 검색 → WriteSection. 인용 번호는 절 안 번호 → 표 번호로 바꾼다(update_citation_index)."""
    secs, cur = [], None
    for ln in outl.split('\n'):
        if re.match(r'#\s', ln): cur = [ln[2:].strip(), []]; secs.append(cur)
        elif cur and ln.startswith('#'): cur[1].append(ln.lstrip('#').strip())
    out = []
    def one(sec):
        title, subs = sec
        if SKIP_SEC.match(title): return None
        pick = retrieve(tab, [title] + subs, D['retrieve_top_k'])
        # 12/17 노도강 시험: 정보 조각에 출처 종류가 안 보여 2차 글(블로그·카페) 숫자로 절을 썼고, verify가 그 문장을 다 빼서 소제목만 남았다(42문장 중 유지 6).
        #   검증 기준(verify.py ① 숫자는 공식 원문에만)과 같은 표시를 쓰는 단계에 미리 보여 준다 — 기준은 그대로, 쓰는 쪽을 맞춘다.
        info = ''.join(f"[{n + 1}] {'(공식 원문)' if tab[i].get('official') else '(2차 글 — 숫자는 쓰지 않음)'}\n" + '\n'.join(tab[i]['snippets']) + '\n\n' for n, i in enumerate(pick))
        info = limit_words(info, S.WORDS['section_info'])
        k = KO['WriteSection']
        sec_outline = '\n'.join(['# ' + title] + ['## ' + s for s in subs])
        inst = '\n'.join([k['doc'], ADD_READER, ADD_NUM, ADD_SRC] + ([extra] if extra else []) + ['', k['info'] + info, k['topic'] + topic, k['section'] + sec_outline, k['output']])
        txt = llm(AGENTWRITE.replace('$INST$', inst).replace('$PLAN$', outl).replace('$TEXT$', '\n\n'.join(out) or '(아직 없음)')
                  .replace('$STEP$', f"'{title}' 절"), 'WriteSection+AgentWrite')
        txt = clean_section(txt)
        txt = re.sub(r'\[(\d+)\]', lambda m: f'[{pick[int(m.group(1)) - 1] + 1}]' if 0 < int(m.group(1)) <= len(pick) else '', txt)
        return txt
    for sec in secs:   # AgentWrite: 차례로(STORM 원래는 절마다 동시에 — article_generation.py ThreadPoolExecutor)
        r = one(sec)
        if r: out.append(r)
    return out


# ───────── 다듬기 ─────────
def polish(topic, sections, dedupe=False, extra=''):   # extra: 덧붙일 지시 줄(cafe/run.py). 없으면 원래와 같다
    """article_polish.py StormArticlePolishingModule: 첫머리(WriteLeadSection) + (remove_duplicate=True일 때만) PolishPage. engine.py 기본은 False."""
    draft = '\n\n'.join(sections)
    k = KO['WriteLeadSection']
    lead = llm('\n'.join([k['doc'], ADD_READER, ADD_NUM] + ([extra] if extra else []) + ['', k['topic'] + topic, k['draft_page'] + draft, k['lead_section']]), 'WriteLeadSection')
    if '첫머리:' in lead: lead = lead.split('첫머리:')[-1]          # 93~94행: 'The lead section:' 뒤만
    if 'The lead section:' in lead: lead = lead.split('The lead section:')[-1]
    lead = '\n'.join(l for l in lead.strip().split('\n') if not l.startswith('#'))
    if dedupe:
        k = KO['PolishPage']
        draft = llm('\n'.join([k['doc'], '', k['draft_page'] + draft, k['page']]), 'PolishPage').strip()
    return lead.strip(), draft
