# 해설 대본 단계 — TEA _generate_scene_implementation_single 마지막 단계(prompt_scene_animation_narration)를 그대로 옮김(work/gen/tea/SOURCE.txt).
#   입력: out/<편>/plan.json · storyboard.json (plan.py)   출력: script.md — lfvoice.sections()가 읽는 꼴('## 장 제목' 아래 '- 문장', 첫 '\n---' 앞까지가 말)
#   py -3.12 work/gen/script.py <out 폴더>
# 표의 한 줄 = 바꾼 곳 하나(주석: TEA 원문 → 바꾼 이유). 공통 낱말 표·언어·규칙 덧붙임은 plan.py와 같다.
import concurrent.futures, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import plan as P

# TEA는 이 자리에 technical_implementation(Manim 코드 계획)을 넣는다 — 우리 화면은 기존 부품 조립이라 그 단계가 없다
NO_TECH = '(none — our screen is assembled from existing scene kinds; there is no code-plan stage. Use the scene list JSON in the storyboard.)'

# prompt_scene_animation_narration.txt — (원문 줄에 들어 있는 글, 새 줄(None=지움), 이유)
SUB_NARR = [
    # TEA "expert in educational video production and Manim animation, skilled ..." → ①
    ('You are an expert in educational video production and Manim animation', 'You are an expert in educational video production and in building videos from our screen scene list (JSON of Remotion scene kinds), skilled in creating engaging and pedagogically effective learning experiences.', '① 도구 이름'),
    # TEA "The following manim plugins are relevant to the scene:" → ① 우리 부품 목록
    ('The following manim plugins are relevant to the scene:', 'Our screen scene kinds (kind: data keys, most used first). Use only these kinds:', '① TEA 플러그인 목록 자리에 우리 화면 부품(kind) 목록'),
    # TEA "Specify animation types (`Create`, `Write`, `FadeIn` ...) for elements." → ①
    ('Specify animation types (`Create`', '        - Specify motion types (appear, write, fade in, transform, highlight, in sequence) for elements.', '① Manim 애니메이션 클래스 → 움직임 종류'),
    # TEA "... Detail sequences and timing for `AnimationGroup` or `Succession`." → ①
    ('Detail sequences and timing for `AnimationGroup`', '        - For each element animation, specify motion type, target element(s), and duration (seconds). Detail sequences and timing for grouped or sequential motions.', '① Manim 클래스 이름 뺌'),
    # TEA "If groups are used, specify transitions (`Shift`, `Transform`, `FadeIn`, `FadeOut`) ..." → ①
    ('specify transitions (`Shift`', '        - If groups are used, specify transitions (shift, transform, fade in, fade out) with motion type, direction, magnitude, target group, and duration (seconds).', '① Manim 클래스 이름 → 움직임 이름'),
    # TEA "Provide the full narration script for Scene {scene_number}." → ③ 한국어 + lfvoice가 읽는 꼴
    ('Provide the full narration script for Scene', '    - Provide the full narration script for Scene {scene_number} in Korean, one spoken sentence per line, each line starting with "- " (our voice tool reads only these lines). Length: about {narr_chars} Korean characters in total (about {narr_lines} spoken sentences) — this scene is one chapter of the video; fill it with the question, numbers, traps and who-it-applies-to from the description, not with repetition.', '③ 출력 언어 · 우리 목소리 도구(lfvoice.sections)가 "- 문장" 줄만 읽는다 · ⑤ 장 길이 = plan.length_target(옛 롱폼 실측) ÷ 장 수'),
    # TEA "**Embed precise animation timing cues** within the narration script" → 꼬리표 꼴만 우리 것으로
    ('**Embed precise animation timing cues**', '    - **Embed precise animation timing cues** at the end of the spoken line as "(화면: …)" (our voice tool strips that part before speaking).', 'lfvoice.sections()가 줄 끝 "(화면…" 부분을 지우고 읽는다 — TEA의 큐 넣기를 그 꼴로'),
]


def changes(): return P.changes() + len(SUB_NARR) + 1   # +1 = technical_implementation 자리 채움(NO_TECH)


def narration_one(plan, sb, d, kinds, ver=0, fix_note=''):
    s = next(x for x in plan['scenes'] if x['n'] == sb['n'])
    per = round(sum(P.LT['chars']) / 2 / len(plan['scenes']))   # ⑤ 옛 롱폼 글자 수 사분위 가운데 ÷ 장 수
    prompt = P.adapt('prompt_scene_animation_narration.txt', SUB_NARR,
                     {'scene_number': s['n'], 'topic': plan['topic'], 'description': plan['description'], 'scene_outline': s['outline'],
                      'scene_vision_storyboard': sb['plan_text'], 'technical_implementation_plan': NO_TECH, 'relevant_plugins': kinds,
                      'narr_chars': per, 'narr_lines': max(1, round(per / P.LT['chars_per_line']))})
    if fix_note: prompt += '\n\n' + fix_note
    txt = P.cached(d, f'scene{s["n"]}_animation_narration.txt' if not ver else f'scene{s["n"]}_animation_narration_v{ver}_fix_log.txt',
                   lambda: P.llm(prompt, f'narration{s["n"]}' + (f'_v{ver}' if ver else '')))
    m = re.search(r'(<SCENE_ANIMATION_NARRATION_PLAN>.*?</SCENE_ANIMATION_NARRATION_PLAN>)', txt, re.DOTALL)
    block = m.group(1) if m else txt
    nar = block.split('[NARRATION]', 1)[-1]
    nar = re.split(r'\n\s*-\s*\*\*Narration Sync', nar)[0]   # TEA [NARRATION] 둘째 항목(동기화 설명)은 말이 아니다
    lines = []
    for l in nar.splitlines():
        l = l.strip()
        if not l.startswith('- '): continue
        t = l[2:].strip()
        if not t or t.startswith('**') or not re.search(r'[가-힣]', t): continue   # 머리말·영어 설명 줄은 말이 아니다
        lines.append(t.strip('"“”'))
    return {'n': s['n'], 'title': s['title'], 'lines': lines}


def make_script(d):
    plan = json.load(open(os.path.join(d, 'plan.json'), encoding='utf-8'))
    sbs = json.load(open(os.path.join(d, 'storyboard.json'), encoding='utf-8'))['scenes']
    kinds = P.kinds_list()
    # TEA는 장면 전부 동시 — 무료 Gemini 한도(429, 12/2 시험)로 2개씩
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(2, len(sbs))) as ex:
        secs = sorted(ex.map(lambda sb: narration_one(plan, sb, d, kinds), sbs), key=lambda x: x['n'])
    # ⑤ 길이 관문: 말 글자 합이 옛 롱폼 아래 사분위(plan.LT chars[0] — 8분 아래로 안 내려감)보다 짧으면, 장 몫(그 값 ÷ 장 수)보다 짧은 장만
    #    TEA 고치기 꼴(_v{n}_fix_log)로 다시 쓴다(storyboard 재시도와 같은 2번). 그래도 짧으면 그대로 두고 ytlong gate 8분 관문이 막는다.
    ln = lambda s: sum(len(re.sub(r'\s', '', t)) for t in s['lines'])
    for ver in (1, 2):
        tot = sum(map(ln, secs)); need = P.LT['chars'][0]
        if tot >= need: break
        floor = need / len(secs); short = [s['n'] for s in secs if ln(s) < floor]
        print(f'  대본 길이 {tot}자 < {need}자(옛 롱폼 {P.LT["sec"][0]}초 × {P.LT["cps"]}자/초) — 짧은 장 {short} 다시({ver}번째)', flush=True)
        by = {s['n']: s for s in secs}
        def redo(sb):
            s = by[sb['n']]
            note = (f'[LENGTH FIX] Your previous narration for this scene had {ln(s)} Korean characters ({len(s["lines"])} sentences); '
                    f'it must be at least {round(floor)} characters. Previous narration:\n' + '\n'.join('- ' + t for t in s['lines']) +
                    '\nWrite the full narration again, longer: add the concrete question, the numbers from the description, the traps and who this applies to. Do not repeat sentences.')
            return narration_one(plan, sb, d, kinds, ver, note)
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
            for r in ex.map(redo, [sb for sb in sbs if sb['n'] in short]):
                if r['lines'] and ln(r) > ln(by[r['n']]): by[r['n']] = r
        secs = [by[s['n']] for s in secs]
    out = [f"# {plan['topic']}", '',
           f"생성: work/gen (TEA scene_plan → vision_storyboard → animation_narration, 바꾼 곳 {changes()}) · 숫자 사실 확인 안 함", '']
    for s in secs:
        out.append(f"## {s['title']}"); out += [f'- {t}' for t in s['lines']]; out.append('')
    out += ['---', '출처: TheoremExplainAgent (MIT) 프롬프트를 옮김 — work/gen/tea/SOURCE.txt']
    open(os.path.join(d, 'script.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    empty = [s['n'] for s in secs if not s['lines']]
    if empty: raise RuntimeError(f'장면 {empty}에서 대본 줄을 못 뽑음 — raw/scene*_animation_narration.txt 확인')
    return secs


if __name__ == '__main__':
    secs = make_script(sys.argv[1])
    print('대본 장', len(secs), '문장', sum(len(s['lines']) for s in secs), '· LLM 호출', len(P.CALLS))
