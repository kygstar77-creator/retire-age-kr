# 롱폼 생성기 — 코드 파이프라인 한 대(2026-12-02 사장님 "AI 직원들이 알아서 운영하는 건 실패. 100% 기계화, 토큰 낭비 말고").
#   py -3.12 work/gen/run.py                         # 멈춘 편이 있으면 그 단계부터 이어 하고, 없으면 learn → optimize → topics → … → upload
#   py -3.12 work/gen/run.py --vid <큐 videoId> --to render   # 그 주제로 렌더까지(업로드 안 함)
#   py -3.12 work/gen/run.py --ep G-1203 --from voice  # 그 편을 voice 단계부터
#   py -3.12 work/gen/run.py --only learn|optimize|topics|plan|script|export|screen|voice|render|viewer|upload [--ep 편] [--vid 큐 videoId]
#   py -3.12 work/gen/run.py --to viewer --dry       # daily.py dry: 큐 다음 편(또는 멈춘 편)을 viewer까지 — --dry면 upload 단계도 관문만
#   py -3.12 work/gen/run.py --steps                 # 단계와 입력·출력 꼴만 보여 준다
#   py -3.12 work/gen/run.py --state                 # 이어 하기 상태(state/run.json)와 Gemini 하루 한도 기록
# 원칙: 단계마다 코드가 입력 파일이 있는지 보고, 기존 부품(work/*.py)을 그대로 불러 쓴다(lfvoice·lfrender·ytlong·ytupload는 고치지 않는다).
#   LLM은 정해진 단계(optimize·plan·script·screen·viewer)에서만. claude.exe 헤드리스 먼저, 실패하면 Gemini(plan.llm).
# 12/3 지휘자 지시로 바뀐 것:
#   ① screen·render를 실제 부품에 연결 — screen = gen/screen.py make_screen(TEA 오류 루프 + Code2Video 비평) → assemble → work/video/<편>.json +
#      src/<편>.tsx(골라 쓴 기존 컴포지션을 이름만 바꿔 옮김) + src/GenComps.tsx 등록 + lfrender.write_screen_text(편집자가 볼 화면 글자).
#      render = voice.json 줄 길이·소리로 props를 다시 맞춘 뒤 lfrender.py render(관문·렌더 줄·렌더본 화면 관문 그대로).
#      upload = ytlong.py gate → ytlong.py up(ytupload.service) → optimize.link → meta.apply_after_upload(live만). upload 앞 meta 단계 = gen/yt/meta.py build → meta.json. 관문은 끄거나 돌아가지 않는다(편집 서명 2개는 편집자 몫).
#      순서: screen을 voice 앞으로(pipeline.py와 같은 순서 — 화면은 목소리 전 실측 초/글자 길이로 만들고, render에서 voice.json 길이로 다시 맞춘다).
#   ② 되먹임 루프: learn이 retention.py로 새로 48시간 지난 편 + optimize가 배정한 생성 편을 하루 한 번 다시 재고, optimize가 collect→record로
#      실측(30초 남은 비율·조회)을 배정된 지시문에 붙인 뒤 사후확률로 고른다(gen/optimize.py, 문턱·사전분포는 거기 출처 그대로). 다음 편 script가
#      optimize.instruction_for로 지시문을 받는다. 이 파일은 숫자 기준을 새로 두지 않는다.
#   ③ 한도·이어 하기: Gemini 하루 한도(429 PerDay)는 gen/gemini.py가 기록하고, 다 막히면 gemini.Exhausted — 그 단계에서 멈추고 state/run.json에
#      다음 단계를 적어 다음 실행이 거기서 이어 간다. 받은 LLM 응답은 단계마다 파일로 남아 있어 다시 부르지 않는다(plan.cached·screen 판 파일).
#      learn·optimize는 하루 한 번(같은 날 다시 돌면 건너뜀), 카페 STORM 조사가 같은 주제로 이미 있으면 사실표를 그대로 가져온다(STORM 호출 40번 안팎 아낌).
import datetime, glob, hashlib, json, os, re, shutil, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE); REPO = os.path.dirname(WORK)
sys.path.insert(0, WORK); sys.path.insert(0, HERE)   # gen 먼저 — work/selfcheck.py(다른 파일)와 이름이 같다
EPS = os.path.join(WORK, 'research', 'longform', 'ep')
VID = os.path.join(WORK, 'video'); SRC = os.path.join(VID, 'src')
UPL = os.path.join(WORK, 'research', 'longform', 'loop', 'uploads.jsonl')
RUNSTATE = os.path.join(HERE, 'state', 'run.json')
COMPS = os.path.join(HERE, 'state', 'comps.json')
PY = [sys.executable]
KST = datetime.timezone(datetime.timedelta(hours=9))
DAILY = ('learn', 'optimize', 'reserve')
RESERVE_MIN = 2   # 옛 firemap-youtube-loop·video-producer SKILL '대본 비축은 늘 2편 이상 유지한다'(CUTOVER B37) — 새 값 아님
import gemini


class Stop(Exception):
    """사람 말로 된 멈춤 이유."""


def today(): return datetime.datetime.now(KST).strftime('%Y-%m-%d')
def now(): return datetime.datetime.now(KST).isoformat(timespec='minutes')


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


def jload(p, default=None):
    try: return json.load(open(p, encoding='utf-8'))
    except Exception: return default


def jsave(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    tmp = p + '.tmp'; json.dump(d, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(tmp, p)


def out_of(ctx):
    d = ctx.get('out')
    if not d and ctx.get('vid'):   # --only·--from으로 들어와 이어 하기 기록이 없을 때: 그 주제 폴더(plan.out_dir와 같은 이름 꼴) 중 가장 늦은 것
        old = sorted(glob.glob(os.path.join(HERE, 'out', '*_' + ctx['vid'])))
        d = ctx['out'] = old[-1] if old else None
    if not d or not os.path.exists(os.path.join(d, 'plan.json')): raise Stop('이 편의 gen/out 폴더(plan.json)가 없음 — plan 단계가 안 끝났다')
    return d


# ───────── 단계 ─────────
def s_learn(ctx):
    """retention.py: 공개 48시간 지난 새 편 + optimize가 지시문을 배정한 생성 편(올라간 것)을 다시 잰다 — 조회가 쌓이면 표본이 커지므로 하루 한 번."""
    code, tail = sh([os.path.join(HERE, 'retention.py')], ok=(0, 1))
    msg = tail.splitlines()[-1] if tail else '잴 편 없음'
    import optimize
    up = {json.loads(l).get('ep') for l in open(UPL, encoding='utf-8') if l.strip().startswith('{')} if os.path.exists(UPL) else set()
    mine = [x['unit'] for x in optimize.load('longform_script')['assign'] if x['unit'] in up]
    if mine:
        code, tail2 = sh([os.path.join(HERE, 'retention.py')] + mine, ok=(0, 1))
        msg += f' · 생성 편 다시 잼 {len(mine)}편: ' + (tail2.splitlines()[-1] if tail2 else '')
    return msg


def s_optimize(ctx):
    """OPRO 제안 + 사후확률 판정(gen/optimize.py cycle): learn이 잰 편 점수를 record로 배정된 지시문에 붙이고 → P(후보>현재)로 바꿈·버림 →
    실측 줄이 비면 reserve에서 채우고 reserve도 비면 OPRO 새 지시문."""
    import optimize
    try: got, msg, new = optimize.cycle('longform_script')
    except gemini.Exhausted as e: raise Stop(f'OPRO 새 지시문: {e}')
    S = optimize.load('longform_script')
    cur = S['arms'][S['current']]['text'][:40] if S.get('current') else ''
    return (f"실측 되먹임 {len(got)}편 · {msg or '비교할 후보 없음'}" + (f" · 새 후보 {len(new[0])}개" if new else '') +
            f" · 현재 지시문 {cur!r} · 실측 줄 {len(S['candidates'])} · reserve {len(S.get('reserve') or [])}")


def s_topics(ctx):
    if ctx.get('vid') or ctx.get('out'): return '주제가 정해져 있음(--vid 또는 이어 하기) — 건너뜀'
    code, tail = sh([os.path.join(HERE, 'topics.py')], ok=(0, 1, 3))
    import topics
    n_new = sum(it.get('status') == 'new' for it in topics.load_queue()['items'])
    it = topics.take()   # 12/3: 맨 앞 new를 'taken'으로 표시(topics.take) — 인자 없이 다시 불러도 같은 주제를 또 고르지 않는다
    if not it: raise Stop('주제 큐에 새 항목이 없음 — ' + (tail.splitlines()[-1] if tail else ''))
    ctx['topic'] = it
    return f"큐 새 항목 {n_new}개, 맨 앞 [{it['scope']}] {it['clicked_title'][:40]} ({it['x']}배) → taken"


def s_plan(ctx):
    """TEA(TheoremExplainAgent, MIT) 기획을 옮긴 gen/plan.py: 장면 계획 → 장면별 스토리보드. 받은 응답은 raw/에 있어 다시 부르지 않는다.
    입력: ctx['topic'](없으면 queue.json에서 --vid 또는 맨 앞 new). 출력: gen/out/<날짜>_<videoId>/plan.json·storyboard.json·raw/."""
    import plan
    it = ctx.get('topic') or plan.pick(ctx.get('vid'))
    d = plan.out_dir(it); ctx['out'] = d; ctx['vid'] = it['videoId']
    p = plan.make_plan(it, d); plan.make_storyboards(p, d)
    return f"장면 {len(p['scenes'])}개: {' / '.join(s['title'] for s in p['scenes'])} · LLM {len(plan.CALLS)}회 → {os.path.relpath(d, REPO)}"


def reuse_facts(d, vid):
    """같은 주제(videoId)로 카페 STORM 조사가 이미 돈 폴더(gen/cafe/out/ff_<videoId>)가 있으면 사실표를 그대로 가져온다 —
    storm.fill_facts는 행이 있는 facts.txt를 다시 만들지 않으므로(storm.py:133) 결과는 같고 STORM 호출(한 편 40번 안팎, cafe/llm.py 머리)만 아낀다."""
    import fix
    f = os.path.join(d, 'facts.txt')
    if os.path.exists(f) and fix.fact_rows(f): return ''
    src = os.path.join(HERE, 'cafe', 'out', f'ff_{vid}')
    if os.path.exists(os.path.join(src, 'facts.txt')) and fix.fact_rows(os.path.join(src, 'facts.txt')):
        shutil.copyfile(os.path.join(src, 'facts.txt'), f); return f' · 사실표는 카페 STORM 결과({os.path.relpath(src, REPO)}) 그대로'
    rj = os.path.join(src, 'raw', 'storm_research.json')
    if os.path.exists(rj) and not os.path.exists(os.path.join(d, 'raw', 'storm_research.json')):
        os.makedirs(os.path.join(d, 'raw'), exist_ok=True); shutil.copyfile(rj, os.path.join(d, 'raw', 'storm_research.json'))
        return ' · STORM 조사 응답은 카페 쪽 것을 다시 씀'
    return ''


def s_script(ctx):
    """TEA animation_narration을 옮긴 gen/script.py → gen/fix.py 대본 관문 재작성 루프(TEA generate_video.py:382-418, 최대 5회).
    입력: gen/out/<편>/plan.json·storyboard.json + facts.txt(cafe/storm.fill_facts — 비면 멈춤). optimize.instruction_for가 고른 지시문을 해설 프롬프트 끝에.
    출력: 같은 폴더 script.md(lfvoice.sections 꼴) · gate.json · opt.json(이 편에 배정된 지시문)."""
    import plan, script, fix, optimize
    d = out_of(ctx)
    it = json.load(open(os.path.join(d, 'plan.json'), encoding='utf-8')).get('queue_item')
    note = reuse_facts(d, it.get('videoId'))
    try: facts = fix.facts_for(it, d)
    except gemini.Exhausted: raise
    except RuntimeError as e: raise Stop(str(e))
    # OPRO(gen/optimize.py): 이 편에 쓸 대본 지시문 — 원문 instruction_pos="Q_end"처럼 해설 프롬프트 끝(규칙 뒤)에 붙인다.
    arm, ins = optimize.instruction_for('longform_script', ctx['ep'])
    json.dump({'task': 'longform_script', 'unit': ctx['ep'], 'arm': arm, 'instruction': ins}, open(os.path.join(d, 'opt.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if ins:
        base = plan.rules_text
        plan.rules_text = lambda: base() + '\n\n' + ins
    # '다음 실행은 script부터 이어 감'을 말 그대로: 지난번 고치기 루프가 멈춘(gate.json ok False) 뒤 해설이 새로 안 나왔으면
    #   script.md를 해설 캐시에서 다시 만들지 않고(그러면 고친 것이 다 사라진다) 그 판에서 같은 관문으로 이어 고친다. 관문은 그대로.
    g = jload(os.path.join(d, 'gate.json'), {}) or {}
    nar = glob.glob(os.path.join(d, 'raw', 'scene*_animation_narration*.txt'))
    start = g.get('version', 0) if (g.get('ok') is False and nar and os.path.exists(os.path.join(d, 'script.md'))
                                     and os.path.getmtime(os.path.join(d, 'script.md')) >= max(map(os.path.getmtime, nar))) else 0
    secs = [l for l in open(os.path.join(d, 'script.md'), encoding='utf-8').read().split('\n---')[0].splitlines() if l.startswith('## ')] if start else script.make_script(d)
    if start: print(f'  지난번 v{start}에서 멈춘 대본에서 이어 고침', flush=True)
    fix.PACK.update(ep=ctx['ep'], title=(jload(os.path.join(d, 'plan.json'), {}) or {}).get('topic') or '', item=it)   # 대본 단계 pack 시험(지휘자 12/3 5번)
    try: v = fix.fix_loop(d, facts, start)
    except gemini.Exhausted: raise
    except RuntimeError as e: raise Stop(str(e))
    return f"script.md {len(secs)}장 · 관문 통과(고친 횟수 {v}) · 지시문 {arm[:8]} · LLM 호출 {len(plan.CALLS)}회{note} → {os.path.relpath(d, REPO)}"


def s_export(ctx):
    """gen/fix.export: 관문 통과 대본을 ep/<편>/script.md·tts.json(lfvoice.NEW_EP)·facts.txt로. 녹음·렌더·업로드는 안 한다."""
    import fix
    d = out_of(ctx)
    try: msg = fix.export(d, ep_dir(ctx['ep'])) + f" → {os.path.relpath(ep_dir(ctx['ep']), REPO)}"
    except RuntimeError as e: raise Stop(str(e))
    return msg + ' · ' + sign_script(d, ep_dir(ctx['ep']))


def sign_script(d, E):
    """편집 서명(script.md.edit.json — lfvoice.signed_ok가 sha만 본다)을 실제로 돌린 검사 이름으로 찍는다(12/3 지휘자: 사람·옛 직원 이름 금지).
    ① gen/fix 대본 관문 gate.json ok(대본보다 새것 — fix.checks: aitell script·말 숫자·사실표·구어·gen/craft/scriptcheck 결정적+LLM 2번)
    ② 내보낸 ep/<편>/script.md에 ytlong gate와 같은 aitell 검사를 다시: script_check·script_habits·script_numbers·spoken_check.
    하나라도 걸리면 서명하지 않는다 → voice 단계(lfvoice make)가 막는다."""
    import aitell
    g = jload(os.path.join(d, 'gate.json'), {}) or {}; md_out = os.path.join(d, 'script.md'); md = os.path.join(E, 'script.md')
    bad = []
    if not g.get('ok'): bad.append('gate.json ok 아님')
    elif os.path.getmtime(os.path.join(d, 'gate.json')) < os.path.getmtime(md_out): bad.append('gate.json이 대본보다 오래됨')
    ok_s, per, multi, n, bad_s = aitell.script_check(aitell.script_text(E))
    hab = aitell.script_habits(aitell.script_lines(E), aitell.script_lines(E, 'say'), aitell.screen_titles(E))
    sn = aitell.script_numbers(aitell.script_lines(E, 'say')); sp, _ = aitell.spoken_check(aitell.script_lines(E, 'say'))
    if not ok_s: bad += bad_s[:3]
    if hab: bad.append(f'말 습관 {len(hab)}건')
    if sn: bad.append(f'말 숫자 많은 줄 {len(sn)}')
    if sp: bad.append(f'구어 아닌 말 {len(sp)}')
    if bad: raise Stop('대본 서명 안 함 — ' + ' · '.join(bad))
    sha = hashlib.sha256(open(md, 'rb').read()).hexdigest()
    old = jload(os.path.join(E, 'script.md.edit.json'), {}) or {}
    if old.get('sha') == sha: return f"대본 서명 그대로({old.get('by')} {old.get('at')})"
    if old and not str(old.get('by', '')).startswith('gen/'): raise Stop(f"script.md.edit.json이 사람·다른 도구 서명({old.get('by')}) — 덮지 않음")
    rec = {'by': 'gen/fix.checks+gen/craft/scriptcheck+aitell', 'at': datetime.datetime.now(KST).strftime('%Y-%m-%d %H:%M'), 'sha': sha,
           'aitell': round(aitell.score(aitell.script_text(E))[0], 1),
           'script_check': f'aitell script 숫자 {per:.1f}/1,000·2개↑ {multi:.0f}% 통과·말 습관 0·말 숫자 많은 줄 0·구어 아님 0',
           'note': f"gen/run.py export: gen/fix 대본 관문 gate.json v{g.get('version')} ok(scriptcheck LLM 판정 2번 포함) 뒤 내보낸 파일을 다시 검사해 통과 — 사람 편집자 아님"}
    jsave(os.path.join(E, 'script.md.edit.json'), rec)
    return f"대본 서명 {rec['by']} {sha[:8]}"


# ───────── 화면: 컴포지션 등록(Root.tsx는 GenComps 한 줄만 — 생성 편은 src/GenComps.tsx에 모은다) ─────────
GEN_MARK = '// work/gen/run.py가 만듦'


def _ident(base):
    """기존 컴포지션 이름 꼴(Root.tsx import 줄과 같다): X1 → (X1, X1Props, x1Frames)."""
    return base, base + 'Props', base.lower() + 'Frames'


def write_gencomps():
    reg = jload(COMPS, {}) or {}
    ok = {cid: b for cid, b in sorted(reg.items()) if os.path.exists(os.path.join(SRC, cid + '.tsx')) and os.path.exists(os.path.join(VID, cid.lower() + '.json'))}
    L = [f'{GEN_MARK} — 손으로 고치지 않는다. 생성 편 컴포지션(편마다 src/<편>.tsx + ../<편>.json, state/comps.json 목록). Root.tsx가 <GenComps />로 부른다.',
         "import React from 'react';", "import {Composition} from 'remotion';"]
    for cid in ok:
        c, P, F = _ident(cid)
        L += [f"import {{{c}, {P}, {F}}} from './{cid}';", f"import {cid.lower()}_p from '../{cid.lower()}.json';"]
    L += ['', 'export const GenComps: React.FC = () => (', '  <>']
    for cid in ok:
        c, P, F = _ident(cid); v = cid.lower() + '_p'
        L += [f'    <Composition id="{cid}" component={{{c} as unknown as React.FC<Record<string, unknown>>}} durationInFrames={{{F}({v} as unknown as {P})}} fps={{30}}',
              f'      width={{1920}} height={{1080}} defaultProps={{{v} as unknown as Record<string, unknown>}}',
              f'      calculateMetadata={{({{props: pp}}) => ({{durationInFrames: {F}(pp as unknown as {P})}})}} />']
    L += ['  </>', ');', '']
    txt = '\n'.join(L)
    f = os.path.join(SRC, 'GenComps.tsx')
    if not os.path.exists(f) or open(f, encoding='utf-8').read() != txt: open(f, 'w', encoding='utf-8', newline='\n').write(txt)
    root = open(os.path.join(SRC, 'Root.tsx'), encoding='utf-8').read()
    if '<GenComps />' not in root: raise Stop('Root.tsx에 <GenComps /> 줄이 없음 — 생성 편 컴포지션을 등록할 자리가 없다')
    return list(ok)


def register_comp(ep, base):
    """골라 쓴 기존 컴포지션(base, 예 X1)의 tsx를 이름 세 개만 바꿔 src/<편>.tsx로(lfrender.comp_id·tsx_files가 이 이름을 찾는다). 남이 만든 같은 이름 파일은 덮지 않는다."""
    import lfrender
    cid = lfrender.comp_id(ep_dir(ep))
    dst = os.path.join(SRC, cid + '.tsx')
    if os.path.exists(dst) and GEN_MARK not in open(dst, encoding='utf-8').read().split('\n', 1)[0]:
        raise Stop(f'{os.path.relpath(dst, REPO)}가 이미 있고 생성기가 만든 게 아님 — 덮지 않는다(--ep를 바꿔라)')
    t = open(os.path.join(SRC, base + '.tsx'), encoding='utf-8').read()
    for a, b in zip(_ident(base), _ident(cid)): t = re.sub(rf'\b{a}\b', b, t)
    t = f'{GEN_MARK} — src/{base}.tsx를 이름({", ".join(_ident(base))} → {", ".join(_ident(cid))})만 바꿔 옮김. 손으로 고치지 않는다.\n' + t
    if not os.path.exists(dst) or open(dst, encoding='utf-8').read() != t: open(dst, 'w', encoding='utf-8', newline='\n').write(t)
    reg = jload(COMPS, {}) or {}; reg[cid] = base; jsave(COMPS, reg)
    write_gencomps()
    return cid


def write_props(ep, P):
    import lfrender
    pp = lfrender.props_path(ep_dir(ep))
    if os.path.exists(pp) and 'gen_from' not in (jload(pp, {}) or {}):
        raise Stop(f'{os.path.relpath(pp, REPO)}가 이미 있고 생성기가 만든 게 아님 — 덮지 않는다')
    json.dump(P, open(pp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return pp


def _src_sig(d):
    h = hashlib.sha1()
    for n in ('script.md', 'facts.txt', 'storyboard.json'):
        f = os.path.join(d, n)
        h.update(open(f, 'rb').read() if os.path.exists(f) else b'')
    return h.hexdigest()


def add_broll(ep, base, P):
    """옛 X-1 꼴(video/x1.json, 10/19~21 PD)을 그대로: 판 장면의 첫 줄에 숫자가 없으면 그 줄을 한 줄짜리 꽉 찬 실사(TallyBroll)로 떼어 앞에 둔다.
    X-1 실측: 실사 장면 50개 중 49개가 한 줄, 실사 51줄 중 36줄이 숫자 없는 줄(숫자는 판에서 — TallyBroll이 say 숫자를 거부), 화면 27%.
    ytlong gate·ytupload의 롱폼 디자인 관문(bgcheck: 실사 ≥10%·컷 분당 ≥3)이 내는 처방 '관점·사례·비유·장 머리를 TallyBroll 꽉 찬 실사로' 그대로.
    영상은 pexelsvid.py와 같은 Pexels 영상 API(가로·1920 이하 가장 큰 HD) → video/public/bg/gen/<편>/, 출처는 ep/<편>/bg_used.json(meta 설명란 출처·썸네일 사진이 읽음)."""
    tsx = os.path.join(VID, 'src', base + '.tsx')
    if not (os.path.exists(tsx) and "'broll'" in open(tsx, encoding='utf-8').read()): return f'실사 없음(틀 {base}에 broll 장면이 없다)'
    cand = [i for i, s in enumerate(P['scenes']) if s['kind'] != 'broll' and len(s['lines']) >= 2 and not re.search(r'\d', s['lines'][0]['text'])]
    if not cand: return '실사 0(첫 줄에 숫자 없는 판 없음)'
    import lfpack, urllib.request, urllib.parse
    q, _ = lfpack.ask_json('아래 한국어 문장마다, 그 문장 뒤에 깔 실사 영상(사람 얼굴 클로즈업·상표·글자 화면 피함)을 Pexels에서 찾을 영어 검색어 2~4낱말.\n'
                           + '\n'.join(f'{k}. {P["scenes"][i]["lines"][0]["text"]}' for k, i in enumerate(cand)) + '\nJSON 배열만(차례대로): ["...", ...]', 'broll-q', '[')
    key = open(os.path.join(os.path.expanduser('~'), 'Documents', 'pexels_key.txt'), encoding='utf-8-sig').read().strip().split('=')[-1].strip()
    UA = {'User-Agent': 'Mozilla/5.0'}; low = ep.replace('-', '').lower(); rel = f'bg/gen/{low}'; od = os.path.join(VID, 'public', 'bg', 'gen', low)
    os.makedirs(od, exist_ok=True); E = ep_dir(ep); bu = os.path.join(E, 'bg_used.json'); used = {}; credit = {}
    for k, i in reversed(list(enumerate(cand))):   # 뒤에서부터 끼워 넣어 앞 번호가 안 밀리게
        qq = q[k] if k < len(q) and isinstance(q[k], str) else ''
        if not qq: continue
        try:
            vs = json.load(urllib.request.urlopen(urllib.request.Request('https://api.pexels.com/videos/search?' + urllib.parse.urlencode(
                {'query': qq, 'per_page': 5, 'orientation': 'landscape', 'size': 'medium'}), headers={'Authorization': key, **UA}), timeout=20)).get('videos', [])
        except Exception as e: print(f'  실사 검색 실패 {qq}: {type(e).__name__}', flush=True); continue
        v = next((v for v in vs if v['id'] not in used), None)
        fs = [f for f in (v or {}).get('video_files', []) if f.get('file_type') == 'video/mp4' and f.get('width') and f['width'] <= 1920 and f['width'] >= f['height']]
        if not fs: continue
        f = max(fs, key=lambda f: f['width']); fn = os.path.join(od, f"{v['id']}.mp4")
        if not os.path.exists(fn): open(fn, 'wb').write(urllib.request.urlopen(urllib.request.Request(f['link'], headers=UA), timeout=120).read())
        used[v['id']] = used.get(v['id'], 0) + 1
        credit[v['id']] = {'id': v['id'], 'file': f"{rel}/{v['id']}.mp4", 'query': qq, 'desc_line': f"영상 일부: {v['user']['name']} / Pexels ({v['url']})"}
        s = P['scenes'][i]; l0 = s['lines'][0]
        br = {'kind': 'broll', 'lines': [l0], 'frames': l0['frames'],
              'data': {'src': f"{rel}/{v['id']}.mp4", 'license': f"Pexels {v['id']} 무료({v['user']['name']})", 'say': '', 'side': 'left', 'chapter': None, 'from': 0}}
        s['lines'] = s['lines'][1:]; s['frames'] = sum(x['frames'] for x in s['lines'])
        # 판 안 '몇 번째 줄에 나타나나' 번호를 한 칸 당긴다(screen.BODY: rows[3]·bars[4], Pair at2, LineS tags[3])
        dd = s['data']
        for key_, (fld, ai) in screen_body().items():
            if s['kind'] == key_ and ai is not None:
                for x in dd.get(fld) or []:
                    if isinstance(x, list) and len(x) > ai and isinstance(x[ai], int): x[ai] = max(0, x[ai] - 1)
        if isinstance(dd.get('at2'), int): dd['at2'] = max(0, dd['at2'] - 1)
        for t in dd.get('tags') or []:
            if isinstance(t, list) and len(t) > 3 and isinstance(t[3], int): t[3] = max(0, t[3] - 1)
        P['scenes'].insert(i, br)
    jsave(bu, [dict(c, used=used[c['id']]) for c in credit.values()])
    tot = sum(s['frames'] for s in P['scenes']) or 1
    return f"실사 {sum(used.values())}장면(X-1 꼴 · 화면 {sum(s['frames'] for s in P['scenes'] if s['kind'] == 'broll') / tot:.0%}) → {os.path.relpath(bu, REPO)}"


def screen_body():
    import screen
    return screen.BODY


def scene_refs(ctx, d, sig):
    """CUTOVER B9 — 옛 PD 순서(경쟁 장면 조사 → 장마다 따라 할 장면·구상 → 만듦)를 화면 단계 앞에: gen/lfpack shot_refs(공개 스토리보드 장면 설명)·shot_pick.
    표본은 toc가 쓴 경쟁 목차 표본(toc_comps.json), 없으면 같은 lfpack.competitors. 실패하면 찍고 구상 없이 만든다(shot_plan의 '따라 한 경쟁 장면' 칸이 비어 관문이 막는다)."""
    import lfpack, lfvoice
    ep = ctx['ep']
    try:
        it = (jload(os.path.join(d, 'plan.json'), {}) or {}).get('queue_item') or {}
        comps = lfpack.toc_comps(ep) or lfpack.competitors(ep, it)[0]
        rows = lfpack.shot_refs(ep, comps)
        if not rows: print('  경쟁 장면 조사: 스토리보드를 받은 경쟁 장면 0 — 구상 없이 만든다', flush=True); return {}
        secs = lfvoice.sections(ep_dir(ep))
        pick = lfpack.shot_pick(ep, [(k + 1, s['title'], ' '.join(s['lines'][:2])) for k, s in enumerate(secs)], rows, sig)
        print(f'  경쟁 장면 조사 {len(rows)}개 → 장 {len(pick)}/{len(secs)}개에 따라 할 장면·구상 (ep/{ep}/shot_ref.json)', flush=True)
        return {n: lfpack.shot_ref_text(rows[p['ref'] - 1], p['ref'], p['idea']) for n, p in pick.items()}
    except Exception as e:
        print(f'  경쟁 장면 조사 실패(구상 없이 만듦): {type(e).__name__}: {str(e)[:200]}', flush=True); return {}


def s_screen(ctx):
    """gen/screen.py make_screen(장면마다 TEA 생성→미리보기 렌더→오류 되먹임 5회, 통과하면 Code2Video 렌더 후 비평) → assemble → props·tsx·GenComps 등록 →
    lfrender.write_screen_text(ep/<편>/screen_text.txt — 편집자가 보고 lfrender.py stamp). 대본·사실표·스토리보드가 바뀌면 옛 screen/은 screen_stale_<시각>/으로 옮기고 새로 만든다."""
    import screen, lfrender
    d = out_of(ctx); ep = ctx['ep']; E = ep_dir(ep)
    need(ep, 'script.md')
    sig = _src_sig(d); sd = os.path.join(d, 'screen'); sj = os.path.join(sd, 'src.json')
    if os.path.isdir(sd) and (jload(sj, {}) or {}).get('sig') != sig:
        old = sd + '_stale_' + datetime.datetime.now(KST).strftime('%Y%m%d%H%M'); os.replace(sd, old)
        print(f'  대본·사실표가 바뀜 — 옛 화면은 {os.path.relpath(old, REPO)}로 옮김', flush=True)
    os.makedirs(sd, exist_ok=True); jsave(sj, {'sig': sig, 'at': now()})
    refs = scene_refs(ctx, d, sig)
    try: res = screen.make_screen(d, None, ep=E if os.path.exists(os.path.join(E, 'voice.json')) else None, unit=ep, refs=refs)
    except gemini.Exhausted: raise
    except RuntimeError as e: raise Stop(str(e))
    bad = [r for r in res if not os.path.exists(os.path.join(sd, f"scene{r['n']}", 'succ_rendered.txt'))]
    summ = ' · '.join(f"장면{r['n']} {r.get('comp', '')} v{r.get('final_v', '?')}{(' 멈춤: ' + r['stopped'][:80]) if r.get('stopped') else ''}"
                      f"{(' 남은 지적 ' + str(len(r['unresolved']))) if r.get('unresolved') else ''}" for r in res)
    if bad: raise Stop(f'화면 통과 못 한 장면 {[r["n"] for r in bad]} — {summ}')
    base, P, ns = screen.assemble(d)
    bnote = add_broll(ep, base, P)
    P['gen_from'] = {'comp': base, 'scenes': ns, 'out': os.path.relpath(d, REPO).replace(os.sep, '/'), 'sig': sig}
    pp = write_props(ep, P); cid = register_comp(ep, base)
    lfrender.write_screen_text(E)
    sig_note = sign_screen(E, d, res)
    return (sig_note + ' · ' + bnote + ' · ' + f"{summ} · LLM {len(screen.CALLS)}회 →{os.path.relpath(pp, REPO)}(틀 {base}→{cid}, {sum(s['frames'] for s in P['scenes']) / 30:.0f}초, 목소리 전 길이) · "
            f"편집자 확인 자리: {os.path.relpath(os.path.join(E, 'screen_text.txt'), REPO)}")


def sign_screen(E, d, res):
    """화면 글자 서명(screen_text.edit.json — lfrender.edit_check는 sha만 본다)을 실제 검사 뒤 gen/screen 이름으로.
    ① 모든 장면 succ_rendered(미리보기 렌더 통과)·멈춤 없음 ② screen_text.txt 숫자가 모두 대본·사실표에 있음(gen/screen._nums — 화면 단계 대조와 같은 셈)
    ③ aitell.screen_memos(A48 화면 작업 메모) 0. 걸리면 서명하지 않는다 → render 단계(lfrender 관문)가 막는다."""
    import screen, aitell, lfrender
    bad = [f"장면{r['n']} 멈춤" for r in res if r.get('stopped')]
    st = open(os.path.join(E, 'screen_text.txt'), encoding='utf-8').read()
    # 이 편 props 칸만 본다 — '## 화면 코드:' 칸은 여러 편이 같이 쓰는 부품(parts/fm.tsx '월 100만원 원금' 등)이고, gen_from.sig는 해시(12/3 실측 '2204' 오탐)
    props_part = st.split('\n## 화면 코드:', 1)[0]
    body = '\n'.join(l.split('] ', 1)[1] for l in props_part.splitlines() if l.startswith('[') and '] ' in l and not l.startswith('[gen_from.'))
    ok_n = screen._nums(open(os.path.join(E, 'script.md'), encoding='utf-8').read() + open(os.path.join(E, 'facts.txt'), encoding='utf-8').read())
    extra = sorted(screen._nums(body) - ok_n)
    if extra: bad.append('대본·사실표에 없는 화면 숫자 ' + ', '.join(extra[:6]))
    memo = aitell.screen_memos(E)
    if memo: bad.append(f'화면 작업 메모 {len(memo)}')
    if bad: raise Stop('화면 글자 서명 안 함 — ' + ' · '.join(bad))
    n = sum(1 for r in res)
    lfrender.stamp(E, 'gen/screen', f'gen/run.py screen: 장면 {n}개 미리보기 렌더·비평 통과, 화면 숫자 전부 대본·사실표 안, 작업 메모 0 — 사람 편집자 아님')
    return '화면 글자 서명 gen/screen'


def _lfv(args):
    r = subprocess.run(PY + [os.path.join(WORK, 'lfvoice.py')] + args, cwd=REPO, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return r.returncode, (r.stdout or '') + (r.stderr or '')


def say_commas(d, recs):
    """받아쓰기 합의오독 줄 → say.json [원문 조각, 쉼표 넣은 조각] 쌍(lfvoice.speak가 녹음할 말에만 적용, 대본·화면 글자는 그대로).
    선례: ep/H-3·C-1 say.json(사람 PD) — 쉼표·띄어쓰기만 바꾼다. 쉼표·띄어쓰기를 지운 글이 원문 조각과 같지 않으면 버린다(말을 바꾸지 않음)."""
    import lfpack
    sp = os.path.join(d, 'say.json'); pairs = jload(sp, []) or []
    ask = '\n'.join(['한국어 TTS가 아래 문장을 읽었더니 두 받아쓰기 모델이 모두 같은 자리를 다르게 들었습니다. 그 자리를 또렷하게 읽히도록',
                     '쉼표(,)나 띄어쓰기만 넣은 조각을 만드세요. 낱말·글자는 하나도 바꾸지 마세요. 조각은 원문에 그대로 있는 4~20자.',
                     '표시 괄호 안 "A→B"가 틀리게 들린 글자입니다. 그 글자가 든 낱말 바로 앞에서 끊어 읽히게 하세요.',
                     *[f"- 원문: {r['text']}\n  들린 것: {' / '.join(r.get('heard') or [])}\n  표시: {r.get('flag')}"
                       + ''.join(f"\n  이미 해 봤는데 또 걸림: {x} → {y}" for x, y in pairs if x in r['text']) for r in recs],
                     'JSON 배열만: [["원문 조각", "쉼표 넣은 조각"], ...]'])
    got, _ = lfpack.ask_json(ask, 'say-commas', '[')
    norm = lambda x: re.sub(r'[\s,]', '', x)
    body = open(os.path.join(d, 'script.md'), encoding='utf-8').read()   # 다른 줄 녹음 이름(hash)이 바뀌지 않게 — 걸린 줄에만 있는 조각만
    only = lambda a: body.count(a) == sum(r['text'].count(a) for r in recs)
    add = [[a, b] for a, b in (g for g in got if isinstance(g, list) and len(g) == 2)
           if isinstance(a, str) and isinstance(b, str) and a != b and norm(a) == norm(b) and any(a in r['text'] for r in recs) and only(a) and [a, b] not in pairs]
    if add: jsave(sp, [q for q in pairs if q[0] not in {x for x, _ in add}] + add)   # 같은 조각의 옛 쌍(또 걸린 것)은 새 쌍으로 바꾼다
    print(f'  say.json 쉼표 쌍 {add}', flush=True)
    return len(add)


def s_voice(ctx):
    """기존 부품: lfvoice.py make <ep폴더>(편집 서명 script.md.edit.json 없으면 녹음 안 함 — 관문 그대로) → lfvoice.py check(말 속도·음높이)."""
    need(ctx['ep'], 'script.md', 'tts.json')
    d = ep_dir(ctx['ep']); vj = os.path.join(d, 'voice.json')
    made = 'voice.json 있음(대본보다 새것) — 다시 안 만듦'
    if not (os.path.exists(vj) and os.path.getmtime(vj) >= os.path.getmtime(os.path.join(d, 'script.md'))):
        sh([os.path.join(WORK, 'lfvoice.py'), 'make', d]); made = 'voice.json 만듦'
    # check·readback은 매번(이어 하기로 make를 건너뛰어도). 막히면 lfvoice·ytlong이 출력에 적는 처방을 기계가 그대로 적용하고 다시 돈다(최대 3바퀴, 관문 기준은 그대로):
    #   ① check '→ 다시 받기: … retake <ep> 장:줄 --takes 3 --nat'(붙음/끊김) → 그 명령 그대로
    #   ② check '튀는 문장'(음높이·빠르기) 줄 → 'retake 장:줄 --takes 3'(lfvoice.retake: takes번 받고 못 넘으면 가장 덜 벗어난 것)
    #   ③ check '→ 쉼이 길다: tts.json "pause_v": 2 … 다시 받기·build' → tts.json에 pause_v 2가 없을 때만 넣고 make 다시(이미 2면 할 것 없음 — check는 쉼으로 막지 않는다, 막는 곳은 렌더본 ytlong gate)
    #   ④ readback 합의오독·받아쓰기 실패·숫자 줄 → 그 줄 'retake --takes 3' 뒤 'readback --resume'(걸렸던 줄은 다시 듣는다)
    #   TTS는 tts.json 그대로(Chirp 3 HD Charon) — 모델·목소리를 바꾸지 않는다.
    import ytlong
    LV = os.path.join(WORK, 'lfvoice.py'); log = []
    for k in range(4):
        rc, out = _lfv(['check', d])
        cfg = jload(os.path.join(d, 'tts.json'), {}) or {}
        if '"pause_v": 2' in out and cfg.get('pause_v') != 2:
            if k == 3: raise Stop('쉼 처방(pause_v 2) 뒤에도 3바퀴 — 멈춤')
            cfg['pause_v'] = 2; jsave(os.path.join(d, 'tts.json'), cfg); log.append(f'{k + 1}바퀴 pause_v 2·다시 녹음')
            print('  쉼 처방: tts.json pause_v 2 → make 다시', flush=True)
            sh([LV, 'make', d]); continue
        if rc != 0:
            if k == 3: raise Stop('lfvoice check 3바퀴 다시 받기 뒤에도 막힘 — ' + ' / '.join(out.strip().splitlines()[-6:])[:400])
            nat = re.search(r'retake \S+ ([\d:,]+) --takes 3 --nat', out)
            V = jload(vj, {}) or {}; odd = []
            for l in out.splitlines():   # '  <장 이름 12자> | <문장 24자> | 9.0음절/초 · 135Hz | 빠름'
                m = re.match(r'\s+(.{1,12}) \| (.{1,24}) \| [\d.]+음절/초', l)
                if not m: continue
                for si, sec in enumerate(V.get('sections', [])):
                    if sec['title'][:12] != m.group(1): continue
                    for li, ln in enumerate(sec['lines']):
                        if ln['text'][:24] == m.group(2): odd.append(f'{si}:{li}')
            natl = nat.group(1).split(',') if nat else []
            odd = [x for x in dict.fromkeys(odd) if x not in natl]
            if not natl and not odd: raise Stop('lfvoice check 막힘(처방 줄 없음 — 편 단위·속도 등) — ' + ' / '.join(out.strip().splitlines()[-6:])[:400])
            print(f'  check 막힘 {k + 1}바퀴 — 다시 받기 붙음/끊김 {natl} · 튀는 줄 {odd}', flush=True)
            log.append(f'{k + 1}바퀴 check 다시 받기 {natl + odd}')
            if natl: sh([LV, 'retake', d, ','.join(natl), '--takes', '3', '--nat'])
            if odd: sh([LV, 'retake', d, ','.join(odd), '--takes', '3'])
            continue
        # check 통과 → 받아쓰기 대조
        if ytlong.readback_check(d): sh([LV, 'readback', d, '--resume'], ok=(0, 1))
        rb = ytlong.readback_check(d)
        if not rb: break
        rbj = {x['at']: x for x in (jload(os.path.join(d, 'check', 'voice_readback.json'), []) or [])}
        flagged = [a for a, x in rbj.items() if any(f in (x.get('flag') or '') for f in ('받아쓰기 실패', '합의오독', '숫자'))]
        if k == 3 or not flagged: raise Stop('받아쓰기 대조 안 됨' + (' (3바퀴 다시 받기 뒤)' if flagged else '') + ' — ' + ' · '.join(rb)[:400])
        print(f'  받아쓰기 걸림 {k + 1}바퀴 — 다시 받기 {flagged}', flush=True)
        log.append(f'{k + 1}바퀴 readback 다시 받기 {flagged}')
        if k >= 1:   # 같은 말로 다시 받아도 같은 자리가 또 걸리면(12/3 G-1203 4:3·4:5 두 바퀴) 사람 PD가 하던 say.json 쉼표 끊어 읽기(H-3·C-1 선례)를 기계가 한다
            n_say = say_commas(d, [rbj[a] for a in flagged])
            if n_say: log.append(f'say.json 쉼표 {n_say}쌍')
        sh([LV, 'retake', d, ','.join(sorted(flagged, key=lambda a: tuple(map(int, a.split(':'))))), '--takes', '3'])
    made += ' · check·readback 통과' + (f" ({' / '.join(log)})" if log else '')
    return made


def retime(P, vj):
    """화면 props 줄(목소리 전 추정 길이·무음)을 voice.json 줄의 소리·길이로. 줄 순서·글자가 같아야 한다(screen.narration과 같은 대조)."""
    V = [l for s in json.load(open(vj, encoding='utf-8'))['sections'] for l in s['lines']]
    i = 0
    for s in P['scenes']:
        for l in s['lines']:
            if i >= len(V) or V[i].get('text') != l['text'] or not V[i].get('audio'):
                raise Stop(f"voice.json {i}번째 줄과 화면 줄이 다름 — 화면 {l['text'][:30]!r} / 목소리 {(V[i].get('text') if i < len(V) else '(없음)')!r:.40} — screen 다시")
            l['audio'], l['frames'] = V[i]['audio'], V[i]['frames']; l.pop('est', None); i += 1
        s['frames'] = sum(l['frames'] for l in s['lines'])
    if i != len(V): raise Stop(f'voice.json 줄 {len(V)}개 중 화면에 {i}개만 있음 — screen 다시')
    P.pop('gen_preview', None)
    return P


def s_render(ctx):
    """voice.json 길이로 props를 다시 맞추고(retime) → lfrender.py render <ep폴더>(관문: 화면 글자 편집 서명·누적 막대·로고·목소리·겹침 → renderlock 안 렌더 →
    렌더본 화면 관문) → work/video/out/<편>.mp4."""
    import lfrender
    ep = ctx['ep']; E = ep_dir(ep)
    need(ep, 'voice.json')
    pp = lfrender.props_path(E)
    P = jload(pp)
    if not P or 'gen_from' not in P: raise Stop(f'props {os.path.relpath(pp, REPO)} 없음(또는 생성기 것이 아님) — screen 단계가 안 끝났다')
    import screen   # 빈 화면(본문 0개·본문이 화면 줄 밖에서 나타남)은 렌더하지 않는다 — screen.empty_body(12/3 G-1203 f101)
    empty = [(i, e) for i, s in enumerate(P['scenes']) for e in [screen.empty_body(s)] if e]
    if empty: raise Stop('빈 화면 — screen 단계부터 다시: ' + ' / '.join(f'화면 {i} {e[:90]}' for i, e in empty))
    write_props(ep, retime(P, os.path.join(E, 'voice.json')))
    register_comp(ep, P['gen_from']['comp'])
    # ytlong gate 처방을 렌더 앞뒤에서 기계가 적용(관문 기준은 그대로, 같은 도구·같은 잣대):
    #   ① '문장 wav 치직 N곳 — clickscan.py fix <audio 폴더> 뒤 다시 렌더' → 렌더 전에 같은 검사(clickscan.bursts)·같은 fix
    #   ② '쉿소리 > -12dB — deess.py <영상>'·loudnorm(B-42) → 렌더 뒤 deess.py --chirp(Chirp 편 필터, 음량 맞춤 포함) → <편>_ds.mp4(meta 단계가 _ds를 먼저 집는다)
    sys.path.insert(0, VID); import clickscan
    ad = os.path.join(VID, 'public', 'audio', os.path.basename(os.path.normpath(E)).lower())
    clicks = sum(len(clickscan.bursts(*clickscan.load(f))) for f in glob.glob(os.path.join(ad, '*.wav')))
    fixed = ''
    if clicks:
        sh([os.path.join(VID, 'clickscan.py'), 'fix', ad])
        left = sum(len(clickscan.bursts(*clickscan.load(f))) for f in glob.glob(os.path.join(ad, '*.wav')))
        if left: raise Stop(f'문장 wav 치직 {clicks}곳 → clickscan fix 뒤에도 {left}곳 — 멈춤')
        fixed = f' · 치직 {clicks}곳 clickscan fix'
    code, tail = sh([os.path.join(WORK, 'lfrender.py'), 'render', E], ok=(0, 1, 75))
    if code == 75: raise Stop('렌더 줄이 바쁨(renderlock 75) — 다음 실행에서 이어 감')
    if code: raise Stop('lfrender 관문/렌더 거부 — ' + tail.replace('\n', ' | ')[-500:])
    mp4 = os.path.join(VID, 'out', lfrender.comp_id(E).lower() + '.mp4'); ds = mp4[:-4] + '_ds.mp4'
    cfg = jload(os.path.join(E, 'tts.json'), {}) or {}
    code, tail = sh([os.path.join(VID, 'deess.py'), mp4, ds] + (['--chirp'] if 'chirp' in str(cfg.get('model', '')) else []), ok=(0, 1))
    if code: raise Stop('deess 뒤에도 쉿소리 기준(-12dB) 못 넘음 — ' + tail.replace('\n', ' | ')[-300:])
    return f"렌더·화면 관문 통과{fixed} → work/video/out/{os.path.basename(mp4)} · deess·음량 맞춤 → {os.path.basename(ds)}"


def s_viewer(ctx):
    v = os.path.join(WORK, 'viewer.py')
    if not os.path.exists(v): return 'viewer.py 없음 — 건너뜀(자리만)'
    try: rival = __import__('legacy.rival', fromlist=['x']).args(ctx['ep'])   # CUTOVER B24 경쟁 1위 --rival — 실패해도 막지 않고 찍고 넘어감(12/3 지휘자)
    except Exception as e: rival = []; print(f'  legacy.rival 실패(건너뜀): {type(e).__name__}: {e}', flush=True)
    code, tail = sh([v, ctx['ep']] + rival, ok=(0, 1, 3, 75))
    if code == 3: raise Stop('기계 시청: 제미나이 한도가 다 막힘 — 다음 실행에서 이어 감')
    if code == 75: raise Stop('기계 시청: 렌더 중인 영상이라 기다림')
    first = next((l for l in tail.splitlines() if 'VIEWER' in l), tail.splitlines()[-1] if tail else '')
    if '고칠 것' in first: raise Stop('기계 시청 결과 ' + first)
    return first or '기계 시청 끝'


def thumb_photos(ep, topic):
    """썸네일 배경 사진이 없으면 옛 디자이너 순서(research/visual/H-5-thumb/pex.py search→get)를 그대로 돈다:
    Pexels 가로 사진 검색 8장 → 견본(alt)을 보고 3장 고름 → large2x를 research/visual/<편>-thumb/photo/에, 출처는 sources.json.
    여러 장이면 meta.gen_thumbs가 후보마다 돌려 쓰고 C-39 짝 비교가 고른다. 키는 Documents\\pexels_key.txt에서만 읽고 찍지 않는다."""
    from yt import thumb   # work/thumb.py(쇼츠 쪽)와 이름이 같아 꾸러미 이름으로 (meta.py와 같음)
    if thumb.photos(ep)[0]: return
    import urllib.request, urllib.parse, lfpack
    kp = os.path.join(os.path.expanduser('~'), 'Documents', 'pexels_key.txt')
    if not os.path.exists(kp): raise Stop('썸네일 배경 사진 없음 + pexels_key.txt 없음')
    key = open(kp, encoding='utf-8-sig').read().strip().split('=')[-1].strip(); UA = {'User-Agent': 'Mozilla/5.0'}
    api = lambda u: json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'Authorization': key, **UA}), timeout=30))
    qs, _ = lfpack.ask_json(f'''유튜브 롱폼 썸네일 배경 사진을 Pexels에서 찾는다. 주제: {topic}
글자가 위에 올라가므로 주제 분위기가 드러나는 실사 사진(사람 얼굴 클로즈업·로고·글자 많은 사진은 피함).
영어 검색어 3개를 좋은 순서로 JSON 배열만: ["...", "...", "..."]''', 'thumb-photo-q', '[')
    cand = []
    for q in [q for q in qs if isinstance(q, str)][:3]:
        cand = api('https://api.pexels.com/v1/search?' + urllib.parse.urlencode({'query': q, 'per_page': 8, 'orientation': 'landscape'})).get('photos', [])
        if len(cand) >= 3: break
    if not cand: raise Stop(f'썸네일 배경 사진: Pexels 검색 결과 없음 {qs}')
    pick, _ = lfpack.ask_json(f'''주제 "{topic}" 유튜브 썸네일 배경으로 쓸 사진 3장을 고르세요(번호). 글자가 얹혀도 읽히는 단순한 배경이 좋다.
''' + '\n'.join(f'{i}. {p.get("alt", "")[:100]}' for i, p in enumerate(cand)) + '\nJSON 배열만: [번호, 번호, 번호]', 'thumb-photo-pick', '[')
    pick = [i for i in pick if isinstance(i, int) and 0 <= i < len(cand)][:3] or list(range(min(3, len(cand))))
    d = os.path.join(thumb.VIS, f'{ep}-thumb', 'photo'); os.makedirs(d, exist_ok=True)
    sp = os.path.join(d, 'sources.json'); src = jload(sp, {}) or {}
    for i in dict.fromkeys(pick):
        p = cand[i]; name = f"p_{p['id']}.jpg"
        open(os.path.join(d, name), 'wb').write(urllib.request.urlopen(urllib.request.Request(p['src']['large2x'], headers=UA), timeout=60).read())
        src[name] = {'site': 'Pexels', 'id': p['id'], 'by': p['photographer'], 'url': p['url'], 'alt': p.get('alt', ''),
                     'license': 'Pexels License(무료·상업 이용 가능·출처 표기 의무 없음)', 'query': qs, 'by_tool': 'gen/run.py thumb_photos'}
    jsave(sp, src); print(f'  썸네일 배경 사진 {len(src)}장 ← Pexels {qs[:1]}', flush=True)


def s_meta(ctx):
    """유튜브 포장(gen/yt/meta.py, 커밋 f8a3322): meta.build(편) → 제목·설명·태그·챕터·썸네일 후보·자막 → meta_for_ytlong을 ep/<편>/meta.json으로.
    video = 렌더본(work/video/out/<x>_ds.mp4가 있으면 그것, 없으면 <x>.mp4 — lfrender 출력 이름), missing = voice.json의 missing.
    §5.2 판단 5문항(answers)은 pack 단계(gen/lfpack.answers)가 적는다. 사람이 만든 meta.json은 덮지 않는다."""
    ep = ctx['ep']; need(ep, 'voice.json'); E = ep_dir(ep)
    sys.path.insert(0, os.path.join(HERE, 'yt'))
    import lfrender, meta as ytmeta
    low = lfrender.comp_id(ep).lower()
    mp4 = next((p for p in (os.path.join(VID, 'out', low + '_ds.mp4'), os.path.join(VID, 'out', low + '.mp4')) if os.path.exists(p)), None)
    if not mp4: raise Stop(f'렌더본 work/video/out/{low}.mp4 없음 — render 단계가 안 끝났다')
    mp = os.path.join(E, 'meta.json'); old = jload(mp, {}) or {}
    if old and old.get('made_by') != 'gen/run.py': raise Stop(f'{ep}/meta.json이 사람·다른 도구가 만든 것(made_by={old.get("made_by")}) — 덮지 않음')
    # 예약 칸(옛 규칙)과 research.md를 build 앞에 — meta.context가 칸 item에서 주제 축을, research.md 첫 줄에서 주제를 읽는다
    import lfpack
    d = out_of(ctx); it = (jload(os.path.join(d, 'plan.json'), {}) or {}).get('queue_item') or {}
    try:
        at, how = lfpack.slot(ep, it.get('scope') or '', (jload(os.path.join(d, 'plan.json'), {}) or {}).get('topic') or ep)
        rbad, rinfo = lfpack.research(ep, d, it)
    except RuntimeError as e: raise Stop(str(e))
    print(f'  칸 {at}({how}) · research.md {rinfo} · research_gate 문제 {len(rbad)}', flush=True)
    thumb_photos(ep, (jload(os.path.join(d, 'plan.json'), {}) or {}).get('topic') or ep)
    try: g = ytmeta.build(ep)
    except SystemExit as e: raise Stop(f'meta.build 멈춤: {e}')
    m = dict(old); m.update(g['meta_for_ytlong'])
    m.update(ep=ep, video=mp4.replace(os.sep, '/'), missing=jload(os.path.join(E, 'voice.json'), {}).get('missing', 1),
             made_by='gen/run.py', made_at=now(), meta_gen=os.path.relpath(os.path.join(HERE, 'yt', 'out', ep, 'meta_gen.json'), REPO).replace(os.sep, '/'))
    jsave(mp, m)
    return (f"meta.json ← meta.build: 제목 '{m['title'][:40]}' · 태그 {len(m.get('tags') or [])} · 챕터 {len(m.get('chapters') or [])} · "
            f"5문항 {'있음' if m.get('answers') else '없음(ytlong gate가 막음)'}")


def s_toc(ctx):
    """녹음 전 경쟁 목차 맞대기(10/19 '목차 근거 없는 대본은 녹음 전에 막는다' — lfvoice make가 toc_check를 본다).
    장 이름은 script.md 장 머리(lfvoice·meta 장 이름과 같은 것), 경쟁 표본은 큐 item 검색어로 gen/yt/pair 검색. 문제가 남으면 멈춘다(관문을 낮추지 않음)."""
    import lfpack
    ep = ctx['ep']; E = ep_dir(ep); need(ep, 'script.md'); d = out_of(ctx)
    it = (jload(os.path.join(d, 'plan.json'), {}) or {}).get('queue_item') or {}
    m = {'chapters': [[0, n] for n, _ in lfpack.sections(ep)]}
    try: bad, info, comps = lfpack.toc(ep, it, m)
    except RuntimeError as e: raise Stop(str(e))
    if bad: raise Stop(f'toc_compare.md 관문 문제 {len(bad)} — ' + ' / '.join(bad[:3]) + f' · {info}')
    return f'toc_compare.md toc_check 통과 {info} · LLM {len(lfpack.CALLS)}회'


def s_pack(ctx):
    """ytlong gate가 읽는 묶음을 gen/lfpack이 실제 조사·검사로 만든다: toc_compare.md(경쟁 목차·기대하는 장·끝맺음·우리 목차·비교 3줄) →
    review.md(LLM 심사 3명) → understand_test.md(40·50·60세 1·2차) → meta.json answers(§5.2, 통과 쪽 답일 때만) → bench_check.md → shot_plan.md.
    결과가 나빠도 파일은 적고(미달·안 맞춤) 다음 항목을 계속 만든다 — 막는 것은 upload 단계의 ytlong gate."""
    import lfpack
    ep = ctx['ep']; E = ep_dir(ep); need(ep, 'meta.json'); d = out_of(ctx)
    m = jload(os.path.join(E, 'meta.json'), {}); it = (jload(os.path.join(d, 'plan.json'), {}) or {}).get('queue_item') or {}
    rep, comps = [], []
    def run(name, f, *a):
        try:
            r = f(*a); bad, info = r[0], r[1]
            rep.append(f"{name} {'통과' if not bad else '문제 ' + str(len(bad))} {info}" + (' — ' + ' / '.join(bad[:2]) if bad else ''))
            return r
        except Exception as e:
            rep.append(f'{name} 못 만듦 {type(e).__name__}: {str(e)[:160]}'); return None
    import research_gate
    tp = os.path.join(E, 'toc_compare.md'); chs = [c[1] for c in m.get('chapters') or []]
    if os.path.exists(tp) and os.path.getmtime(tp) >= os.path.getmtime(os.path.join(E, 'script.md')) and lfpack.toc_comps(ep) and not research_gate.toc_check(E, chs):
        comps = lfpack.toc_comps(ep); rep.append(f'toc 그대로(toc 단계가 만든 것, meta 장 이름으로 toc_check 통과) 표본 {len(comps)}')
    else:
        r = run('toc', lfpack.toc, ep, it, m)
        if r: comps = r[2]
    run('review', lfpack.review, ep, m)
    run('understand', lfpack.understand, ep, m)
    run('answers', lfpack.answers, ep, m)
    m = jload(os.path.join(E, 'meta.json'), {})
    run('bench', lfpack.bench, ep, m, it, d)
    if comps: run('shot', lfpack.shot, ep, m, comps, d)
    else: rep.append('shot 못 만듦 — 경쟁 장 목록(toc) 없음')
    for l in rep: print('  ' + l[:400], flush=True)
    return ' | '.join(x[:120] for x in rep) + f' · LLM {len(lfpack.CALLS)}회'


def s_upload(ctx):
    """기존 부품 그대로: ytlong.py gate <ep폴더> → 통과면 ytlong.py up <ep폴더>(같은 관문을 다시 보고 ytupload.service로 올림, uploads.jsonl 기록)
    → optimize.link(편 이름 ↔ videoId) → meta.apply_after_upload(편, videoId, really=True)(재생목록·자막·현지화 — gen/yt/meta.py).
    --dry: 관문만 보고 올리지 않으며, apply_after_upload는 호출 목록만 찍는다(really=False)."""
    need(ctx['ep'], 'meta.json')
    E = ep_dir(ctx['ep'])
    code, tail = sh([os.path.join(WORK, 'ytlong.py'), 'gate', E], ok=(0, 1, 2, 3))
    if code: raise Stop('업로드 관문(ytlong gate) 거부 — ' + tail.replace('\n', ' | ')[-400:])
    sys.path.insert(0, os.path.join(HERE, 'yt')); import meta as ytmeta
    if ctx.get('dry'):
        ytmeta.apply_after_upload(ctx['ep'], '(dry-run)', really=False)
        raise Stop('--dry: 관문 통과까지만 — 올리지 않음')
    sh([os.path.join(WORK, 'ytlong.py'), 'up', E])
    rec = [json.loads(l) for l in open(UPL, encoding='utf-8') if l.strip().startswith('{')]
    vid = next((r['videoId'] for r in reversed(rec) if r.get('ep') == ctx['ep'] and r.get('videoId')), None)
    if not vid: raise Stop('ytlong up 뒤 uploads.jsonl에 이 편 videoId가 없음 — 올라갔는지 확인 필요')
    import optimize; optimize.link('longform_script', ctx['ep'], vid)
    try: ytmeta.apply_after_upload(ctx['ep'], vid, really=True)
    except Exception as e: print(f'  apply_after_upload 실패(업로드는 됨): {type(e).__name__}: {str(e)[:200]}', flush=True)
    return f'업로드 끝 {vid} · 올린 뒤 호출(meta.apply_after_upload) 함'


def new_ep_name(taken=()):
    """새 편 이름 G-<월일>, 같은 날 이미 있으면 G-<월일>2, 3 … (lfrender 출력 이름 [a-z]숫자.mp4 꼴을 지키려고 글자 대신 숫자)"""
    base = 'G-' + datetime.datetime.now(KST).strftime('%m%d'); ep = base; k = 2
    while os.path.exists(ep_dir(ep)) or ep in taken: ep = f'{base}{k}'; k += 1
    return ep


def reserve_left(st):
    """비축 대본 중 아직 녹음 안 한 편(ep/<편>/voice.json 없음·지금 만드는 편 아님)."""
    cur = (st.get('cur') or {}).get('ep')
    return [r for r in st.get('reserve') or [] if r['ep'] != cur and not os.path.exists(os.path.join(ep_dir(r['ep']), 'voice.json'))
            and os.path.exists(os.path.join(ep_dir(r['ep']), 'script.md.edit.json'))]


def s_reserve(ctx):
    """CUTOVER B37 대본 비축 — 옛 youtube-loop·video-producer SKILL 순서 그대로: '대본 비축은 늘 2편 이상 유지한다' ·
    '모자라면 다음 회차 첫 일이 비축분 만들기' · '무료 TTS 한 창에 1편분을 녹음한다'(녹음은 본편만, 비축은 대본까지).
    같은 부품 topics → plan → script → export(관문·편집 서명 그대로)를 따로 연 편에 돌리고 state/run.json reserve에 적는다.
    새 편(인자 없이 실행)은 비축분이 있으면 그 편을 screen부터 잇는다(main)."""
    st = ctx['st']; st['reserve'] = reserve_left(st); made = []
    while len(st['reserve']) < RESERVE_MIN:
        sub = {'ep': new_ep_name({r['ep'] for r in st['reserve']} | {ctx['ep']}), 'vid': None, 'out': None, 'dry': ctx.get('dry')}
        for f in (s_topics, s_plan, s_script, s_export):
            try: print(f'  비축 {sub["ep"]} {f.__name__[2:]}: {f(sub)[:160]}', flush=True)
            except (Stop, gemini.Exhausted): raise
            except Exception as e: raise Stop(f'비축 {sub["ep"]} {f.__name__[2:]} 오류 {type(e).__name__}: {str(e)[:200]}')   # 되먹임 단계처럼 본편은 계속
        st['reserve'].append({'ep': sub['ep'], 'vid': sub['vid'], 'out': os.path.relpath(sub['out'], REPO), 'at': now()}); jsave(RUNSTATE, st)
        made.append(sub['ep'])
    return f"대본 비축 {len(st['reserve'])}편(최소 {RESERVE_MIN})" + (f" · 새로 {', '.join(made)}" if made else ' — 충분')


STEPS = [('learn', s_learn, '공개 48시간 지난 편 + 생성 편 지속 곡선 → 문장·규칙 후보(하루 한 번)'),
         ('optimize', s_optimize, 'OPRO 대본 지시문: 실측 record → 사후확률 판정 → 새 후보(gen/optimize.py, 하루 한 번)'),
         ('reserve', s_reserve, '대본 비축 2편(옛 SKILL "모자라면 다음 회차 첫 일", CUTOVER B37): 모자라면 topics→plan→script→export를 새 편에(하루 한 번)'),
         ('topics', s_topics, '경쟁 아웃라이어 검색 → 주제 큐'),
         ('plan', s_plan, '기획 TEA 장면 계획·스토리보드(gen/plan.py)'),
         ('script', s_script, '대본 TEA 해설 + 관문 재작성 루프(gen/script.py·fix.py)'),
         ('export', s_export, '관문 통과 대본을 ep/<편>/로(gen/fix.py export)'),
         ('screen', s_screen, '화면 props·컴포지션(gen/screen.py) + 화면 글자(편집 확인용)'),
         ('toc', s_toc, '경쟁 목차 맞대기 gen/lfpack.toc → toc_compare.md(lfvoice make가 녹음 전에 요구)'),
         ('voice', s_voice, '목소리 lfvoice(편집 서명 관문)'),
         ('render', s_render, '목소리 길이로 다시 맞춤 → 렌더 lfrender(관문·렌더본 화면 관문)'),
         ('viewer', s_viewer, '완성본 기계 시청 viewer.py'),
         ('meta', s_meta, '예약 칸(옛 규칙 gen/lfpack.slot) + research.md → 유튜브 포장 gen/yt/meta.py build → ep/<편>/meta.json'),
         ('pack', s_pack, 'gate 묶음 gen/lfpack: toc·review·understand·answers(§5.2)·bench·shot'),
         ('upload', s_upload, '업로드 ytlong gate → up(ytupload) → optimize.link → meta.apply_after_upload(live만 really)')]
NAMES = [n for n, _, _ in STEPS]


def show_state():
    st = jload(RUNSTATE, {}) or {}
    print(json.dumps(st, ensure_ascii=False, indent=1))
    import second_opinion as so, viewer
    print('Gemini 하루 한도 기록(gen/state/gemini_quota.json):')
    for l in gemini.status(list(dict.fromkeys(so.MODELS + viewer.MODELS))): print('  ' + l)


def main(a):
    def opt(k):
        return a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else None
    if '--steps' in a:
        for n, f, d in STEPS: print(f'{n:8} {d}' + (('\n         ' + ' '.join(f.__doc__.split())) if f.__doc__ else ''))
        return 0
    if '--state' in a: show_state(); return 0
    st = jload(RUNSTATE, {}) or {}; st.setdefault('daily', {})
    cur = st.get('cur') or {}
    resume = bool(cur.get('next') and not opt('--from') and not opt('--only')
                  and (not opt('--ep') or opt('--ep') == cur.get('ep')) and (not opt('--vid') or opt('--vid') == cur.get('vid')))
    if resume:
        ep, vid, start = cur['ep'], cur.get('vid'), cur['next']
        out = os.path.join(REPO, cur['out']) if cur.get('out') else None
        print(f"이어 하기: {ep} — 지난번 {cur.get('stopped_at') or start} 단계에서 멈춤({(cur.get('reason') or '')[:120]}) → {start}부터")
    else:
        ep = opt('--ep'); vid = opt('--vid'); start = opt('--from'); out = None
        rs = reserve_left(st) if not (ep or vid or start) else []
        if rs:   # 비축 대본(B37)이 있으면 새 주제 대신 가장 오래된 비축 편을 screen부터 잇는다
            r = rs[0]; st['reserve'] = [x for x in st.get('reserve') or [] if x['ep'] != r['ep']]
            ep, vid, start, out = r['ep'], r['vid'], 'screen', os.path.join(REPO, r['out'])
            print(f"비축 대본 {ep}({r['at']}) → screen부터")
        elif not ep:
            ep = cur['ep'] if (cur.get('ep') and cur.get('vid') == vid and vid and os.path.exists(ep_dir(cur['ep']))) else new_ep_name()
        if start and cur.get('ep') == ep and cur.get('out'): out = os.path.join(REPO, cur['out']); vid = vid or cur.get('vid')
    if opt('--only'): todo = [opt('--only')]
    else:
        todo = NAMES[NAMES.index(start):] if start else list(NAMES)
        todo = [n for n in DAILY if n not in todo] + todo            # 되먹임은 이어 하기·중간 시작이어도 하루 한 번은 돈다
    if opt('--to'):
        if opt('--to') not in todo: print(f'--to {opt("--to")}: 이 편은 이미 그 단계를 지났다(다음 단계 {start})'); todo = [n for n in todo if n in DAILY]
        else: todo = todo[:todo.index(opt('--to')) + 1]
    ctx, done = {'ep': ep, 'vid': vid, 'out': out, 'dry': '--dry' in a, 'st': st}, []

    def save_cur(nxt, stopped=None, reason=None):
        st['cur'] = {'ep': ep, 'vid': ctx.get('vid'), 'out': os.path.relpath(ctx['out'], REPO) if ctx.get('out') else None,
                     'next': nxt, 'stopped_at': stopped, 'reason': reason, 'at': now()}
        jsave(RUNSTATE, st)

    for n in todo:
        if n in DAILY and not opt('--only') and st['daily'].get(n) == today():
            print(f'[{n}] 오늘({today()}) 이미 함 — 건너뜀'); continue
        f = dict((x, y) for x, y, _ in STEPS)[n]
        try: msg = f(ctx)
        except (Stop, gemini.Exhausted) as e:
            quota = isinstance(e, gemini.Exhausted)
            why = ('Gemini 하루 한도 — ' if quota else '') + str(e)
            if n in DAILY and not opt('--only'):   # 되먹임이 막혀도 편 만들기는 계속(하루 표시는 안 남겨 다음 실행이 다시 함)
                print(f'[{n}] 멈춤(편 만들기는 계속): {why[:300]}'); continue
            print(f'[{n}] 멈춤: {why}')
            if n not in DAILY: save_cur(n, n, why)
            print(f'요약: {ep} — {" → ".join(done) or "시작 전"} 까지 됨, {n} 단계에서 멈춤 · 다음 실행은 {n}부터 이어 감')
            return 2
        except Exception as e:
            print(f'[{n}] 오류: {type(e).__name__}: {str(e)[:300]}')
            if n not in DAILY: save_cur(n, n, f'{type(e).__name__}: {str(e)[:300]}')
            print(f'요약: {ep} — {n} 단계에서 예상 못 한 오류로 멈춤')
            return 1
        print(f'[{n}] {msg}', flush=True); done.append(n)
        if n in DAILY: st['daily'][n] = today(); jsave(RUNSTATE, st)
        elif n == 'upload':
            st.setdefault('history', []).append({'ep': ep, 'vid': ctx.get('vid'), 'at': now()}); st['cur'] = {}; jsave(RUNSTATE, st)
        else:
            i = NAMES.index(n); save_cur(NAMES[i + 1] if i + 1 < len(NAMES) else None)
    print(f'요약: {ep} — {" → ".join(done) or "(할 단계 없음)"} 끝' + (f" · 다음 실행은 {st['cur']['next']}부터" if (st.get('cur') or {}).get('next') else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
