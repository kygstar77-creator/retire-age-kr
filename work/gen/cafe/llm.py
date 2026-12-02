# LLM 부르기 — work/gen/plan.py llm()과 같은 순서(claude.exe 헤드리스 → Gemini). 키는 second_opinion.KEY(파일에서 읽음)만 쓰고 찍지 않는다.
# plan.py와 다른 점 두 가지(이유): ① 한 번 성공한 Gemini 모델을 다음 호출에 먼저 쓴다 — STORM은 한 편에 호출이 40번 안팎이라
#   매번 429 나는 모델부터 도는 데만 몇 분이 간다(12/2 시험: flash 3종 429, flash-lite 성공) ② 그림을 같이 보낼 수 있다(표지 100px 읽기).
import base64, glob, json, os, subprocess, sys, tempfile, threading, time, urllib.error, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(os.path.dirname(HERE))
CLAUDE_GLOB = os.path.join(os.environ.get('APPDATA', ''), 'Claude', 'claude-code', '*', '*', 'claude.exe')
CALLS = []          # (태그, 엔진, 초)
_DEAD = []          # claude 인증 실패가 한 번 나면 이 실행에서는 다시 안 부른다
_GOOD = []          # 마지막으로 성공한 Gemini 모델
_LOCK = threading.Lock()


def _claude(prompt):
    if _DEAD: return None
    c = glob.glob(CLAUDE_GLOB)
    if not c: _DEAD.append('claude.exe 없음'); return None
    exe = max(c, key=os.path.getmtime)
    try:
        r = subprocess.run([exe, '-p', '--output-format', 'json', '--tools', ''], input=prompt, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', timeout=900, cwd=tempfile.gettempdir())
        j = json.loads(r.stdout or '{}')
        if r.returncode == 0 and not j.get('is_error') and (j.get('result') or '').strip(): return j['result']
        msg = j.get('result') or r.stderr or ''
        if 'authenticat' in msg or 'login' in msg or 'Failed' in msg: _DEAD.append(msg[:160])
    except Exception as e:
        _DEAD.append(f'{type(e).__name__}')
    return None


def _gemini(parts, tag):
    sys.path.insert(0, WORK); import second_opinion as so
    body = json.dumps({'contents': [{'parts': parts}]}).encode()
    for rnd in range(4):
        if rnd: time.sleep(20 * rnd)
        order = _GOOD[-1:] + [m for m in so.MODELS if m not in _GOOD[-1:]]
        for m in order:
            try:
                r = json.load(urllib.request.urlopen(urllib.request.Request(
                    f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={so.KEY}',
                    data=body, headers={'Content-Type': 'application/json'}), timeout=300))
                t = ''.join(p.get('text', '') for p in r['candidates'][0]['content']['parts'])
                if t.strip():
                    with _LOCK:
                        if not _GOOD or _GOOD[-1] != m: _GOOD.append(m)
                    return t, m
            except urllib.error.HTTPError as e:
                if e.code not in (429, 503, 500): print(f'  [{tag}] {m} {e.code}')
            except Exception as e:
                print(f'  [{tag}] {m} {str(e)[:80]}')
    raise RuntimeError(f'{tag}: claude·Gemini 모두 실패')


def llm(prompt, tag, images=()):
    t0 = time.time()
    if not images:
        out = _claude(prompt)
        if out:
            CALLS.append((tag, 'claude', round(time.time() - t0))); return out
    parts = [{'text': prompt}] + [{'inline_data': {'mime_type': 'image/png', 'data': base64.b64encode(open(p, 'rb').read()).decode()}} for p in images]
    t, m = _gemini(parts, tag)
    CALLS.append((tag, m, round(time.time() - t0)))
    return t
