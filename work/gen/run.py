# 롱폼 생성기 — 코드 파이프라인 한 대(2026-12-02 사장님 "AI 직원들이 알아서 운영하는 건 실패. 100% 기계화, 토큰 낭비 말고").
#   py -3.12 work/gen/run.py                         # learn → topics → plan … 막히는 단계에서 멈추고 한 줄 요약
#   py -3.12 work/gen/run.py --ep G-1203 --from voice  # 그 편을 voice 단계부터
#   py -3.12 work/gen/run.py --only learn|topics|plan|script|viewer [--ep 편] [--vid 큐 videoId]
#   py -3.12 work/gen/run.py --steps                 # 단계와 입력·출력 꼴만 보여 준다
# 원칙: 단계마다 코드가 입력 파일이 있는지 보고, 기존 부품(work/*.py)을 그대로 불러 쓴다(고치지 않는다).
#   LLM은 정해진 단계에서 좁은 질문으로만 부른다 — 1단계에서는 아직 LLM을 부르는 단계가 없다.
# 1단계(12/2)에서 동작하는 것: learn(gen/retention.py) · topics(gen/topics.py) · viewer(work/viewer.py 있으면).
#   plan·script(12/2 2단계): 공개 생성기 TheoremExplainAgent(MIT, gen/tea/)의 프롬프트·단계 순서를 그대로 옮긴 gen/plan.py·gen/script.py.
#   LLM은 claude.exe 헤드리스 먼저, 실패하면 Gemini. screen은 아직 자리만.
#   voice·render·upload는 기존 부품 호출 명령까지 적어 두되, 앞 단계 출력이 없으면 부르지 않는다.
import datetime, json, os, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE); REPO = os.path.dirname(WORK)
EPS = os.path.join(WORK, 'research', 'longform', 'ep')
PY = [sys.executable]
KST = datetime.timezone(datetime.timedelta(hours=9))


class Stop(Exception):
    """사람 말로 된 멈춤 이유."""


def sh(args, ok=(0,)):
    r = subprocess.run(PY + args, cwd=REPO, capture_output=True, text=True, encoding='utf-8', errors='replace')
    tail = '\n'.join((r.stdout or '').strip().splitlines()[-6:])
    if r.returncode not in ok:
        err = '\n'.join(((r.stderr or '') + '\n' + (r.stdout or '')).strip().splitlines()[-4:])
        raise Stop(f'{os.path.basename(args[0])}가 종료코드 {r.returncode}로 끝남 — {err[:400]}')
    return r.returncode, tail


def rules_block():
    """기획·대본 프롬프트에 끼울 규칙 글(확인된 규칙 + 후보는 '후보'로 표시). 생성기 단계가 정해지면 그 프롬프트 앞에 붙인다."""
    R = json.load(open(os.path.join(HERE, 'rules.json'), encoding='utf-8'))
    out = ['[실측 규칙 — 근거가 있는 것만]']
    for r in R.get('rules', []): out.append(f"- {r['text']} (근거: {r['evidence'][0]}; {r['date']})")
    for c in R.get('candidates', []):
        ev = '; '.join(f"{e['ep']} {e['at']} −{e['drop']}" for e in c.get('evidence', [])[:3])
        out.append(f"- (후보) {c['text']} (근거: {ev})")
    return '\n'.join(out)


def ep_dir(ep): return os.path.join(EPS, ep)


def need(ep, *names):
    miss = [n for n in names if not os.path.exists(os.path.join(ep_dir(ep), n))]
    if miss: raise Stop(f'{ep} 폴더에 {", ".join(miss)}이(가) 없음 — 앞 단계가 안 끝났다')


# ───────── 단계 ─────────
def s_learn(ctx):
    code, tail = sh([os.path.join(HERE, 'retention.py')], ok=(0, 1))
    return tail.splitlines()[-1] if tail else '잴 편 없음'


def s_optimize(ctx):
    """OPRO 제안 + 사후확률 판정(gen/optimize.py): learn이 잰 편 점수를 배정된 지시문에 붙이고 → P(후보>현재) ≥0.9 바꿈·≤0.1 버림 → 실측 줄이 비면 reserve·새 지시문 8개."""
    sys.path.insert(0, HERE); import optimize
    got, msg, new = optimize.cycle('longform_script')
    return f"점수 {len(got)}편 모음 · {msg or '비교할 후보 없음'}" + (f" · 새 후보 {len(new[0])}개" if new else '')


def s_topics(ctx):
    code, tail = sh([os.path.join(HERE, 'topics.py')], ok=(0, 1, 3))
    sys.path.insert(0, HERE); import topics
    q = topics.load_queue(); new = [it for it in q['items'] if it.get('status') == 'new']
    if not new: raise Stop('주제 큐에 새 항목이 없음 — ' + (tail.splitlines()[-1] if tail else ''))
    ctx['topic'] = new[0]
    return f"큐 새 항목 {len(new)}개, 맨 앞 [{new[0]['scope']}] {new[0]['clicked_title'][:40]} ({new[0]['x']}배)"


def s_plan(ctx):
    """TEA(TheoremExplainAgent, MIT) 기획을 옮긴 gen/plan.py: 장면 계획 → 장면별 스토리보드(동시에).
    입력: ctx['topic'](없으면 queue.json 맨 앞 new) · rules.json 확인 규칙. 출력: gen/out/<날짜>_<videoId>/plan.json·storyboard.json·raw/."""
    sys.path.insert(0, HERE); import plan
    it = ctx.get('topic') or plan.pick(ctx.get('vid'))
    d = plan.out_dir(it); p = plan.make_plan(it, d); plan.make_storyboards(p, d); ctx['out'] = d
    return f"장면 {len(p['scenes'])}개: {' / '.join(s['title'] for s in p['scenes'])} → {os.path.relpath(d, REPO)}"


def s_script(ctx):
    """TEA animation_narration을 옮긴 gen/script.py → gen/fix.py 대본 관문 재작성 루프(TEA generate_video.py:382-418, 최대 5회).
    입력: gen/out/<편>/plan.json·storyboard.json + facts.txt(gen/fix.facts_for — 조사 단계 자리, 없으면 빈 사실표).
    출력: 같은 폴더 script.md(lfvoice.sections 꼴) · gate.json. 5번 고쳐도 실패면 이 편은 멈춘다."""
    sys.path.insert(0, HERE); import plan, script, fix
    d = ctx.get('out') or ((sorted(os.path.join(plan.OUT, x) for x in os.listdir(plan.OUT)) or [None])[-1] if os.path.isdir(plan.OUT) else None)
    if not d or not os.path.exists(os.path.join(d, 'storyboard.json')): raise Stop('gen/out에 storyboard.json이 있는 폴더가 없음 — plan 단계가 안 끝났다')
    ctx['out'] = d
    it = json.load(open(os.path.join(d, 'plan.json'), encoding='utf-8')).get('queue_item')
    facts = fix.facts_for(it, d)
    # OPRO(gen/optimize.py): 이 편에 쓸 대본 지시문 — 원문 instruction_pos="Q_end"처럼 해설 프롬프트 끝(규칙 뒤)에 붙인다.
    import optimize
    arm, ins = optimize.instruction_for('longform_script', ctx['ep'])
    json.dump({'task': 'longform_script', 'unit': ctx['ep'], 'arm': arm, 'instruction': ins}, open(os.path.join(d, 'opt.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if ins:
        base = plan.rules_text
        plan.rules_text = lambda: base() + '\n\n' + ins
    secs = script.make_script(d)
    try: v = fix.fix_loop(d, facts)
    except RuntimeError as e: raise Stop(str(e))
    return f"script.md {len(secs)}장 · 관문 통과(고친 횟수 {v}) · LLM 호출 {len(plan.CALLS)}회 → {os.path.relpath(d, REPO)}"


def s_export(ctx):
    """gen/fix.export: 관문 통과 대본을 ep/<편>/script.md·tts.json(lfvoice.NEW_EP)·facts.txt로. 녹음·렌더·업로드는 안 한다."""
    sys.path.insert(0, HERE); import fix
    import plan
    d = ctx.get('out') or ((sorted(os.path.join(plan.OUT, x) for x in os.listdir(plan.OUT)) or [None])[-1] if os.path.isdir(plan.OUT) else None)
    if not d: raise Stop('gen/out 폴더 없음')
    try: return fix.export(d, ep_dir(ctx['ep'])) + f" → {os.path.relpath(ep_dir(ctx['ep']), REPO)}"
    except RuntimeError as e: raise Stop(str(e))


def s_voice(ctx):
    """기존 부품: py -3.12 work/lfvoice.py make <ep폴더> → voice.json, 그다음 lfvoice.py check(말 속도·음높이)·readback(받아쓰기 숫자 대조)."""
    need(ctx['ep'], 'script.md', 'tts.json')
    d = ep_dir(ctx['ep'])
    sh([os.path.join(WORK, 'lfvoice.py'), 'make', d]); sh([os.path.join(WORK, 'lfvoice.py'), 'check', d])
    return 'voice.json 만듦·check 통과'


def s_screen(ctx):
    """입력: ep/<편>/voice.json(+plan.json). 출력: work/video/<편 소문자, - 뺌>.json props {fps, scenes:[{kind, lines:[{text,audio,frames,cap}], frames, data}]}
    + 컴포지션 work/video/src/<편>.tsx(Root 등록). 꼴은 h6.json과 같다."""
    need(ctx['ep'], 'voice.json')
    raise Stop('화면 단계는 자리만 있음(2단계)')


def s_render(ctx):
    """기존 부품: work/renderlock.py(한 번에 하나) 안에서 py -3.12 work/lfrender.py render <ep폴더> → work/video/out/<편>.mp4, 이어서 lfrender.py screen."""
    comp = ctx['ep'].replace('-', '').lower()
    if not os.path.exists(os.path.join(WORK, 'video', comp + '.json')): raise Stop(f'props work/video/{comp}.json 없음 — 화면 단계가 안 끝났다')
    d = ep_dir(ctx['ep'])
    sh([os.path.join(WORK, 'lfrender.py'), 'render', d]); sh([os.path.join(WORK, 'lfrender.py'), 'screen', d])
    return '렌더·화면 관문 통과'


def s_viewer(ctx):
    v = os.path.join(WORK, 'viewer.py')
    if not os.path.exists(v): return 'viewer.py 없음 — 건너뜀(자리만)'
    if not ctx.get('ep'): raise Stop('viewer는 편 이름(--ep)이 있어야 돈다')
    code, tail = sh([v, ctx['ep']], ok=(0, 1, 3, 75))
    if code == 3: raise Stop('기계 시청: 제미나이 한도가 다 막힘 — 다음 회차로')
    if code == 75: raise Stop('기계 시청: 렌더 중인 영상이라 기다림')
    first = next((l for l in tail.splitlines() if 'VIEWER' in l), tail.splitlines()[-1] if tail else '')
    if '고칠 것' in first: raise Stop('기계 시청 결과 ' + first)
    return first or '기계 시청 끝'


def s_upload(ctx):
    """기존 부품: py -3.12 work/ytlong.py gate <ep폴더> → 통과면 ytlong.py up <ep폴더>(meta.json 필요). 1단계에서는 gate까지만 부른다."""
    need(ctx['ep'], 'meta.json')
    sh([os.path.join(WORK, 'ytlong.py'), 'gate', ep_dir(ctx['ep'])])
    raise Stop('업로드 자동 연결은 2단계 — gate만 봤다')


STEPS = [('learn', s_learn, '공개 48시간 지난 편의 지속 곡선 → 빠진 문장 → 규칙 후보'),
         ('optimize', s_optimize, 'OPRO 대본 지시문: 점수 모으기 → 고르기 → 새 후보(gen/optimize.py)'),
         ('topics', s_topics, '경쟁 아웃라이어 검색 → 주제 큐'),
         ('plan', s_plan, '기획 TEA 장면 계획·스토리보드(gen/plan.py)'),
         ('script', s_script, '대본 TEA 해설(gen/script.py)'),
         ('export', s_export, '관문 통과 대본을 ep/<편>/로(gen/fix.py export)'),
         ('voice', s_voice, '목소리 lfvoice'),
         ('screen', s_screen, '화면 props(자리만)'),
         ('render', s_render, '렌더 lfrender'),
         ('viewer', s_viewer, '완성본 기계 시청 viewer.py'),
         ('upload', s_upload, '업로드 관문 ytlong gate')]


def main(a):
    def opt(k):
        return a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else None
    if '--steps' in a:
        for n, f, d in STEPS: print(f'{n:7} {d}' + (('\n        ' + ' '.join(f.__doc__.split())) if f.__doc__ else ''))
        return 0
    names = [n for n, _, _ in STEPS]
    ep = opt('--ep') or 'G-' + datetime.datetime.now(KST).strftime('%m%d')
    if opt('--only'): todo = [opt('--only')]
    else: todo = names[names.index(opt('--from')):] if opt('--from') else names
    if opt('--to'): todo = todo[:todo.index(opt('--to')) + 1]   # 예: --from plan --to export(녹음 전까지)
    ctx, done = {'ep': ep, 'vid': opt('--vid')}, []
    for n in todo:
        f = dict((x, y) for x, y, _ in STEPS)[n]
        try: msg = f(ctx)
        except Stop as e:
            print(f'[{n}] 멈춤: {e}')
            print(f'요약: {ep} — {" → ".join(done) or "시작 전"} 까지 됨, {n} 단계에서 멈춤({e})')
            return 2
        except Exception as e:
            print(f'[{n}] 오류: {type(e).__name__}: {str(e)[:300]}')
            print(f'요약: {ep} — {n} 단계에서 예상 못 한 오류로 멈춤')
            return 1
        print(f'[{n}] {msg}'); done.append(n)
    print(f'요약: {ep} — {" → ".join(done)} 모두 끝')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
