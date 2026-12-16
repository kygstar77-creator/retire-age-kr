# OmniThink 개요 넓히기 — github.com/zjunlp/OmniThink(MIT, 커밋 3895b78) src/tools/mindmap.py · src/actions/outline_generation.py 이식(work/gen/omnithink/SOURCE.txt).
#   논문 arXiv 2501.09751. 내려받아 돌리지 않고 방법·프롬프트만 옮겼다(dspy 대신 프롬프트 줄 잇기 — storm_ko.py와 같은 방식).
# 옮긴 것:
#   MindMap.build_map(topic): root_info = retriever(topic) → GenConcept → depth만큼 층마다 MindPoint.extend()
#     (ExtendConcept로 '-[분류]' '--{검색어}' → 분류마다 retriever(검색어들) → GenConcept → 자식). depth 기본 2(examples/gpt4o.py).
#   ConceptGenerator: 조각을 번호 붙여 잇고 3,000낱말까지, 답에서 '\d+\.\s*(.*)'로 개념을 뽑는다.
#   export_categories_and_concepts → PolishPageOutline(draft, concepts) — 개요 고치기에 개념을 넣는다.
#   get_all_infos: 주소가 겹치지 않는 조각 모음.
# 다른 곳(이유):
#   retriever = rm.RM(official).forward(공식 원문 먼저, 그다음 네이버 공개 검색) — 원문은 Bing/Google·임베딩(SentenceTransformer). 유료 검색·외부 모델 금지.
#   개념은 개요(구조)에만 쓴다. 숫자·사실은 계속 공식 원문 사실표에서만(사장님 12/2) — 네이버 검색 조각은 정보표에 넣지 않는다.
#   '위키백과 문서' → '네이버 {카페|블로그} 정보글'(storm_ko KO_WHY와 같은 바꿈). MindPoint 병렬(ThreadPool 3) → 차례로(LLM 한도).
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from llm import llm
import rm as RMmod
import storm_ko as K

GEN_CONCEPT = ('다음 웹 페이지 정보를 분석·요약·평가하세요. 사람처럼 생각해 정보마다 핵심을 뽑고, 그것을 종합해 하나의 포괄적인 의견으로 만드세요. '
               '포괄적인 의견을 1. 2. ... 꼴로 내놓으세요.')
GEN_CONCEPT_INFO = '모은 웹 페이지 정보:'
EXTEND = ('당신은 분석 로봇입니다. 주제, 그 주제로 검색한 정보, 그리고 그에 대한 우리의 첫 개념을 드립니다. 이를 바탕으로 자세하고 깊이 있고 통찰력 있는 보고서를 만들어 '
          '첫 생각을 더 탐구해야 합니다.\n\n먼저 주제를 몇 개의 큰 분류로 나눈 다음, 분류마다 맞는 검색어를 만드세요.\n\n'
          '주의: 새 분류는 앞의 분류를 되풀이하면 안 됩니다.\n\n출력 꼴은 다음과 같아야 합니다:\n-[분류 1]\n--{검색어 1}\n--{검색어 2}\n-[분류 2]\n--{검색어 1}\n--{검색어 2}')
EXTEND_F = ('웹 페이지에서 모은 정보:', '앞 개념 요약:', '더 넓혀야 할 큰 분류:')
POLISH = ('네이버 {m} 정보글의 개요를 고치세요. 일반 정보를 다룬 초안 개요가 이미 있습니다.\n'
          '이제 정보를 찾는 과정에서 배운 개념을 바탕으로 개요를 더 알차게 고치려 합니다.\n다음 꼴로 쓰세요:\n'
          '1. "# 제목"은 절 제목, "## 제목"은 소절 제목, "### 제목"은 그 아래 제목을 나타냅니다.\n2. 다른 정보는 넣지 마세요.\n3. 주제 이름 자체는 개요에 넣지 마세요.')
POLISH_F = ('지금 개요:\n', '대화에서 배운 정보:\n', '개요를 쓰세요:\n')


def concepts_of(infos):
    """ConceptGenerator.forward"""
    sn = [s for i in infos for s in i.get('snippets', [])]
    txt = K.limit_words('\n'.join(f'{n + 1}. {s}' for n, s in enumerate(sn)), 3000)
    if not txt.strip(): return []
    return [m.strip() for m in re.findall(r'\d+\.\s*(.*)', llm('\n'.join([GEN_CONCEPT, '', GEN_CONCEPT_INFO + txt]), 'OmniThink-GenConcept'))]


class Node:
    def __init__(self, category, concept, info):
        self.category, self.concept, self.info, self.children = category, concept, info, {}

    def extend(self, retriever):
        """MindPoint.extend"""
        out = llm('\n'.join([EXTEND, '', EXTEND_F[0] + '\n'.join(str({'title': i['title'], 'snippets': i['snippets']}) for i in self.info)[:6000],
                             EXTEND_F[1] + '\n'.join(self.concept), EXTEND_F[2] + self.category]), 'OmniThink-ExtendConcept')
        cats, cur = {}, None
        for line in out.split('\n'):
            line = line.strip()
            if (line.startswith('-[') and line.endswith(']')) or (line.startswith('- [') and line.endswith(']')):
                cur = line[2:-1].strip('[ '); cats[cur] = []
            elif (line.startswith('--{') or line.startswith('-- {')) and cur:
                kw = line[3:-1].strip('{ ')
                if kw: cats[cur].append(kw)
        for c, kws in cats.items():
            info = retriever(kws or [c])
            self.children[c] = Node(c, concepts_of(info), info)


def build_map(topic, official, depth=2, k=3):
    retriever = lambda qs: RMmod.RM(official, k).forward([qs] if isinstance(qs, str) else qs)
    root_info = retriever(topic)
    root = Node(topic, concepts_of(root_info), root_info)
    level = [root]
    for count in range(depth):
        if count == depth - 1: break   # build_map: 마지막 층은 넓히지 않는다
        nxt = []
        for n in level:
            n.extend(retriever); nxt += n.children.values()
        level = nxt
    return root


def export(root):
    """export_categories_and_concepts"""
    out = []
    def tr(n, ind=0):
        out.append(' ' * ind + n.category)
        out.extend(' ' * (ind + 2) + c for c in n.concept)
        for ch in n.children.values(): tr(ch, ind + 2)
    tr(root); return '\n'.join(out)


def to_json(n): return {'category': n.category, 'concept': n.concept, 'info': [{'url': i['url'], 'title': i['title']} for i in n.info],
                        'children': {k: to_json(v) for k, v in n.children.items()}}


def polish_outline(draft, concepts, medium='cafe'):
    """outline_generation.py WriteOutline.forward 둘째 줄: polish_page_outline(draft=outline, concepts=concepts)"""
    m = {'cafe': '카페', 'blog': '블로그'}[medium]
    return K.clean_outline(llm('\n'.join([POLISH.format(m=m), K.ADD_READER.replace('네이버 카페', f'네이버 {m}'), K.ADD_MID_OUTLINE, '',   # 12/17 원론 금지(RULES.md 5-1) — 개념 넓히기가 '기본 개념' 절을 붙이지 않게
                                          POLISH_F[0] + draft, POLISH_F[1] + concepts, POLISH_F[2]]), 'OmniThink-PolishPageOutline'))


def run(topic, official, outline, d, medium='cafe'):
    """마인드맵(raw/mindmap.json에 남김) → 개념 → 개요 고치기. 반환 (고친 개요, 개념 글)."""
    f = os.path.join(d, 'raw', 'mindmap.json')
    if os.path.exists(f):
        j = json.load(open(f, encoding='utf-8')); concepts = j['export']
    else:
        root = build_map(topic, official)
        concepts = export(root)
        json.dump({'export': concepts, 'map': to_json(root)}, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return polish_outline(outline, concepts, medium), concepts
