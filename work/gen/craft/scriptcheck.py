# 대본 채점 — 근거 있는 기준만으로 롱폼·쇼츠 대본(script.md 꼴)을 재고, 걸린 줄을 구체적으로 돌려준다(2026-12-03).
#   py -3.12 work/gen/craft/scriptcheck.py <script.md|out 폴더> [--llm] [--shorts]   # 전체 보고(관문 + 참고)
# fix.py가 부르는 입구(같은 꼴 [(검사 이름·출처, 메시지)] — 비면 통과):
#   from craft import scriptcheck; out += scriptcheck.check(md, facts)            # 결정적 검사만(LLM 안 부름)
#   out += scriptcheck.check(md, facts, llm=True)                                # + 근거 있는 이진 문항 3개(LLM 판정)
# 관문(check)에 넣는 것 — 전부 출처가 있는 것만(SOURCES.md 번호):
#   ① rules.json 'rules'(확정) 중 'check' 칸이 있는 것 — craftloop.py가 우리 실측으로 올린 것. 숫자는 경쟁 통계·실측에서 온 값 그대로.
#   ② A2 챕터: 유튜브 공식 조건(3개 이상·각 10초 이상) — 장(## )을 챕터로 쓰므로 그대로 적용.
#   ③ A5 첫 15초 인사 금지(유튜브 2011 '브랜딩은 뒤로') · 첫 5초 주제(2014 '무엇을 볼지 첫 5초 안에') — 시각은 우리 목소리 실측 속도로 계산.
#   ④ (llm=True) 이진 문항: 답이 2분 안(C-37·A1·A5) · 제목 약속 지킴(A4 만족 4~5점이 신호) · 투자 권유 없음(지휘자 12/2 지시·fix.py 메모).
#      문항은 긍정문(2611.04091: 한국어 부정·예외 문항은 불일치 5.6배), 걸린 줄 번호를 같이 받는다(Self-Refine 표 2: 구체적 피드백 43.2 vs 일반 31.2).
# 참고(report만, 관문 아님): rules.json candidates의 'check'(미확정 — optimize.py에서 시험 중), Mayer 일관성·신호·개인화 문항, Guo·Kim 길이.
import glob, json, os, re, statistics, sys
CRAFT = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.dirname(CRAFT); WORK = os.path.dirname(GEN)
sys.path.insert(0, CRAFT); sys.path.insert(0, GEN); sys.path.insert(0, WORK)
import features as F

RULES = os.path.join(GEN, 'rules.json')
EPS = os.path.join(WORK, 'research', 'longform', 'ep')
WINDOW = 90   # outlier.WINDOW와 같은 구간(경쟁 통계와 같은 자)


def our_cps():
    """우리 목소리(lfvoice) 실측 글자/초 — research/longform/ep/*/voice.json 줄 frames(쉼 포함) 합의 중앙값. 지은 값 없음."""
    rs = []
    for f in glob.glob(os.path.join(EPS, '*', 'voice.json')):
        try: v = json.load(open(f, encoding='utf-8'))
        except Exception: continue
        fps = v.get('fps', 30); ch = fr = 0
        for s in v.get('sections', []):
            for l in s.get('lines', []): ch += len(re.sub(r'\s', '', l.get('text', ''))); fr += l.get('frames', 0)
        if fr > 60 * fps: rs.append(ch / (fr / fps))
    return statistics.median(rs) if rs else None, len(rs)


def parse(md):
    """script.md → (제목, [(줄 번호, 장 번호, 장 첫 줄?, 문장)]). fix.speech_lines와 같은 자르기(본문은 '---' 앞, '- ' 줄, '(화면' 뒤 버림)."""
    title, out, ch = '', [], -1; first = False
    body = (md if '\n' in md else open(md, encoding='utf-8').read()).split('\n---', 1)[0]   # fix.checks는 경로를 넘긴다 — 본문 문자열도 받음
    for i, l in enumerate(body.splitlines(), 1):
        s = l.strip()
        if s.startswith('# ') and not title: title = s[2:].strip()
        elif s.startswith('## '): ch += 1; first = True
        elif s.startswith('- '):
            t = re.sub(r'\s*\(화면.*$', '', s[2:]).strip()
            if t: out.append((i, max(ch, 0), first, t)); first = False
    return title, out


def timed(lines, cps):
    t, out = 0.0, []
    for i, ch, first, s in lines:
        out.append((t, i, ch, first, s)); t += len(re.sub(r'\s', '', s)) / cps
    return out, t


def features(md):
    cps, n = our_cps()
    title, lines = parse(md)
    T, total = timed(lines, cps)
    f = F.compute([(t, s) for t, i, ch, first, s in T], WINDOW, title, {'dur': total})
    return f, {'title': title, 'cps': round(cps, 2), 'cps_eps': n, 'total_sec': round(total), 'timed': T}


def _rule_fail(spec, f):
    v = f.get(spec['feature'])
    if v is None: return None
    ok = v >= spec['value'] if spec['op'] == '>=' else v <= spec['value']
    return None if ok else v


def deterministic(md, fmt='long'):
    """[(이름, 메시지, 관문?)]"""
    f, info = features(md); T = info['timed']; out = []
    R = json.load(open(RULES, encoding='utf-8'))
    for kind, gate in (('rules', True), ('candidates', False)):
        for r in R.get(kind, []):
            spec = r.get('check')
            if not spec or spec.get('format', 'long') != fmt: continue
            v = _rule_fail(spec, f)
            if v is not None:
                out.append((f"{r['id']} ({'확정 규칙' if gate else '후보 — 시험 중, 관문 아님'} · {r.get('source')})",
                            f"{r['text']} — 이 대본 {spec['feature']}={v} (기준 {spec['op']} {spec['value']}, 근거: {r['evidence'][0] if r.get('evidence') else ''})", gate))
    # ② A2 챕터
    chs = sorted({ch for _, _, ch, _, _ in T})
    starts = [min(t for t, _, c, _, _ in T if c == ch) for ch in chs] + [info['total_sec']]
    short = [k + 1 for k in range(len(chs)) if starts[k + 1] - starts[k] < 10]
    if fmt == 'long' and (len(chs) < 3 or short):
        out.append(('A2 유튜브 챕터 조건 (support.google.com/youtube/answer/9884579)',
                    f'장 {len(chs)}개' + (f', 10초 안 되는 장 {short}' if short else '') + ' — 공식 조건: 0:00부터 3개 이상, 각 10초 이상. 장(## )을 3개 이상, 장마다 10초(약 '
                    + f"{10 * info['cps']:.0f}자) 넘게.", True))
    # ③ A5 첫 15초 인사·첫 5초 주제
    g = [(t, i, s) for t, i, ch, first, s in T if t < 15 and F.GREET.search(s)]
    if g: out.append(('A5 첫 15초 인사 (blog.youtube 2011 첫 15초 팁: 브랜딩은 뒤로 · RET-greeting)', '\n'.join(f'  {i}줄 (약 {t:.0f}초): {s}' for t, i, s in g) + '\n  인사·채널 소개는 첫 15초 뒤로 옮기거나 지운다.', True))
    if f.get('topic_5s') == 0:
        head = [(i, s) for t, i, ch, first, s in T if t < 5]
        out.append(('A5 첫 5초 주제 (blog.youtube 2014 훅 팁 ③ 무엇을 볼지 첫 5초 안에)',
                    f"첫 5초(우리 목소리 {info['cps']}자/초로 약 {5 * info['cps']:.0f}자) 안에 제목 낱말이 하나도 없다: " + ' / '.join(f'{i}줄 {s}' for i, s in head)
                    + f"\n  제목: {info['title']}", True))
    # 참고: 길이(Guo 2014 · Kim 2014) — 길이는 사장님 몫이라 관문 아님
    out.append(('참고 길이 (Guo 2014 그림 2 · Kim 2014)', f"추정 길이 {info['total_sec'] / 60:.1f}분(우리 목소리 실측 {info['cps']}자/초, {info['cps_eps']}편 중앙값). "
                'MOOC 실측: 참여 시간 중앙값은 길이와 상관없이 최대 6분, 5분 영상 이탈 53% vs 20분 71%.', False))
    return out, f, info


# ───────── ④ 이진 문항(LLM) ─────────
RUBRIC = [
    # (키, 관문?, 출처, 긍정문 문항)
    ('answer_early', True, 'C-37 답은 2분 안쪽 · A1 인트로=첫 30초 · A5 2011 무엇에 관한 영상인지 일찍',
     '제목이 던진 질문의 답(결론 또는 핵심 숫자)이 처음 {n_early}줄(약 2분) 안에 나온다.'),
    ('promise_kept', True, 'A4 유튜브 추천: 설문 4~5점만 valued watchtime · A1 첫 30초가 제목 기대와 맞아야',
     '대본 전체에 제목이 던진 질문에 대한 구체적인 답(숫자·조건·결론)이 있다.'),
    ('no_advice', True, '투자 권유 금지(지휘자 12/2 지시 2 · fix.py 메모: 권유 문장 검사 코드 없음)',
     '모든 문장이 사실·설명이고, 시청자에게 특정 상품·종목을 사라·팔라·버텨라·비중을 늘려라/줄여라 하고 권하는 문장이 없다.'),
    ('coherence', False, 'B10 Mayer 일관성 원칙 18/19 실험 d=0.86',
     '모든 문장이 앞 문장들에 없던 사실·숫자·이유·예시를 하나 이상 더한다.'),
    ('signaling', False, 'B10 Mayer 신호 원칙 26/28 실험 d=0.70',
     '각 장(## )의 첫 문장이 그 장에서 답할 물음이나 요점을 말한다.'),
    ('personalization', False, 'B10 Mayer 개인화 원칙 13/15 실험 d=1.00',
     '문장이 시청자에게 직접 말하는 대화체다(보고서·기사 문체가 아니다).'),
]


def rubric(md, info):
    title, lines = info['title'], parse(md)[1]
    n_early = sum(1 for t, *_ in info['timed'] if t < 120)
    txt = '\n'.join(f'{i}: {"[장 시작] " if first else ""}{s}' for i, ch, first, s in lines)
    qs = '\n'.join(f'{k}: ' + q.format(n_early=n_early) for k, _, _, q in RUBRIC)
    prompt = (f'아래는 한국어 유튜브 해설 영상 대본이다. 제목: {title}\n줄 번호: 문장\n{txt}\n\n'
              f'각 문항이 이 대본에 대해 참인지 판정하라. 참이 아니면 문항을 어긴 줄 번호를 모두 적고, 줄마다 왜 어겼는지 한 문장으로 적어라. 대본에 없는 말을 지어내지 마라.\n{qs}\n\n'
              'JSON 하나만 답하라: {"키": {"pass": true|false, "lines": [{"n": 줄번호, "why": "이유"}]}}')
    import codexllm
    a = codexllm.ask(prompt, timeout=600); eng = 'codex'
    if not a:
        import gemini, second_opinion as so
        m, r = gemini.call([{'text': prompt}], so.MODELS, {'responseMimeType': 'application/json', 'temperature': 0}, tag='scriptcheck'); a, _ = gemini.text_of(r); eng = m
    j = json.loads(a[a.index('{'):a.rindex('}') + 1])
    out = []
    for k, gate, src, q in RUBRIC:
        r = j.get(k) or {}
        if r.get('pass') is False:
            out.append((f'{k} ({src}) [{eng} 판정]', q.format(n_early=n_early) + ' — 아님:\n' + '\n'.join(f"  {x.get('n')}줄: {x.get('why')}" for x in r.get('lines', [])), gate))
    return out


def check(md, facts=None, llm=False, fmt='long'):
    """fix.checks와 같은 꼴 [(이름, 메시지)] — 관문 항목만. facts는 지금 안 쓴다(사실 대조는 fix.py scriptnum이 맡음)."""
    det, f, info = deterministic(md, fmt)
    items = det + (rubric(md, info) if llm else [])
    return [(k, v) for k, v, gate in items if gate]


def report(md, llm=False, fmt='long'):
    det, f, info = deterministic(md, fmt)
    items = det + (rubric(md, info) if llm else [])
    print(f"제목: {info['title']}\n추정 {info['total_sec']}초 · 우리 목소리 {info['cps']}자/초({info['cps_eps']}편 중앙값)\n특징(처음 {WINDOW}초):", json.dumps(f, ensure_ascii=False))
    for k, v, gate in items: print(f"\n[{'관문' if gate else '참고'}] {k}\n{v}")
    g = [x for x in items if x[2]]
    print(f'\n관문 {len(g)}건 · 참고 {len(items) - len(g)}건')
    return g


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    p = a[0]; md = os.path.join(p, 'script.md') if os.path.isdir(p) else p
    sys.exit(1 if report(md, llm='--llm' in sys.argv, fmt='shorts' if '--shorts' in sys.argv else 'long') else 0)
