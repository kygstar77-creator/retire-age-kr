# 대본 관문 재작성 루프 + 사실표 + voice 넘기기 (2026-12-02 지휘자 지시 1·2·4).
#   TEA 원본: generate_video.py:382-418(tea/src_core/) — 렌더 → error_message가 있으면 code_generator.fix_code_errors(prompt_fix_error.txt)에
#   계획·코드·오류 메시지를 넣어 고친 코드를 받고 다시 렌더, curr_version >= max_retries면 멈춤. max_retries 기본 5(generate_video.py:682).
#   여기: '렌더' 자리에 대본 단계에서 돌 수 있는 기존 검사, '코드' 자리에 script.md. 5번 고쳐도 실패면 그 편은 멈춘다(통과로 처리하지 않음).
#   py -3.12 work/gen/fix.py <out 폴더>            # 검사 → 재작성 루프
#   py -3.12 work/gen/fix.py check <out 폴더>      # 검사만(LLM 안 부름)
# 새 검사 규칙은 짓지 않는다 — 검사는 아래 CHECKS 출처의 기존 코드를 그대로 부른다. 예외 하나: 인물 발언 탐지(ATTR)는 기존 코드가 없어 최소 낱말로 만들었다(출처 표시).
import hashlib, json, os, re, shutil, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE); sys.path.insert(0, HERE); sys.path.insert(0, WORK)
import plan as P
PY = sys.executable
MAX_RETRIES = P.MAX_RETRIES   # TEA generate_video.py:682 기본 5
PACK = {}   # run.py s_script가 {ep, title, item}을 넣으면 checks 끝에 lfpack.script_checks(이해 시험·5문항·첫 60초)를 돈다

# ───────── 사실표 ─────────
# 형식: 기존 편 facts.txt 그대로(research/longform/ep/NDX-1/facts.txt) — '# 대조' 아래 | 원문 | 원값 | 대본 값 | 출처 | 표.
FACTS_HEAD = '# 대조\n대본 말 값 · 정확한 값은 대본 [자막] 줄에 원값 그대로\n| 원문 | 원값 | 대본 값 | 출처 |\n|---|---|---|---|\n'


def facts_for(it, d):
    """사실표 경로. 채우는 조사 단계는 다른 직원이 work/gen/cafe/에 STORM을 옮기는 중 — 그 모듈의 fill_facts(item, out_dir) -> facts.txt 경로를 부를 자리.
    사실표가 비면(모듈 없음 포함) 대본을 만들지 않고 멈춘다 — gate.json ok=false '사실표 없음 — 조사 단계 필요'.
    (12/2 지휘자 정정: 처음엔 '비면 숫자 없이 쓰라'였으나, 그렇게 나온 G-1202가 관문은 넘고 사람 눈에서 떨어졌다 — 근거 없는 단정·권유·예고.)"""
    f = os.path.join(d, 'facts.txt')
    try:
        from cafe import storm   # 자리만 — 아직 없음(12/2)
        f = storm.fill_facts(it, d)
    except ImportError:
        if not os.path.exists(f): open(f, 'w', encoding='utf-8').write(FACTS_HEAD)
    official_only(f)
    if not fact_rows(f):
        why = '사실표 없음 — 조사 단계 필요'
        json.dump({'ok': False, 'error': why}, open(os.path.join(d, 'gate.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        raise RuntimeError(why)
    return f


UNVERIFIED = '# 확인 안 됨 — 공식 출처 없음(대본·화면에 쓰지 않는다)'


def official_only(facts):
    """12/3 지휘자: 숫자 출처는 KRX·한국은행·공식 언론 원문만. 공식 출처가 없으면 그 숫자를 빼고 '확인 안 됨'으로 남긴다.
    STORM(gen/cafe/storm.verify)은 공식 원문(출처 'S1 …')이 없으면 네이버 블로그 2곳('2차 …')으로도 줄을 세운다 — 블로그는 언론 원문이 아니다
    (G-1203 화면 출처에 개인 블로그 blog.naver.com/tnsmdduddj가 찍힘). 출처가 '2차'뿐인 줄을 표에서 빼 파일 끝 '확인 안 됨'으로 옮긴다.
    표에서 빠지면 scriptnum(사실표 숫자 대조)·화면 숫자 관문이 그 숫자를 쓰지 못하게 막는다."""
    t = open(facts, encoding='utf-8').read(); keep, gone = [], []
    for l in t.splitlines():
        c = [x.strip() for x in l.strip().strip('|').split('|')]
        if l.startswith('|') and len(c) >= 4 and c[0] != '원문' and not set(c[0]) <= set('-: ') and c[-1].startswith('2차'): gone.append(l)
        else: keep.append(l)
    if not gone: return 0
    # scriptnum은 facts.txt 전체 숫자를 보므로 뺀 줄은 다른 파일로(같은 폴더 facts_unverified.txt). 표에서 안 쓰게 된 출처 주소 줄(S2 …)도 뺀다.
    used = set(re.findall(r'\bS\d+\b', '\n'.join(l for l in keep if l.startswith('|'))))
    keep = [l for l in keep if not (re.match(r'S\d+ https?://', l) and l.split()[0] not in used)]
    if UNVERIFIED not in keep: keep += ['', UNVERIFIED, '- 뺀 줄은 같은 폴더 facts_unverified.txt']
    open(facts, 'w', encoding='utf-8').write('\n'.join(keep) + '\n')
    uv = os.path.join(os.path.dirname(facts), 'facts_unverified.txt')
    open(uv, 'a', encoding='utf-8').write('\n'.join([UNVERIFIED] + gone) + '\n')
    print(f'  사실표: 출처가 블로그(2차)뿐인 줄 {len(gone)}개 → 확인 안 됨(facts_unverified.txt)', flush=True)
    return len(gone)


def fact_rows(facts):
    rows = []
    for l in open(facts, encoding='utf-8').read().splitlines():
        c = [x.strip() for x in l.strip().strip('|').split('|')]
        if l.startswith('|') and len(c) >= 4 and c[0] != '원문' and not set(c[0]) <= set('-: '): rows.append(c)
    return rows


# ───────── 검사(TEA의 '렌더' 자리) ─────────
# 지휘자 12/2 지시 2: 인물 발언은 사실표에 있는 것만. 기존 코드에 이 검사가 없어 최소 낱말로 탐지 — 시험 대본 2번 문장('이광수 위원이 … 제시하며')에서 출발.
# 임시·출처 없음 — 아래 ATTR 낱말은 내가 지은 것이다. 글 조사(survey-text-1202.md)의 사실검증 1위 방식으로 교체 예정.
ATTR = re.compile(r'(위원|교수|대표|애널리스트|전문가|센터장)[이가은는도]?\s|말했|밝혔|제시했|제시하며|주장했|전망했|경고했|내다봤|에\s?따르면')


def speech_lines(md):
    body = open(md, encoding='utf-8').read().split('\n---', 1)[0]
    return [(i, re.sub(r'\s*\(화면.*$', '', l.strip()[2:]).strip()) for i, l in enumerate(body.splitlines(), 1) if l.lstrip().startswith('- ')]   # lfvoice.sections()와 같은 자르기


def checks(md, facts):
    """[(검사 이름·출처, 실패 메시지 원문)] — 비면 통과. TEA처럼 도구가 낸 메시지를 그대로 모은다."""
    import aitell
    out = []
    # ① aitell script — ytlong gate(work/ytlong.py gate, '대본 AI 티(10/17 PD)' 줄)가 부르는 대본 검사와 같은 CLI
    r = subprocess.run([PY, os.path.join(WORK, 'aitell.py'), 'script', md], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0: out.append(('aitell script (work/aitell.py script · ytlong gate)', r.stdout.strip()))
    # ② ytlong gate의 '말 숫자 많은 줄'(aitell.script_numbers — 한 줄 1개 기본, 2개는 비교할 때만, 3개+ 안 됨)
    sn = aitell.script_numbers(aitell.script_lines(md, 'say'))
    if sn: out.append(('ytlong gate 말 숫자 많은 줄 (aitell.script_numbers)', f'말 숫자 많은 줄 {len(sn)}개(한 줄 1개 기본, 2개는 비교할 때만, 3개+ 안 됨):\n' + '\n'.join(f'  {i}줄: {l}' for i, l in sn)))
    # ③ 사실표 숫자 대조 — work/scriptnum.py(대본 숫자가 전부 facts.txt에 있는지, RULES 2장 9/30)
    r = subprocess.run([PY, os.path.join(WORK, 'scriptnum.py'), md, facts], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0: out.append(('사실표 숫자 대조 (work/scriptnum.py)', r.stdout.strip() + '\n  사실표에 없는 숫자는 문장에서 지운다(숫자 없이 다시 쓴다).'))
    # ⑤ C-37 롱폼 첫 문장(work/research/criteria/registry.md 267행): '인사 금지("안녕하세요, 파이어맵입니다" 우리 3/3) — 첫 문장은 질문 또는 시청자 조건'.
    #    정의에 나온 말만 쓴다: 인사 = 정의 속 예문의 두 말, 질문 = 물음표로 끝남. '시청자 조건'은 정의에 판별 낱말이 없어 코드로 못 가린다 —
    #    물음표가 없으면 실패로 보내되 메시지에 정의 원문을 그대로 넣는다(조건 문장이면 고치는 쪽이 질문으로 바꾼다). '답은 2분 안쪽'은 시간이 있어야 해 대본 단계에선 안 잰다.
    sl = speech_lines(md)
    if sl:
        i, first = sl[0]
        bad37 = [w for w in ('안녕하세요', '파이어맵입니다') if w in first]
        if bad37 or not first.rstrip().endswith('?'):
            out.append(('C-37 롱폼 첫 문장 (criteria/registry.md 267행)', f'{i}줄 첫 문장: {first}\n  C-37: 인사 금지("안녕하세요, 파이어맵입니다") — 첫 문장은 질문 또는 시청자 조건.'
                        + (f' 인사 말: {", ".join(bad37)}' if bad37 else ' 지금 첫 문장은 질문이 아니다.')))
    # 권유 검사는 넣지 않았다(12/2 지휘자 지시 2 검토): editgate.disclaim_check(editgate.py 234행)는 권유 문장을 잡지 않고, 상품 말(editgate.PRODUCT)이 있으면
    #   '권유 아님' 줄(disclaim.line)을 요구할 뿐이다. 롱폼은 그 줄을 설명란에 둔다(disclaim.py 머리 10/14 — 영상 끝 면책 A23을 뺀 대신) — 대본에 부르면
    #   면책 한 줄만 붙고 '비중을 늘릴 기회' 같은 문장은 그대로 남는다. aitell.assert_check(보장 9개 말)도 G-1202에서 0건. 권유 문장 검사는 기존 코드에 없다.
    # ④ 인물 발언 — 사실표 '원문' 칸 글이 그 문장에 없으면 사실표에 없는 발언(지휘자 12/2 지시 2)
    src = [r[0] for r in fact_rows(facts) if len(r[0]) >= 4]
    at = [(i, l) for i, l in speech_lines(md) if ATTR.search(l) and not any(s in l for s in src)]
    if at: out.append(('사실표 밖 인물 발언 (지휘자 12/2 지시 2)', '사실표에 없는 사람의 말·주장 문장 — 지운다(출처가 경쟁 영상 제목뿐인 주장은 사실이 아니다):\n' + '\n'.join(f'  {i}줄: {l}' for i, l in at)))
    try: out += [('가상 인물 (옛 SKILL 10/21)', m) for m in __import__('legacy.cafecheck', fromlist=['x']).persona_msgs(open(md, encoding='utf-8').read())]   # CUTOVER B42
    except Exception as e: print(f'  legacy.cafecheck 실패(건너뜀): {type(e).__name__}: {e}', flush=True)
    # ⑦ C7 금지 표현 — ytlong gate(§5.1 C7)가 대본에서 잡는 같은 목록(ytlong.BANNED)을 렌더 전 대본 단계에서 먼저. 12/3 G-1203 '무조건 버티는'이 gate에서야 걸렸다
    import ytlong
    c7 = [(i, l, [w for w in ytlong.BANNED if w in l]) for i, l in speech_lines(md)]
    c7 = [x for x in c7 if x[2]]
    if c7: out.append(('C7 금지 표현 (ytlong.BANNED · ytlong gate §5.1)', 'C7 금지 표현 — 그 말을 빼고 다시 쓴다(뜻을 바꾸지 말고 다른 말로, 질문이면 질문 그대로):\n'
                       + '\n'.join(f'  {i}줄: [{",".join(w)}] {l}' for i, l, w in c7)))
    # ⑤-2 구어 아닌 말 —ytlong gate가 녹음 원고(say)에 거는 aitell.spoken_check(data/not_spoken.json)를 대본 단계에서 먼저(12/3 지휘자: 어느 관문에도 없었다)
    sp, _ = aitell.spoken_check(aitell.script_lines(md, 'say'))
    if sp: out.append(('구어 아닌 말 (aitell.spoken_check · data/not_spoken.json · ytlong gate)', f'구어 아닌 말 {len(sp)}곳 — 바꿀 말로 고쳐 쓴다:\n'
                       + '\n'.join(f'  {i}줄: {w} → {t}  ({l[:60]})' for w, i, l, t in sp)))
    # ⑥ 대본 채점 gen/craft/scriptcheck.py(커밋 c3dca1b) — 결정적 관문 + LLM 이진 문항 3개(2분 안 답·제목 약속·투자 권유).
    #    12/3 지휘자: 투자 권유 판정이 시험 두 번 중 한 번 45행을 놓침 → LLM 판정은 두 번 돌리고 하나라도 걸리면 실패(같은 문항이 둘 다 걸리면 지적 줄을 합친다).
    from craft import scriptcheck
    got = {}
    def judged():   # 12/3 실측: LLM 답 JSON이 깨져 JSONDecodeError로 단계가 죽음 → 같은 판정을 3번까지 다시 받고, 그래도 깨지면 단계 멈춤(RuntimeError)
        for t in range(3):
            try: return scriptcheck.check(md, facts, llm=True)
            except ValueError as e: last = e; print(f'  scriptcheck 판정 답 깨짐({t + 1}/3): {str(e)[:80]}', flush=True)
        raise RuntimeError(f'scriptcheck LLM 판정 답이 3번 다 깨짐: {last}')
    for k in range(2):
        for name, msg in judged():
            key = re.sub(r'\s*\[[^\]]*판정\]$', '', name)   # '[codex 판정]' 꼬리만 다름
            if key not in got: got[key] = (name, msg)
            elif msg != got[key][1] and msg not in got[key][1]: got[key] = (got[key][0], got[key][1] + f'\n  (판정 {k + 1}회째)\n' + msg)
    out += list(got.values())
    # ⑧ 길이 — ytlong gate 8분(롱폼 길이)을 대본 단계에서: 말 글자 합 < plan.LT chars[0](옛 롱폼 실측 아래 사분위·8분 × 말 속도)이면 늘려 쓴다
    tot = sum(len(re.sub(r'\s', '', l)) for _, l in sl)
    if tot < P.LT['chars'][0]:
        out.append(('롱폼 길이 (ytlong gate 8분 · gen/plan.length_target 옛 롱폼 실측)', f'말 글자 {tot}자 ≈ {tot / P.LT["cps"] / 60:.1f}분 < {P.LT["chars"][0]}자({P.LT["sec"][0] // 60}분, '
                    f'{P.LT["cps"]}자/초) — 장마다 사실표의 숫자 비교·함정·누구라면 어떤지를 더 담아 늘린다(같은 말 되풀이 금지). 줄이지 않는다.'))
    # ⑨ pack 시험을 대본 단계에서 먼저(지휘자 12/3 5번) — 값싼 검사가 다 통과한 뒤에만(LLM 호출이 많다). PACK은 run.py s_script가 채운다.
    if not out and PACK.get('ep'):
        import lfpack
        out += lfpack.script_checks(PACK['ep'], os.path.dirname(md), PACK.get('title') or '', PACK.get('item') or {}, P.LT['cps'])
    return out


# ───────── TEA prompt_fix_error.txt → 대본 고치기 ─────────
SUB_FIX = [
    # TEA "You are an expert Manim developer specializing in debugging ... implementation plan and Manim code ..." → ① 고칠 대상 = 대본
    ('You are an expert Manim developer', 'You are an expert Korean video narration script editor specializing in fixing script check failures. Based on the provided scene plan and narration script, analyze the error message to provide a comprehensive fix and explanation.', '① 도구 이름: Manim 코드 → 우리 대본(script.md)'),
    # TEA "Implementation Plan of the Scene:" → ① 장면 계획(plan.json)
    ('Implementation Plan of the Scene:', 'Scene Plan of the Video:', '① TEA 구현 계획 자리에 우리 장면 계획'),
    # TEA "Manim Code:" → ①
    ('=Manim Code:', 'Narration Script (script.md):', '① 도구 이름'),
    # TEA "{error_message}" 뒤에 사실표 칸을 붙인다 → 지휘자 지시 2(사실표에 있는 숫자·발언만)
    ('={error_message}', '{error_message}\n\nFact Table (facts.txt — the only numbers and attributed statements allowed):\n{facts}', '지휘자 12/2 지시 2: 사실표를 고칠 때 함께 본다'),
    # TEA "2. Include exact instructions for every code change." → ①
    ('2. Include exact instructions for every code change.', '2. Include exact instructions for every sentence change.', '① 코드 → 문장'),
    # TEA "4. If external assets (e.g., images, audio, video) are referenced, remove them." → 같은 자리(허용 안 된 재료는 지운다)를 사실표 밖 숫자·발언에
    ('4. If external assets', '4. If a sentence states a number or a person\'s statement that is not in the Fact Table, remove that number or statement and rewrite the sentence without it. A claim whose only source is a competing video title is not a fact.', 'TEA는 외부 자산을 지우게 함 → 우리는 사실표 밖 숫자·인물 발언을 지우게 함(지휘자 12/2 지시 2)'),
    # TEA "5. **If voiceover is present in the original code, ensure it remains preserved ...**" → 우리 목소리 도구가 읽는 꼴 유지
    ('5. **If voiceover is present', '5. **Keep the "## " scene headings and the "- " one-sentence-per-line format (our voice tool reads only these lines).**', 'TEA는 voiceover 보존 → 우리는 lfvoice.sections()가 읽는 꼴 보존'),
    # TEA "6. Preserve all original code that is not causing the reported error. ..." → ①
    ('6. Preserve all original code', '6. Preserve all original sentences that are not causing the reported error. Do not remove or alter any intentional elements unnecessarily.', '① 코드 → 문장'),
    # TEA "7. Follow best practices for code clarity and the current Manim version." → ①
    ('7. Follow best practices', '7. Follow best practices for spoken Korean narration clarity.', '① 도구 이름'),
    # TEA 출력 칸 안 주석 두 줄(파이썬 코드 전체) → ①
    ('# Complete corrected and fully implemented Python code', '## [scene title]\n- [one spoken sentence]\n(the complete corrected script: every scene heading and every sentence, not only the changed ones)', '① 출력 = 고친 대본 전체'),
    ('# Include all necessary imports', None, '① 파이썬 import 안내 — 대본엔 없음'),
]
WORDS_FIX = [
    ('FULL_CORRECTED_CODE', 'FULL_CORRECTED_SCRIPT', '① 출력 태그 이름'),
    ('```python', '```markdown', '① 코드 울타리 → 대본'),
    ('{manim_code}', '{script}', '① 채우는 칸 이름(Manim 코드 → 대본)'),
]


def changes(): return len(SUB_FIX) + len(WORDS_FIX)


def write_md(md, head, sections):
    out = head + ['']
    for t, ls in sections:
        out.append(f'## {t}'); out += [f'- {x}' for x in ls]; out.append('')
    out += ['---', '출처: TheoremExplainAgent (MIT) 프롬프트를 옮김 — work/gen/tea/SOURCE.txt']
    open(md, 'w', encoding='utf-8').write('\n'.join(out) + '\n')


def parse_fixed(txt):
    m = re.search(r'<FULL_CORRECTED_SCRIPT>(.*?)(?:</FULL_CORRECTED_SCRIPT>|\Z)', txt, re.DOTALL)
    secs, cur = [], None
    for l in (m.group(1) if m else txt).splitlines():
        l = l.strip()
        if l.startswith('## ') and not l.startswith('## ['): cur = (l[3:].strip(), []); secs.append(cur)
        elif l.startswith('- ') and cur is not None and l[2:].strip(): cur[1].append(l[2:].strip())
    return [s for s in secs if s[1]]


def fix_loop(d, facts, start=0):
    """TEA generate_video.py:382-418 그대로: 검사 → 통과면 끝 → curr_version >= MAX_RETRIES면 멈춤 → 고치기 → 다시 검사.
    start = 지난번 멈춘 판(gate.json version) — 다시 부르면 그 대본에서 이어 고친다(판 번호도 이어서, 받은 응답 캐시와 안 겹침)."""
    md = os.path.join(d, 'script.md')
    plan = json.load(open(os.path.join(d, 'plan.json'), encoding='utf-8'))
    plan_txt = '\n'.join(f"Scene {s['n']}: {s['title']} — {s['purpose']}" for s in plan['scenes'])
    head = [l for l in open(md, encoding='utf-8').read().split('\n## ', 1)[0].splitlines() if l.strip()]
    ver = start
    while True:
        bad = checks(md, facts)
        err = '\n\n'.join(f'[{k}]\n{v}' for k, v in bad)
        P.save(d, f'check_v{ver}.txt', err or '통과')
        if not bad: break
        if ver >= start + MAX_RETRIES:
            json.dump({'ok': False, 'version': ver, 'error': err}, open(os.path.join(d, 'gate.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            raise RuntimeError(f'대본 관문 {MAX_RETRIES}번 고쳐도 실패 — 이 편은 멈춤(raw/check_v{ver}.txt): ' + ' / '.join(k for k, _ in bad))
        ver += 1
        shutil.copy(md, os.path.join(d, 'raw', f'script_v{ver - 1}.md'))
        body = open(md, encoding='utf-8').read().split('\n---', 1)[0]
        prompt = P.adapt('prompt_fix_error.txt', SUB_FIX,
                         {'implementation_plan': plan_txt, 'script': body, 'error_message': err, 'facts': open(facts, encoding='utf-8').read()}, WORDS_FIX)
        h = hashlib.sha1(prompt.encode('utf-8')).hexdigest()[:8]   # 같은 프롬프트일 때만 받은 응답을 다시 쓴다(검사가 바뀌면 새로 부른다)
        txt = P.cached(d, f'script_v{ver}_{h}_fix_log.txt', lambda: P.llm(prompt, f'fix_v{ver}'))
        secs = parse_fixed(txt)
        if secs: write_md(md, head, secs)   # 꼴이 틀리면 대본은 그대로 — 다음 검사가 같은 오류를 다시 낸다
    json.dump({'ok': True, 'version': ver, 'facts': os.path.basename(facts)}, open(os.path.join(d, 'gate.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return ver


# ───────── voice로 넘기기(지휘자 지시 4) ─────────
def export(d, ep_dir):
    """통과한 대본을 lfvoice가 읽는 자리로: ep/<편>/script.md · tts.json(lfvoice.NEW_EP — 새 편 기본, 기존 편 NDX-1 tts.json과 같은 값) · facts.txt.
    녹음·렌더·업로드는 하지 않는다. 남의 편 폴더는 덮지 않는다."""
    g = os.path.join(d, 'gate.json')
    if not (os.path.exists(g) and json.load(open(g, encoding='utf-8')).get('ok')): raise RuntimeError('대본 관문 통과(gate.json ok) 없음 — 넘기지 않는다')
    mark = os.path.join(ep_dir, 'gen_source.txt')
    if os.path.exists(os.path.join(ep_dir, 'script.md')) and not os.path.exists(mark): raise RuntimeError(f'{ep_dir}에 다른 script.md가 있음 — 덮지 않는다')
    os.makedirs(ep_dir, exist_ok=True)
    import lfvoice
    shutil.copy(os.path.join(d, 'script.md'), os.path.join(ep_dir, 'script.md'))
    shutil.copy(os.path.join(d, 'facts.txt'), os.path.join(ep_dir, 'facts.txt'))
    if not os.path.exists(os.path.join(ep_dir, 'tts.json')):   # lfvoice 규칙 1: tts.json은 처음 한 번 적고 잠근다
        json.dump(dict(lfvoice.NEW_EP, note='work/gen export — lfvoice.NEW_EP 그대로'), open(os.path.join(ep_dir, 'tts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    open(mark, 'w', encoding='utf-8').write(os.path.relpath(d, ep_dir) + '\n')
    secs = lfvoice.sections(ep_dir)
    return f'{len(secs)}장 {sum(len(s["lines"]) for s in secs)}줄(lfvoice.sections로 읽음)'


if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'check':
        d = a[1]; bad = checks(os.path.join(d, 'script.md'), facts_for(None, d))
        for k, v in bad: print(f'[{k}]\n{v}\n')
        print('통과' if not bad else f'실패 {len(bad)}건'); sys.exit(0 if not bad else 1)
    v = fix_loop(a[0], facts_for(None, a[0])); print('통과 — 고친 횟수', v, '· LLM 호출', len(P.CALLS))
