# Codex CLI 헤드리스(ChatGPT 유료 구독 로그인) — 생성기 LLM 첫 순서.
# 2026-12-03 사장님 "gpt도 지금 유료잖아": 이 PC의 Codex 앱이 ChatGPT로 로그인돼 있다(`codex login status` = Logged in using ChatGPT).
#   `codex exec`는 claude -p와 같은 무인 호출이다. API 키는 쓰지 않는다(auth.json의 키는 비어 있음). 구독 한도 안에서 돈다.
# 순서: codex → (기존) claude.exe → Gemini. 실패·한도 문구가 한 번 나오면 이 실행 안에서는 다시 부르지 않고 다음 엔진으로 넘긴다.
#   py -3.12 work/gen/codexllm.py "질문"     # 한 번 시험
import glob, os, subprocess, sys, tempfile, threading, time

BIN_GLOB = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'OpenAI', 'Codex', 'bin', '*', 'codex.exe')
_DEAD = []                          # 실패 이유(한 번 나면 이 실행에서는 안 부름)
_SEM = threading.Semaphore(int(os.environ.get('CODEX_PAR', '3')))   # codex.exe가 무거워(약 350MB) 동시 3개까지
_LIMIT_WORDS = ('rate limit', 'usage limit', 'quota', 'Too Many Requests', '429', 'not logged in', 'Not logged in', 'login')


def exe():
    c = glob.glob(BIN_GLOB)
    return max(c, key=os.path.getmtime) if c else None


def ask(prompt, images=(), timeout=900):
    """답 글자 또는 None(못 부름 → 호출한 쪽이 다음 엔진으로)."""
    if _DEAD or os.environ.get('GEN_NO_CODEX'): return None   # GEN_LLM=gemini는 claude 로그인 만료용이라 여기선 보지 않는다
    x = exe()
    if not x: _DEAD.append('codex.exe 없음'); return None
    with _SEM:
        d = tempfile.mkdtemp(prefix='codexllm_')   # 빈 폴더 — 저장소 파일을 읽히지 않는다
        out = os.path.join(d, 'answer.txt')
        cmd = [x, 'exec', '--skip-git-repo-check', '--sandbox', 'read-only', '--ephemeral', '-o', out]
        for p in images: cmd += ['-i', os.path.abspath(p)]
        cmd.append('-')
        try:
            r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, encoding='utf-8', errors='replace',
                               timeout=timeout, cwd=d)
            t = open(out, encoding='utf-8', errors='replace').read() if os.path.exists(out) else ''
            if r.returncode == 0 and t.strip(): return t
            msg = (r.stderr or r.stdout or '')[-300:]
            if any(w in msg for w in _LIMIT_WORDS) or r.returncode != 0: _DEAD.append(msg[-160:])
            print(f'  codex 실패(코드 {r.returncode}): {msg[-160:]!r} — 다음 엔진으로')
        except Exception as e:
            _DEAD.append(type(e).__name__); print(f'  codex 실패: {type(e).__name__} — 다음 엔진으로')
    return None


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    t0 = time.time(); a = ask(' '.join(sys.argv[1:]) or '한 단어로만 답해: 확인')
    print(a, f'({round(time.time() - t0)}초)', _DEAD)
