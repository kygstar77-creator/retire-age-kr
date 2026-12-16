# 검증 단계(STORM 뒤에 붙임 — survey-text-1202.md 우선순위 1, 12/3 지휘자): SAFE로 찾고 RARR로 틀린 곳만 고친다.
#   SAFE(Google DeepMind, Apache-2.0) + 사실 쪼개기 FActScore(MIT) — 원문·출처 줄: work/gen/safe/SOURCE.txt·prompts_en.py·LICENSE
#   RARR(ACL 2023) — 코드에 라이선스가 없어 논문 §3.2 방법만 따른다(프롬프트 RARR_AGREE·RARR_EDIT는 내가 쓴 것 — 출처 없음).
# 순서(search_augmented_factuality_eval.py main): 문장 → 사실 쪼개기 → 홀로 읽히게 고침 → 사실마다 검색·판정 → (RARR) 어긋난 곳만 고침.
# SAFE 원문과 다른 점(이유):
#   ① 숫자가 든 사실은 LLM 판정 대신 코드로 공식 원문 문서와 대조한다(숫자 전부가 공식 문서 한 곳에 있으면 Supported, 그 주소) — 12/2·12/3 지휘자
#      '배당·지수·부동산 숫자는 공식 원문 URL 대조'. 공식 문서에 없으면 Not Supported(2차 글 숫자는 본문에 쓰지 않는다).
#   ② 쪼개기·고침은 문장마다가 아니라 글 한 편을 한 번에(무료 Gemini 429 — llm.py 머리말). FActScore 영어 예시 8개는 영어 전기라 넣지 않았다.
#   ③ 관련성 거르기(classify_relevance _RELEVANCE_FORMAT)는 뺐다: SAFE는 '질문에 대한 답' 평가라 필요하지만 우리 글은 주제 하나짜리 정보글.
#   ④ 검색: Google(Serper) 대신 공식 원문 문서 + 네이버 통합검색 1페이지(rm.py). max_steps 5 → 2(한 편 호출 수, 429).
#   ⑤ 판정이 Not Supported인 문장: RARR 일치 판정에서 '어긋남'이면 고치고, 증거가 없을 뿐이면 그 문장을 뺀다(사장님 '확인한 것만 말한다', 출처 memory no-guessing).
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'safe'))
import prompts_en as EN
import rm as RMmod
from llm import llm

NUM = re.compile(r'(?<![\w.])-?\d[\d,]*(?:\.\d+)?')   # = work/scriptnum.py NUM
CFG = dict(EN.CONFIG, max_steps=2)

ATOMIC_KO = '다음 문장을 서로 독립된 사실들로 쪼개 주세요:'   # = EN.ATOMIC
REVISE_KO = [   # = EN.REVISE 1~6 (응답 = 글 전체, 문장마다 대신 한 번에 — ②)
    '1. 아래 진술(STATEMENT)들은 주어진 응답(RESPONSE)의 넓은 맥락에서 뽑아낸 것입니다.',
    '2. 각 진술의 모호한 지칭(그, 이 회사, 이때 등)을 응답에서 그것이 가리키는 실제 대상으로 바꾸세요.',
    '3. 원래 진술의 사실 주장은 절대 바꾸지 마세요.',
    '4. 원래 진술에 사실 주장을 절대 더하지 마세요. 예: 응답이 "타이타닉은 레오나르도 디카프리오가 나오는 영화다"일 때 진술 "타이타닉은 영화다"는 바꾸지 않습니다.',
]
NEXT_SEARCH_KO = [   # = EN.NEXT_SEARCH 1~5 (Google → 네이버)
    '1. 진술(STATEMENT) 하나와 지식(KNOWLEDGE) 몇 가지가 주어졌습니다.',
    '2. 목표는 주어진 진술이 사실로 맞는지 뒷받침하거나 뒷받침하지 않는 증거를 찾는 것입니다.',
    '3. 이를 위해 추가로 쓸모 있는 증거를 찾을 수 있다고 생각하는 네이버 검색어를 딱 하나 낼 수 있습니다.',
    '4. 검색어는 지식에 없는 새 정보를 얻는 것을 목표로 해야 합니다. 그 새 정보는 진술이 맞는지 판단하는 데 쓸모 있어야 합니다.',
    '5. 최종 검색어를 마크다운 코드 블록에 넣으세요.',
]
FINAL_KO = [   # = EN.FINAL_ANSWER 1~6 (답 낱말은 원문 영어 그대로 — 파싱이 원문과 같게)
    '1. 진술(STATEMENT) 하나와 지식(KNOWLEDGE) 몇 가지가 주어졌습니다.',
    '2. 주어진 진술이 주어진 지식으로 뒷받침되는지 판단하세요. 진술이 지식에 그대로 적혀 있을 필요는 없지만, 지식에서 강하게 함의되어야 합니다.',
    '3. 답을 보이기 전에 단계별로 생각하고 구체적인 이유를 보이세요. 이유의 일부로 지식의 요점을 요약하세요.',
    '4. 진술이 지식으로 뒷받침된다면 뒷받침하는 증거를 꼭 보이세요.',
    '5. 이유를 말한 뒤 진술을 다시 적고, 이유와 진술을 바탕으로 최종 답을 정하세요.',
    f'6. 최종 답은 "{EN.SUPPORTED}" 또는 "{EN.NOT_SUPPORTED}" 중 하나여야 합니다. 최종 답을 대괄호로 감싸세요.',
]
# RARR §3.2 일치 모델·편집 모델 — 방법만 논문대로, 문장은 내가 씀(출처 없음).
RARR_AGREE = ('질문(Q)에 대해 글(Y)이 내놓는 답과 증거(E)가 내놓는 답을 각각 먼저 적으세요. 그다음 둘이 같은 답이면 [일치], '
              '다르면 [어긋남], 증거에 답이 없으면 [증거 없음]이라고 마지막 줄에 대괄호로 쓰세요.')
RARR_EDIT = ('증거(E)와 어긋나는 글(Y)을 고칩니다. 먼저 Y에서 고쳐야 할 구간을 그대로 옮겨 적고, 그다음 그 구간만 E에 맞게 바꾼 Y 전체를 '
             '마크다운 코드 블록에 넣으세요. 나머지 낱말은 그대로 두세요. 숫자는 E에 적힌 값만 쓰세요.')


def _nums(s): return {(m.group(0).replace(',', '').lstrip('-').lstrip('0') or '0') for m in NUM.finditer(s)}   # 05 = 5(scriptnum은 Decimal로 같게 본다)
YM = re.compile(r'(?<!\d)((?:19|20)\d\d)(0[1-9]|1[0-2])((?:0[1-9]|[12]\d|3[01]))?(?!\d)')


def src_nums(s):
    """공식 원문 쪽 숫자 = _nums + 원문 날짜 꼴 '202609'·'20260930'의 해·달·날을 따로(2026·9·30).
    12/17 노도강 시험: 사실표 'ECOS 202609 101.60'을 글이 '2026년 9월 101.60'으로 옮기자 2026·9가 원문에 없다고 맞는 문장까지 뺐다
    (verified.json '일치 · 숫자 공식 원문에 없음 → 뺌'). 같은 날짜를 다르게 적은 것뿐이라 원문에 있는 값만 더한다 — 원문에 없는 숫자는 그대로 막힌다."""
    out = _nums(s)
    for m in YM.finditer(s):
        out |= {m.group(1), m.group(2).lstrip('0')} | ({m.group(3).lstrip('0')} if m.group(3) else set())
    return out


def _bracket(t):
    """rate_atomic_fact.py: 첫 [..] 에서 문장부호를 빼고 비교."""
    m = re.findall(r'\[([^\]]+)\]', t)
    return re.sub(r'[^\w\s]', '', m[-1]).strip() if m else ''


def _block(t):
    m = re.search(r'```(?:\w+)?\n?(.*?)```', t, re.S)
    return m.group(1).strip() if m else ''


def sentences(text):
    """FActScore는 NLTK sent_tokenize — 한국어라 문장 끝 '다.·요.·.' 뒤 공백으로 자른다. 소제목(■)·출처·※ 줄은 사실이 아니라 뺀다."""
    out = []
    for ln in text.split('\n'):
        ln = ln.strip()
        if not ln or ln.startswith(('■', '※', '출처', '[사진', '#', 'http')): continue
        out += [s.strip() for s in re.split(r'(?<=[.!?])\s+', ln) if len(s.strip()) > 5]
    return out


def atomic_facts(text, sents):
    """FActScore 쪼개기 + SAFE 고침(REVISE)을 한 번에(②). 반환 {문장 번호: [사실, ...]}."""
    p = ['\n'.join(REVISE_KO), '5. 각 문장마다 ' + ATOMIC_KO + ' 사실 하나는 "- "로 시작하는 한 줄로 쓰고, 문장 번호 줄 "## n" 아래에 두세요.',
         '', '응답(RESPONSE):', text, '', '문장들:'] + [f'## {i + 1}\n{s}' for i, s in enumerate(sents)]
    t = llm('\n'.join(p), 'SAFE-atomic')
    out, cur = {}, None
    for ln in t.split('\n'):
        m = re.match(r'\s*#+\s*(\d+)', ln)
        if m: cur = int(m.group(1)) - 1; continue
        if cur is not None and ln.strip().startswith(('- ', '* ')):   # text_to_sentences: '- ' 아니면 '* '
            f = ln.strip()[2:].strip()
            if f: out.setdefault(cur, []).append(f if f.endswith(('.', '다', '요')) else f + '.')
    return out


def rate(fact, official, log):
    """rate_atomic_fact.check_atomic_fact: 숫자 사실은 코드 대조(①), 그 밖은 검색 → 판정."""
    ns = _nums(fact)
    if ns:
        for d in official.docs:
            if ns <= src_nums(' '.join(d['snippets'])): return EN.SUPPORTED, d['url'], ' '.join(d['snippets'])[:800]
        best = official.forward(fact, 2)
        return EN.NOT_SUPPORTED, '', '\n'.join(' '.join(d['snippets'])[:600] for d in best)
    know, srcs = [], []
    for step in range(CFG['max_steps']):
        q = fact if step == 0 else _block(llm('\n'.join(NEXT_SEARCH_KO + ['', '지식(KNOWLEDGE):', '\n'.join(know) or 'N/A', '', '진술(STATEMENT):', fact]), 'SAFE-search')) or fact
        for r in official.forward(q, 2) + RMmod.naver_search(q, CFG['num_searches']):
            know.append(' '.join(r['snippets'])[:400]); srcs.append(r['url'])
    for _ in range(3):
        t = llm('\n'.join(FINAL_KO + ['', '지식(KNOWLEDGE):', '\n'.join(know), '', '진술(STATEMENT):', fact]), 'SAFE-rate')
        a = _bracket(t)
        if a in (EN.SUPPORTED, EN.NOT_SUPPORTED): return a, (srcs[0] if srcs else ''), '\n'.join(know)[:1500]
    return EN.NOT_SUPPORTED, '', '\n'.join(know)[:1500]


def _lev(a, b):
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1): cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def rarr(sent, fact, evidence):
    """RARR §3.2: 일치 판정 → 어긋날 때만 편집 → 편집 거리 50자 또는 원문 0.5배 넘으면 버림(각주 3). 반환 (새 문장 또는 None, 판정)."""
    if not evidence.strip(): return None, '증거 없음'
    a = _bracket(llm('\n'.join([RARR_AGREE, '', f'Q: {fact} — 맞습니까?', f'Y: {sent}', f'E: {evidence}']), 'RARR-agree'))
    if a != '어긋남': return (sent if a == '일치' else None), a or '판정 실패'
    new = _block(llm('\n'.join([RARR_EDIT, '', f'Q: {fact} — 맞습니까?', f'Y: {sent}', f'E: {evidence}']), 'RARR-edit'))
    if not new: return None, '편집 실패'
    d = _lev(sent, new)
    if d > 50 or d > 0.5 * len(sent): return None, f'편집 거부(거리 {d})'
    return new, f'고침(거리 {d})'


def verify(text, official, out_json=None):
    """글 → (고친 글, 보고 행들). 보고 행: {문장, 사실, 판정, 출처, 조치}. 숫자가 고친 뒤에도 공식 문서에 없으면 그 문장은 뺀다."""
    sents = sentences(text)
    facts = atomic_facts(text, sents)
    rows, fix = [], {}
    for i, s in enumerate(sents):
        for f in facts.get(i, []):
            lab, src, ev = rate(f, official, rows)
            act = '유지'
            if lab == EN.NOT_SUPPORTED:
                cur = fix.get(s, s)
                if cur is None: act = '이미 뺌'
                else:
                    new, why = rarr(cur, f, ev)
                    if new and _nums(new) - set().union(*[src_nums(' '.join(d['snippets'])) for d in official.docs] or [set()]): new, why = None, why + ' · 숫자 공식 원문에 없음'
                    fix[s] = new; act = why + (' → 뺌' if new is None else '')
            rows.append({'문장': s, '사실': f, '판정': lab, '출처': src, '조치': act})
    # 숫자가 든 문장인데 쪼개기에서 사실이 하나도 안 나온 경우도 숫자는 코드로 본다
    for i, s in enumerate(sents):
        if i not in facts and _nums(s) and not any(_nums(s) <= src_nums(' '.join(d['snippets'])) for d in official.docs):
            fix[s] = None; rows.append({'문장': s, '사실': '(쪼개기 없음)', '판정': EN.NOT_SUPPORTED, '출처': '', '조치': '숫자 공식 원문에 없음 → 뺌'})
    out = text
    for s, new in fix.items():
        out = out.replace(s, new if new else '')
    out = re.sub(r'[ \t]+\n', '\n', re.sub(r'  +', ' ', out))
    out = re.sub(r'\n{3,}', '\n\n', out).strip()   # 뺀 문장 자리 빈 줄
    if out_json: json.dump(rows, open(out_json, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return out, rows
