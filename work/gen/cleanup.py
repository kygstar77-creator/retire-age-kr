# 디스크 정리 — 다시 만들 수 있는 것만 지운다(2026-12-03 사장님 "필요없는 저장파일들은 주기적으로 삭제해야 용량이 꽉 안 차").
#   py -3.12 work/gen/cleanup.py          # 시험: 지울 목록과 크기만
#   py -3.12 work/gen/cleanup.py --live   # 실제로 지움 → state/cleanup_<날짜>.json
# 12/3 실측: C: 511GB 중 여유 7.6GB. 큰 덩어리 = Temp remotion 묶음 5.7GB(렌더 끝나도 남음)·Temp 옛 병합 사본 4.5GB·
#   work/video/out 시험 렌더 7GB·research 영상.
# 지우는 규칙(전부 '다시 만들 수 있음'):
#   ① Temp remotion-webpack-bundle-*·remotion-v*-assets*: 렌더가 돌고 있으면 24시간, 아니면 6시간 지난 것(렌더마다 새로 만든다)
#   ② Temp codexllm_*: 1시간 지난 것(codexllm.ask가 쓰고 버린 빈 폴더)
#   ③ Temp dispmerge*: 2일 지났고 HEAD가 원격에 이미 있는 것(병합용 사본, 고친 것 없음 확인 후)
#   ④ work/video/out 영상: git에 안 올린 것만 — 시험 이름(old_·_dsl·_cNN·test·try)·조각(_part_)은 6시간, 최종본 _ds가 있는 중간본은 12시간, 나머지는 14일
#   ⑤ work/gen/out·work/research 영상·소리(mp4·webm·mov·wav·m4a): git에 안 올린 것, 21일 지난 것
#   ⑥ work/video/public/bg 영상(스톡·잘라 쓴 클립): git에 안 올린 것, 파일과 그 폴더가 모두 21일 지난 것
# 절대 안 지움: git에 올린 파일, 글·설정(json·txt·md·py), 키, _boss_*, ~/Downloads, .claude·.codex·huggingface(사장님 자료·모델).
import datetime, glob, json, os, re, shutil, subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
TEMP = os.environ.get('TEMP') or os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Temp')
LIVE = '--live' in sys.argv
NOW = time.time(); H = 3600; D = 86400
MEDIA = ('.mp4', '.webm', '.mov', '.wav', '.m4a', '.mkv')
TRY = re.compile(r'(^old_|_dsl|_c\d\d|test|try)', re.I)
PART = re.compile(r'_part_\d+-\d+\.', re.I)   # 쇼츠 조각 렌더(합친 뒤 안 씀)


def size(p):
    if os.path.isfile(p): return os.path.getsize(p)
    t = 0
    for r, _, fs in os.walk(p):
        for f in fs:
            try: t += os.path.getsize(os.path.join(r, f))
            except OSError: pass
    return t


def age(p):
    """폴더면 안의 가장 최근 수정 시각 기준(쓰는 중인 폴더를 오래됐다고 보지 않게)."""
    m = os.path.getmtime(p)
    if os.path.isdir(p):
        for r, ds, fs in os.walk(p):
            if '.git' in ds: ds.remove('.git')   # git status만 해도 .git/index가 갱신돼 '방금 씀'으로 보인다
            for f in fs:
                try: m = max(m, os.path.getmtime(os.path.join(r, f)))
                except OSError: pass
    return NOW - m


def rendering():
    try:
        out = subprocess.run(['powershell', '-NoProfile', '-Command',
                              "Get-CimInstance Win32_Process -Filter \"Name='node.exe'\" | % CommandLine"],
                             capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60).stdout
        return 'remotion' in out
    except Exception:
        return True   # 모르면 렌더 중으로 본다(덜 지우는 쪽)


def tracked():
    r = subprocess.run(['git', 'ls-files', '-z', 'work/video/out', 'work/gen/out', 'work/research', 'work/video/public/bg'], cwd=REPO,
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode != 0: raise SystemExit('git ls-files 실패 — 아무것도 안 지움')
    return {os.path.normcase(os.path.join(REPO, p)) for p in r.stdout.split('\0') if p}


def pushed(d):
    r = subprocess.run(['git', 'branch', '-r', '--contains', 'HEAD'], cwd=d, capture_output=True, text=True)
    s = subprocess.run(['git', 'status', '--porcelain'], cwd=d, capture_output=True, text=True)
    return r.returncode == 0 and r.stdout.strip() and s.returncode == 0 and not s.stdout.strip()


def candidates():
    busy = rendering()
    lim = 24 * H if busy else 6 * H
    for pat in ('remotion-webpack-bundle-*', 'remotion-v*-assets*'):
        for p in glob.glob(os.path.join(TEMP, pat)):
            if age(p) > lim: yield '① remotion 임시', p
    for p in glob.glob(os.path.join(TEMP, 'codexllm_*')):
        if age(p) > H: yield '② codex 빈 폴더', p
    for p in glob.glob(os.path.join(TEMP, 'dispmerge*')):   # 본 저장소의 git worktree(.git이 파일)
        if os.path.exists(os.path.join(p, '.git')) and age(p) > 2 * D and pushed(p): yield '③ 병합 사본', p
    tr = tracked()
    vo = os.path.join(REPO, 'work', 'video', 'out')
    for p in glob.glob(os.path.join(vo, '*')):
        if not p.lower().endswith(MEDIA) or os.path.normcase(p) in tr: continue
        n = os.path.basename(p)
        # 12/4 사장님 "그저께부터 엄청 쌓았잖아": 시험 렌더·쇼츠 조각은 6시간, 최종본(_ds)이 있는 중간본은 12시간
        if TRY.search(n) or PART.search(n): lim = 6 * H
        elif os.path.exists(re.sub(r'(\.\w+)$', r'_ds\1', p)) and not n.endswith('_ds.mp4'): lim = 12 * H
        else: lim = 14 * D
        if age(p) > lim: yield '④ 렌더 영상', p
    for base in (os.path.join(REPO, 'work', 'gen', 'out'), os.path.join(REPO, 'work', 'research')):
        for r, _, fs in os.walk(base):
            for f in fs:
                p = os.path.join(r, f)
                if f.lower().endswith(MEDIA) and os.path.normcase(p) not in tr and age(p) > 21 * D:
                    yield '⑤ 옛 영상·소리', p
    # ⑥ 12/17 사장님 "쓸데없이 저장해놓는 거 주기적으로 지워": 화면 재료 public/bg(스톡·잘라 쓴 클립 6.8GB, 전부 git 밖)
    #   편마다 폴더에 복사해 쓰므로, 파일과 그 폴더가 모두 21일 넘게 안 쓰인 것만(만드는 중인 편 폴더는 안 건드림)
    bg = os.path.join(REPO, 'work', 'video', 'public', 'bg')
    for r, _, fs in os.walk(bg):
        if not any(f.lower().endswith(MEDIA) for f in fs) or age(r) <= 21 * D: continue
        for f in fs:
            p = os.path.join(r, f)
            if f.lower().endswith(MEDIA) and os.path.normcase(p) not in tr and age(p) > 21 * D:
                yield '⑥ 옛 화면 재료', p


def main():
    free0 = shutil.disk_usage(REPO).free
    got = {}; done = []; fail = []
    for rule, p in candidates():
        if '_boss_' in p or os.path.normcase(os.path.expanduser('~/Downloads')) in os.path.normcase(p): continue
        b = size(p); got.setdefault(rule, [0, 0]); got[rule][0] += 1; got[rule][1] += b
        if LIVE:
            try:
                if rule.startswith('③') and os.path.isfile(os.path.join(p, '.git')):
                    # worktree는 git으로 뗀다(--force 없이: 고친 게 있으면 git이 거부한다)
                    r = subprocess.run(['git', 'worktree', 'remove', p], cwd=REPO, capture_output=True, text=True)
                    if r.returncode != 0: raise RuntimeError(r.stderr.strip()[:120])
                    subprocess.run(['git', 'worktree', 'prune'], cwd=REPO, capture_output=True)
                else:
                    shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
                done.append(p)
            except Exception as e:
                fail.append(f'{p}: {type(e).__name__}')   # 쓰는 중이면 다음에
    free1 = shutil.disk_usage(REPO).free
    for k in sorted(got): print(f'{k:12} {got[k][0]:5}개 {got[k][1] / 1e9:6.2f}GB')
    tot = sum(v[1] for v in got.values()) / 1e9
    print(f"{'지움' if LIVE else '지울 것(시험)'} {tot:.2f}GB · 여유 {free0 / 1e9:.1f}GB → {free1 / 1e9:.1f}GB · 실패 {len(fail)}")
    if LIVE:
        os.makedirs(os.path.join(HERE, 'state'), exist_ok=True)
        day = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).strftime('%Y-%m-%d')
        json.dump({'free_before_gb': round(free0 / 1e9, 1), 'free_after_gb': round(free1 / 1e9, 1),
                   'rules': {k: {'n': v[0], 'gb': round(v[1] / 1e9, 2)} for k, v in got.items()},
                   'deleted': done, 'failed': fail},
                  open(os.path.join(HERE, 'state', f'cleanup_{day}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # 여유가 20GB 밑이면 막힘(1) — daily/watch 보고에 그대로 보인다
    return 1 if free1 < 20e9 else 0


if __name__ == '__main__':
    sys.exit(main())
