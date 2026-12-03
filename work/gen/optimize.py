# 세 갈래(롱폼·쇼츠·카페) 공통 지시문 최적화 — OPRO("Large Language Models as Optimizers", Yang et al. 2023,
# arXiv 2309.03409, github.com/google-deepmind/opro, Apache-2.0, 커밋 a76bdce2cbf6d4a0d1e570a6fcfe17be9c2abdd7)를 옮김.
#   원문·라이선스: work/gen/opro/LICENSE · work/gen/opro/SOURCE.txt (고른 이유, TextGrad·DSPy·Reflexion 비교 포함)
#
#   py -3.12 work/gen/optimize.py status [task]          # 현재 지시문·후보 줄·점수 기록
#   py -3.12 work/gen/optimize.py step longform_script   # 실측 점수를 모으고(collect) → 고르고(decide) → 후보가 없으면 OPRO 한 단계(새 지시문 8개)
#   py -3.12 work/gen/optimize.py collect <task>         # 점수만 모음
#
# 부르는 쪽(세 갈래 같은 함수):
#   arm_id, text = optimize.instruction_for(task, unit)   # 이번 편(unit)에 쓸 지시문 — 현재 + 실측 줄 후보 사이 Thompson 추출(아래 g2)
#   optimize.link(task, unit, ext_id)                     # 편 이름과 점수 잴 ID를 잇는다(쇼츠 videoId·카페 articleId)
#   optimize.record(task, unit, value, source)            # 점수를 직접 넣을 때(카페 STORM 쪽이 이미 조회수를 쟀다면)
#   optimize.cycle(task)                                  # collect → decide(사후확률) → reserve로 채움 → (다 비면) step
#   optimize.register_judge(task, fn)                     # 사전 채점 판정기 자리(g1) — fn(instruction, examples) → 점수
#
# 옮긴 것(원 코드: opro/optimization/opt_utils.py · optimize_instructions.py · opro/evaluation/eval_utils.py)
#   ① gen_ins_and_score_pairs_substr  — opt_utils.py L52~87 그대로(점수 오름차순, 상위 max_num_instructions개, "text:/score:" 꼴, 버킷)
#   ② gen_meta_prompt                 — opt_utils.py gen_meta_prompt, meta_prompt_type="both_instructions_and_exemplars"·gpt 갈래 문장 그대로
#   ③ 새 지시문 뽑기·거르기            — opt_utils.py run_evolution 안 "<INS>…</INS>" 뽑기, polish_sentence, md5 중복 제거,
#                                       "too long"(>500자) · "contains 'INS'" 건너뛰기 그대로
#   ④ 설정값                           — optimize_instructions.py: num_generated_instructions_in_each_step=8, max_num_instructions=20,
#                                       num_score_buckets=100, num_few_shot_questions_for_instruction_refinement=3,
#                                       few_shot_selection_criteria="random"(np.random.seed(i_step)), optimizer temperature=1.0,
#                                       initial_instructions 목록의 "" (빈 지시문) 선택지
# 바꾼 곳(이유) — 이 표 밖에서 새로 정한 규칙은 없다
#   a. 채점기: OPRO는 scorer LLM이 학습셋 정답률을 바로 잰다 → 우리는 공개 뒤 실측(롱폼 30초 남은 비율·쇼츠 7일 조회·카페 사흘 조회).
#      그래서 "한 단계 = 후보 8개를 한 번에 채점"을 "후보를 한 편씩 실제로 써서 채점"으로 늘여 놓는다.
#   b. (12/3 고침) 첫 판은 "MIN_N=2편 평균 비교 + 1:1 번갈아"였다. work/research/quality/survey-improve-1202.md 0절 계산:
#      롱폼 30초 남은 비율 표준편차 0.090 → 2편 평균 비교는 0.05 나은 후보가 질 확률 29%. 그래서 조사 1순위 구조로 바꿨다 —
#      LOLA(arXiv 2406.02611, Marketing Science 2025 — LLM 사전 채점 + 밴딧, 표 7: 노출 50에서 UCB보다 +6.95%)를 OPRO 제안기 위에 얹음.
#      g1 사전 채점: step() 뒤 판정기(register_judge 자리 함수)로 후보 8개를 매겨 상위 N_LIVE=2개만 실측 줄에 세운다(조사 0절 2번).
#      g2 배정: instruction_for()는 현재 + 실측 줄 후보 사이 Thompson sampling(Russo 외 arXiv 1707.02038 — 정규 갈래는 7절 꼴,
#         사전분포는 지난 편 평균: 8.1.2절 "정보 있는 사전분포가 regret 상한을 낮춘다"; 조사 0절 1번).
#      g3 판정: P(후보 > 현재) ≥ 0.9 → 바꿈, ≤ 0.1 → 버림, 그 사이 → 계속 배정(조사 0절 1번 문턱 그대로).
#      g4 점수: 롱폼 = left_at_30s, 관측 분산 = 편 사이 분산 + p(1−p)/조회(조회 가중), 조회 50회 미만 편은 사전분포에만(조사 0절 3번).
#         쇼츠 = log(d7_views) ÷ 같은 주제 묶음(같은 롱폼 from_long) log 중앙값(조사 0절 3번, Beyond Views arXiv 1709.02541 relative engagement).
#         카페 = 조사에 정의 없음 → 쇼츠와 같은 꼴(log 조회 ÷ 사흘 지난 우리 카페 글 log 조회 중앙값).
#      g5 순서: 조사 0절 4번 "카페 → 쇼츠 → 롱폼" — 앞 갈래에서 판정이 한 번 나기 전에는 뒤 갈래는 현재 지시문만 쓴다(active()).
#   c. 예시(exemplar)의 "Ground truth answer:" — 우리에겐 정답이 없다. 그 자리에 "우리가 낸 결과와 실측"(시청자가 빠진 문장)을 넣는다.
#   d. instruction_to_filename md5: 원문 instruction.encode("ascii") → 한국어라 "utf-8".
#   e. 점수 범위: 0~1 비율(롱폼)은 OPRO처럼 num_score_buckets=100으로 0~100 정수 + gpt 머리말("The score ranges from 0 to 100.").
#      범위 없는 조회 수(쇼츠·카페)는 버킷 없이(np.inf 갈래, round(score,3)) + 범위 말이 없는 text-bison 머리말 문장을 쓴다(둘 다 원문 문장).
#   g6. (12/3) yt_title·yt_thumb(gen/yt): 점수 = 노출 클릭률, 분산 꼴은 롱폼 갈래와 같음(편 사이 분산 + p(1−p)/노출). ORDER 밖이라 active() True.
#   f. 최적화 LLM: (12/3) Codex 헤드리스(ChatGPT 구독, gen/codexllm.py, 온도 조절 없음) 먼저 → Gemini(temperature 1.0 = OPRO 값) → claude.exe 헤드리스(plan.llm).
import datetime, hashlib, json, os, random, re, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE)
STATE = os.path.join(HERE, 'opro'); RUNS = os.path.join(STATE, 'runs'); os.makedirs(RUNS, exist_ok=True)
KST = datetime.timezone(datetime.timedelta(hours=9))
INF = float('inf')

# ④ optimize_instructions.py 설정값
NUM_GENERATED_PER_STEP = 8          # num_generated_instructions_in_each_step = 8
MAX_NUM_INSTRUCTIONS = 20           # max_num_instructions = 20
NUM_FEW_SHOT = 3                    # num_few_shot_questions_for_instruction_refinement = 3
OPTIMIZER_TEMPERATURE = 1.0         # optimizer_gpt_temperature = 1.0
OLD_SCORE_THRESHOLD = 0.0           # text-bison 채점기 갈래 old_instruction_score_threshold = 0.0(전부 넣음) — 우리 채점기는 LLM이 아니라 실측이라 gpt 갈래 0.3(정답률 30%)은 뜻이 없다
MAX_INS_LEN = 500                   # run_evolution: "if len(instruction) > 500: ... too long, skipped"
N_LIVE = 2                          # 바꾼 곳 g1: 실측 줄에 세울 후보 수(조사 0절 2번 "상위 2개만")
P_SWITCH, P_DROP = 0.9, 0.1         # 바꾼 곳 g3(조사 0절 1번)
MIN_VIEWS = 50                      # 바꾼 곳 g4(조사 0절 3번 "조회 50회 미만 편은 사전분포에만 약하게")
ORDER = ['cafe_post', 'shorts_pick', 'longform_script']   # 바꾼 곳 g5: 조사 0절 4번 "카페 → 쇼츠 → 롱폼" — 앞 갈래에서 판정(바꿈·버림)이 한 번 나야 다음 갈래가 후보를 실측에 쓴다
JUDGES = {}                         # 바꾼 곳 g1: task → fn(instruction, examples) → 점수(클수록 좋음). 다른 직원이 viewer.py·글 평가로 채운다

# 갈래별 점수 정의 — 전부 이미 저장소에 있는 실측
TASKS = {
    'longform_script': dict(
        what='롱폼 해설 대본 지시문(gen/script.py TEA narration 프롬프트 끝에 덧붙임)',
        score='learn/<편>.json left_at_30s(공개 48시간 뒤 30초 시점 남은 시청자 비율, gen/retention.py)',
        buckets=100, instruction_pos='Q_end'),
    'shorts_pick': dict(
        what='쇼츠 구간 고르기 지시문(gen/shorts/highlights.py HIGHLIGHT_SYSTEM_PROMPT 끝에 덧붙임)',
        score='research/cardshorts/log.jsonl d7_views(공개 7일 조회, shortsdaily.py d7)',
        buckets=INF, instruction_pos='Q_end'),
    'cafe_post': dict(
        what='카페 글 지시문(gen/cafe/ STORM 이식 쪽이 붙일 자리 — 이 파일은 함수만 제공)',
        score='카페 글 readCount, 올린 지 사흘 지난 글만(cafestudy.py FRESH_MS "사흘 안 올라온 글은 조회수가 아직 안 쌓였다")',
        buckets=INF, instruction_pos='Q_end'),
    'shorts_layout': dict(   # 12/3 추가: 지시문이 아니라 고정 갈래(화면 배치 후보) — OPRO 단계 없음, Thompson만(layout_for)
        what='쇼츠 화면 배치(gen/shorts/make.py LAYOUTS — OpusClip Fit/Fill·SamurAIGPT _reframe_vertical에서 베낀 후보)',
        score='YouTube Analytics averageViewPercentage(ytanalytics.q, dims=video) ÷ 100, 공개 7일 지나고 조회 50회 이상만',
        buckets=INF, instruction_pos=None),
    # 12/3 추가(gen/yt — 영상 본편 밖 포장). 갈래 = 지시문(OPRO 제안), 편마다 현재 + 실측 줄 2개 = 후보 3개(= Studio A/B 테스트 최대 3개, answer/16391400).
    #   점수 = 노출 클릭률(Reporting API channel_reach_basic_a1 — ytreach.py csv, Analytics API impressions는 12/3 실측 400), 노출 수 가중.
    #   지금 걸린 제목·썸네일이 어느 갈래인지는 gen/yt/feedback.py reattribute가 videos.list로 맞춘 뒤 collect.
    'yt_title': dict(
        what='롱폼 제목 지시문(gen/yt/meta.py 제목 후보 프롬프트 끝에 덧붙임)',
        score='노출 클릭률(ytreach csv 공개 뒤 받은 날 전부, 노출 수 가중) — gen/yt/feedback.value',
        buckets=100, instruction_pos='Q_end'),
    'yt_thumb': dict(
        what='롱폼 썸네일 문구 지시문(gen/yt/meta.py 썸네일 글 후보 프롬프트 끝에 덧붙임)',
        score='노출 클릭률(ytreach csv 공개 뒤 받은 날 전부, 노출 수 가중) — gen/yt/feedback.value',
        buckets=100, instruction_pos='Q_end'),
    # 12/3 옛 직원 이식(work/gen/legacy): 옛 지시문이 감으로 고른 갈림길 — 우리 실측으로 갈리지 않았다 → 고정 갈래 Thompson(arm_for)이 실측으로 고른다.
    #   OPRO 단계 없음. 점수 꼴은 위 갈래와 같다(카페 = cafe_post 꼴, 롱폼 = longform_script 꼴). 근거는 legacy/variants.py 머리 주석.
    'cafe_form': dict(what='카페 글 형식 4종(옛 firemap-write form.txt: 1 원문 정리·2 계산 사례·3 일정·4 통계 기록) — legacy/variants.py',
                      score='cafe_post와 같음(카페 readCount, 사흘 지난 글)', buckets=INF, instruction_pos=None),
    'cafe_title_end': dict(what='카페 제목 끝맺음(명사로 끝 vs 물음으로 끝, 옛 titlestudy·textrule 판정 보류) — legacy/variants.py',
                           score='cafe_post와 같음(카페 readCount, 사흘 지난 글)', buckets=INF, instruction_pos=None),
    'yt_motion': dict(what='롱폼 화면 틀(Remotion 컴포지션) 고르기 — 옛 motion-designer "편마다 같은 틀 반복 금지"(B43) · legacy/motion.py',
                      score='longform_script와 같음(learn/<편>.json left_at_30s, 조회 가중)', buckets=100, instruction_pos=None),
}
YT_CTR = ('yt_title', 'yt_thumb')
CAFE_FIXED = ('cafe_form', 'cafe_title_end')   # 단위 = 카페 item — 글 번호(ext)는 cafe_post 배정에서 가져온다(따로 link 안 해도 됨)
FIXED = CAFE_FIXED + ('yt_motion',)


# ───────── 상태 파일 ─────────
def path(task): return os.path.join(STATE, task + '.json')


def load(task):
    if os.path.exists(path(task)): return json.load(open(path(task), encoding='utf-8'))
    return {'task': task, 'about': TASKS[task], 'step': 0, 'current': None, 'arms': {}, 'candidates': [], 'assign': [], 'meta_prompts': []}


def save(task, S):
    S['updated'] = datetime.datetime.now(KST).isoformat(timespec='minutes')
    tmp = path(task) + '.tmp'
    json.dump(S, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    os.replace(tmp, path(task))


def ins_id(text):
    """d. eval_utils.instruction_to_filename(md5_hashing=True) — encode('ascii') → utf-8"""
    return hashlib.md5(text.encode('utf-8')).hexdigest()


def add_arm(S, text, step, origin):
    a = ins_id(text)
    if a not in S['arms']: S['arms'][a] = {'id': a, 'text': text, 'step': step, 'origin': origin, 'scores': []}
    return a


def mean(xs): return sum(xs) / len(xs) if xs else None


def arm_score(arm, source=None):
    v = [s['value'] for s in arm['scores'] if source is None or s.get('source') == source]
    return mean(v), len(v)


# ───────── 부르는 쪽 함수(세 갈래 공통) ─────────
def active(task):
    """g5: 앞 갈래(ORDER)에서 decide()가 바꿈·버림을 한 번이라도 냈으면 True. 그 전에는 현재 지시문만 쓴다(후보는 줄에서 기다림)."""
    if task not in ORDER: return True   # 12/3: 조사 0절 4번 순서는 세 갈래(카페·쇼츠·롱폼 대본)에만 정해져 있다 — yt_* 포장 갈래는 순서 밖
    i = ORDER.index(task)
    return i == 0 or bool(os.path.exists(path(ORDER[i - 1])) and load(ORDER[i - 1]).get('decisions'))


def register_judge(task, fn):
    """사전 채점 판정기 자리(바꾼 곳 g1). fn(instruction:str, examples:list[{'question','outcome',...}]) → float(클수록 좋음).
    롱폼은 viewer.py, 카페는 STORM 쪽 글 평가를 다른 직원이 붙인다. 붙기 전에는 OPRO가 낸 순서 그대로 앞 N_LIVE개."""
    JUDGES[task] = fn


def instruction_for(task, unit):
    """이번 편(unit)에 쓸 지시문 (arm_id, text). 이미 배정된 편이면 같은 것을 돌려준다.
    바꾼 곳 g2: 현재 지시문 + 실측 줄 후보(최대 N_LIVE개) 각 사후분포에서 한 번씩 뽑아 가장 큰 쪽(Thompson sampling, 1707.02038)."""
    S = load(task)
    for x in S['assign']:
        if x['unit'] == unit: return x['arm'], S['arms'][x['arm']]['text']
    if S['current'] is None:
        S['current'] = add_arm(S, '', -1, 'OPRO initial_instructions 선택지 "" (빈 지시문)')
    pool = [S['current']] + (S['candidates'][:N_LIVE] if active(task) else [])
    rnd = random.Random(int(hashlib.md5(f'{task}|{unit}'.encode('utf-8')).hexdigest()[:8], 16))   # 같은 편은 같은 뽑기(다시 돌려도 같다)
    post = posteriors(task, S)
    draw = {a: rnd.gauss(*post[a]) if post.get(a) else 0 for a in pool}
    arm = max(pool, key=lambda a: draw[a])
    S['assign'].append({'unit': unit, 'arm': arm, 'at': datetime.datetime.now(KST).isoformat(timespec='minutes'), 'ext': None,
                        'thompson': {a[:8]: round(v, 4) for a, v in draw.items()}})
    save(task, S)
    return arm, S['arms'][arm]['text']


def link(task, unit, ext_id):
    S = load(task)
    for x in S['assign']:
        if x['unit'] == unit: x['ext'] = ext_id
    save(task, S)


def record(task, unit, value, source='gen', S=None, **extra):
    """unit에 배정된 지시문에 점수를 붙인다(같은 unit을 다시 재면 갈아 끼운다). extra = 표본 크기 등(롱폼 views — observations()가 조회 가중에 쓴다).
    S를 넘기면 저장은 부르는 쪽이 한다(collect가 여러 편을 한 번에)."""
    own = S is None
    S = S or load(task)
    x = next((x for x in S['assign'] if x['unit'] == unit), None)
    if not x: return False
    arm = S['arms'][x['arm']]
    arm['scores'] = [s for s in arm['scores'] if s['unit'] != unit] + [
        dict({'unit': unit, 'value': value, 'source': source, 'measured': datetime.datetime.now(KST).isoformat(timespec='minutes')}, **extra)]
    if own: save(task, S)
    return True


# ───────── 점수 모으기(실측만) ─────────
def _learn(ep):
    f = os.path.join(HERE, 'learn', ep + '.json')
    return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else None


def _shorts_rows():
    return [json.loads(l) for l in open(os.path.join(WORK, 'research', 'cardshorts', 'log.jsonl'), encoding='utf-8') if l.strip()]


def _cafe_list():
    """우리 카페(CLUBID 31789001, work/cafemembers.py) 글 목록 API(cafestudy.get, ArticleListV2dot1 — cafestudy.py와 같은 주소)에서
    사흘(cafestudy.FRESH_MS "사흘 안 올라온 글은 조회수가 아직 안 쌓였다") 지난 글만 {articleId: readCount}."""
    sys.path.insert(0, WORK); import cafestudy
    out, now = {}, time.time() * 1000
    for pg in range(1, 11):
        d = cafestudy.get('https://apis.naver.com/cafe-web/cafe2/ArticleListV2dot1.json?search.clubid=31789001'
                          f'&search.queryType=lastArticle&search.page={pg}&search.perPage=20')
        lst = (((d or {}).get('message') or {}).get('result') or {}).get('articleList') or []
        if not lst: break
        for a in lst:
            if now - (a.get('writeDateTimestamp') or now) >= cafestudy.FRESH_MS: out[str(a.get('articleId'))] = a.get('readCount') or 0
    return out


def collect(task):
    """배정된 편마다 실측 원값을 붙인다(변환은 posteriors에서)."""
    S = load(task); got = []
    if task == 'cafe_post' or task in CAFE_FIXED:
        ref = _cafe_list(); S['cafe_ref'] = list(ref.values())
    if task in CAFE_FIXED:   # 글 번호는 cafe_post 배정(같은 item)에서 — 카페 쪽이 optimize.link('cafe_post', item, articleId) 한 번만 하면 된다
        cp = {x['unit']: x.get('ext') for x in load('cafe_post')['assign']}
        for x in S['assign']:
            if not x.get('ext') and cp.get(x['unit']): x['ext'] = cp[x['unit']]
    if task == 'shorts_pick': rows = _shorts_rows()
    if task == 'shorts_layout':
        ret = _retention(); S['ref'] = [v for v, n in ret.values() if n >= MIN_VIEWS]
    if task in YT_CTR:
        sys.path.insert(0, HERE); from yt import feedback as ytfb; ctr = ytfb.ctr_all()
    for x in S['assign']:
        extra = {}
        if task in YT_CTR:
            v, extra = ytfb.value(task, x, ctr)
        elif task in ('longform_script', 'yt_motion'):
            L = _learn(x['unit']); v = L and L.get('left_at_30s'); extra = {'views': L and L.get('views')}
        elif task == 'shorts_pick':
            r = next((r for r in rows if (x.get('ext') and r.get('id') == x['ext']) or os.path.splitext(os.path.basename(r.get('spec') or ''))[0] == x['unit']), None)
            v = r and r.get('d7_views'); extra = {'group': r and r.get('from_long'), 'id': r and r.get('id')}
        elif task == 'shorts_layout':
            v, n = ret.get(x.get('ext') or '', (None, 0)); extra = {'views': n}
            if n < MIN_VIEWS: v = None
        else: v = ref.get(str(x.get('ext')))
        if not isinstance(v, (int, float)): continue
        record(task, x['unit'], v, 'gen', S, **extra)   # 실측 되먹임은 record 한 길로(12/3)
        got.append((x['unit'], v))
    save(task, S)
    return got


def _retention():
    """우리 쇼츠(research/cardshorts/log.jsonl id) 중 공개 7일 지난 것의 {videoId: (averageViewPercentage/100, views)} — ytanalytics.q(dims=video)."""
    sys.path.insert(0, WORK); import ytanalytics
    now = datetime.datetime.now(KST); ids = set()
    for r in _shorts_rows():
        t = r.get('publishAt') or r.get('at') or ''
        try: d = datetime.datetime.fromisoformat(t.replace('Z', '+00:00'))
        except ValueError: continue
        if d.tzinfo is None: d = d.replace(tzinfo=KST)
        if r.get('id') and (now - d).days >= 7: ids.add(r['id'])
    out = {}
    for row in ytanalytics.q('views,averageViewPercentage', dims='video', sort='-views', maxResults=200).get('rows', []):
        if row[0] in ids: out[row[0]] = (row[2] / 100, row[1])
    return out


# ───────── shorts_layout: 고정 갈래 Thompson(12/3) ─────────
LAYOUT_FAIL_MAX, LAYOUT_RETRY_DAYS = 3, 7   # 관문에서 최근 3편 연달아 떨어진 배치는 뽑기에서 뺀다(렌더 낭비 막기) — 마지막 떨어짐 7일 뒤 다시 넣는다(관문이 바뀌었을 수 있다)


def _gate_out(g):
    h = g.get('hist') or []
    if len(h) < LAYOUT_FAIL_MAX or any(ok for _, ok in h[-LAYOUT_FAIL_MAX:]): return False
    return (datetime.datetime.now(KST) - datetime.datetime.fromisoformat(h[-1][0])).days < LAYOUT_RETRY_DAYS


def layout_for(unit, layouts, exclude=()):
    """이번 편(unit)에 쓸 화면 배치 이름. layouts = {이름: 설명}. 갈래마다 사후분포에서 한 번씩 뽑아 가장 큰 쪽(Thompson, instruction_for와 같은 법).
    exclude = 이번 편에서 관문에 떨어진 배치 — 남은 것 중 다시 뽑고 배정을 갈아 끼운다."""
    task = 'shorts_layout'; S = load(task)
    for k, v in layouts.items():
        if k not in S['arms']: S['arms'][k] = {'id': k, 'text': v, 'step': 0, 'origin': 'make.py LAYOUTS', 'scores': []}
    x = next((x for x in S['assign'] if x['unit'] == unit), None)
    if x and x['arm'] not in exclude: return x['arm']
    gf = S.setdefault('gate', {})
    pool = [k for k in layouts if k not in exclude and not _gate_out(gf.get(k, {}))]
    if not pool: return None
    rnd = random.Random(int(hashlib.md5(f'{task}|{unit}|{len(exclude)}'.encode('utf-8')).hexdigest()[:8], 16))
    post = posteriors(task, S)
    draw = {a: rnd.gauss(*post.get(a, (0.0, 1.0))) for a in pool}
    arm = max(pool, key=lambda a: draw[a])
    S['assign'] = [y for y in S['assign'] if y['unit'] != unit] + [{'unit': unit, 'arm': arm, 'at': datetime.datetime.now(KST).isoformat(timespec='minutes'),
                                                                    'ext': None, 'excluded': list(exclude), 'thompson': {a: round(v, 4) for a, v in draw.items()}}]
    save(task, S); return arm


def arm_for(task, unit, arms, pool=None):
    """고정 갈래(FIXED) 배정 — layout_for와 같은 법(갈래마다 사후분포에서 한 번씩 뽑아 가장 큰 쪽), 관문 떨어짐 장치는 없다.
    arms = {이름: 설명} 전부(장부에 올림). pool = 이번에 뽑을 수 있는 이름(옛 규칙이 거른 것, 없으면 전부).
    같은 unit이면 같은 갈래를 돌려준다(다시 돌려도 같다)."""
    S = load(task)
    for k, v in arms.items():
        if k not in S['arms']: S['arms'][k] = {'id': k, 'text': v, 'step': 0, 'origin': 'legacy 이식(옛 지시문 갈림길)', 'scores': []}
    x = next((x for x in S['assign'] if x['unit'] == unit), None)
    if x and x['arm'] in arms: return x['arm']
    pool = [a for a in (pool or arms) if a in arms] or list(arms)
    rnd = random.Random(int(hashlib.md5(f'{task}|{unit}'.encode('utf-8')).hexdigest()[:8], 16))
    post = posteriors(task, S)
    draw = {a: rnd.gauss(*post.get(a, (0.0, 1.0))) for a in pool}
    arm = max(pool, key=lambda a: draw[a])
    S['assign'] = [y for y in S['assign'] if y['unit'] != unit] + [{'unit': unit, 'arm': arm, 'at': datetime.datetime.now(KST).isoformat(timespec='minutes'),
                                                                    'ext': None, 'thompson': {a: round(v, 4) for a, v in draw.items()}}]
    save(task, S); return arm


def layout_gate(unit, arm, ok, why=''):
    """관문 결과를 배치 갈래에 적는다(통과 수·떨어진 수·마지막 이유). 떨어짐은 시청 점수가 아니다 — 사후분포에 넣지 않는다."""
    S = load('shorts_layout'); g = S.setdefault('gate', {}).setdefault(arm, {'pass': 0, 'fail': 0})
    g.setdefault('hist', []).append([datetime.datetime.now(KST).isoformat(timespec='minutes'), bool(ok)])
    if ok: g['pass'] += 1
    else: g['fail'] += 1; g['last'] = {'unit': unit, 'why': why[:300]}
    save('shorts_layout', S)


# ───────── g2·g3·g4 사후분포(정규-정규 켤레) ─────────
def _var(xs):
    m = mean(xs); return sum((x - m) ** 2 for x in xs) / (len(xs) - 1) if len(xs) > 1 else None


def _post(prior_m, prior_v, obs):
    """정규 사전 N(m0,v0) + 관측 (y_i, s_i²) → 정규 사후(평균, 표준편차). 역분산 가중 = 1707.02038 7절 Gaussian 갈래의 켤레 갱신."""
    prec = 1 / prior_v + sum(1 / s for _, s in obs)
    m = (prior_m / prior_v + sum(y / s for y, s in obs)) / prec
    return m, (1 / prec) ** 0.5


def observations(task, S):
    """(사전 평균, 사전 분산, {arm: [(y, 관측 분산)]}, 설명). 조사 0절 3번 점수 정의."""
    import math
    obs = {a: [] for a in S['arms']}
    if task in ('longform_script', 'yt_motion'):
        leg = [(L['left_at_30s'], L['views']) for L in (_learn(f[:-5]) for f in os.listdir(os.path.join(HERE, 'learn')) if f.endswith('.json')) if L and L.get('views')]
        sb = _var([y for y, _ in leg])                                    # 편 사이 분산(5편 표준편차 0.090)
        if sb is None: return None
        sv = lambda y, n: sb + y * (1 - y) / n                            # + 조회 수 표본 분산 = 조회 가중
        w = [(y, sv(y, n)) for y, n in leg]                               # 사전분포: 지난 편 전부(50회 미만도 여기에만, 분산이 커서 약하게)
        m0 = sum(y / s for y, s in w) / sum(1 / s for _, s in w)
        for a, arm in S['arms'].items():
            for s in arm['scores']:
                if s.get('source') == 'gen' and (s.get('views') or 0) >= MIN_VIEWS: obs[a].append((s['value'], sv(s['value'], s['views'])))
        return m0, sb, obs, f'롱폼 30초 남은 비율, 편 사이 표준편차 {sb ** 0.5:.3f}, 사전 평균 {m0:.3f}(지난 {len(leg)}편 조회 가중)'
    if task in YT_CTR:   # 12/3: 롱폼 갈래와 같은 꼴 — 비율(클릭률) · 관측 분산 = 편 사이 분산 + p(1−p)/노출 수(노출 가중)
        sys.path.insert(0, HERE); from yt import feedback as ytfb
        leg = ytfb.legacy_scores()
        sb = _var([y for y, _ in leg])
        if sb is None: return None
        sv = lambda y, n: sb + y * (1 - y) / n
        w = [(y, sv(y, n)) for y, n in leg]
        m0 = sum(y / s for y, s in w) / sum(1 / s for _, s in w)
        for a, arm in S['arms'].items():
            for s in arm['scores']:
                if s.get('source') == 'gen' and s.get('impressions'): obs[a].append((s['value'], sv(s['value'], s['impressions'])))
        return m0, sb, obs, f'롱폼 노출 클릭률, 편 사이 표준편차 {sb ** 0.5:.3f}, 사전 평균 {m0:.3f}(지난 {len(leg)}편 노출 가중)'
    if task == 'shorts_pick':
        rows = [r for r in _shorts_rows() if isinstance(r.get('d7_views'), (int, float))]
        lg = lambda v: math.log(max(v, 1))
        med = {}
        for g in {r.get('from_long') for r in rows}:
            xs = sorted(lg(r['d7_views']) for r in rows if r.get('from_long') == g); med[g] = xs[len(xs) // 2] if len(xs) % 2 else (xs[len(xs) // 2 - 1] + xs[len(xs) // 2]) / 2
        rel = lambda v, g: lg(v) / med[g] if med.get(g) else None
        ys = [rel(r['d7_views'], r.get('from_long')) for r in rows]; ys = [y for y in ys if y is not None]
        sb = _var(ys)
        if sb is None: return None
        for a, arm in S['arms'].items():
            for s in arm['scores']:
                y = rel(s['value'], s.get('group')) if s.get('source') == 'gen' else None
                if y is not None: obs[a].append((y, sb))
        return mean(ys), sb, obs, f'쇼츠 log(7일 조회)÷같은 롱폼 묶음 중앙값, {len(ys)}편 분산 {sb:.4f}'
    if task == 'shorts_layout':
        ref = S.get('ref') or []; sb = _var(ref)
        if sb is None: return None
        for a, arm in S['arms'].items():
            for s in arm['scores']:
                if s.get('source') == 'gen': obs[a].append((s['value'], sb))
        return mean(ref), sb, obs, f'쇼츠 평균 시청 비율÷100, 우리 쇼츠 {len(ref)}편(7일·50회↑) 사전 평균 {mean(ref):.3f} 분산 {sb:.4f}'
    ref = [v for v in S.get('cafe_ref') or [] if v]
    if len(ref) < 2: return None
    xs = sorted(math.log(v) for v in ref); md = xs[len(xs) // 2]
    if md <= 0: return None
    ys = [x / md for x in xs]; sb = _var(ys)
    for a, arm in S['arms'].items():
        for s in arm['scores']:
            if s.get('source') == 'gen': obs[a].append((math.log(max(s['value'], 1)) / md, sb))
    return mean(ys), sb, obs, f'카페 log(조회)÷사흘 지난 글 {len(ref)}개 중앙값, 분산 {sb:.4f}'


def posteriors(task, S):
    o = observations(task, S)
    if not o: return {a: (0.0, 1.0) for a in S['arms']}   # 잴 거리가 없으면 모두 같은 분포 → 뽑기는 무작위
    m0, v0, obs, _ = o
    return {a: _post(m0, v0, obs[a]) for a in S['arms']}


def p_better(a, b):
    """P(갈래 a 평균 > b 평균), 두 정규 사후분포 차."""
    import math
    (ma, sa), (mb, sb) = a, b
    return 0.5 * (1 + math.erf((ma - mb) / max(1e-9, (2 * (sa * sa + sb * sb)) ** 0.5)))


def decide(task):
    """바꾼 곳 g3: 실측 줄 후보마다 P(후보 > 현재) — ≥0.9면 현재로, ≤0.1이면 버림, 그 사이면 계속(조사 0절 1번). 진 쪽도 arms에 남아 메타 프롬프트에 들어간다."""
    S = load(task)
    if not S['candidates']: return None
    post = posteriors(task, S); msgs = []
    for c in list(S['candidates'][:N_LIVE]):
        n = sum(1 for s in S['arms'][c]['scores'] if s.get('source') == 'gen')
        if not n: continue
        p = p_better(post[c], post[S['current']])
        if p >= P_SWITCH:
            S['candidates'].remove(c); msgs.append(f'{c[:8]} P={p:.2f} → 현재로'); S['current'] = c; S['decisions'] = S.get('decisions', 0) + 1
        elif p <= P_DROP:
            S['candidates'].remove(c); S['arms'][c]['dropped'] = round(p, 3); msgs.append(f'{c[:8]} P={p:.2f} → 버림'); S['decisions'] = S.get('decisions', 0) + 1
        else: msgs.append(f'{c[:8]} P={p:.2f}({n}편) 계속')
    save(task, S); return ' · '.join(msgs) or '실측된 후보 없음'

# ───────── ① ② OPRO 메타 프롬프트 ─────────
def _bucketize_float(num, n_buckets=20):
    """opt_utils._bucketize_float 그대로"""
    assert 0 <= num <= 1, 'The given number must be between 0 and 1.'
    return round(num * n_buckets)


def gen_ins_and_score_pairs_substr(old_instructions_and_scores, old_instruction_score_threshold=0.1,
                                   max_num_instructions=1000, num_score_buckets=INF):
    """opt_utils.gen_ins_and_score_pairs_substr (return_str_only=True 갈래) 그대로."""
    s = ''
    for instruction, score, i_step in sorted(old_instructions_and_scores, key=lambda x: x[1])[-max_num_instructions:]:
        if not old_instruction_score_threshold or score >= old_instruction_score_threshold:
            score_to_show = round(score, 3) if num_score_buckets == INF else _bucketize_float(score, num_score_buckets)
            s += f'\ntext:\n{instruction}\nscore:\n{score_to_show}\n'
    return s


def gen_meta_prompt(old_instructions_and_scores, exemplars, num_score_buckets, instruction_pos='Q_end'):
    """opt_utils.gen_meta_prompt — meta_prompt_type="both_instructions_and_exemplars", optimizer gpt 갈래, include_qa=False,
    few_shot_qa_pairs=True, instructions_before_exemplars=True. 바꾼 곳 c(정답 자리)·e(범위 없는 점수 머리말)만 다르다.
    exemplars: [(question, outcome)]"""
    if num_score_buckets == INF:   # e. 원문 text-bison 머리말(범위 말 없음)
        head = ('I have some texts along with their corresponding scores.'
                ' The texts are arranged in ascending order based on their scores,'
                ' where higher scores indicate better quality.\n\n')
    else:                           # 원문 gpt 머리말
        head = ('Your task is to generate the instruction <INS>.'
                ' Below are some previous instructions with their scores.'
                ' The score ranges from 0 to 100.\n')
    old = head + gen_ins_and_score_pairs_substr(old_instructions_and_scores, OLD_SCORE_THRESHOLD, MAX_NUM_INSTRUCTIONS, num_score_buckets)
    ex = 'Below are some problems.\n'
    for question, outcome in exemplars:
        # include_qa=False 갈래: Q_begin → "\nProblem:\n<INS>\n{q}\n", Q_end → "\nProblem:\n{q}\n<INS>\n"
        ex += f'\nProblem:\n<INS>\n{question}\n' if instruction_pos == 'Q_begin' else f'\nProblem:\n{question}\n<INS>\n'
        ex += f'\nOur output and its measured result (no ground truth answer exists):\n{outcome}\n'   # c. 원문 "\nGround truth answer:\n{true_answer}\n"
    meta = old + '\n\n' + ex
    meta += ('\n\nGenerate an instruction that'
             ' is different from all the instructions <INS> above,'
             ' and has a higher score than all the instructions <INS> above.'
             ' The instruction should begin with <INS> and end with </INS>.'
             ' The instruction should be concise, effective,'
             ' and generally applicable to all problems above.')
    return meta


def polish_sentence(sentence, add_ending_punc=False):
    """eval_utils.polish_sentence 그대로"""
    sentence = sentence.strip()
    if sentence:
        sentence = sentence.replace('**', '')
        if len(sentence) > 1: sentence = sentence[0].upper() + sentence[1:]
        if add_ending_punc and not sentence.endswith(('.', '?', '!')): sentence += '.'
    return sentence


def extract_ins(raw_output, start_string='<INS>', end_string='</INS>'):
    """run_evolution의 gpt 갈래 뽑기 그대로(태그가 없으면 처음/끝까지)."""
    s = raw_output.index(start_string) + len(start_string) if start_string in raw_output else 0
    e = raw_output.index(end_string) if end_string in raw_output else len(raw_output)
    return raw_output[s:e].strip()


# ───────── f. 최적화 LLM ─────────
CALLS = []


def optimizer_llm(prompt, tag):
    sys.path.insert(0, WORK); import second_opinion as so   # 키는 so.KEY(파일) — 출력하지 않는다
    sys.path.insert(0, HERE); import gemini, plan, codexllm   # 12/3: 하루 한도 모델은 건너뜀, 다 막히면 gemini.Exhausted로 멈춘다(run.py가 다음 실행에서 이어 감)
    t0 = time.time()
    a = codexllm.ask(prompt)   # 12/3 지휘자: Codex(ChatGPT 유료 구독) 먼저. 온도 조절은 없다(claude 갈래와 같음 — 바꾼 곳 f)
    if a: CALLS.append((tag, 'codex', round(time.time() - t0))); return a
    try:
        m, r = gemini.call([{'text': prompt}], so.MODELS, {'temperature': OPTIMIZER_TEMPERATURE}, tag=tag, timeout=300)
        t, _ = gemini.text_of(r)
        if t.strip(): CALLS.append((tag, m, round(time.time() - t0))); return t
    except gemini.Exhausted: raise
    except RuntimeError as e: print(f'  [{tag}] {str(e)[:120]}')
    t = plan.llm(prompt, tag); CALLS.append((tag, 'claude', round(time.time() - t0))); return t


# ───────── 갈래별 예시(exemplar) ─────────
def exemplars_longform():
    """학습셋 = gen/learn/*.json(공개 48시간 뒤 잰 편). 문제 = 그 편 주제, 우리 결과 = 첫 30초 대본 문장 + 실측(30초 남은 비율·가장 크게 빠진 구간 문장)."""
    sys.path.insert(0, HERE); import retention
    out = []
    for f in sorted(os.listdir(os.path.join(HERE, 'learn'))):
        if not f.endswith('.json'): continue
        L = json.load(open(os.path.join(HERE, 'learn', f), encoding='utf-8'))
        tl, _, _ = retention.timeline(L['ep'])
        first = [t for a, b, t, si, fi in tl if a < 30]
        drops = '; '.join(f"{d['at']} -{d['drop'] * 100:.0f}%p on \"{(d.get('lines') or [{}])[0].get('text', '')}\"" for d in L['top_drops'])
        q = f'Write the Korean narration script for our YouTube video titled "{L["title"]}".'
        o = (f'Opening narration (first 30 s):\n' + '\n'.join(f'- {t}' for t in first) +
             f'\nMeasured: {L["left_at_30s"] * 100:.0f}% of viewers still watching at 30 s ({L["views"]} views, average view {L["avg_view_pct"]}%). '
             f'Biggest drops: {drops}')
        out.append({'ep': L['ep'], 'question': q, 'outcome': o, 'score': L['left_at_30s'], 'views': L['views']})
    return out


def exemplars_shorts():
    """학습셋 = research/cardshorts/log.jsonl에서 7일 조회를 잰 쇼츠(사람·PD가 고른 구간). 문제 = 그 롱폼에서 쇼츠 구간 고르기, 결과 = 제목·7일 조회."""
    return [{'ep': r['id'], 'question': 'Pick the Short segment from our longform video' + (f' {r["from_long"]}' if r.get('from_long') else '') + '.',
             'outcome': f'Our Short: "{r.get("title", "")}". Measured: {r["d7_views"]} views in 7 days.', 'score': r['d7_views']}
            for r in _shorts_rows() if isinstance(r.get('d7_views'), (int, float)) and r.get('id')]


def exemplars_cafe():
    """학습셋 = 우리 카페 글 중 사흘 지난 글(cafestudy.FRESH_MS). 문제 = 그 제목의 카페 글 쓰기, 결과 = 조회."""
    sys.path.insert(0, WORK); import cafestudy
    out, now = [], time.time() * 1000
    for pg in range(1, 6):
        d = cafestudy.get('https://apis.naver.com/cafe-web/cafe2/ArticleListV2dot1.json?search.clubid=31789001'
                          f'&search.queryType=lastArticle&search.page={pg}&search.perPage=20')
        lst = (((d or {}).get('message') or {}).get('result') or {}).get('articleList') or []
        if not lst: break
        for a in lst:
            if now - (a.get('writeDateTimestamp') or now) >= cafestudy.FRESH_MS:
                out.append({'ep': str(a.get('articleId')), 'question': f'Write our Naver cafe post titled "{a.get("subject", "")}".',
                            'outcome': f'Measured: {a.get("readCount") or 0} reads (post older than 3 days).', 'score': a.get('readCount') or 0})
    return out


def exemplars_yt(task):
    """12/3: 학습셋 = 올린 롱폼(uploads.jsonl) 중 노출이 잡힌 편. 문제 = 그 편 제목·썸네일 글 쓰기, 결과 = 우리가 건 글 + 노출 클릭률(gen/yt/feedback.exemplars)."""
    sys.path.insert(0, HERE); from yt import feedback as ytfb
    return ytfb.exemplars(task)


EXEMPLARS = {'longform_script': lambda: exemplars_longform(), 'shorts_pick': lambda: exemplars_shorts(), 'cafe_post': lambda: exemplars_cafe(),
             'yt_title': lambda: exemplars_yt('yt_title'), 'yt_thumb': lambda: exemplars_yt('yt_thumb')}


def baseline_longform(S, ex):
    """빈 지시문("")의 점수 = 지금까지 잰 편(gen 지시문 없이 만든 사람·PD 대본) 30초 남은 비율 평균. source='legacy'로 따로 둔다 —
    decide()는 source='gen'만 비교하므로, 이 값은 메타 프롬프트에만 들어간다."""
    a = add_arm(S, '', -1, 'OPRO initial_instructions 선택지 "" (빈 지시문)')
    S['current'] = S['current'] or a
    have = {s['unit'] for s in S['arms'][a]['scores']}
    for e in ex:
        if e['ep'] not in have:
            S['arms'][a]['scores'].append({'unit': e['ep'], 'value': e['score'], 'source': 'legacy', 'measured': 'exemplars'})
    return a


# ───────── ③ OPRO 한 단계 ─────────
def step(task):
    S = load(task)
    ex = EXEMPLARS[task]()
    if not ex: raise SystemExit(f'{task}: 잰 예시가 없다')
    baseline_longform(S, ex)
    i_step = S['step']
    rnd = random.Random(i_step)   # few_shot_selection_criteria="random": np.random.seed(i_step) → choice(train_index, 3, replace=False)
    few = sorted(rnd.sample(range(len(ex)), min(NUM_FEW_SHOT, len(ex))))
    pairs = []
    for a in S['arms'].values():
        m, n = arm_score(a)
        if n: pairs.append((a['text'], m, a['step']))
    meta = gen_meta_prompt(pairs, [(ex[i]['question'], ex[i]['outcome']) for i in few], TASKS[task]['buckets'], TASKS[task]['instruction_pos'])
    raw, seen = [], {a for a in S['arms']}
    for k in range(NUM_GENERATED_PER_STEP):   # gpt 갈래: batch_size=1, num_decodes=1 → 8번 부른다
        raw.append(extract_ins(optimizer_llm(meta, f'opro{i_step}_{k}')))
    raw = [polish_sentence(x) for x in raw]
    new, skipped = [], []
    for ins in raw:
        h = ins_id(ins)
        if h in seen: skipped.append((ins, 'already evaluated')); continue
        seen.add(h)
        if len(ins) > MAX_INS_LEN: skipped.append((ins, 'too long')); continue
        if 'INS' in ins: skipped.append((ins, "contains 'INS'")); continue
        if not ins: skipped.append((ins, 'empty')); continue
        new.append(ins)
    now = datetime.datetime.now(KST).isoformat(timespec='minutes')
    ids = [add_arm(S, ins, i_step, f'OPRO step {i_step}') for ins in new]
    S.setdefault('reserve', []).extend(a for a in ids if a not in S['reserve'] and a not in S['candidates'])
    prescreen(task, S, [ex[i] for i in few])
    S['meta_prompts'].append({'step': i_step, 'at': now, 'few_shot': [ex[i]['ep'] for i in few], 'file': f'runs/{now[:10]}_{task}_step{i_step}.md'})
    S['step'] = i_step + 1
    save(task, S)
    rep = [f'# OPRO step {i_step} — {task} ({now})', '', f'최적화 LLM 호출: {CALLS}', '',
           '## 점수가 붙은 지시문(메타 프롬프트에 들어간 것)', ''] + [f'- score {round(m * 100) if TASKS[task]["buckets"] == 100 else m} · step {st} · "{t}"' for t, m, st in sorted(pairs, key=lambda x: x[1])] + \
          ['', f'## 새 지시문(판정기 사전 채점 → 상위 {N_LIVE}개만 실측 줄, 나머지는 reserve)', ''] + [f'{i + 1}. {t}' for i, t in enumerate(new)] + \
          ['', '## 건너뛴 것(OPRO 거르기)', ''] + [f'- ({why}) {t[:200]}' for t, why in skipped] + \
          ['', '## 메타 프롬프트(그대로)', '', '```', meta, '```']
    open(os.path.join(STATE, S['meta_prompts'][-1]['file']), 'w', encoding='utf-8').write('\n'.join(rep) + '\n')
    return new, skipped, pairs, S['meta_prompts'][-1]['file']


def prescreen(task, S, examples):
    """바꾼 곳 g1(조사 0절 2번, LOLA 사전 채점): reserve 후보를 판정기로 매겨 실측 줄(candidates)을 N_LIVE개까지 채운다.
    판정기가 없으면 OPRO가 낸 순서 그대로(점수 없음으로 적어 둔다). examples = OPRO few-shot과 같은 지난 편 3개."""
    S.setdefault('reserve', [])
    fn = JUDGES.get(task)
    for a in S['reserve']:
        if fn and S['arms'][a].get('judge') is None:
            try: S['arms'][a]['judge'] = float(fn(S['arms'][a]['text'], examples))
            except Exception as e: S['arms'][a]['judge_error'] = f'{type(e).__name__}: {str(e)[:120]}'
    if fn: S['reserve'].sort(key=lambda a: -(S['arms'][a].get('judge') if S['arms'][a].get('judge') is not None else -1e9))
    while len(S['candidates']) < N_LIVE and S['reserve']:
        a = S['reserve'].pop(0); S['candidates'].append(a)
        S['arms'][a]['live_at'] = datetime.datetime.now(KST).isoformat(timespec='minutes'); S['arms'][a]['live_by'] = 'judge' if fn else 'OPRO 순서(판정기 없음)'


def cycle(task):
    """collect → decide → 실측 줄이 비면 reserve에서 채움(prescreen) → reserve도 비면 OPRO step."""
    got = collect(task); msg = decide(task); S = load(task); new = None
    if S.get('reserve') and len(S['candidates']) < N_LIVE:
        prescreen(task, S, EXEMPLARS[task]()[:NUM_FEW_SHOT]); save(task, S)
    if not S['candidates'] and not S.get('reserve'): new = step(task)
    return got, msg, new


def _spearman(xs, ys):
    rk = lambda v: [sorted(v).index(x) for x in v]
    a, b = rk(xs), rk(ys); n = len(a)
    return 1 - 6 * sum((p - q) ** 2 for p, q in zip(a, b)) / (n * (n * n - 1))


def status(task):
    S = load(task)
    o = observations(task, S); post = posteriors(task, S)
    print(f"[{task}] step {S['step']} · 현재 {S['current'] and S['arms'][S['current']]['text'][:80]!r} · 실측 줄 {len(S['candidates'])} · reserve {len(S.get('reserve') or [])} · 배정 {len(S['assign'])}편")
    if o: print('  점수:', o[3])
    for a in S['arms'].values():
        m, n = arm_score(a, 'gen'); pm, ps = post.get(a['id'], (None, None))
        tag = '*' if a['id'] == S['current'] else ('L' if a['id'] in S['candidates'] else ('r' if a['id'] in (S.get('reserve') or []) else ' '))
        print(f"  {tag} {a['id'][:8]} step {a['step']:>2} · 실측 {n}편 · 사후 {pm if pm is None else round(pm, 3)}±{ps if ps is None else round(ps, 3)} · 판정 {a.get('judge')} · {a['text'][:80]!r}")
    both = [(a['judge'], post[a['id']][0]) for a in S['arms'].values() if a.get('judge') is not None and arm_score(a, 'gen')[1]]
    print(f"  판정기↔실측 순위 상관(조사 0절 2번: 0 근처면 판정기를 쓰지 않는다): {round(_spearman(*zip(*both)), 3) if len(both) >= 3 else f'계산 불가(둘 다 있는 지시문 {len(both)}개)'}")


if __name__ == '__main__':
    a = sys.argv[1:]
    cmd = a[0] if a else 'status'
    if cmd == 'status':
        for t in ([a[1]] if len(a) > 1 else TASKS):
            if os.path.exists(path(t)): status(t)
            else: print(f'[{t}] 아직 기록 없음')
    elif cmd == 'collect': print(collect(a[1]))
    elif cmd == 'record_layout':   # 올린 뒤: link + collect(공개 7일 뒤 실제 평균 시청 비율로 사후 갱신). py -3.12 work/gen/optimize.py record_layout <unit> <videoId>
        link('shorts_layout', a[1], a[2]); print(collect('shorts_layout')); status('shorts_layout')
    elif cmd == 'step':
        new, skipped, pairs, f = step(a[1])
        print(f'새 지시문 {len(new)}개 · 건너뜀 {len(skipped)} · 메타 프롬프트 지시문 {len(pairs)}개 → work/gen/opro/{f}')
        for i, t in enumerate(new): print(f'  {i + 1}. {t}')
    elif cmd == 'cycle': print(cycle(a[1]))
    elif cmd == 'prescreen':   # 12/3 구조 바꿈: 이미 줄 선 후보 8개 → 실측 줄 N_LIVE + reserve
        S = load(a[1]); S['reserve'] = [c for c in S['candidates'][N_LIVE:]] + [c for c in S.get('reserve', []) if c not in S['candidates']]
        S['candidates'] = S['candidates'][:N_LIVE]; prescreen(a[1], S, EXEMPLARS[a[1]]()[:NUM_FEW_SHOT]); save(a[1], S); status(a[1])
