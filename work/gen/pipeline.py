# 롱폼 한 편 전 과정(주제 → 업로드 직전) 한 명령 — 순서·상태·재시도(2026-12-02).
#   py -3.12 work/gen/pipeline.py [--vid 큐videoId] [--out gen/out/<폴더>] [--ep G-1203] [--stop-at 단계] [--scenes 1,2] [--vfix 2] [--critic code2video|tea]
#                                 [--ep-root 폴더] [--vid-root 폴더]     # 시험용: 편 폴더·props를 다른 곳에(공용 work/video·ep를 안 건드림)
#   단계: topic → plan → script → screen → ep → voice → props → gates → render → viewer → upload_gate (업로드 자체는 하지 않는다)
#
# 출처 — 전 과정 구성은 MoneyPrinterTurbo(harry0703, MIT, work/gen/moneyprinterturbo/SOURCE.txt) app/services/task.py를 옮김:
#   단계 나눔·순서  task.py _run_pipeline: script → terms → audio → subtitle → materials → final videos(단계마다 함수 하나)
#   중간에서 멈춤   task.py stop_at('script'|'terms'|'audio'|'subtitle'|'materials'|'video', 기본 'video') → 우리 --stop-at(기본 upload_gate)
#   상태 저장       state.py update_task(task_id, state, progress, **kwargs) · task.py _mark_task_failed(state=FAILED, failed_stage, error)
#                   → 우리 out/<편>/pipeline_state.json {state, progress, stage, failed_stage, error, steps{}}
#   결과물 자리     utils.task_dir(task_id) 아래 audio.mp3·subtitle.srt·final-1.mp4 → 우리 gen/out/<편>/ 아래
#   재시도          llm.py generate_script·generate_terms: _max_retries = 5, for i in range(_max_retries) — 실패하면 바로 다시
#                   → LLM 부르기 재시도는 각 단계 안(plan.llm 3바퀴·viewer.ask 모델 넘김), 장면 오류 재시도는 TEA 방식(screen.py MAX_RETRIES 5)
#   (MoneyPrinterTurbo 줄 번호는 WebFetch 요약이 손으로 센 값이라 적지 않는다 — 함수 이름으로만 가리킴, 커밋 7248b48)
# 이어 하기는 MoneyPrinterTurbo에 없다(시작할 때 칸을 지움) — TEA generate_video.py:496-499(장면 계획 파일 있으면 다시 안 만듦)·:568(succ_rendered.txt 장면 건너뜀)을 따랐다.
# 새로 정한 것: 우리 기존 부품(lfvoice·lfrender·renderlock·viewer·ytlong)을 단계에 끼운 자리, 진행률 = 끝난 단계 수 비율.
# 지키는 것: 관문은 끄거나 돌아가지 않는다 — lfrender.gates가 거부하면(편집 도장·목소리 등) 거기서 멈춘다. 도장은 편집자 몫(이 파일은 찍지 않음). 업로드는 부르지 않는다.
import datetime, json, os, shutil, subprocess, sys, time, traceback
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE); REPO = os.path.dirname(WORK)
sys.path.insert(0, WORK); sys.path.insert(0, HERE)   # gen 먼저 — work/selfcheck.py(다른 파일)와 이름이 같다
os.environ.setdefault('GEN_LLM', 'gemini')   # plan.llm: claude.exe 헤드리스 로그인 만료(12/2) — Gemini만
EPS = os.path.join(WORK, 'research', 'longform', 'ep')
VID = os.path.join(WORK, 'video')
KST = datetime.timezone(datetime.timedelta(hours=9))
PY = sys.executable
BUSY = 75


class Stop(Exception):
    """사람 말로 된 멈춤 이유(MoneyPrinterTurbo _mark_task_failed의 error 자리)."""


def now(): return datetime.datetime.now(KST).strftime('%Y-%m-%d %H:%M:%S')


# ───────── 상태(MoneyPrinterTurbo state.update_task 꼴, 파일 하나) ─────────
class State:
    def __init__(self, path, task):
        self.path = path
        self.d = json.load(open(path, encoding='utf-8')) if os.path.exists(path) else {'task_id': task, 'steps': {}}

    def update(self, **kw):
        self.d.update(kw); self.d['updated'] = now()
        if 'progress' in self.d: self.d['progress'] = min(100, int(self.d['progress']))   # state.py: progress 100 상한
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        tmp = self.path + '.tmp'; json.dump(self.d, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(tmp, self.path)

    def step(self, name, status, msg=''):
        self.d['steps'][name] = {'status': status, 'at': now(), 'msg': msg}; self.update()


def sh(args, ok=(0,), cwd=REPO, tries=3):
    """기존 부품 부르기. 종료코드 75(렌더 바쁨)면 기다렸다 다시(renderlock 규칙)."""
    for t in range(tries):
        r = subprocess.run([PY] + args, cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')
        if r.returncode == BUSY and BUSY not in ok:
            print(f'  {os.path.basename(args[0])} 바쁨(75) — {t + 1}/{tries} 다시', flush=True); time.sleep(60); continue
        out = '\n'.join(((r.stdout or '') + '\n' + (r.stderr or '')).strip().splitlines()[-12:])
        if r.returncode not in ok: raise Stop(f'{os.path.basename(args[0])} 종료코드 {r.returncode} — {out[-600:]}')
        return r.returncode, out
    raise Stop(f'{os.path.basename(args[0])}: 렌더 줄 {tries}번 모두 바쁨(75) — 다음 회차에')


# ───────── 단계 ─────────
def s_topic(c):
    import plan
    if c.get('out') and os.path.exists(os.path.join(c['out'], 'plan.json')):
        it = json.load(open(os.path.join(c['out'], 'plan.json'), encoding='utf-8'))['queue_item']
    else:
        it = plan.pick(c.get('vid')); c['out'] = plan.out_dir(it)
    c['item'] = it
    return f"[{it.get('scope')}] {it.get('clicked_title', '')[:50]} → {os.path.relpath(c['out'], REPO)}"


def s_plan(c):
    import plan
    if os.path.exists(os.path.join(c['out'], 'storyboard.json')): return 'storyboard.json 있음 — 다시 안 만듦(TEA generate_video.py:496-499 방식)'
    p = plan.make_plan(c['item'], c['out']); plan.make_storyboards(p, c['out'])
    return f"장면 {len(p['scenes'])}개 · LLM {len(plan.CALLS)}회"


def s_script(c):
    import script
    if os.path.exists(os.path.join(c['out'], 'script.md')): return 'script.md 있음 — 다시 안 만듦'
    secs = script.make_script(c['out'])
    return f"script.md {len(secs)}장"


def s_screen(c):
    import screen
    res = screen.make_screen(c['out'], c.get('scenes'), ep=c['ep_dir'] if os.path.exists(os.path.join(c['ep_dir'], 'voice.json')) else None, vfix=c['vfix'], critic=c['critic'])
    bad = [r for r in res if not os.path.exists(os.path.join(c['out'], 'screen', f"scene{r['n']}", 'succ_rendered.txt'))]
    summ = ' · '.join(f"장면{r['n']} {r.get('comp', '')} v{r.get('final_v', '?')} {r.get('vfix') or ''}{(' 멈춤: ' + r['stopped'][:80]) if r.get('stopped') else ''}{(' 남은 지적 ' + str(len(r['unresolved'])) + '개') if r.get('unresolved') else ''}" for r in res)
    c['screen'] = res
    if bad: raise Stop(f'화면 통과 못 한 장면 {[r["n"] for r in bad]} — {summ}')
    return summ


def s_ep(c):
    """편 폴더(형식: research/longform/ep/X-1 — script.md·tts.json·voice.json·meta.json·screen_text.txt). script.md를 옮긴다. 이미 있고 다르면 덮지 않는다(편집본 보호)."""
    d = c['ep_dir']; os.makedirs(d, exist_ok=True)
    src, dst = os.path.join(c['out'], 'script.md'), os.path.join(d, 'script.md')
    if os.path.exists(dst) and open(dst, encoding='utf-8').read() != open(src, encoding='utf-8').read():
        return f'{dst} 이미 있고 생성본과 다름 — 편집본으로 보고 그대로 둠'
    shutil.copyfile(src, dst)
    json.dump({'gen_out': os.path.relpath(c['out'], REPO).replace(os.sep, '/'), 'at': now()}, open(os.path.join(d, 'gen_source.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    return f'{os.path.relpath(d, REPO)} ← script.md'


def s_voice(c):
    """기존 부품 lfvoice.py make·check(run.py s_voice와 같은 명령). tts.json(목소리 잠금, lfvoice 규칙 1)을 만드는 단계는 아직 없다."""
    d = c['ep_dir']
    if os.path.exists(os.path.join(d, 'voice.json')): return 'voice.json 있음'
    if not os.path.exists(os.path.join(d, 'tts.json')):
        c['voice_missing'] = True
        sig = '' if os.path.exists(os.path.join(d, 'script.md.edit.json')) else ' · script.md 편집 서명(script.md.edit.json)도 없음 — lfvoice make가 서명 없이는 녹음 안 함'
        return '건너뜀 — tts.json 없음(목소리 잠금 파일을 만드는 단계 없음)' + sig + '. 화면은 미리보기 길이(실측 초/글자)·무음으로 이어 가고 관문이 목소리를 막는다'
    sh([os.path.join(WORK, 'lfvoice.py'), 'make', d]); sh([os.path.join(WORK, 'lfvoice.py'), 'check', d])
    return 'voice.json 만듦·check 통과'


def s_props(c):
    """장면별 통과 props를 한 편으로 이어 <vid>/<편 소문자>.json(lfrender.props_path). voice.json이 생겼으면 screen을 다시 돌려 줄 길이를 맞춘다."""
    import screen, lfrender
    cid, P, ns = screen.assemble(c['out'])
    P['gen_from'] = {'comp': cid, 'scenes': ns, 'out': os.path.relpath(c['out'], REPO).replace(os.sep, '/')}
    os.makedirs(c['vid_root'], exist_ok=True)
    pp = lfrender.props_path(c['ep_dir'], c['vid_root'])
    json.dump(P, open(pp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    c['comp_base'] = cid
    return f"{os.path.relpath(pp, REPO)} ← 장면 {ns} (그리는 틀 {cid}, {sum(s['frames'] for s in P['scenes']) / 30:.0f}초)"


def s_gates(c):
    """lfrender 렌더 전 관문 그대로(화면 글자 편집 도장·누적 막대·로고·목소리). 거부면 멈춘다 — 도장은 편집자가 screen_text.txt를 보고 찍는다."""
    import lfrender
    ok, out = lfrender.gates(c['ep_dir'], c['vid_root'])
    c['gate_lines'] = out
    if not ok: raise Stop('렌더 전 관문 거부 — ' + ' | '.join(out))
    return ' | '.join(out)


def s_render(c):
    """기존 부품 lfrender.py render(관문 + renderlock + 렌더본 화면 관문). 컴포지션 <편>은 Root.tsx에 등록돼 있어야 한다."""
    import lfrender
    cid = lfrender.comp_id(c['ep_dir'])
    if os.path.abspath(c['vid_root']) != os.path.abspath(VID): raise Stop('시험 모드(--vid-root) — 본편 렌더는 work/video에서만')
    if f'id="{cid}"' not in open(os.path.join(VID, 'src', 'Root.tsx'), encoding='utf-8').read():
        raise Stop(f'컴포지션 {cid} 미등록 — {c.get("comp_base")}.tsx를 {cid}.tsx로 옮기고 Root.tsx 등록(PD 몫, 이 파일은 Root를 고치지 않음)')
    sh([os.path.join(WORK, 'lfrender.py'), 'render', c['ep_dir']])
    return '렌더·화면 관문 통과'


def s_viewer(c):
    code, out = sh([os.path.join(WORK, 'viewer.py'), os.path.basename(c['ep_dir'])], ok=(0, 1, 3, 75))
    if code == 3: raise Stop('기계 시청: 제미나이 한도가 다 막힘 — 다음 회차로')
    if code == 75: raise Stop('기계 시청: 렌더 중인 영상이라 기다림')
    first = next((l for l in out.splitlines() if 'VIEWER' in l), out.splitlines()[-1] if out else '')
    if '고칠 것' in first: raise Stop('기계 시청 결과 ' + first)
    return first or '기계 시청 끝'


def s_upload_gate(c):
    """ytlong.py gate만(업로드 'up'은 부르지 않는다)."""
    if not os.path.exists(os.path.join(c['ep_dir'], 'meta.json')): raise Stop('meta.json 없음 — 제목·설명·공개 시각을 정하는 단계가 아직 없다')
    sh([os.path.join(WORK, 'ytlong.py'), 'gate', c['ep_dir']])
    return '업로드 관문 통과 — 여기서 멈춤(업로드는 사람/정해진 루틴)'


STEPS = [('topic', s_topic), ('plan', s_plan), ('script', s_script), ('screen', s_screen), ('ep', s_ep), ('voice', s_voice),
         ('props', s_props), ('gates', s_gates), ('render', s_render), ('viewer', s_viewer), ('upload_gate', s_upload_gate)]


def run_pipeline(vid=None, out=None, ep=None, stop_at='upload_gate', start='topic', scenes=None, vfix=2, ep_root=EPS, vid_root=VID, critic='code2video'):
    """run.py에 붙일 함수. 끝나면 (상태 dict). 상태는 <out>/pipeline_state.json에도 남는다."""
    ep = ep or 'G-' + datetime.datetime.now(KST).strftime('%m%d')
    c = {'vid': vid, 'out': os.path.abspath(out) if out else None, 'scenes': scenes, 'vfix': vfix, 'critic': critic,
         'ep_dir': os.path.join(os.path.abspath(ep_root), ep), 'vid_root': os.path.abspath(vid_root)}
    names = [n for n, _ in STEPS]
    todo = names[names.index(start): names.index(stop_at) + 1]
    if 'topic' not in todo: s_topic(c)   # 폴더·주제는 늘 알아야 한다
    st = State(os.path.join(c['out'] or os.path.join(HERE, 'out', '_pending'), 'pipeline_state.json'), ep)
    st.update(ep=ep, ep_dir=c['ep_dir'], state='processing', progress=0, stage=None, failed_stage=None, error=None, stop_at=stop_at)
    for i, (n, f) in enumerate(STEPS):
        if n not in todo: continue
        st.update(stage=n)
        try:
            msg = f(c)
            if n == 'topic' and c['out'] and os.path.dirname(st.path) != c['out']:   # 주제가 정해져 폴더가 생기면 상태 파일을 그 폴더로
                old = st.d; st = State(os.path.join(c['out'], 'pipeline_state.json'), ep); st.d.update({k: v for k, v in old.items() if k != 'steps'}); st.d['steps'].update(old['steps'])
        except Stop as e:
            st.step(n, 'stopped', str(e)); st.update(state='stopped', failed_stage=n, error=str(e))
            print(f'[{n}] 멈춤: {e}'); return st.d
        except Exception as e:
            st.step(n, 'failed', f'{type(e).__name__}: {e}'); st.update(state='failed', failed_stage=n, error=f'{type(e).__name__}: {str(e)[:500]}', trace=traceback.format_exc()[-1500:])
            print(f'[{n}] 오류: {type(e).__name__}: {str(e)[:300]}'); return st.d
        st.step(n, 'done', msg); st.update(progress=100 * (names.index(n) + 1) / len(names))
        print(f'[{n}] {msg}', flush=True)
    st.update(state='complete' if stop_at == 'upload_gate' else 'stopped_at', stage=stop_at)
    return st.d


def main(a):
    def opt(k, d=None): return a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else d
    r = run_pipeline(vid=opt('--vid'), out=opt('--out'), ep=opt('--ep'), stop_at=opt('--stop-at', 'upload_gate'), start=opt('--from', 'topic'),
                     scenes=[int(x) for x in opt('--scenes').split(',')] if opt('--scenes') else None, vfix=int(opt('--vfix', 2)), critic=opt('--critic', 'code2video'),
                     ep_root=opt('--ep-root', EPS), vid_root=opt('--vid-root', VID))
    done = [k for k, v in r['steps'].items() if v['status'] == 'done']
    print(f"요약: {r['ep']} — {' → '.join(done) or '시작 전'} · 상태 {r['state']}" + (f" · {r['failed_stage']}에서 멈춤" if r.get('failed_stage') else ''))
    return {'complete': 0, 'stopped_at': 0, 'stopped': 2}.get(r['state'], 1)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
