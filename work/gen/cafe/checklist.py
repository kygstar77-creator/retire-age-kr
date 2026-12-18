# 글 잘 쓰기 채점 — WritingBench 질의별 기준(arXiv 2503.05244, github.com/X-PLUG/WritingBench Apache-2.0 커밋 ae2d517, work/gen/writingbench/SOURCE.txt)
#   + CheckEval 예/아니오 항목(arXiv 2611.04091) + 인과 문장 SAFE 판정(공식 원문만 지식) + elements.py 코드 검사.
#   py -3.12 work/gen/cafe/checklist.py <pkg> --topic "삼성전자 배당금" --item <글> [--dart 00126380 --name 삼성전자 --from 2018]
# 순서(원문 그대로인 곳과 다른 곳):
#   ① 질의 만들기: 원문 질의 = 사용자가 낸 글쓰기 요청 + 요구. 우리 질의 = 주제 + 매체 + 독자 + 공식 사실표 + elements.REQ(출처 있는 요구 줄).
#   ② 기준 5개: 부록 C.5 프롬프트 한국어판(JSON 칸 이름은 원문 그대로). 같은 질의면 다시 만들지 않는다(고치기 회차마다 같은 자로 잰다 — 원문에 없는 장치).
#   ③ 채점: prompt.py evaluate_prompt(C.6) 한국어판, 기준마다 따로 부르고 평균(calculate_scores.py read_scores_file과 같은 평균).
#   ④ 예/아니오 항목: 기준을 긍정문 점검 질문으로 쪼갬(CheckEval, 부정문은 불일치 5.6배) → 한 번에 답. 통과 = 전부 '예'.
#   ⑤ 인과 문장: 인과 표지가 든 문장을 SAFE 판정 프롬프트(verify.FINAL_KO)로, 지식은 공식 원문 문서만(네이버 검색은 쓰지 않음).
#   ⑥ 코드 검사: elements.check.
# 점수(1~10)로는 막지 않는다(새 숫자 문턱을 짓지 않음). 막는 것은 ④·⑤·⑥ 지적뿐. 점수는 checklist.json에 남겨 되먹임(feedback.py)이 쓴다.
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, WORK)
from llm import llm
import elements as EL
import verify as V

# ── 부록 C.5 (기준 만들기) 한국어판 ──
GEN_SYSTEM = '당신은 주어진 질의에 대한 응답을 평가해 온 경험이 풍부한 전문 평가자입니다.'
GEN_USER = ('다음 질의에 대한 응답을 평가할 엄격한 평가 기준 다섯 개를 만드세요. 각 기준에는 name, criteria_description, 1-2, 3-4, 5-6, 7-8, 9-10 필드가 있어야 합니다. '
            '기준은 세밀한 평가를 강조하고 품질의 미묘한 차이를 가를 수 있게 설계하세요. 관련성, 일관성, 깊이, 구체성, 질의 맥락 준수 같은 문제를 가려낼 수 있어야 합니다. '
            '다른 글은 넣지 마세요. 지정된 JSON 형식으로 기준만 내놓으세요.\n'
            '형식: [{"name": "...", "criteria_description": "...", "1-2": "...", "3-4": "...", "5-6": "...", "7-8": "...", "9-10": "..."}, ...]\n'
            '** 질의 **\n{query}')
# ── 부록 C.6 = prompt.py evaluate_prompt 한국어판 ──
RULES = ('"1-2": "낮은 점수: 제 기능을 못 하게 하는 치명적 결함과 큰 문제.",\n'
         '"3-4": "평균 아래: 전체 효과를 떨어뜨리는 눈에 띄는 부족함이 있어 고쳐야 함.",\n'
         '"5-6": "평균: 충분하지만 모범적이지 않음. 꼭 필요한 요구는 채우는 기본 수준. 대부분의 모델이 받을 수 있는 점수.",\n'
         '"7-8": "평균 위: 능숙하게 해낸 강한 수행이지만 탁월하려면 작은 손질이 필요함.",\n'
         '"9-10": "높은 점수: 모든 면이 가장 알맞게 다뤄진 뛰어난 수행, 흠 없이 효과와 품질이 우수함."')
EVAL = ('질의와 기준에 따라 채점 규칙대로 응답을 평가하세요.\n\n** 채점 규칙 **\n\n' + RULES + '\n\n'
        '-점수마다 응답의 구체적인 강점이나 부족함을 들어 이유를 대세요. 응답의 문구를 그대로 인용해 근거로 삼고, 이유가 구체적이고 기준 요구와 맞으며 이상적인 답과의 핵심 차이를 드러내게 하세요.\n\n'
        '-매우 엄격하게 평가하고 형식이나 길이에 속지 마세요. 겉모습을 넘어 응답을 철저히 평가하세요.\n\n'
        '-응답 내용이 그럴듯해 보이지만 실제로는 지어낸 것(환각)인지 가려내세요.\n\n'
        '-모델이 질의를 실제로 끝내지 않고 소개나 개요만 내놓을 때가 있는데, 이는 실패한 응답으로 봐야 합니다. 잘 가려내세요.\n\n'
        '-점수 범위: 1부터 10 사이 정수\n\n'
        '** 출력 형식 **\n(JSON 파싱을 방해하는 기호는 빼고, reason 안에 " 를 쓰지 마세요)\n아래 JSON 형식으로만 내놓고 다른 것은 쓰지 마세요:\n'
        '```json\n{{\n    "score": 1부터 10 사이 정수,\n    "reason": "응답의 글을 들어 점수를 정한 구체적이고 자세한 근거."\n}}\n```\n\n'
        '** 기준 **\n```{criteria}```\n\n** 질의 **\n```{query}```\n\n** 응답 **\n```{response}```\n\n'
        '아래에 다시 적은 기준에 따라 평가하세요:\n\n```{criteria}```\n\n'
        '** 출력 형식 **\n(JSON 파싱을 방해하는 기호는 빼고, reason 안에 " 를 쓰지 마세요)\n아래 JSON 형식으로만 내놓고 다른 것은 쓰지 마세요:\n'
        '```json\n{{\n    "score": 1부터 10 사이 정수,\n    "reason": "응답의 글을 들어 점수를 정한 구체적이고 자세한 근거."\n}}\n```')
# ── CheckEval(2611.04091 방법) — 이 프롬프트 글은 내가 쓴 한국어(원문 프롬프트 아님) ──
SPLIT = ('아래 평가 기준 다섯 개를 각각, 응답만 보고 "예" 또는 "아니오"로 답할 수 있는 점검 질문으로 쪼개세요. '
         '질문은 모두 긍정문으로 쓰고("~하는가?", "~이 있는가?"), "~하지 않는가?" 같은 부정문은 쓰지 마세요. '
         '"예"가 좋은 글 쪽이 되게 하세요. 기준 설명에 있는 요구만 쓰고 새 요구를 더하지 마세요.\n'
         '형식(JSON만): [{{"criterion": "기준 name", "q": "점검 질문"}}, ...]\n\n** 질의 **\n{query}\n\n** 기준 **\n{criteria}')
ANSWER = ('아래 응답을 읽고 점검 질문마다 "예" 또는 "아니오"로 답하세요. 엄격하게 보고, "아니오"면 문제가 되는 응답 문구를 그대로 quote에 옮기세요. '
          '"예"면 quote는 빈 칸으로 두세요.\n'
          # 12/4 사장님 승인: readcheck 365와 충돌 해소 — 본문 맨 주소는 링크 카드가 끼어 발행이 실패한다(readcheck 365~366, 9/27). 출처는 이름으로 판정
          '판정 규칙: ① 출처를 "연결"·"밝히는지" 묻는 질문은 URL이 없어도, 출처 줄이 구체적인 공식 문서 이름과 기관을 함께 적었으면(예: "DART 분기보고서(삼성전자, 2026.11)") "예"입니다. '
          '"언론 보도"처럼 막연하거나 기관 이름만 적었으면 "아니오"입니다. '
          '② 배당락·기준일·매수 기한을 묻는 질문은, 그해 기준일이 아직 공시되지 않았을 때 "기준일 공시 전 — 한국거래소 공시로 확인"처럼 밝혔으면 "예"입니다. 확인되지 않은 날짜를 적었으면 "아니오"입니다.\n'
          '형식(JSON만): [{{"id": 번호, "answer": "예" 또는 "아니오", "quote": "..."}}, ...]\n\n'
          '** 질의 **\n{query}\n\n** 점검 질문 **\n{items}\n\n** 응답 **\n{response}')

CAUSAL = re.compile(r'때문|이유(는|로|가|를)|덕분|덕에|영향(으로|을 받|이 컸|이 크)|탓|(으)?로 인(해|한)|그 결과|결과(로|적으로)|따라서|그래서|원인|(되|하)면서\s|이어져|비롯(해|된)')
MEDIUM_KO = {'cafe': '네이버 카페', 'blog': '네이버 블로그'}


def _json(t, kind='['):
    t = re.sub(r'^```\w*|```$', '', t.strip(), flags=re.M).strip()
    i, j = t.find(kind), t.rfind(']' if kind == '[' else '}')
    if i < 0 or j < i: return None
    try: return json.loads(t[i:j + 1])
    except Exception:
        try: return json.loads(re.sub(r',\s*([\]}])', r'\1', t[i:j + 1]))
        except Exception: return None


NUMRE = re.compile(r'\d[\d,.]*')


def facts_of(official, n=None, text=None):
    """질의에 넣을 공식 사실: '계산' 문서(원문 값 표)를 앞에, 그다음 원문 문서 — n자까지.
    text(채점할 글)를 주면 원문 문서를 글에 나온 숫자와 겹치는 수 순으로.
    자르지 않는다(n=None) — 12/3 시험: 처음에 둔 3,000자 자르기(근거 없는 숫자)에서 잘린 DART 문서의 값(2021년 1,444원)·배당결정 날짜를 '사실표에 없음'으로 판정했다."""
    used = {m.group(0).replace(',', '') for m in NUMRE.finditer(text or '')}
    hit = lambda d: len(used & {m.group(0).replace(',', '') for m in NUMRE.finditer(' '.join(d['snippets']))})
    docs = sorted(official.docs, key=lambda d: (d.get('kind') != '계산', -hit(d) if text else 0))
    out = '\n\n'.join(f"[{d['title']}]\n" + '\n'.join(d['snippets']) for d in docs)
    return out[:n] if n else out


def build_query(topic, medium, facts=''):
    req = EL.requirements(medium)
    return '\n'.join([f"{MEDIUM_KO[medium]}에 올릴 '{topic}' 정보 글을 써 주세요.",
                      '쓸 수 있는 숫자·사실은 아래 공식 원문 사실표에 있는 것뿐입니다. 사실표에 없는 숫자·원인·전망은 쓰지 마세요.',
                      '지켜야 할 것:'] + [f'- {r}' for r in req] +
                     (['', '공식 원문 사실표:', facts] if facts else []))


def criteria_for(query, cache):
    if cache.get('query') == query and cache.get('criteria'): return cache['criteria']
    for _ in range(3):
        c = _json(llm(GEN_SYSTEM + '\n\n' + GEN_USER.replace('{query}', query), 'WritingBench-criteria'))
        if isinstance(c, list) and len(c) >= 5 and all(isinstance(x, dict) and x.get('name') for x in c): return c[:5]
    raise RuntimeError('WritingBench 기준 만들기 실패(JSON)')


def score(query, crit, response):
    # 12/17 순돌이: 기준마다 따로 채점하므로 동시에 돌린다(채점 수·내용 그대로, 시간만 준다 — sam16 한 편 3,224초 > 칸 한도 3,000초)
    def one(c):
        cj = json.dumps(c, ensure_ascii=False)
        for _ in range(3):
            j = _json(llm(EVAL.format(criteria=cj, query=query, response=response), 'WritingBench-score'), '{')
            if isinstance(j, dict) and isinstance(j.get('score'), (int, float)): return {'name': c['name'], 'score': int(j['score']), 'reason': j.get('reason', '')}
        return {'name': c['name'], 'score': None, 'reason': '채점 실패(JSON)'}
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max(1, len(crit))) as ex: return list(ex.map(one, crit))


def items_for(query, crit, cache):
    if cache.get('query') == query and cache.get('items'): return cache['items']
    for _ in range(3):
        j = _json(llm(SPLIT.format(query=query, criteria=json.dumps(crit, ensure_ascii=False, indent=1)), 'CheckEval-split'))
        if isinstance(j, list) and j and all(isinstance(x, dict) and x.get('q') for x in j): return j
    raise RuntimeError('점검 질문 쪼개기 실패(JSON)')


def answer(query, items, response):
    # 12/17 dry(tf1217-1): LLM이 목록 일부만 돌려줘 나머지가 '답 없음'(= 걸림)으로 남았다 — 답 못 받은 번호만 같은 질문으로 다시 묻는다(번호는 원래 번호 그대로)
    got, want = {}, set(range(1, len(items) + 1))
    for _ in range(3):
        todo = sorted(want - set(got))
        if not todo: break
        lst = '\n'.join(f'{i}. {items[i - 1]["q"]}' for i in todo)
        j = _json(llm(ANSWER.format(query=query, items=lst, response=response), 'CheckEval-answer'))
        if isinstance(j, list):
            for x in j:
                try: k = int(x.get('id', 0))
                except (AttributeError, TypeError, ValueError): continue
                if k in todo and x.get('answer'): got[k] = x
    return got


NO_REASON = re.compile(r'(?:(?:이유|원인)[은는이가]?|왜\s[^.?!]{0,20}?지는)\s.{0,20}?(통계|공시|원문|자료|보고서)(에는|에|에서는|에서)\s*(따로\s*|아직\s*)?(나오지 않|나와 있지 않|적혀 있지 않|밝히지 않|밝혀져 있지 않|없)'
                       r'|(?:이유|원인|까닭)[은는이가]?\s.{0,12}?(?:알\s*수\s*없|알려지지\s*않|밝혀지지\s*않|확인되지\s*않)')   # 12/18 저녁: readcheck.EVADE와 같은 꼴
# 12/18 jdrate1218 시험 4 때 넣은 예외(only_no_reason: '이유가 통계에 없다' 문장만 짚은 '아니오'를 세지 않음)는 12/18 저녁 뺐다.
#   두 질문이 서로 막던 원인은 FIXED가 그 문장을 요구한 데 있었다 — FIXED를 고쳤으니 그 문장은 어느 질문에서든 실패다.


def causal(body, official):
    """인과 표지 문장 → 공식 원문 문서만 지식으로 SAFE 판정(verify.FINAL_KO, [Supported]/[Not Supported] 낱말 그대로)."""
    out = []
    for s in V.sentences(body):
        if not CAUSAL.search(s): continue
        # 12/18 jdrate1218 시험 3: "국고채 금리가 1.29%p 오른 이유는 통계에 따로 적혀 있지 않아요"를 '출처 없는 인과'로 걸었다.
        #   그런데 FIXED 질문은 "공시에 이유가 없다고 글이 밝혔으면 예" — 이유가 원문에 없다고 밝히라는 문장을 이유 주장으로 막는 모순.
        #   '이유·원인 + 통계·공시·원문·자료에 + 없음' 꼴만 빼고, 그 문장에 다른 인과 표지(때문·탓·영향으로…)가 남아 있으면 그대로 본다.
        # 12/18 저녁 사장님 반려("숫자만 드립다 나열") 뒤: 위 예외가 '이유를 조사하지 않고 통계에 없다고 쓰기'를 통과시켰다.
        #   같은 질문의 답이 한국은행 설명·금융위 발표·보도 원문에 있었다(jdrate1218 research.md '# 왜'). 이제 그 꼴은 빼 주지 않고 바로 실패(조사 회피).
        if NO_REASON.search(s):
            out.append({'문장': s, '판정': '조사 회피', '지식': []}); continue
        docs = official.forward(s, 3) or official.docs[:3]
        docs = docs + [d for d in official.docs if d.get('kind') == '계산' and d not in docs]   # 12/3 시험: '따라서 세후 …원'(계산 문서 값)을 근거 없음으로 판정 — 계산 문서를 늘 지식에 넣는다
        know = '\n'.join(f"[{d['title']}] " + ' '.join(d['snippets'])[:900] for d in docs)
        lab = None
        for _ in range(3):
            lab = V._bracket(llm('\n'.join(V.FINAL_KO + ['', '지식(KNOWLEDGE):', know, '', '진술(STATEMENT):', s]), 'causal-SAFE'))
            if lab in (V.EN.SUPPORTED, V.EN.NOT_SUPPORTED): break
        out.append({'문장': s, '판정': lab, '지식': [d['title'] for d in docs]})
    return out


# 기준에서 쪼갠 질문(LLM·질의마다 저장) 말고 늘 묻는 항목. 12/3 사장님 '3분기 4,601원이 1·2분기의 12배인데 왜가 없다' → 가장 큰 변화와 그 이유.
FIXED = [{'criterion': '가장 큰 변화의 이유(사장님 12/3)', 'fixed': True,
          'q': '글에 나온 값 가운데 가장 크게 오르거나 내린 변화(급등·급락)가 있으면, 글이 그 변화를 짚고 회사가 공시한 이유로 왜 그렇게 바뀌었는지 답하는가?'
               ' 회사 공시가 없는 시장 지표(금리·지수 등)는 공식 발표·보도 원문에 나온 이유로 답하면 예.'
               ' (그런 변화가 없으면 예. "이유는 통계·공시에 나오지 않는다", "이유는 알 수 없다"처럼 이유를 찾지 않고 넘긴 글은 아니오 — 12/18 사장님 반려)'}]
# 12/18 코디네이터: Q18 '키워드를 자연스러운 문장 안에 쓰고 어미를 절마다 고르게 섞었는가?'는 LLM 판정이 같은 글에서도 흔들렸다
#   (tf1217-3 sam39·40·42·45 — 인용 문장이 판마다 다르고 실제 절마다 -요:-니다 약 2:2). 같은 것을 이미 코드가 잰다:
#   elements.register(절마다 합쇼·해요 비율이 우리 발행 글 절 범위 안) · elements.kw_stuff(주제어 1,000자당 횟수가 발행 글 최댓값 이하).
#   → 그 질문은 이 두 측정으로 답한다. 둘 중 하나라도 한도 밖이면 '아니오'(인용 = 측정 결과). 다른 질문은 그대로 LLM.
# 12/18 jdrate1218 시험 1·3: 같은 질문이 "각 절에서 '-요'와 '-습니다' 말투를 대체로 고르게 섞어 유지하는가?"로 만들어져 '어미'가 없어 코드 측정을 비껴갔고,
#   LLM이 시험 1은 c01, 시험 3은 c03(실제 해요 3·합쇼 2 문장)을 '아니오'로 짚었다(시험 2는 '예'). elements.register는 세 번 다 통과 → 말투·-요/-습니다 꼴도 같은 코드 측정으로.
CODE_Q = [(re.compile(r"(어미|말투|-?요.{0,6}-?습니다).{0,20}(고르게|섞)|키워드.{0,20}자연스러운"), 'register+kw_stuff',
           '코드 측정(elements.register·kw_stuff) — LLM 판정이 같은 글에서 흔들림(12/18 tf1217-3 sam39·40·42·45, 실제 절 비율 약 2:2)')]
def code_answer(how, P):
    out = []
    if 'register' in how: out += EL.register(P)
    if 'kw_stuff' in how: out += EL.kw_stuff(P)
    return out
ROUNDS = 3   # 12/17 순돌이: 같은 글 판정 횟수(모두 '예'여야 통과)
FACT_Q = re.compile(r'사실표|원문|근거|값|숫자|금액|일치|정확')
def grounded(x, official):
    """'값이 사실표에 있나'류 점검에서 LLM이 '아니오'라고 한 인용문의 숫자가 전부 공식 원문 문서에 있으면 True.
    12/3 samdivstorm1205v2: 사실표에 '배당기준일 2026-03-31(3월 31일)'·'보통주 374원'이 있는데 "기준일 3월 31일", "2분기 374원"을 '아니오'로 판정(LLM 오판).
    숫자 없는 인용("다음 해 배당을 보장하지 않습니다")은 코드로 못 가리니 그대로 둔다."""
    if not FACT_Q.search(x.get('q', '')): return False
    nums = {m.group(0).replace(',', '').rstrip('.') for m in NUMRE.finditer(x.get('quote', '') or '')}
    if not nums: return False
    have = set()
    for d in official.docs:
        for m in NUMRE.finditer(' '.join(d['snippets'])):
            v = m.group(0).replace(',', '').rstrip('.'); have.add(v); have.update(v.split('-')); have.add(v.lstrip('0') or '0')
    return all(n in have or (n.lstrip('0') or '0') in have for n in nums)


# 12/4 사장님 승인: readcheck 365와 충돌 해소 — '공식 출처를 연결하는가'는 URL이 아니라 출처 줄의 문서 이름+기관으로 본다(readcheck가 본문 URL을 막는다).
#    LLM이 '아니오'라 해도 출처 줄에 공식 문서(보고서·공시·법·고시)와 기관이 함께 있고 막연한 출처(언론 보도·기사)가 없으면 코드가 '예'로 본다. 막연하면 그대로 '아니오'.
SRC_Q = re.compile(r'출처|(기관|문서).{0,12}(이름|밝히|연결)')   # 12/4 v33: '공식 기관과 문서 이름을 밝히는가?'(출처 낱말 없음)를 놓쳤다
SRC_DOC = re.compile(r'보고서|공시|법\b|법 |시행령|고시|규정|안내|통계')
SRC_ORG = re.compile(r'DART|금융감독원|한국거래소|KRX|국세청|국가법령정보센터|법제처|한국은행|통계청|국토교통부|한국부동산원|기획재정부')
SRC_VAGUE = re.compile(r'언론|보도|기사|커뮤니티|블로그|카더라|일부 자료')
def sourced(x, body):
    if not SRC_Q.search(x.get('q', '')): return False
    # 12/17 사장님 규칙: 출처는 끝 '기준일 … · 출처 …' 한 줄(elements.FOOT_L) — 그 줄의 '출처' 뒤도 출처 줄로 본다
    ls = [l.strip().lstrip('-· ').strip() for l in body.splitlines() if re.match(r'\s*[-·]?\s*출처', l)] + \
         [l.split(' · 출처 ', 1)[1] for l in body.splitlines() if EL.FOOT_L.match(l.strip())]
    return any(SRC_DOC.search(l) and SRC_ORG.search(l) and not SRC_VAGUE.search(l) for l in ls)


OWNER_RULE = "사장님 규칙(12/17): 본문은 숫자와 해석만, 출처와 계산 방식은 끝 한 줄(elements.FOOT_L · memory cafe-clean-no-source-clutter)"
_DEMAND = re.compile(r'(계산 ?(과정|방식|방법|식|근거)|세금 계산|원 단위 (처리|절사|버림)|1원 미만|산출 (과정|방식)|자료 (취득|수집)|취득 방식|출처를 본문|본문에 출처|문서명을 본문|원천징수 세율|세율과 세금 항목)')   # 12/18 sam26: '배당 원천징수 세율과 세금 항목을 정확히 설명했는가'가 '계산 방식·용어 뜻은 설명하지 않았는가'와 맞부딪힘


def owner_conflict(q):
    """점검 질문이 사장님 규칙과 부딪히면 뺄 이유를, 아니면 None. 금지형('…하지 않는가', '…없이')·'끝 한 줄' 질문은 규칙과 같은 방향이라 둔다."""
    t = q.strip().rstrip('?')
    if re.search(r'(않는가|않았는가|없는가|없이|않고|금지)$', t) or '끝' in t: return None
    if _DEMAND.search(t) and re.search(r'(설명|보여|풀어|밝히|밝혔|제시|적었|적는|확인할 수 있|알 수 있|담았|담는|포함|알렸|알리|알려|언급)', t): return '부딪힘 — ' + OWNER_RULE
    return None


def run(pkg, topic, official, facts=None, medium=None, out_name='checklist.json', scored=True, rounds=None):
    """scored=False: WritingBench 1~10점 채점(기준 5개 = LLM 5번)은 건너뛰고 지난 점수를 둔다 — 통과·실패는 점검 항목·인과·코드로만 정해지고,
    점수는 되먹임(optimize extra)용이라 고치기 회차마다 다시 낼 까닭이 없다(12/3 daily 시험: 한 편 3,870초 중 채점 505초)."""
    P = EL.load(pkg); medium = medium or P['medium']
    if not official or not official.docs: raise SystemExit('공식 원문 사실표가 비었다 — 멈춤(사실은 공식 원문에서만)')
    f = os.path.join(pkg, out_name)
    cache = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
    query = build_query(topic, medium, facts if facts is not None else facts_of(official))   # 기준·점검 질문은 이 질의로 고정(고칠 때마다 바뀌지 않게)
    response = P['title'] + '\n\n' + P['body']
    query_r = query if facts is not None else build_query(topic, medium, facts_of(official, text=response))   # 채점·답하기는 글에 나온 숫자의 원문부터
    crit = criteria_for(query, cache)
    sc = score(query_r, crit, response) if scored or not cache.get('scores') else cache['scores']
    # 12/17 순돌이(sam7~16): 같은 글을 다시 잴 때마다 점검 질문이 새로 만들어져(질의의 사실표가 종가 등으로 바뀜) 회마다 다른 항목을 짚었다.
    #   합집합으로 쌓았더니 46→80개로 불고 서로 부딪히는 질문이 생겼다 → 질문 목록은 한 글(item)에 한 번만 만들어 out/<item>/checklist_q.json에 고정하고
    #   이후 판정은 모두 그 목록으로 한다. 사장님 규칙과 부딪히는 질문은 만들 때 빼고 'excluded'에 이유를 적는다.
    #   같은 글을 ROUNDS번 따로 판정해 한 번이라도 '아니오'면 아니오(운으로 통과한 판을 막는다) — ROUNDS번은 동시에 돌린다(판정 수는 그대로, 걸리는 시간만 준다)
    qf = os.path.join(os.path.dirname(os.path.abspath(pkg)), 'checklist_q.json')
    if os.path.exists(qf): QL = json.load(open(qf, encoding='utf-8'))
    else:
        QL = []
        for x in items_for(query, crit, cache):
            if x.get('fixed'): continue
            y = {'criterion': x.get('criterion', ''), 'q': x['q']}; why = owner_conflict(x['q'])
            if why: y['excluded'] = why
            QL.append(y)
        json.dump(QL, open(qf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ch = False
    for x in QL:   # 12/18 코디네이터: 코드로 잴 수 있는 질문은 LLM 대신 코드가 잰다(느슨하게가 아니라 정확하게 — 기준은 기존 코드 한도 그대로)
        if x.get('excluded') or x.get('code'): continue
        for rx, how, why in CODE_Q:
            if rx.search(x['q']): x['code'], x['code_reason'] = how, why; ch = True; break
    if ch: json.dump(QL, open(qf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    items = [{'criterion': x.get('criterion', ''), 'q': x['q']} for x in QL if not x.get('excluded') and not x.get('code')] + [dict(x) for x in FIXED]
    for x in items: x['answer'], x['quote'] = '예', ''
    from concurrent.futures import ThreadPoolExecutor
    nr = rounds or ROUNDS
    with ThreadPoolExecutor(nr) as ex: answers = list(ex.map(lambda _: answer(query_r, items, response), range(nr)))
    for x in QL:
        if x.get('code') and not x.get('excluded'):
            bad = code_answer(x['code'], P)
            items.append({'criterion': x.get('criterion', ''), 'q': x['q'], 'code': x['code'], 'answer': '아니오' if bad else '예', 'quote': ' / '.join(bad)})
    for ans in answers:   # rounds=1: 고치기 회차 중간 판정(빠르게). 통과·실패를 정하는 처음·끝 판정은 ROUNDS
        for i, x in enumerate(items):
            if x.get('code'): continue
            a = ans.get(i + 1, {}); y = {'q': x['q'], 'answer': a.get('answer', '답 없음'), 'quote': a.get('quote', '')}
            if y['answer'] != '예' and not x.get('fixed') and grounded(y, official):   # 고정 항목은 숫자 대조로 '예'로 뒤집지 않는다   # 숫자 대조는 코드가 한다(storm.verify·editgate와 같은 원칙
                x.setdefault('llm_answer', []).append(y['answer']); continue
            if y['answer'] != '예' and not x.get('fixed') and sourced(y, P['body']):   # 12/4 사장님 승인: readcheck 365와 충돌 해소
                x.setdefault('llm_answer', []).append(y['answer']); continue
            # 12/18 저녁: only_no_reason(이유가 원문에 없다는 문장만 짚은 '아니오'를 세지 않던 예외)은 뺐다 — FIXED가 더는 그 문장을 요구하지 않는다.
            if y['answer'] != '예' and x['answer'] == '예': x['answer'], x['quote'] = y['answer'], y['quote']
    cz = causal(P['body'], official)
    code = EL.check(pkg)
    valid = [s['score'] for s in sc if s['score'] is not None]
    fail = ([f"[점검] {x['q']} → {x['answer']}" + (f" — \"{x['quote'][:120]}\"" if x['quote'] else '') for x in items if x['answer'] != '예'] +
            [f"[조사 회피] {c['문장']} — 이유를 '통계·공시에 없다'로 넘김. 한국은행·금융위 발표, 보도 원문에서 이유를 찾아 쓰거나 문단을 빼세요" for c in cz if c['판정'] == '조사 회피'] +
            [f"[출처 없는 인과] {c['문장']} — 공식 원문({', '.join(c['지식'])[:80]})에 이 이유가 없음. 이유 말은 빼고 사실만 남기세요" for c in cz if c['판정'] not in (V.EN.SUPPORTED, '조사 회피')] +
            [f'[코드 {k}] {b}' for k, b in code])
    res = {'query': query, 'criteria': crit, 'scores': sc, 'mean': round(sum(valid) / len(valid), 2) if valid else None,
           'items': items, 'causal': cz, 'code': code, 'fail': fail, 'pass': not fail}
    json.dump(res, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return res


def report(res):
    lines = [f"WritingBench 평균 {res['mean']} · " + ' · '.join(f"{s['name']} {s['score']}" for s in res['scores']),
             f"점검 {len(res['items'])}개 중 '아니오' {sum(1 for x in res['items'] if x['answer'] != '예')} · 인과 문장 {len(res['causal'])}개 중 근거 없음 "
             f"{sum(1 for c in res['causal'] if c['판정'] != V.EN.SUPPORTED)} · 코드 지적 {len(res['code'])}"]
    return '\n'.join(lines + ['  ' + x[:220] for x in res['fail']])


if __name__ == '__main__':
    import argparse
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser(); ap.add_argument('pkg'); ap.add_argument('--topic', required=True); ap.add_argument('--item', required=True)
    ap.add_argument('--dart'); ap.add_argument('--name'); ap.add_argument('--from', dest='first', type=int, default=2018); ap.add_argument('--us')
    a = ap.parse_args()
    import storm
    item = {'topic': a.topic, 'query': a.topic}
    if a.dart: item['dart'] = (a.dart, a.name or a.topic.split()[0], a.first)
    if a.us: item['us'] = a.us
    print(report(run(a.pkg, a.topic, storm.official_for(item))))
