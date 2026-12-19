# 롱폼 목소리 — RULES.md '목소리 고정·말 속도' 규칙 1~3을 코드로 지킨다(ep/A-1/voice.py의 후속, A-1에서 난 사고 세 가지를 막는다).
#   py -3.12 work/lfvoice.py plan  <ep폴더> [--maxreq 9] [--cap 270]   # 요청 묶음만 보여 준다(API 안 부름) · --cap = 요청당 음절 상한(교훈 24)
#   py -3.12 work/lfvoice.py make  <ep폴더> [--maxreq 9] [--first 1] [--gate 0.10 --budget 10]   # --gate: 요청마다 음높이 재서 벗어나면 그 자리에서 다시 받기(budget = 이번 실행 새 요청 상한) · 없는 문장만 만든다 → 자르기 → voice.json · --first N = 새 요청 N회만 보내고 멈춤(첫 묶음 뒤 check로 높낮이 먼저 보기, lessons R-1 v6)
#   ep/tts.json에 'prompt'가 있으면 그 편은 그 지시문으로 고정(편 안에서 바꾸면 전부 다시 녹음 — 한 날·한 목소리 규칙)
#   py -3.12 work/lfvoice.py check <ep폴더>                 # 편 전체 말 속도·음높이 일관성 검사(공개 전 필수, 규칙 3) + 10/19 붙음/끊김(nat_gate 편, 5% 넘으면 막힘)
#   Chirp 엔진(2026-10-11 사장님 '롱폼 목소리 = Chirp 3 HD Charon'): ep/tts.json이 {"model": "chirp3-hd", "voice": "ko-KR-Chirp3-HD-Charon"[, "speakingRate": 1.1]}이면
#     tts.json "markup": true면 쉼 태그(cloudtts.markup, korsay 다음)를 넣어 받는다 — 10/15부터 새로 녹음하는 편 기본(이미 녹음한 편은 안 켬, 한 편 한 설정)
#     make가 줄마다 work/cloudtts.py synth로 한 줄씩 받는다(묶음·cutat·fixcut 필요 없음, 무료 한도 장치는 cloudtts가 지킴). speakingRate는 편 전체 하나로 고정(atempo 아님).
#   py -3.12 work/lfvoice.py retake <ep폴더> 3:1,7:0 [--takes 4] [--nat]  # --nat(10/19): 붙음/끊김 걸린 줄을 say_v 2로·걸림 0인 소리 고름 · Chirp 편만: 튀는 줄(장:줄)만 같은 설정으로 다시 받기(옛 파일은 _raw/<키>.rej<n>.wav로 보관, --takes = 통과할 때까지 최대 N번·못 넘으면 가장 가까운 것)
#   py -3.12 work/lfvoice.py cutat <ep폴더> <묶음번호> 6.7,19.0,...  # 자르기 실패 묶음을 받아쓰기로 확인한 문장 시작 시각으로 자른다(API 안 부름)
#   py -3.12 work/lfvoice.py fixcut <ep폴더> <묶음번호> [--dry]  # 조각마다 받아써서 대본 문장에 맞춰 자른다(지시문 읽은 앞머리 버림) — 공개 전 받아쓰기 대조에서 어긋나면
#   py -3.12 work/lfvoice.py readback <ep폴더> [3:6,12:0]  # 공개 전 필수: 문장마다 받아써 숫자 대조·지시문 앞머리 의심 찾기(lessons 9)
#   py -3.12 work/lfvoice.py readback <ep폴더> --offline   # 10/18 PD: API 없이 저장된 받아쓰기로 판정만 다시(판정 코드 고친 뒤)
#   py -3.12 work/lfvoice.py readback <ep폴더> --resume --batch  # 10/18 PD: 둘째 받아쓰기(3.5-flash)를 줄 20개 묶음 한 요청으로 — 무료 하루 20요청 안에 한 편
# 규칙 1: 모델·목소리는 ep/tts.json에 처음 한 번 적고 잠근다. 429여도 다른 모델로 넘어가지 않고 멈춘다(다음 날 같은 모델로 이어서).
# 규칙 2(10/3 22시 사장님 "목소리 속도는 일정하게"로 바뀜): 빠르기는 늘 1.0 — atempo로 늘이거나 줄이지 않는다. 장면 길이가 목소리 길이를 따라간다.
# 규칙 4(10/3 22시 '목소리 한결같음'): 문장 f0가 편 중앙값 ±12% 밖이면 다시 녹음 · 한 편은 한 날에 녹음(문장마다 rec 날짜, 날짜 둘 이상이면 check 막힘 — 이어 붙이기 금지).
#         편 전체(대본 음절 ÷ 내레이션 길이) 5.5 이상이어야 check 통과. .slow 통과 없음.
# 무료 등급은 모델당 하루 10회라 장 여러 개를 한 요청에 묶는다(기본 9회 이하). 받은 소리는 _raw/에 먼저 저장해 다시 요청하지 않는다.
import sys, os, re, json, glob, time, base64, wave, hashlib, subprocess, urllib.request, urllib.error
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(HERE, 'video', 'public')
SR, FPS, GAP_F, SEC_F = 24000, 30, 8, 18      # 문장 사이 8프레임(0.27초), 장 끝 18프레임 — A-1(12·24)보다 짧게
# 기준 리뉴얼 B갈래(10/19, work/research/criteria/B-screen-1019.md):
#   B-31 쉼: 우리 C-2 0.25초 넘는 쉼 분당 21.7·중앙 0.49초·전체의 18.5% vs 사람 진행자 경쟁 12편 분당 9.3·중앙 0.3초·6.0%, 경쟁 23편 중 18편이 12% 이하·15편이 중앙 0.40초 이하.
#     → 관문: 편 쉼 중앙 ≤ 0.40초·쉼 비율(0.25초 넘는 쉼 합 ÷ 길이) ≤ 12%(잣대 = criteria/B-samples/pauses.py, voicenat.quiet_runs) — 공개 2026-10-23 이후 편만(소급 없음).
#     → 맞추는 법(tts.json "pause_v": 2 편만 — 옛 편 타이밍은 그대로): 줄 사이 GAP_F 8 → 6, 줄 wav 앞뒤 무음을 0.05초로(옛 0.06 남김 + 0.08 덧붙임 = 0.14). 장 끝 SEC_F는 그대로(장 카드 띠링 자리).
#   B-30 줄 빠르기 4.8~8.8 하나로(voicenat.HUMAN 사람 12편, 옛 lfvoice 8.2). B-34 녹음 날 하나(둘째 날 20%) 규칙은 뺌 — 목소리 바뀜은 B-33(앞뒤 차·IQR)이 직접 잰다.
GAP_F2, EDGE2 = 6, 0.05
PAUSE_MED_MAX, PAUSE_SHARE_MAX, PAUSE_FROM = 0.40, 0.12, '2026-10-23'
RATE_LO, RATE_HI = 4.8, 8.8
def gap_f(cfg): return GAP_F2 if (cfg or {}).get('pause_v') == 2 else GAP_F
DEFAULT = {'model': 'gemini-3.8-flash-tts', 'voice': 'Charon'}   # 옛 제미나이 편 기록용 — 새 편은 아래 NEW_EP
# 10/19 목소리 담당(voice-naturalness-1019): 새 편 tts.json 기본 = 롱폼 목소리(Chirp Charon 1.1, 10/11 사장님) + 쉼 태그(10/13 사장님 '3번') + say_v 2(숫자+단위 붙임·문장 끝 짧은 쉼) + nat_gate(붙음/끊김 관문)
NEW_EP = {'model': 'chirp3-hd', 'voice': 'ko-KR-Chirp3-HD-Charon', 'speakingRate': 1.1, 'markup': True, 'say_v': 2, 'nat_gate': True, 'pause_v': 2}   # pause_v 2 = B-31(10/19)
PROMPT = 'Read these Korean lines in order as an energetic, brisk YouTube finance narration. Keep a quick pace. Pause briefly between lines:\n'
SAY = [('S&P500', '에스앤피 500'), ('JEPQ', '제피큐'), ('JEPI', '제피'), ('SCHD', '슈드'), ('QQQ', '큐큐큐'), ('SPY', '에스피와이'),
       ('KODEX', '코덱스'), ('ETF', '이티에프'), ('ISA', '아이에스에이'), ('HBM', '에이치비엠'), ('DRAM', '디램'), ('NAND', '낸드'),
       ('SEC', '에스이씨'), ('8-K', '에잇케이'), ('10-K', '텐케이'), ('Form 4', '폼 포'), ('DART', '다트'), ('AI', '에이아이'),
       ('%포인트', '퍼센트포인트'), ('%p', '퍼센트포인트'),
       ('(H)', ' 에이치')]   # 12/18 PD SP-1: '(H)'를 소리 그대로 — 음절 셈에서 빠져 6:5가 4.6음절/초 '느림'으로 잡혔고 읽기도 TTS 맡김이었다(이 줄 쓰는 편 SP-1뿐)
syl = lambda t: len(re.findall('[가-힣0-9]', t))

def nkr(n):   # 정수를 한국어로 읽을 때 음절 수(만 단위, '일십·일백·일천'의 '일'은 읽지 않음)
    if n == 0: return 1
    c, u = 0, 0
    while n:
        g = n % 10000
        if g:
            for d, k in ((g // 1000, 1), (g // 100 % 10, 1), (g // 10 % 10, 1), (g % 10, 0)):
                if d: c += (0 if (d == 1 and k) else 1) + k
            if u: c += 1
        n //= 10000; u += 1
    return c
def est(t):   # 자르기용 음절 어림: 숫자는 읽는 길이로, %는 '퍼센트'
    t = re.sub(r'\[pause[^\]]*\]', ' ', t)   # 쉼 태그는 말이 아니다
    t = re.sub(r'(\d[\d,]*)(?:\.(\d+))?', lambda m: '가' * (nkr(int(m.group(1).replace(',', ''))) + (1 + len(m.group(2)) if m.group(2) else 0)), t)
    return len(re.findall('[가-힣A-Za-z]', t.replace('%', '가가가')))

def ffmpeg():
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()

def key():
    return [l.split('=', 1)[-1].strip() for l in open(r'C:\Users\강영준\Documents\gemini_key.txt', encoding='utf-8-sig') if l.strip()][0]

def lock(ep):
    fn = os.path.join(ep, 'tts.json')
    if not os.path.exists(fn): json.dump({**NEW_EP, 'note': time.strftime('%Y-%m-%d') + ' lfvoice 새 편 기본(NEW_EP)'}, open(fn, 'w', encoding='utf-8'), ensure_ascii=False)
    return json.load(open(fn, encoding='utf-8'))

MAX_LINES = 100
CHIRP_MAX_LINES = 260   # 10/17 롱폼 8분 이상(사장님 '대충') — Chirp 이번 달 56,270자/상한 50만자라 여유 · 이전: 10/11: 100줄은 무료 제미나이 TTS 한 창 때문 — Chirp은 같은 날 한 번에 녹음되므로 150줄
is_chirp = lambda cfg: cfg.get('model') == 'chirp3-hd'

def speak(ep, t):
    orig = t   # nat_lines는 대본 줄 글 그대로와 맞댄다(아래 SAY 바꾸기 전에 — 10/19 X-1 0:0 'S&P500' 줄이 안 맞아 v2가 안 걸렸던 것)
    extra = os.path.join(ep, 'say.json')
    pairs = (json.load(open(extra, encoding='utf-8')) if os.path.exists(extra) else []) + SAY
    for a, b in sorted(pairs, key=lambda p: -len(p[0])): t = t.replace(a, b)
    # 10/11 사장님 "17년이면 십칠 년이라고 읽어야 하는데 왜 일칠 년이라고 해?" — Chirp 3 HD는 숫자를 자리별로 읽는 일이 있어
    # Chirp 편만 마지막 단계로 숫자를 한국어 읽기로 바꾼다(work/korsay.py). 제미나이 편은 그대로. 대본·화면 글자는 안 바뀐다(녹음할 말만).
    cfg = lock(ep)
    if is_chirp(cfg):
        # 10/19 say_v 2(편 전체) 또는 nat_lines(이미 녹음한 편에서 붙음/끊김으로 다시 받는 줄만 — 나머지 줄 소리 파일 이름은 그대로): 숫자+단위 붙임 + 쉼 태그 자리(korsay.phrase)
        sys.path.insert(0, HERE); import korsay
        v2 = int(cfg.get('say_v', 1)) >= 2 or orig in (cfg.get('nat_lines') or [])
        t = korsay.say(t, 2 if v2 else 1)
        if v2 and cfg.get('markup'): t = korsay.phrase(t)
    return t

# B-62(12/19 사장님 "m 은 엠이 아니라 미터야"): BD-1 '920m'를 Chirp이 '구백이십 엠'으로, '84㎡'를 '팔십사 엠'으로 읽었다(받아쓰기 확인).
#   말할 글(speak 뒤)에 숫자 바로 뒤 라틴 단위·단위 기호가 남아 있으면 녹음 안 함 → 편 say.json 읽기표에 '920m'→'920미터', '㎡'→'제곱미터'처럼 넣는다.
#   12/19 40편 말할 글 전부에서 숫자 뒤 라틴 글자는 ㎡·m 둘뿐(다른 글자 0) — 오탐 없음.
#   단위 기호(㎡ 등)는 숫자 없이 '㎡당'처럼 와도 못 읽으니 어디 있든 막는다(BD-1 4:1 '㎡당'→'엠당').
UNIT_LEFT = re.compile(r'(?:[0-9][0-9,.]*|[영일이삼사오육칠팔구십백천만억점]+)\s*'
                       r'(?:km|cm|mm|m|kg|mg|g|ha|ml|mL|l|L|kWh|kW|MW|GW|GB|MB|TB|KB)(?![A-Za-z])|[㎡㎢㎥㎞㎝㎜㎏㎎㎖ℓ]|m²|m³')
def unit_left(say):
    return [m.group(0) for m in UNIT_LEFT.finditer(say)]
def unit_gate(ep):
    """녹음 전 편 전체: 읽기표 없이 남은 숫자+라틴 단위 → ['장:줄 920 m', ...] (빈 목록 = 통과)."""
    return [f'{si}:{li} {u}' for si, s in enumerate(sections(ep)) for li, t in enumerate(s['lines']) for u in unit_left(speak(ep, t))]

def sections(ep):
    body = open(os.path.join(ep, 'script.md'), encoding='utf-8').read().split('\n---', 1)[0]
    out, cur = [], None
    for line in body.splitlines():
        if line.startswith('## '): cur = {'title': line[3:].strip(), 'lines': []}; out.append(cur)
        elif line.lstrip().startswith('- ') and cur is not None:
            t = re.sub(r'\s*\(화면.*$', '', line.strip()[2:]).strip()
            t = re.sub(r'\{[A-Z]\}\s*', '', t).strip()   # 10/15 PD: script.md 꼬리표('{F}' = 확정값 갱신 표시)는 말이 아니다 — TTS에 보내지 않는다
            if t: cur['lines'].append(t)
    return out

def aud_dir(ep):
    d = os.path.join(PUB, 'audio', os.path.basename(os.path.normpath(ep)).lower()); os.makedirs(os.path.join(d, '_raw'), exist_ok=True); return d
def wav_of(ep, cfg, say):
    r = float(cfg.get('speakingRate') or 1.0)   # Chirp 빠르기를 바꾸면 다른 파일(옛 값 소리와 섞이지 않게)
    h = hashlib.md5((cfg['model'] + '|' + cfg['voice'] + '|' + say + (f'|rate{r:g}' if r != 1.0 else '') + ('|markup' if cfg.get('markup') else '')).encode()).hexdigest()[:16]
    return h, os.path.join(aud_dir(ep), h + '.wav')

def read(fn):
    with wave.open(fn) as w: return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32), w.getframerate()
def write(fn, a, sr=SR):
    # 10/02 사장님 "말 끝나고 치직": TTS 응답 끝에 붙는 0.12초 잡음을 지우고 DC 제거·앞뒤 페이드(work/video/clickscan.py)
    sys.path.insert(0, os.path.join(HERE, 'video')); import clickscan
    a = clickscan.clean(np.asarray(a, dtype=np.float32), sr)
    with wave.open(fn, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.clip(a, -32768, 32767).astype(np.int16).tobytes())

def loud_mask(a, sr, win_s=0.02, th=600):
    win = int(sr * win_s); n = len(a) // win
    return np.abs(a[:n * win]).reshape(n, win).max(1) > th, win

def speech_sec(a, sr):
    # 0.6초 넘는 쉼과 앞뒤 무음을 뺀 길이(경쟁 실측 '말만' 속도와 같은 잣대)
    m, win = loud_mask(a, sr)
    if not m.any(): return 0.0
    idx = np.where(m)[0]; m = m[idx[0]:idx[-1] + 1]; t, run = 0, 0
    for v in m:
        if v: t += 1 + (run if run * 0.02 <= 0.6 else 0); run = 0
        else: run += 1
    return t * win / sr

def f0(a, sr):
    # 40ms 틀 자기상관으로 70~300Hz 중앙값(목소리 바뀜 감지용 — 절대값보다 편 안 비교가 목적)
    fr, hop, out = int(sr * 0.04), int(sr * 0.02), []
    lo, hi = sr // 300, sr // 70
    for i in range(0, len(a) - fr, hop):
        x = a[i:i + fr]
        if np.abs(x).max() < 1500: continue
        x = x - x.mean(); c = np.correlate(x, x, 'full')[fr - 1:]
        if c[0] <= 0: continue
        k = lo + int(np.argmax(c[lo:hi]));
        if c[k] / c[0] > 0.45: out.append(sr / k)
    return float(np.median(out)) if out else 0.0

def cut(pcm, texts):
    # 무음 후보 가운데 글자 수 누적 비율에 가장 가까운 자리를 순서대로 고른다(ep/A-1/voice.py split_dp와 같은 생각).
    for mingap in (8, 5, 3):
        m, win = loud_mask(pcm, SR)
        cand, i = [], 0
        while i < len(m):
            if not m[i]:
                j = i
                while j < len(m) and not m[j]: j += 1
                if i > 0 and j < len(m) and j - i >= mingap: cand.append(((i + j) // 2 * win, j - i))
                i = j
            else: i += 1
        need, tl = len(texts) - 1, len(pcm)
        if need == 0: return [pcm]
        if len(cand) < need: continue
        s = [est(t) for t in texts]; ts = sum(s); tgt = [sum(s[:k + 1]) / ts * tl for k in range(need)]
        n, INF = len(cand), float('inf')
        cost = lambda k, c: abs(cand[c][0] - tgt[k]) / tl - 0.002 * cand[c][1]
        best = [[INF] * n for _ in range(need)]; prev = [[-1] * n for _ in range(need)]
        for c in range(n): best[0][c] = cost(0, c)
        for k in range(1, need):
            run, arg = INF, -1
            for c in range(n):
                if c > 0 and best[k - 1][c - 1] < run: run, arg = best[k - 1][c - 1], c - 1
                if arg >= 0: best[k][c] = run + cost(k, c); prev[k][c] = arg
        c = min(range(n), key=lambda x: best[need - 1][x])
        if best[need - 1][c] == INF: continue
        cuts = []
        for k in range(need - 1, -1, -1): cuts.append(cand[c][0]); c = prev[k][c]
        cuts = sorted(cuts); segs = [pcm[a:b] for a, b in zip([0] + cuts, cuts + [tl])]
        if all(0.6 <= (len(g) / tl) / (x / ts) <= 1.6 for g, x in zip(segs, s)): return segs
    return None

ALIGN_MODELS = ['gemini-3.8-flash', 'gemini-3.7-flash', 'gemini-3.6-flash', 'gemini-3.5-flash', 'gemini-flash-latest']   # 받아쓰기·시각 맞추기용(목소리 모델 아님 — 규칙 1과 무관)
def align(pcm, texts):
    # cut()이 실패하면(숫자 많은 문장은 음절 비율이 어긋남) 받아쓰기(문장마다 [초] 표시)로 대본 문장 시작 시각을 찾고,
    # 0.4초 넘는 쉼 가운데 그 시각에 가장 가까운 것들을 순서대로(DP) 고른다. 모델 시각은 1~2초 틀릴 수 있어 '긴 쉼'만 후보로 둔다.
    # 10/1 E-1: 모델에게 시각만 받아 가장 가까운 무음에 붙였더니 한 문장씩 밀린 파일이 나왔다(받아쓰기 대조로 발견) → 이 방식으로 바꿈.
    import io, difflib, urllib.error
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.clip(pcm, -32768, 32767).astype(np.int16).tobytes())
    body = {'contents': [{'parts': [{'inlineData': {'mimeType': 'audio/wav', 'data': base64.b64encode(buf.getvalue()).decode()}},
             {'text': 'Transcribe this Korean audio verbatim, one sentence per line, each line starting with its start time in seconds like [12.3].'}]}],
            'generationConfig': {'temperature': 0}}
    txt = None
    for tries in range(3):
        for m in ([x for x in os.environ.get('LFCUT_MODELS', '').split(',') if x] or ALIGN_MODELS):   # 받아쓰기 503·429 때 lite로(10/5 PD)
            try:
                r = json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={key()}",
                    data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'}), timeout=300))
                txt = r['candidates'][0]['content']['parts'][0]['text']; break
            except Exception as e: print('  받아쓰기 실패', m, str(e)[:40])
        if txt: break
        time.sleep(20)
    if not txt: return None
    heard = []
    for ln in txt.splitlines():
        mm = re.match(r'\s*\[(?:(\d+):)?(\d+(?:\.\d+)?)\]\s*(.*)', ln)
        if mm: heard.append(((int(mm.group(1)) * 60 if mm.group(1) else 0) + float(mm.group(2)), re.sub('[^가-힣0-9]', '', mm.group(3))))
    key8 = lambda t: re.sub('[^가-힣0-9]', '', t)[:10]
    starts, j = [], 0
    for t in texts[1:]:                       # 대본 문장 첫머리와 가장 닮은 받아쓰기 줄(순서 유지)
        best = max(range(j, len(heard)), key=lambda k: difflib.SequenceMatcher(None, key8(t), heard[k][1][:10]).ratio(), default=None)
        if best is None or difflib.SequenceMatcher(None, key8(t), heard[best][1][:10]).ratio() < 0.5: print('  받아쓰기에서 못 찾음:', t[:20]); return None
        starts.append(heard[best][0] * SR); j = best + 1
    m, win = loud_mask(pcm, SR); gaps, i = [], 0
    while i < len(m):
        if not m[i]:
            k = i
            while k < len(m) and not m[k]: k += 1
            if i > 0 and k < len(m) and (k - i) * win / SR >= 0.4: gaps.append((i + k) // 2 * win)
            i = k
        else: i += 1
    n, need, INF = len(gaps), len(starts), float('inf')
    if n < need: return None
    best = [[INF] * n for _ in range(need)]; prev = [[-1] * n for _ in range(need)]
    for c in range(n): best[0][c] = abs(gaps[c] - starts[0])
    for k in range(1, need):
        run, arg = INF, -1
        for c in range(n):
            if c > 0 and best[k - 1][c - 1] < run: run, arg = best[k - 1][c - 1], c - 1
            if arg >= 0: best[k][c] = run + abs(gaps[c] - starts[k]); prev[k][c] = arg
    c = min(range(n), key=lambda x: best[need - 1][x])
    if best[need - 1][c] == INF: return None
    cuts = []
    for k in range(need - 1, -1, -1): cuts.append(gaps[c]); c = prev[k][c]
    cuts = sorted(cuts)
    if max(abs(a - b) for a, b in zip(cuts, starts)) > 2.0 * SR: print('  받아쓰기 시각과 쉼이 2초 넘게 어긋남'); return None
    segs = [pcm[a:b] for a, b in zip([0] + cuts, cuts + [len(pcm)])]
    rates = [est(t) / (len(g) / SR) for t, g in zip(texts, segs)]
    if not all(3.5 <= r <= 9.5 for r in rates): print('  자른 문장 속도 이상', [round(r, 1) for r in rates]); return None
    return segs

def tempo(fn, rate):
    # 규칙 2(10/3 22시부터): 빠르기 고정 — 늘 1.0. 아래 atempo는 옛 편 기록용으로만 남김.
    if True or rate >= 5.6: return 1.0
    f = min(1.25, 6.8 / max(rate, 0.1)); tmp = fn + '.tmp.wav'
    subprocess.run([ffmpeg(), '-y', '-loglevel', 'error', '-i', fn, '-filter:a', f'atempo={f:.3f}', '-ar', str(SR), '-ac', '1', tmp], check=True)
    os.replace(tmp, fn); return round(f, 3)

def pack(secs, maxreq, cap=0):
    # 장 순서를 지키며 음절이 고르게 maxreq 묶음 이하로 나눈다
    # cap>0: 이웃 장을 cap음절 안까지만 묶는다(장 하나가 cap보다 길면 그 장 혼자) — 교훈 24, G-1 519음절 묶음 자르기 실패·M-1 438음절 성공
    if cap:
        groups, cur, acc = [], [], 0
        for s in secs:
            if not s['lines']: continue
            n = sum(syl(t) for t in s['lines'])
            if cur and acc + n > cap: groups.append(cur); cur, acc = [], 0
            cur.append(s); acc += n
        if cur: groups.append(cur)
        if len(groups) > maxreq: sys.exit(f'--cap {cap}로 묶으면 요청 {len(groups)}회 > --maxreq {maxreq}')
        return groups
    tot = sum(syl(t) for s in secs for t in s['lines']); per = tot / maxreq; groups, cur, acc = [], [], 0
    for s in secs:
        if not s['lines']: continue
        n = sum(syl(t) for t in s['lines'])
        if cur and acc + n > per * 1.15 and len(groups) < maxreq - 1: groups.append(cur); cur, acc = [], 0
        cur.append(s); acc += n
    if cur: groups.append(cur)
    return groups

def request(cfg, texts):
    _u = [u for t in texts for u in unit_left(t)]
    if _u: sys.exit(f'녹음 안 함 — 단위 읽기표 없음(B-62) {_u} → say.json에 "920m"→"920미터"·"㎡"→"제곱미터"')
    body ={'contents': [{'parts': [{'text': cfg.get('prompt', PROMPT) + '\n'.join(texts)}]}],
            'generationConfig': {'responseModalities': ['AUDIO'], 'speechConfig': {'voiceConfig': {'prebuiltVoiceConfig': {'voiceName': cfg['voice']}}}}}
    r = json.load(urllib.request.urlopen(urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{cfg['model']}:generateContent?key={key()}",
        data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'}), timeout=600))
    return np.frombuffer(base64.b64decode(r['candidates'][0]['content']['parts'][0]['inlineData']['data']), dtype=np.int16).astype(np.float32)

def make(ep, maxreq, dry=False, first=0, cap=0, gate=0.0, budget=0):
    # gate>0(10/9 PD): 요청마다 받은 소리 전체 f0를 바로 재서, 이미 받아들인 요청들 중앙값(첫 요청은 tts.json ref_f0, 없으면 148Hz)에서 gate 비율 넘게 벗어나면
    #   _raw/<키>.rej<n>.pcm으로 치우고 같은 묶음을 다시 요청한다(budget 회 안에서). 다시 받아도 벗어나면 가장 가까운 것을 쓴다.
    #   근거: 지난 9편 장별 음높이 — 튀는 건 문장 내용(끝맺음·숫자·길이) 아닌 요청 통째(C-1 5~7장 +9~17%, G-1 6장 +25%), research/longform/ep/C-1/check/pitch_drift_1009.md
    secs = sections(ep); holes = [t for s in secs for t in s['lines'] if '{{' in t or '○' in t]
    if holes: print(f'대본 빈자리 {len(holes)}곳(예: {holes[0][:30]})')
    if holes and not dry: sys.exit('빈자리를 채운 뒤 만든다')
    cfg = lock(ep)
    if is_chirp(cfg): return make_chirp(ep, cfg, secs, dry)
    groups = pack(secs, maxreq, cap)
    print(f"모델 {cfg['model']} · 목소리 {cfg['voice']} · 장 {sum(1 for s in secs if s['lines'])}개 → 요청 {len(groups)}회")
    for g in groups: print('  ', ' + '.join(s['title'][:14] for s in g), sum(syl(t) for s in g for t in s['lines']), '음절')
    if dry: return
    pad = np.zeros(int(SR * 0.08), dtype=np.float32); stopped = None; sent = 0; acc = []
    for g in groups:
        texts = [speak(ep, t) for s in g for t in s['lines']]; todo = [t for t in texts if not os.path.exists(wav_of(ep, cfg, t)[1])]
        if not todo or stopped: continue
        rk = hashlib.md5(('|'.join([cfg['model'], cfg['voice']] + todo)).encode()).hexdigest()[:16]; raw = os.path.join(aud_dir(ep), '_raw', rk + '.pcm')
        takes = []
        while True:
            if os.path.exists(raw): pcm = np.fromfile(raw, dtype=np.int16).astype(np.float32)
            else:
                if first and sent >= first: stopped = f'--first {first}'; print(f'  --first {first}: 요청 {sent}회 뒤 멈춤 — check로 높낮이 본 뒤 이어서 make'); break
                if budget and sent >= budget: stopped = f'--budget {budget}'; print(f'  --budget {budget}: 요청 {sent}회 다 씀'); break
                try: sent += 1; pcm = request(cfg, todo); pcm.astype(np.int16).tofile(raw)
                except urllib.error.HTTPError as e:
                    msg = e.read().decode(errors='ignore'); stopped = f"{e.code} {'하루 할당량' if 'PerDay' in msg else msg[:120]}"
                    print('  멈춤 —', stopped, '(규칙 1: 다른 모델로 넘어가지 않음)'); break
            if not gate: break
            hz = f0(pcm, SR); ref = float(np.median(acc)) if acc else float(cfg.get('ref_f0', 148)); dev = hz / ref - 1
            print(f'  요청 음높이 {hz:.0f}Hz · 기준 {ref:.0f}Hz · {dev:+.1%}')
            if abs(dev) <= gate: acc.append(hz); break
            takes.append((abs(dev), hz, pcm)); rej = raw[:-4] + f'.rej{len(takes)}.pcm'; os.replace(raw, rej)
            if (budget and sent >= budget) or (first and sent >= first) or len(takes) > 2:
                d, hz, pcm = min(takes); pcm.astype(np.int16).tofile(raw); acc.append(hz)
                print(f'  ⚠ 다시 받을 요청 없음/3번째 — 가장 가까운 {hz:.0f}Hz({d:.1%}) 씀'); break
            print(f'  벗어남 → {os.path.basename(rej)}로 치우고 다시 요청')
        if stopped and not os.path.exists(raw): continue
        segs = cut(pcm, todo) or align(pcm, todo)
        if segs is None: print('  자르기 실패(저장본 있음, 다시 요청 안 함):', todo[0][:20]); continue
        for t, sg in zip(todo, segs): write(wav_of(ep, cfg, t)[1], np.concatenate([pad, sg, pad]))
        print('  묶음 완료', len(todo), '문장')
        if est(todo[0]) / (len(segs[0]) / SR) < 3.6: print('  ⚠ 첫 문장이 대본보다 훨씬 김 — TTS가 지시문을 읽었을 수 있음 → readback 뒤 fixcut')
    build(ep)

def chirp_one(ep, cfg, say, fn, tag):
    # 한 줄 → cloudtts.synth(Chirp 3 HD). 앞뒤 무음은 Chirp이 0.1~0.8초로 들쭉날쭉이라 소리 앞뒤 0.06초만 남기고 자른 뒤 pad(0.08초)를 붙인다 — 문장 사이 간격을 고르게(말 자체는 손대지 않음).
    sys.path.insert(0, HERE); import cloudtts
    if unit_left(say): sys.exit(f'녹음 안 함 — 단위 읽기표 없음(B-62) {unit_left(say)} | {say[:40]} → say.json에 "920m"→"920미터"·"㎡"→"제곱미터"')
    pcm = np.frombuffer(cloudtts.synth(say if cfg.get('markup') else cloudtts.plain(say), cfg['voice'], tag, cfg.get('speakingRate'), mark=bool(cfg.get('markup')),
                                       sent_tag=None if cfg.get('pause_v') == 2 else '[pause]'), dtype=np.int16).astype(np.float32)   # B-31: pause_v 2는 줄 안 문장 끝 태그 없음
    m, win = loud_mask(pcm, SR); idx = np.where(m)[0]
    keep, padn = (EDGE2, 0.0) if cfg.get('pause_v') == 2 else (0.06, 0.08)   # B-31: pause_v 2 편은 앞뒤 무음 0.05초만
    if len(idx): pcm = pcm[max(0, idx[0] * win - int(SR * keep)):min(len(pcm), (idx[-1] + 1) * win + int(SR * keep))]
    pad = np.zeros(int(SR * padn), dtype=np.float32); write(fn, np.concatenate([pad, pcm, pad]))
    json.dump({'tempo': 1.0, 'rec': time.strftime('%Y-%m-%d'), 'engine': cfg['model'], 'speakingRate': float(cfg.get('speakingRate') or 1.0), 'markup': bool(cfg.get('markup'))}, open(fn + '.json', 'w'))

def make_chirp(ep, cfg, secs, dry=False):
    lines = [speak(ep, t) for s in secs for t in s['lines']]; todo = [t for t in lines if not os.path.exists(wav_of(ep, cfg, t)[1])]
    print(f"Chirp · 목소리 {cfg['voice']} · speakingRate {cfg.get('speakingRate', 1.0)} · 줄 {len(lines)} · 새로 받을 줄 {len(todo)} · {sum(len(t) for t in todo):,}자")
    if dry: return
    tag = 'lfvoice:' + os.path.basename(os.path.normpath(ep))
    for i, t in enumerate(todo):
        try: chirp_one(ep, cfg, t, wav_of(ep, cfg, t)[1], tag)
        except SystemExit as e: print('  멈춤 —', e); break          # 무료 한도 장치(cloudtts) — 우회하지 않는다
        except Exception as e: print('  실패 —', str(e)[:160]); break
        if (i + 1) % 10 == 0: print(f'  {i + 1}/{len(todo)}줄')
    build(ep)

def _line_bad(say, fn, fm, tol=0.25):
    # check()와 같은 잣대(속도 4.8~8.8 — B-30·음높이 편 중앙 ±25%)로 한 줄이 얼마나 벗어났나(0이면 통과)
    a, sr = read(fn); r = syl(say) / max(speech_sec(a, sr), 0.1); p = f0(a, sr)
    return max(0, RATE_LO - r) / RATE_LO + max(0, r - RATE_HI) / RATE_HI + (max(0, abs(p / fm - 1) - tol) if p and fm else 0), r, p

def _nat_bad(ep, say, fn):
    # 10/19: 붙음/끊김·빠르기 걸림 수(voicenat.judge) — retake --nat가 통과 판정에 더한다(Whisper 캐시는 ep/check/nat_words, check와 같은 곳)
    sys.path.insert(0, HERE); import voicenat
    voicenat.CACHE = os.path.join(ep, 'check', 'nat_words'); return len(voicenat.judge(say, fn)['flags'])

def retake(ep, ats, takes=1, tol=0.25, nat=False):
    # nat=True(10/19, --nat): 붙음/끊김으로 걸린 줄 — 그 줄 글을 tts.json nat_lines에 올려 say_v 2(숫자+단위 붙임·쉼 태그 자리)로 받고, 붙음/끊김이 0인 소리를 고른다.
    #   nat_lines에 없는 줄은 소리 파일 이름(hash)이 그대로라 편의 다른 줄은 손대지 않는다.
    # tol: 음높이 허용(편 중앙 ±). 기본 0.25 = check 줄 기준. 편 앞뒤 차(±7%)를 맞추려면 --tol 0.10으로 중앙 가까운 소리를 고른다(10/15 PD, W-1 2화 −11.1%)
    # Chirp 편 튀는 줄만 같은 설정으로 다시 받기. ats = ['3:1', ...] (voice.json 장:줄 번호)
    # takes>1: 통과할 때까지 최대 takes번 받고, 끝내 못 넘으면 지금 것 포함 가장 덜 벗어난 것을 쓴다(제미나이 --gate와 같은 생각). 빠르기(speakingRate)는 편 전체 값 그대로.
    cfg, secs = lock(ep), sections(ep)
    vj = os.path.join(ep, 'voice.json'); fm = float(np.median([l['f0'] for s in json.load(open(vj, encoding='utf-8'))['sections'] for l in s['lines'] if l.get('f0')])) if os.path.exists(vj) else 0
    if not is_chirp(cfg): sys.exit('retake는 Chirp 편만(제미나이 편은 lfretake.py)')
    tag = 'lfvoice-retake:' + os.path.basename(os.path.normpath(ep))
    if nat:
        fn_cfg = os.path.join(ep, 'tts.json'); raw = json.load(open(fn_cfg, encoding='utf-8'))
        add = [secs[int(a.split(':')[0])]['lines'][int(a.split(':')[1])] for a in ats]
        raw['nat_lines'] = list(dict.fromkeys((raw.get('nat_lines') or []) + add))
        json.dump(raw, open(fn_cfg, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); cfg = raw
    for at in ats:
        si, li = map(int, at.split(':')); say = speak(ep, secs[si]['lines'][li])
        h, fn = wav_of(ep, cfg, say); n = 1
        while os.path.exists(os.path.join(aud_dir(ep), '_raw', f'{h}.rej{n}.wav')): n += 1
        cands = []
        if os.path.exists(fn): cands.append((_line_bad(say, fn, fm, tol)[0], f'{h}.rej{n}.wav')); os.replace(fn, os.path.join(aud_dir(ep), '_raw', f'{h}.rej{n}.wav')); n += 1
        if os.path.exists(fn + '.json'): os.remove(fn + '.json')
        for k in range(takes):
            chirp_one(ep, cfg, say, fn, tag); bad, r, p = _line_bad(say, fn, fm, tol)
            nb = _nat_bad(ep, say, fn) if nat else 0; bad += 0.5 * nb
            print(f'  다시 받음 {at} 시도 {k + 1} · {r:.2f}음절/초 · {p:.0f}Hz' + (f' · 붙음/끊김 {nb}' if nat else '') + f' · {"통과" if not bad else "벗어남"} | {say[:24]}')
            if not bad: break
            cands.append((bad, f'{h}.rej{n}.wav')); os.replace(fn, os.path.join(aud_dir(ep), '_raw', f'{h}.rej{n}.wav')); n += 1
        if not os.path.exists(fn):
            best = min(cands)[1]; os.replace(os.path.join(aud_dir(ep), '_raw', best), fn)
            json.dump({'tempo': 1.0, 'rec': time.strftime('%Y-%m-%d'), 'engine': cfg['model'], 'speakingRate': float(cfg.get('speakingRate') or 1.0), 'markup': bool(cfg.get('markup'))}, open(fn + '.json', 'w'))
            print(f'  ⚠ {at} {takes}번 모두 벗어남 — 가장 가까운 {best} 씀')
    build(ep)

def build(ep):
    cfg, secs = lock(ep), sections(ep); done = miss = 0
    for s in secs:
        out = []
        for t in s['lines']:
            say = speak(ep, t); h, fn = wav_of(ep, cfg, say); rec = {'text': t, 'say': say, 'audio': None}
            if os.path.exists(fn):
                a, sr = read(fn); sp = speech_sec(a, sr); r = syl(say) / max(sp, 0.1)
                meta = fn + '.json'; info = json.load(open(meta)) if os.path.exists(meta) else {}
                if 'tempo' not in info: info = {'tempo': tempo(fn, r), 'rate_raw': round(r, 2)}
                if 'rec' not in info: info['rec'] = time.strftime('%Y-%m-%d', time.localtime(os.path.getmtime(fn)))   # 녹음 날(규칙 4)
                json.dump(info, open(meta, 'w'))
                a, sr = read(fn); sec = len(a) / sr; sp = speech_sec(a, sr)
                rec.update({'audio': f"audio/{os.path.basename(aud_dir(ep))}/{h}.wav", 'sec': round(sec, 2), 'frames': int(sec * FPS + 0.999) + gap_f(cfg),
                            'rate': round(syl(say) / max(sp, 0.1), 2), 'tempo': info['tempo'], 'rec': info['rec'], 'f0': round(f0(a, sr), 1)}); done += 1
            else: miss += 1
            out.append(rec)
        s['lines'] = out; s['frames'] = sum(l.get('frames', 0) for l in out) + (SEC_F if out else 0)
    tot = sum(s['frames'] for s in secs) / FPS; tsyl = sum(syl(l['say']) for s in secs for l in s['lines'])
    res = {'model': cfg['model'], 'voice': cfg['voice'], **({'speakingRate': float(cfg.get('speakingRate') or 1.0)} if is_chirp(cfg) else {}), 'fps': FPS, 'sections': secs, 'done': done, 'missing': miss,
           'seconds': round(tot, 1), 'rate_total': round(tsyl / max(tot, 0.1), 2) if not miss else None}
    json.dump(res, open(os.path.join(ep, 'voice.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f"문장 {done} 완료 · 남음 {miss} · 길이 {tot/60:.1f}분 · 편 전체 {res['rate_total']} 음절/초")

def check(ep, vj=None):
    # 규칙 3: 문장별 음높이 ±25%·속도 4.8 미만·8.8 초과(B-30 10/19, 옛 8.2)·빠르기 1.0 아님, 편 전체 5.5(B-29). 규칙 4 녹음 날은 B-34로 뺌. 쉼 B-31(10/23 공개분~).
    d = json.load(open(vj or os.path.join(ep, 'voice.json'), encoding='utf-8')); rows = []
    for s in d['sections']:
        for l in s['lines']:
            if not l.get('audio'): continue
            a, sr = read(os.path.join(PUB, l['audio'])); sp = speech_sec(a, sr)
            rows.append((s['title'][:12], l['text'][:24], syl(l.get('say', l['text'])) / max(sp, 0.1), f0(a, sr), len(a) / sr, l.get('tempo') or 1.0))
    if not rows: sys.exit('소리 없음')
    fm = float(np.median([r[3] for r in rows if r[3]])); bad = []
    for t, x, r, p, _, tp in rows:
        why = [w for w, c in (('음높이', p and abs(p / fm - 1) > 0.25), ('느림', r < RATE_LO), ('빠름', r > RATE_HI), (f'빠르기{tp}', tp != 1.0)) if c]
        if why: bad.append(f'{t} | {x} | {r:.2f}음절/초 · {p:.0f}Hz | ' + '·'.join(why))
    tot = sum(s.get('frames', 0) for s in d['sections']) / d.get('fps', FPS); tsyl = sum(syl(l.get('say', l['text'])) for s in d['sections'] for l in s['lines'])
    whole = tsyl / max(tot, 0.1); rates = [r[2] for r in rows]
    print(f'문장 {len(rows)} · 음높이 중앙 {fm:.0f}Hz · 문장 속도 중앙 {np.median(rates):.2f}(최저 {min(rates):.2f}) · 편 전체 {whole:.2f}음절/초(목표 5.5 이상)')
    print('튀는 문장', len(bad), *bad[:40], sep='\n  ')
    recs = sorted({l.get('rec') or '?' for s in d['sections'] for l in s['lines'] if l.get('audio')})
    print('녹음 날', recs, '(참고 — B-34로 날짜 규칙은 뺐다, 목소리 바뀜은 아래 편 단위 앞뒤 차·IQR이 잰다)')
    seq = [r[3] for r in rows if r[3]]; ep_bad = []
    if len(seq) >= 8:  # 10/5 16:3x 순돌이: 줄마다 ±12%는 근거 없던 값 — 사장님이 좋다 한 E-1도 22% 줄이 걸렸다. 실측 기준(voice.json f0): 좋다 한 E-1·D-1 vs 지적된 E-2 → 줄 단위는 ±25%(튀는 줄만), 편 단위로 앞·뒤 절반 평균 차 ≤7%(E-1 −6.8·E-2 −11.6)·퍼짐 IQR/중앙 ≤0.16(E-1 0.16·E-2 0.17). 표본 4편 — 새 편이 쌓이면 다시 잰다.
        h = len(seq) // 2; drift = np.mean(seq[h:]) / np.mean(seq[:h]) - 1; iqr = (np.percentile(seq, 75) - np.percentile(seq, 25)) / fm
        print(f'편 단위: 앞·뒤 절반 음높이 차 {drift:+.1%}(기준 ±7%) · 퍼짐 IQR/중앙 {iqr:.2f}(기준 ≤0.20, 0.16 넘으면 주의)')
        if abs(drift) > 0.07: ep_bad.append('drift')
        if iqr > 0.20: ep_bad.append('iqr')   # 10/11 사장님 '롱폼 하루 한 개' — lfrender IQR_MAX와 같은 값
    # 10/10 순돌이: 날짜 하나 규칙은 '목소리가 바뀐다'를 대신 재던 값이다. 실제로 귀에 걸리는 것은 편 단위 앞뒤 차·IQR이고, 그 관문은 그대로 둔다.
    #   lfretake로 튀는 줄만 다음 창에서 다시 받은 경우(둘째 날 줄이 전체의 20% 이하)는 날짜 둘을 허용한다. 20%는 근거가 약한 값이다(C-1 다시 받기 15/80줄 모의 IQR 0.19→0.14) — 새 편이 쌓이면 다시 잰다.
    # B-34(10/19): 위 20%는 근거 없는 값이라 뺐다 — 날짜 수로 막지 않는다('?'(녹음 날 모름)만 막음).
    ok = whole >= 5.5 and not bad and not ep_bad and not d.get('missing') and '?' not in recs
    if not nat_check(ep, d): ok = False
    try: _pa = json.load(open(os.path.join(ep, 'meta.json'), encoding='utf-8')).get('publishAt') or '9'
    except Exception: _pa = '9'
    pz = pause_stats(d)
    if pz:
        # 막는 곳은 ytlong gate(렌더본 소리 — 경쟁을 잰 pauses.py와 같은 잣대, 깔린 음이 쉼을 조금 메움). 여기는 목소리만 이은 값이라 더 엄하게 나온다 — 미리 보기용.
        print(f"쉼(B-31, 목소리만 미리 보기): 0.25초 넘는 쉼 분당 {pz['per_min']}·중앙 {pz['med']}초·비율 {pz['share']:.1%} — 관문(렌더본) 중앙 ≤{PAUSE_MED_MAX}·비율 ≤{PAUSE_SHARE_MAX:.0%}, 공개 {PAUSE_FROM}~")
        if (pz['med'] or 0) > PAUSE_MED_MAX or pz['share'] > PAUSE_SHARE_MAX:
            print('  → 쉼이 길다: tts.json "pause_v": 2(GAP 6·앞뒤 0.05초·줄 안 문장 끝 태그 없음)로 다시 받기·build')
    print('통과' if ok else '막힘'); return ok

def pause_stats(d):
    """B-31 잣대(criteria/B-samples/pauses.py와 같음): voice.json 줄 소리를 frames대로 이어 붙인 목소리 길(장 끝 SEC_F 포함)에서
    0.25초 넘는 쉼(voicenat.quiet_runs, 줄 최고 −25dB 아래) — 앞 180초, 앞뒤 무음 뺌. → {'n','per_min','med','share'} 또는 None"""
    sys.path.insert(0, HERE); import voicenat
    fps = d.get('fps', FPS); parts = []
    for s in d['sections']:
        for l in s['lines']:
            if not l.get('audio') or not l.get('frames'): continue
            a, sr = read(os.path.join(PUB, l['audio']))
            n = int(l['frames'] / fps * sr); seg = np.zeros(max(n, len(a)), dtype=np.float32); seg[:len(a)] = a; parts.append(seg[:max(n, 1)])
        if s['lines']: parts.append(np.zeros(int(SEC_F / fps * SR), dtype=np.float32))
    if not parts: return None
    a = np.concatenate(parts)[:SR * 180] / 32768.0
    a = a[::SR // 16000] if SR % 16000 == 0 else np.interp(np.arange(0, len(a), SR / 16000), np.arange(len(a)), a)
    db = voicenat.env_db(a); th = voicenat.thresh(db)
    runs = [r1 - r0 for r0, r1 in voicenat.quiet_runs(db, th, minrun=0.25)]
    runs = runs[1:-1] if len(runs) > 2 else runs
    dur = len(a) / 16000
    return {'n': len(runs), 'per_min': round(len(runs) / (dur / 60), 1), 'med': round(float(np.median(runs)), 2) if runs else 0.0, 'share': round(sum(runs) / dur, 3)}

NAT_MAX = 0.05
def nat_check(ep, d):
    # 10/19 사장님 "단어를 사람이 말하는 것처럼" — 붙음(쉼표인데 안 쉼)·끊김(숫자+단위·'하는 것' 안 긴 쉼)·줄 빠르기를 Whisper 단어 시각으로 잰다(work/voicenat.py).
    #   기준 = 사람 진행자 12편 실측(research/longform/voice-naturalness-1019.md). 걸린 줄이 전체의 5% 넘으면 막힘 → retake 장:줄.
    #   tts.json "nat_gate": true 편만(T-1부터·새 편 기본). 그 전 편(C-2·H-2 등)은 재지 않는다 — 녹음 방식이 달라 다시 받을 계획이 없다.
    cfg = lock(ep)
    if not cfg.get('nat_gate'): print('붙음/끊김 검사 안 함(tts.json nat_gate 없음)'); return True
    sys.path.insert(0, HERE); import voicenat
    items = [(f'{si}:{li}', l.get('say') or l['text'], os.path.join(PUB, l['audio'].replace('/', os.sep)))
             for si, s in enumerate(d['sections']) for li, l in enumerate(s['lines']) if l.get('audio')]
    os.makedirs(os.path.join(ep, 'check'), exist_ok=True)
    bad, n = voicenat.check_lines(items, cache=os.path.join(ep, 'check', 'nat_words'))
    json.dump([{'at': a, 'say': y, 'flags': [list(map(str, f)) for f in fl]} for a, y, fl in bad], open(os.path.join(ep, 'check', 'voice_nat.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    share = len(bad) / max(n, 1)
    print(f'붙음/끊김: 걸린 줄 {len(bad)}/{n} ({share:.1%}, 기준 {NAT_MAX:.0%} 이하)', *[f'{a} | ' + ' · '.join(f'{f[0]} {f[1]} {f[2]}' for f in fl) + f' | {y[:30]}' for a, y, fl in bad[:30]], sep=chr(10) + '  ')
    if share > NAT_MAX: print('  → 다시 받기: py -3.12 work/lfvoice.py retake', ep, ','.join(a for a, _, _ in bad), '--takes 3 --nat'); return False
    return True

def cutat(ep, gi, times, maxreq=9, cap=0):
    # 받아쓰기로 확인한 문장 시작 시각으로 저장본을 자른다: 시각마다 0.3초 넘는 가장 가까운 쉼(0.8초 안)에 붙인다. API 안 부름.
    cfg = lock(ep); g = pack(sections(ep), maxreq, cap)[gi]   # 녹음 때와 같은 --cap이어야 묶음 번호가 맞는다(10/9 C-1)
    texts = [speak(ep, t) for s in g for t in s['lines']]; todo = [t for t in texts if not os.path.exists(wav_of(ep, cfg, t)[1])]
    rk = hashlib.md5(('|'.join([cfg['model'], cfg['voice']] + todo)).encode()).hexdigest()[:16]
    pcm = np.fromfile(os.path.join(aud_dir(ep), '_raw', rk + '.pcm'), dtype=np.int16).astype(np.float32)
    lead = None
    if len(times) == len(todo): lead, times = times[0], times[1:]      # 시각이 문장 수만큼이면 첫 값은 '여기부터 대본'(앞부분 버림 — TTS가 지시문을 읽은 경우)
    assert len(times) == len(todo) - 1, (len(times), len(todo))
    m, win = loud_mask(pcm, SR); gaps, i = [], 0
    while i < len(m):
        if not m[i]:
            k = i
            while k < len(m) and not m[k]: k += 1
            if i > 0 and k < len(m) and (k - i) * win / SR >= 0.3: gaps.append((i + k) // 2 * win)
            i = k
        else: i += 1
    cuts = []
    for t in times:
        c = min(gaps, key=lambda x: abs(x - t * SR)); assert abs(c - t * SR) <= 0.8 * SR, f'{t}초 근처에 쉼 없음'; cuts.append(c)
    assert cuts == sorted(set(cuts))
    pad = np.zeros(int(SR * 0.08), dtype=np.float32)
    st = min(gaps, key=lambda x: abs(x - lead * SR)) if lead else 0
    for t, sg in zip(todo, [pcm[a:b] for a, b in zip([st] + cuts, cuts + [len(pcm)])]): write(wav_of(ep, cfg, t)[1], np.concatenate([pad, sg, pad]))
    print('  시각으로 자름', len(todo), '문장'); build(ep)

def fixcut(ep, gi, maxreq=9, dry=False, cap=0):
    # 받아쓰기 맞춤 자르기(10/1 E-1 사고 뒤 추가): 저장본을 모든 쉼(0.25초+)에서 조각내 조각마다 받아쓰고,
    # 조각을 대본 문장에 차례대로 붙여(DP, 글자 닮음 최대) 문장 파일을 만든다. 앞머리에 TTS가 읽어 버린 지시문(영어)은 버린다.
    import io, difflib, urllib.error
    cfg = lock(ep); g = pack(sections(ep), maxreq, cap)[gi]   # 녹음 때와 같은 --cap이어야 묶음 번호가 맞는다(10/9 C-1)
    texts = [speak(ep, t) for s in g for t in s['lines']]
    rk = hashlib.md5(('|'.join([cfg['model'], cfg['voice']] + texts)).encode()).hexdigest()[:16]
    pcm = np.fromfile(os.path.join(aud_dir(ep), '_raw', rk + '.pcm'), dtype=np.int16).astype(np.float32)
    m, win = loud_mask(pcm, SR); cuts, i = [], 0
    while i < len(m):
        if not m[i]:
            k = i
            while k < len(m) and not m[k]: k += 1
            if i > 0 and k < len(m) and (k - i) * win / SR >= 0.25: cuts.append((i + k) // 2 * win)
            i = k
        else: i += 1
    bounds = list(zip([0] + cuts, cuts + [len(pcm)]))
    cache = os.path.join(aud_dir(ep), '_raw', rk + '.chunks.json')
    heard = json.load(open(cache, encoding='utf-8')) if os.path.exists(cache) else {}
    for a, b in bounds:
        kk = f'{a}-{b}'
        if kk in heard: continue
        buf = io.BytesIO()
        with wave.open(buf, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm[a:b].astype(np.int16).tobytes())
        body = {'contents': [{'parts': [{'inlineData': {'mimeType': 'audio/wav', 'data': base64.b64encode(buf.getvalue()).decode()}},
                 {'text': 'Transcribe this short audio verbatim (Korean or English). Numbers as digits. Output only the transcript.'}]}], 'generationConfig': {'temperature': 0}}
        for tries in range(4):
            got = None
            for mdl in ['gemini-3.5-flash-lite', 'gemini-flash-lite-latest', 'gemini-3.1-flash-lite', 'gemini-3.5-flash']:
                try:
                    r = json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{mdl}:generateContent?key={key()}",
                        data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'}), timeout=120))
                    got = r['candidates'][0]['content']['parts'][0].get('text', '').strip(); break
                except Exception: pass
            if got is not None: break
            time.sleep(15)
        if got is None: print('  조각 받아쓰기 실패 — 멈춤'); return None
        heard[kk] = got; json.dump(heard, open(cache, 'w', encoding='utf-8'), ensure_ascii=False); time.sleep(1)
    H = [heard[f'{a}-{b}'] for a, b in bounds]
    norm = lambda t: re.sub('[^가-힣0-9]', '', t)
    # 한국어 한 글자도 없는 앞머리 조각 = 지시문 → 버림(앞머리만)
    lead = 0
    PROMPTISH = re.compile(r'Read these|Keep a quick|Pause briefly|narration|brisk|in order', re.I)
    while lead < len(H) and (not re.search('[가-힣]', H[lead]) or PROMPTISH.search(H[lead])): lead += 1
    last_p = max([j for j in range(min(len(H), 6)) if PROMPTISH.search(H[j])], default=-1)
    lead = max(lead, last_p + 1)                 # 지시문이 보인 조각까지는 무조건 버린다
    C = [norm(h) for h in H]; n, L = len(C), len(texts); T = [norm(t) for t in texts]
    def sim(a, b):   # 맞은 글자 − 남는 글자 절반(쓰레기 조각을 붙이면 손해)
        M = sum(x.size for x in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks()); return M - 0.5 * (len(a) - M) - 0.5 * (len(b) - M)
    NEG = -1e9; best = [[NEG] * (n + 1) for _ in range(L + 1)]; prv = [[-1] * (n + 1) for _ in range(L + 1)]
    for s0 in range(lead, min(n, lead + 5)): best[0][s0] = -0.5 * (s0 - lead)   # 앞머리 조각 더 버리기 허용(지시문을 한국어로 잘못 받아쓴 경우)
    for li in range(1, L + 1):
        for e in range(lead + 1, n + 1):
            for s0 in range(max(lead, e - 12), e):
                if best[li - 1][s0] == NEG: continue
                v = best[li - 1][s0] + sim(''.join(C[s0:e]), T[li - 1])
                if v > best[li][e]: best[li][e], prv[li][e] = v, s0
    if best[L][n] == NEG: print('  맞춤 실패'); return None
    seg, e = [], n
    for li in range(L, 0, -1): s0 = prv[li][e]; seg.append((s0, e)); e = s0
    seg.reverse(); ok = True; lead = seg[0][0]
    global LAST_FIX; LAST_FIX = (pcm, bounds, seg)   # 받아쓰기만 틀린 경우 부르는 쪽(lfretake)이 같은 경계로 자를 수 있게
    for (s0, e), t, tt in zip(seg, texts, T):
        got = ''.join(C[s0:e]); r = difflib.SequenceMatcher(None, got, tt).ratio()
        flag = '' if r >= 0.75 else '  <<< 낮음'
        if r < 0.75: ok = False
        print(f'  {r:.2f} [{bounds[s0][0] / SR:.1f}-{bounds[e - 1][1] / SR:.1f}s] {t[:24]} | 들림 {"".join(H[s0:e])[:40]}{flag}')
    if lead: print(f'  앞머리 {bounds[lead - 1][1] / SR:.1f}초 버림(지시문): {" ".join(H[:lead])[:60]}')
    if dry or not ok: return ok
    pad = np.zeros(int(SR * 0.08), dtype=np.float32)
    for (s0, e), t in zip(seg, texts):
        write(wav_of(ep, cfg, t)[1], np.concatenate([pad, pcm[bounds[s0][0]:bounds[e - 1][1]], pad]))
    print('  받아쓰기 맞춤으로 자름', L, '문장'); build(ep); return True

_ONES = {'하나': 1, '한': 1, '둘': 2, '두': 2, '셋': 3, '세': 3, '넷': 4, '네': 4, '다섯': 5, '여섯': 6, '일곱': 7, '여덟': 8, '아홉': 9}
_TENS = {'열': 10, '스무': 20, '스물': 20, '서른': 30, '마흔': 40, '쉰': 50, '예순': 60, '일흔': 70, '여든': 80, '아흔': 90}   # 12/8 PD: 60~90 빠져 '일흔여덟 번'·'여든세 번'을 맞게 듣고도 숫자 틀림(SN-1 3:19·4:11)
_SINO = {c: i for i, c in enumerate('영일이삼사오육칠팔구')}
def _sino(w):   # '사백구십' → 490 (만 아래만 — 만·억·조는 아래 단위 정규화가 맡는다)
    tot, cur = 0, 0
    for c in w:
        if c in _SINO: cur = _SINO[c]
        else: tot += (cur or 1) * {'십': 10, '백': 100, '천': 1000}[c]; cur = 0
    return tot + cur
def readback_num(t, words=False):
    # 대본·받아쓰기 숫자를 같은 꼴로: 쉼표 빼기, '5천7백'→5700, '8만 4,200'→84200·'27만 5천'→275000('만' 정규화, 2026-10-01 ai-lab 요청 — 거짓 경보였다).
    # words=True(받아쓰기 쪽만): 한글 숫자→아라비아. 받아쓰기 전용 모델은 '여덟 분기'처럼 들리는 대로 쓴다. 대본 쪽엔 쓰지 않는다
    # (대본 '세 회사'를 3으로 바꾸면 lite가 '새 회사'로 들은 걸 숫자 틀림으로 잡는다 — 대본에 아라비아로 쓴 숫자만 대조한다).
    t = t.replace(',', '')
    if words:
        t = re.sub(r'(?<![가-힣0-9])(?=[열스서마쉰한하두둘세셋네넷다여일아예])(열|스무|스물|서른|마흔|쉰|예순|일흔|여든|아흔)?\s?(하나|한|둘|두|셋|세|넷|네|다섯|여섯|일곱|여덟|아홉)?(?=\s?(?:분기|달|개|명|번|배|해|살|가지|곳|주|차례|장))',   # 장: '3장에서'를 '세 장에서'로 맞게 들은 것(C-2 1:35·2:26, 10/18 PD)
                   lambda m: str(_TENS.get(m.group(1), 0) + _ONES.get(m.group(2), 0)) if (m.group(1) or m.group(2)) else m.group(0), t)
        t = re.sub(r'(?<![가-힣0-9])([일이삼사오육칠팔구]?[십백천](?:[일이삼사오육칠팔구]?[십백천])*[일이삼사오육칠팔구]?)(?=\s?(?:만|억|조|원|배|%|퍼센트|분기|달|년|월|일|주))',
                   lambda m: str(_sino(m.group(1))), t)
        # 10/18 23:5x PD: 한 자리 달 이름('일 월'·'유월'·'시월')은 위 줄이 십·백·천을 요구해 못 바꿨다 — C-2 5:24 귀 셋 다 '일 월'로 맞게 듣고도 숫자 틀림
        # 10/23 PD: '0원'은 [영 원] — 두 귀가 '영원'으로 맞게 듣고도 숫자 틀림(J-1 6:23 '거의 0원이고요', 귀 넷 모두 '영원')
        t = re.sub(r'(?<![가-힣0-9])영\s?(?=원(?!히)|%|퍼센트|명|건)', '0', t)
        # 11/26 19:5x PD: 지수 이름 '나스닥 백'(대본 '나스닥100') — 뒤에 단위 없이 조사가 붙으면('나스닥 백에만') 위 십·백·천 줄이 못 바꿈.
        #   SQ-1 0:3 다시 받기 10번 중 4번은 두 귀 모두 '나스닥백에만 넣었다면 13억이 넘었고요'로 낱말을 맞게 듣고도 숫자 틀림(check/retake1126_old.txt).
        #   '나스닥' 바로 뒤 '백'만 바꾼다 — '나스덕·라스닥'처럼 이름이 달리 들린 건 그대로 잡힌다.
        # 12/8 PD: SN-1 다시 받기 뒤에도 귀 둘이 '나스딱백·나스닥벡'으로 적음(된소리·ㅐ/ㅔ 표기 차, readback_1208pd16*.log 9줄) — whisper turbo는 같은 소리를 '나스닥 100'으로 들음.
        #   첫 글자 '나'와 '스'가 맞은 것만 같은 이름으로 본다('라스딱·나스덕'은 그대로 잡힘).
        t = re.sub(r'나스[닥딱]\s?[백벡](?![가-힣]*만\s?원)', '나스닥100', t)
        # 12/7 PD: 단지 번호 '5단지'·'3단지'·'10단지'는 [오단지]·[삼단지]·[십단지]로 읽는다 — 귀가 맞게 듣고 한글로 적으면 숫자 틀림(MD-1 2:9·2:13·3:11, 귀 둘 '오단지'·'삼단지').
        #   붙여 쓴 꼴만 바꾼다('이 단지에'처럼 띄운 지시어는 그대로). 받아쓰기에 남는 숫자가 늘어나는 건 miss()가 대본 숫자만 보므로 해가 없다.
        t = re.sub(r'(?<![가-힣0-9])(십[일이삼사]?|일|이|삼|사|오|육|칠|팔|구)(?=단지)',
                   lambda m: str(_sino(m.group(1))), t)
        t = re.sub(r'(?<![가-힣0-9])(십이|십일|일|이|삼|사|오|유|육|칠|팔|구|시)\s?(?=월)',
                   lambda m: str({'십이': 12, '십일': 11, '일': 1, '이': 2, '삼': 3, '사': 4, '오': 5, '유': 6, '육': 6, '칠': 7, '팔': 8, '구': 9, '시': 10}[m.group(1)]), t)
    t = re.sub(r'(\d+)\s?천\s?(\d+)\s?백', lambda m: str(int(m.group(1)) * 1000 + int(m.group(2)) * 100), t)
    t = re.sub(r'(\d+)\s?천', lambda m: str(int(m.group(1)) * 1000), t)          # '9천'='9000'
    t = re.sub(r'(\d+)\s?백', lambda m: str(int(m.group(1)) * 100), t)
    t = re.sub(r'(\d+)만\s?(\d{1,4})(?!\d|\.\d|\s?[만억조%배년월일])', lambda m: str(int(m.group(1)) * 10000 + int(m.group(2))), t)
    t = re.sub(r'(\d+)만(?!\s?\d)', lambda m: str(int(m.group(1)) * 10000), t)
    return sorted(re.findall(r'\d+(?:\.\d+)?', t))

AGREE, OFF = 0.9, 0.85   # 10/18 벤치마크 지시 '합의오독': 두 모델끼리 ≥0.9로 같게 들었는데 대본과는 <0.85 → 사람 귀에도 그렇게 들린다
FLASH = 'gemini-3.5-flash'
# 10/19 PD: --whisper turbo면 large-v3-turbo(무료·로컬). C-2 20줄 시험에서 small은 '딸러·성품·이용남·인엔'처럼 낱말을 틀리고
#   turbo는 '달러·상품·2억·이 낸'으로 맞게 들음(같은 소리) — 고유명사 많은 편(H-2 래미안·리센츠·은마)에서 small 둘째 귀가 헛표시를 낸다.
WHISPER_SIZE = 'large-v3-turbo' if '--whisper' in sys.argv and sys.argv[sys.argv.index('--whisper') + 1] == 'turbo' else 'small'
WHISPER = 'whisper-turbo' if WHISPER_SIZE == 'large-v3-turbo' else 'whisper-small'
WHISPERS = ['whisper-small', 'whisper-turbo']
_WM = []
def tx_whisper(fn):
    """로컬 faster-whisper(ko)로 받아쓴다. 실패하면 None."""
    try:
        if not _WM:
            from faster_whisper import WhisperModel
            _WM.append(WhisperModel(WHISPER_SIZE, device='cpu', compute_type='int8'))
        segs, _ = _WM[0].transcribe(fn, language='ko', beam_size=5)
        return ''.join(x.text for x in segs).strip() or None
    except Exception as e:
        print('  whisper 실패:', str(e)[:80]); return None
SECOND = [FLASH, 'gemini-flash-latest']   # 3.5-flash 무료 한도 하루 20요청(10/18 06:3x 429 실측, quotaValue 20) — 한 편 150줄+는 못 받는다 → 다 쓰면 flash-latest로
#   10/18 10:4x PD: flash-lite-latest를 끝자리에 넣어 봤다가 뺌 — C-2 32줄 중 20줄 합의오독('정우'→'정모'·'세 해'→'새해'), 판단에 못 쓴다.
#   대신 --batch: 둘째 받아쓰기를 줄 20개씩 이어 붙인 소리 한 요청으로(1.5초 쉼, 대본 글자 맞춤으로 줄마다 자름) — 한 편 8요청이면 3.5-flash 20요청 안에 든다.
BATCH_N, BATCH_GAP = 20, 1.5
FIRST = ['gemini-3.5-flash-lite', 'gemini-3.1-flash-lite']
def split_by_script(texts, heard):
    # 묶음 받아쓰기 전체 글을 대본 줄 경계로 자른다: 한글·숫자·%만 남겨 글자 맞춤(difflib) → 대본 줄 [s,e)에 대응하는 들린 글자.
    #   모델은 줄이 아니라 문장마다 끊으므로(10/18 시험: 한 줄 두 문장이면 번호가 밀림) 번호에 기대지 않는다.
    import difflib
    norm = lambda x: re.sub(r'[^가-힣0-9%]', '', x or '')
    A = [norm(t) for t in texts]; a, b = ''.join(A), norm(heard)
    m = [0] * (len(a) + 1)
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        for k in range(i1, i2 + 1): m[k] = j1 + (round((k - i1) * (j2 - j1) / (i2 - i1)) if i2 > i1 else 0)
    out, s = [], 0
    for t in A: out.append(b[m[s]:m[s + len(t)]]); s += len(t)
    return out

def batch_second(ep, v, tx_raw, keys):
    # keys = [(at, wav경로)] → {at: (들린 글, 모델)}. 들린 글은 띄어쓰기·문장부호 없는 꼴(합의오독·숫자 대조는 한글·숫자만 본다).
    #   들린 글이 대본 줄 글자의 절반도 안 되는 묶음은 비운다(그 줄은 받아쓰기 실패로 남아 관문이 막는다 — 지어 맞추지 않음).
    import io
    out = {}; txt = {f'{si}:{li}': l['text'] for si, s in enumerate(v['sections']) for li, l in enumerate(s['lines'])}
    for i in range(0, len(keys), BATCH_N):
        chunk = keys[i:i + BATCH_N]; parts = []
        for _, fn in chunk:
            a, sr = read(fn); parts += [a, np.zeros(int(sr * BATCH_GAP), dtype=a.dtype)]
        buf = io.BytesIO()
        with wave.open(buf, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.concatenate(parts).astype(np.int16).tobytes())
        prompt = ('Transcribe this Korean audio verbatim exactly as heard (do not fix grammar or guess intended words). '
                  'Put a line break at each long silence. Write numbers exactly as spoken using digits.')
        for m in SECOND:
            if m in _DEAD: continue
            heard = tx_raw(buf.getvalue(), m, prompt)
            if heard is None: continue
            segs = split_by_script([txt[at] for at, _ in chunk], heard)
            tot = sum(len(re.sub(r'[^가-힣0-9%]', '', txt[at])) for at, _ in chunk)
            if sum(map(len, segs)) < tot * 0.5: print(f'  묶음 {i // BATCH_N + 1}: 들린 글 너무 짧음({m}) — 비움'); break
            for (at, _), h in zip(chunk, segs): out[at] = (h, m)
            print(f'  묶음 {i // BATCH_N + 1}: {len(chunk)}줄 {m}'); break
        time.sleep(3)
    return out
_DEAD = set()                              # 이번 실행에서 하루 한도(PerDay 429)가 난 모델 — 다시 부르지 않는다
_NUMCH = set('영일이삼사오육칠팔구십백천만억조원퍼센트하나둘셋넷다섯여섯일곱여덟아홉열스무물서른마흔쉰예순일흔여든아흔한두세네째')
def _same_sound(t):
    # 10/19 PD: 소리가 같은데 받아쓰기 표기만 갈리는 자리를 같은 글자로 맞춘다(대본·받아쓰기 둘 다) — H-2 9줄이 3~4번 다시 받아도 매번 같은 표기(래→레·계→개·옆의→옆에)로 걸려
    #   녹음으로는 풀 수 없던 것. ① 낱말 첫 글자 아닌 '의'→'에'(표준 발음법 제5항 다만 3·4: 조사 '의'는 [에]도 허용)
    #   ② ㅖ→ㅔ(초성 ㄹ·ㅇ 빼고, 같은 항 다만 2) ③ ㅐ→ㅔ(두 귀가 같은 소리를 매번 다르게 적음). 다른 글자로 들린 오독(은마→음마·엘스→의)은 그대로 잡는다.
    t = t.replace('KODEX', '코덱스')   # 10/20 PD: 상품 이름 KODEX는 [코덱스] — 한글만 남기면 빠져 두 귀의 '코덱스'가 합의오독으로 걸림(X-1 2:6)
    t = t.replace('㎡', '제곱미터')   # 10/21 PD: 대본 '㎡'는 [제곱미터](H-3 say.json) — 두 귀가 '제곱미터'로 맞게 적어도 기호와 안 맞아 합의오독으로 걸림(H-3 1:10 등 9줄)
    t = t.replace('예요', '에요').replace('들이고', '드리고')   # 10/21 PD: '넓이예요'·'들이고'는 [넓이에요]·[드리고](연음, 표준 발음법 제13항) — 두 귀가 매번 소리 나는 대로 적음(H-3 5:9·7:1 다시 받기 3번 같음)
    for _k in ('제피큐', '제피', '슈드', '타이거', '디보'): t = t.replace(_k, '')   # 10/26 PD: 영문 종목 이름(JEPQ·JEPI·SCHD·TIGER·DIVO)을 두 귀가 한글로 적음 — 대본 쪽은 한글만 남기면 빠지니 받아쓰기 쪽 한글 읽기도 뺀다(D-ETF-1 합의오독 20여 줄)
    t = re.sub(r'나스닥\s?(?:100|백|벡)', '나스닥', t.replace('나스딱', '나스닥'))   # 12/8 PD: 글자 비교에선 지수 이름의 '100'(대본 숫자)↔'백'(귀 한글)을 양쪽 다 뺀다 — 숫자 100은 readback_num(miss)이 따로 본다(SN-1 4:16·5:13 '100의→백에' 헛걸림)
    # 12/8 PD: 같은 이름의 된소리 표기(SN-1 2:3·3:18·4:16 귀 둘 '나스딱백') — '라스딱'처럼 첫 글자가 다르면 그대로 잡힘
    t = re.sub(r'iN', '인', t)   # 10/20 PD: '지식iN'은 [지식인] — 한글만 남기면 'iN'이 빠져 두 귀의 '인'이 합의오독으로 걸림(X-1 0:6)
    t = re.sub(r'(?<=[가-힣])의', '에', t)
    def f(c):
        o = ord(c) - 0xAC00
        if not 0 <= o < 11172: return c
        ini, med, fin = o // 588, (o % 588) // 28, o % 28
        if med == 1 or (med == 7 and ini not in (5, 11)): med = 5   # ㅐ(1)·ㅖ(7, 초성 ㄹ=5·ㅇ=11 제외) → ㅔ(5)
        if med == 11: med = 5   # 10/20 PD: ㅚ(11) → ㅔ — 표준 발음법 제4항 붙임 'ㅚ는 [ㅞ]로 발음함도 허용', 두 귀가 [ㅞ]의 반모음을 빼고 '데·대'로 적음(X-1 3:28 '되바꿀'→'대바꿀' 다시 받기 2번 같음)
        return chr(0xAC00 + ini * 588 + med * 28 + fin)
    t = ''.join(map(f, t))
    # ④ 받침 ㄴ + 다음 글자 초성 ㅁ(띄어쓰기 없이) → 받침 ㅁ: Charon이 '은마'를 [음마]로 읽는다(양순음화 — 표준 발음은 아니지만 입말 그대로).
    #   10/19 H-2: 시험 합성 30여 번 대부분 [음마], 두 귀 모두 '음마'로 적음 · 같은 소리를 '단지 이름이 뭐냐'고 물으면 제미나이 두 모델 모두 '은마'(check/readback_review_1019.md).
    #   '엄마'처럼 모음까지 달리 들린 건 그대로 잡는다. ㄴ+ㅂ·ㅍ는 아직 안 넣음(근거 없음).
    t = re.sub(r'[가-힣](?=[마-밓])', lambda m: chr(ord(m.group()) + 12) if (ord(m.group()) - 0xAC00) % 28 == 4 else m.group(), t)
    # ⑤ 10/20 PD: 받침 ㅅ + 다음 글자 초성 ㅅ(띄어쓰기 없이) → 받침 없앰. 사이시옷 '햇수'는 표준 발음법 제30항 1에 따라 [해쑤]·[핻쑤] 둘 다 표준 —
    #   T-1 0:2 '햇수예요'를 다시 받기 3번 모두 두 귀가 '해수'·'횟수'로 적음(readback 1020). 모음이 달리 들린 '횟수'는 이 규칙으로도 그대로 잡힌다.
    t = re.sub(r'[가-힣](?=\s*[사-싷])', lambda m: chr(ord(m.group()) - 19) if (ord(m.group()) - 0xAC00) % 28 == 19 else m.group(), t)
    return t
# ⑥ 10/23 PD: 연음(표준 발음법 제13·14항 — 받침 뒤 모음으로 시작하는 조사·어미는 받침을 뒤 음절 첫소리로 옮겨 발음)·ㅎ 탈락(제12항 4)·
#   구개음화(제17항)·비음화(제18항). 두 귀가 소리 나는 대로 적은 J-1 '예순은→예수는'·'할인이→하리니'·'부부는/부분은' 같은 줄이
#   글자 경계만 달라 합의오독으로 걸림(readback_1023pd·pd2 17줄, 두 귀 모델을 바꿔도 같음). 두 쪽을 한글만 남긴 뒤 연음을 적용해 한 번 더 비교하고, 연음 전·후 두 비교에 모두 남은 자리만 오독으로 본다
#   (연음은 글자 수를 안 바꿔 자리가 맞음 — 숫자로 적힌 '70이면'처럼 한쪽만 연음이 걸려 새로 생기는 차이는 연음 전 비교에 없어 빠진다).
_LI_ONE = {1: 0, 2: 1, 4: 2, 7: 3, 8: 5, 16: 6, 17: 7, 19: 9, 20: 10, 22: 12, 23: 14, 24: 15, 25: 16, 26: 17}
_LI_TWO = {3: (1, 9), 5: (4, 12), 6: (4, None), 9: (8, 0), 10: (8, 6), 11: (8, 7), 12: (8, 9), 13: (8, 16), 14: (8, 17), 15: (8, None), 18: (17, 9)}
def _liaison(t):
    c = list(t)
    for i in range(len(c) - 1):
        a, b = ord(c[i]) - 0xAC00, ord(c[i + 1]) - 0xAC00
        if not (0 <= a < 11172 and 0 <= b < 11172): continue
        fin, ini2 = a % 28, b // 588
        if ini2 == 11 and fin not in (0, 21):   # 뒤 음절 첫소리 ㅇ — ㅇ 받침은 옮기지 않음
            if fin == 27: keep, mv = 0, None   # ㅎ 탈락
            elif fin in _LI_TWO: keep, mv = _LI_TWO[fin]
            else: keep, mv = 0, _LI_ONE.get(fin)
            if mv is None and fin != 27 and fin not in _LI_TWO: continue
            c[i] = chr(0xAC00 + a - fin + keep)
            if mv is not None:
                med2 = (b % 588) // 28
                if med2 == 20 and mv in (3, 16): mv = 12 if mv == 3 else 14   # 구개음화 ㄷ·ㅌ+이 → 지·치
                c[i + 1] = chr(0xAC00 + mv * 588 + b % 588)
        elif ini2 in (2, 6):   # 비음화: 뒤 첫소리 ㄴ·ㅁ
            to = 21 if fin in (1, 2, 3, 9, 24) else 4 if fin in (7, 19, 20, 22, 23, 25, 27) else 16 if fin in (11, 14, 17, 18, 26) else 0
            if to: c[i] = chr(0xAC00 + a - fin + to)
    return ''.join(c)
def _spots(script, heard):
    # 대본(한글만) 기준으로 받아쓰기가 바꾼 자리 [i1,i2) 목록. 빠진 글자(delete)와 숫자 말↔숫자 표기 차이는 뺀다
    #   (대본 '열네 해'를 '14해'로 쓰면 '열네'가 빠진 것으로 보인다 — 오독이 아니다).
    import difflib
    # ⑦ 10/27 PD: 대본의 영문 이름(SCHD·JEPQ·PLUS·DB·S&P 등)은 '#' 한 칸으로 남긴다 — 예전엔 한글만 남겨 빠졌고, 두 귀가 그 자리에 적은 한글 읽기
    #   (슈더·슈도·쇼도·제피크·재피·플러스·디비)가 매번 합의오독으로 걸림(D-ETF-1 10/22 녹음 17줄, 이름마다 철자를 늘어놓던 10/26 방식은 끝이 없음).
    #   '#' 자리를 바꾼 것·'#' 바로 옆에 끼어든 것만 뺀다. 이름 밖에서 다르게 들린 자리는 그대로 잡는다.
    a = re.sub(r'[^가-힣#]', '', _same_sound(re.sub(r'[A-Za-z][A-Za-z0-9&]*', '#', script)))
    b = re.sub(r'[^가-힣]', '', _same_sound(heard or ''))
    def ops(a, b):
        out = []
        for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if op in ('equal', 'delete'): continue
            if '#' in a[i1:i2] and not a[i1:i2].replace('#', ''): continue
            if op == 'insert' and '#' in a[max(0, i1 - 1):i1 + 1]: continue
            seg = a[i1:i2] + b[j1:j2]
            if seg and set(seg) <= _NUMCH | {'첨', '함'}: continue   # ⑦ '천만·한마' 등 숫자 말에 ④(ㄴ+ㅁ→ㅁ)가 걸려 생긴 '첨·함'(D-ETF-1 5:11 '천만 원'→'첨만')
            out.append((i1, i2, a[i1:i2], b[j1:j2]))
        return out
    lia = ops(_liaison(a), _liaison(b))   # ⑥ 10/23 연음 뒤 비교 — 두 비교 모두에 있는 자리만
    return [(i1, i2, sa.replace('#', ''), sb) for i1, i2, sa, sb in ops(a, b) if any(i1 <= y[1] and y[0] <= i2 for y in lia)]
def consensus(script, h1, h2, win=2):
    # 10/18 합의오독(국소): 두 모델이 대본의 같은 자리(앞뒤 2글자 안)를 둘 다 다르게 들었으면 사람 귀에도 그렇게 들린다.
    #   문장 전체 일치율로는 '안이었거든요'→'아니었거든요'(C-2 4:5, 0.81~0.84) 같은 한 낱말 뒤집힘이 안 잡힌다.
    if not (h1 and h2): return []
    s1, s2 = _spots(script, h1), _spots(script, h2)
    return [(x[2] or '·', x[3], y[3]) for x in s1 for y in s2 if x[0] - win <= y[1] and y[0] - win <= x[1]]

def readback(ep, only=None, resume=False, batch=False, offline=False):
    # 공개 전 필수(lessons 9): 문장마다 받아써서 대본 숫자와 대조하고, 길이가 대본보다 훨씬 긴 문장(지시문을 읽은 앞머리 의심)을 찾는다.
    # 숫자가 다르게 들리면 다른 받아쓰기 모델 2개로 더 듣고, 셋 중 둘 이상이 대본과 다를 때만 '다시 만들 문장'으로 적는다.
    # 10/18: 줄마다 gemini-3.5-flash로 한 번 더 받아쓴다(합의오독). R-1 2:5 '안 했어도'→'안 해서'를 sim 0.78 무표시로 '일치'라 읽었던 것.
    #   only(부분)도 voice_readback.json에 합쳐 쓴다 — ytlong gate C-readback은 전체 파일 하나만 본다. --resume: 같은 글·같은 소리로 이미 통과한 줄은 건너뜀.
    import io, difflib, urllib.error
    v = json.load(open(os.path.join(ep, 'voice.json'), encoding='utf-8')); out, bad = [], []
    os.makedirs(os.path.join(ep, 'check'), exist_ok=True)   # 10/14 PD: check 폴더 없는 새 편에서 다 받아쓰고 저장에서 죽던 것
    full = os.path.join(ep, 'check', 'voice_readback.json')
    old = {}
    if os.path.exists(full):
        try: old = {x['at']: x for x in json.load(open(full, encoding='utf-8'))}
        except Exception: old = {}
    num = readback_num
    def tx(fn, mdl):
        a, sr = read(fn); buf = io.BytesIO()
        with wave.open(buf, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes(a.astype(np.int16).tobytes())
        parts = [{'inlineData': {'mimeType': 'audio/wav', 'data': base64.b64encode(buf.getvalue()).decode()}}]
        if 'transcribe' not in mdl: parts.append({'text': 'Transcribe this Korean audio verbatim. Write numbers exactly as spoken using digits.'})
        body = {'contents': [{'parts': parts}], 'generationConfig': {'temperature': 0}}     # 받아쓰기 전용 모델은 지시문 없이 오디오만
        for tries in range(2 if 'transcribe' in mdl else 3):
            if 'transcribe' in mdl: time.sleep(21)      # 전용 모델 무료 한도가 작다(ai-lab 10-01 실측 429)
            try:
                r = json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{mdl}:generateContent?key={key()}",
                    data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'}), timeout=120))
                p0 = r['candidates'][0]['content']['parts'][0]          # 전용 모델은 text가 아니라 audioTranscription.text로 준다
                return (p0.get('text') or p0.get('audioTranscription', {}).get('text', '')).strip()
            except urllib.error.HTTPError as e:
                if e.code == 429 and 'PerDay' in e.read().decode(errors='ignore'): _DEAD.add(mdl); return None
                time.sleep((25 if e.code == 503 else 10) * (tries + 1))   # 503(과부하)은 길게 기다린다 — 10/18 flash-latest 503 연속
            except Exception: time.sleep(10 * (tries + 1))
        return None
    def tx_raw(wavbytes, mdl, prompt):
        body = {'contents': [{'parts': [{'inlineData': {'mimeType': 'audio/wav', 'data': base64.b64encode(wavbytes).decode()}}, {'text': prompt}]}], 'generationConfig': {'temperature': 0}}
        for tries in range(3):
            try:
                r = json.load(urllib.request.urlopen(urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{mdl}:generateContent?key={key()}",
                    data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'}), timeout=300))
                return r['candidates'][0]['content']['parts'][0].get('text', '').strip()
            except urllib.error.HTTPError as e:
                if e.code == 429 and 'PerDay' in e.read().decode(errors='ignore'): _DEAD.add(mdl); return None
                time.sleep((25 if e.code == 503 else 10) * (tries + 1))
            except Exception: time.sleep(10 * (tries + 1))
        return None
    if offline:   # 10/18 PD rescore: API 없이 저장된 받아쓰기(heard)로 판정만 다시 — 판정 코드를 고친 뒤 쓴다. 소리·글이 바뀐 줄은 다시 받아야 하니 건너뜀
        byfn = {os.path.join(PUB, o['audio'].replace('/', os.sep)): o for o in old.values() if o.get('audio')}
        def tx(fn, mdl):
            o = byfn.get(fn); h = (o or {}).get('heard') or []; ms = (o or {}).get('models') or []
            return h[ms.index(mdl)] if mdl in ms and ms.index(mdl) < len(h) else None
    pre = {}
    if batch:   # 둘째 받아쓰기를 먼저 묶음으로(이번에 다시 볼 줄만)
        keys = []
        for si, sec in enumerate(v['sections']):
            for li, l in enumerate(sec['lines']):
                at = f'{si}:{li}'; o = old.get(at)
                if (only and at not in only) or not l.get('audio'): continue
                if resume and o and o.get('text') == l['text'] and o.get('audio') == l['audio'] and set(SECOND + WHISPERS) & set(o.get('models', [])) and not o.get('flag'): continue
                # 12/18 코디(BD-1 1:5·3:3·5:17): 묶음 귀는 문장부호를 지운 꼴로 받아 '4.2'→'42'·'50.3%'→'503%'·'2,900'처럼 소수점·자릿점을 떨어뜨린다 — 그 줄은 숫자 헛표시.
                #   소수점·자릿점 숫자가 있는 줄은 묶음에 넣지 않고 아래 tx2가 줄마다 둘째 귀(SECOND→Whisper)로 받는다. 정수('2025년 10월 15일')는 묶음에서도 맞게 들림(같은 로그).
                if re.search(r'\d[.,]\d', l['text']): continue
                keys.append((at, os.path.join(PUB, l['audio'].replace('/', os.sep))))
        print(f'  둘째 받아쓰기 묶음: {len(keys)}줄 → {(len(keys) + BATCH_N - 1) // BATCH_N}요청')
        pre = batch_second(ep, v, tx_raw, keys)
    l_text = {f'{si}:{li}': l['text'] for si, sec in enumerate(v['sections']) for li, l in enumerate(sec['lines'])}
    def tx2(fn, at=None):
        if offline:
            o = old.get(at) or {}; ms = o.get('models') or []; h = o.get('heard') or []
            return (h[1], ms[1]) if len(ms) > 1 and len(h) > 1 else (None, FLASH)
        if batch and (at in pre or not re.search(r'\d[.,]\d', l_text.get(at, ''))): return pre.get(at, (None, FLASH))   # 묶음에서 뺀 소수점 줄만 아래 줄마다
        for m in SECOND:
            if m in _DEAD: continue
            h = tx(fn, m)
            if h is not None: return h, m
        # 10/18 23시 사장님 "니가 읽으면 되잖아" — 제미나이 둘째 귀가 하루 한도(429)면 로컬 Whisper small(제미나이와 다른 모델)을 둘째 귀로 쓴다.
        h = tx_whisper(fn)
        if h is not None: return h, WHISPER
        return None, SECOND[-1]
    hg = lambda x: re.sub(r'[^가-힣]', '', _same_sound(x or ''))   # 10/19 PD: 일치율도 같은 소리 표기를 맞춘 뒤(_same_sound)
    sm = lambda a, b: difflib.SequenceMatcher(None, hg(a), hg(b)).ratio()
    def save():
        merged = dict(old); merged.update({x['at']: x for x in out})
        keys = [f'{si}:{li}' for si, sec in enumerate(v['sections']) for li, l in enumerate(sec['lines']) if l.get('audio')]
        rows = [merged[k] for k in keys if k in merged]          # voice.json에 없는 옛 줄은 버린다(줄 수 대조가 맞게)
        json.dump(rows, open(full, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    fails = 0
    for si, sec in enumerate(v['sections']):
        for li, l in enumerate(sec['lines']):
            at = f'{si}:{li}'
            if only and at not in only: continue
            if not l.get('audio'): continue
            o = old.get(at)
            if resume and o and o.get('text') == l['text'] and o.get('audio') == l['audio'] and set(SECOND + WHISPERS) & set(o.get('models', [])) and not o.get('flag'): continue
            if offline and not (o and o.get('text') == l['text'] and o.get('audio') == l['audio']): continue
            # 10/19 PD: 예고 줄 끝 '(재사용 N장)'은 대본 머리말대로 읽지 않는 메모 — 대조 글에서 뺀다(H-2 0:2~0:4가 '2·3'을 못 들었다고 숫자 표시)
            spoken = re.sub(r'\s*\(재사용 \d+장\)', '', l['text'])
            # 11/18 PD: 대본 글 '60~70%'를 말(say)은 '육십퍼센트에서 칠십퍼센트'로 읽는다 — 두 귀가 다 '60%에서 70%'로 맞게 들어도 '~'↔'에서'가 합의오독으로 잡히던 것(H-5 0:4·4:21)
            if '에서' in l.get('say', ''):
                spoken = re.sub(r'(\d)\s*~\s*(\d+)\s*%', r'\1%에서 \2%', spoken); spoken = re.sub(r'(\d)\s*~\s*(\d)', r'\1에서 \2', spoken)
            fn = os.path.join(PUB, l['audio'].replace('/', os.sep)); want = num(spoken)
            # 10/19 PD: 첫 귀 3.5-flash-lite가 하루 한도(500)면 3.1-flash-lite로 — 첫 귀만 바꾸고 둘째 귀·판정은 그대로(쓴 모델 이름은 models에 남는다)
            m1 = ((o or {}).get('models') or [FIRST[0]])[0] if offline else next((m for m in FIRST if m not in _DEAD), FIRST[-1]); h1 = tx(fn, m1)   # offline은 저장된 첫 귀 그대로
            if h1 is None and m1 in _DEAD and m1 != FIRST[-1]: m1 = FIRST[FIRST.index(m1) + 1]; h1 = tx(fn, m1)
            hf, mf = tx2(fn, at)
            votes = [h1, hf]; models = [m1, mf]
            # 12/17 PD 헛표시 둘(BD-1): ① 귀가 숫자 없이 대본 말과 한글이 똑같이 적으면(띄어쓰기만 다름 '주공 사단지'→'주공사 단지', '세'→'새') 들은 것
            #   ② 단위 '호'는 ㅎ이 약해져 '오'로 들린다 — '만 천 호'를 11,005·11,500으로 적음(2:5). TTS 글에 '오백'이 없으니 want+5·+500만 같은 값으로 본다.
            def miss(h):
                if not re.search(r'\d', h) and hg(h) == hg(l['say']): return []
                got = num(h, words=True); ho = bool(re.search(r'\d\s*[천백만]?\s*호(?![가-힣])|[천백만]\s*호', spoken))
                return [x for x in want if x not in got and not (ho and str(x).isdigit() and {str(int(x) + 5), str(int(x) + 500)} & {str(g) for g in got})]
            if any(h is not None and miss(h) for h in votes):
                # 추가 표 중 하나는 받아쓰기 전용 모델(lite 계열은 같이 흔들린다 — ai-lab/bench/2026-10-01-transcribe.md). 429면 lite 표.
                h2, m2 = tx(fn, 'gemini-3.5-transcribe'), 'gemini-3.5-transcribe'
                if h2 is None: h2, m2 = tx(fn, 'gemini-flash-lite-latest'), 'gemini-flash-lite-latest'
                votes += [h2]; models += [m2]
            wrong = sum(1 for h in votes if h is not None and miss(h))
            slow = est(l['say']) / max(l['sec'] / (l.get('tempo') or 1), 0.1) < 3.6      # 대본보다 훨씬 김 = 지시문 앞머리 의심
            # 글자 일치율(한글만, 숫자·띄어쓰기 뺌) — 숫자만 보면 앞뒤 문장이 한 칸 밀려도 못 잡는다(10/3 PD N-1 손자르기에서 발견)
            ds = lambda h: max(sm(l['say'], h), sm(spoken, h))   # 10/18 18시 PD: say(숫자 말)만 대면 '2008년'·'37%'로 받아쓴 맞는 줄이 0.79로 떨어져 헛표시(C-2 1:18) — 글·말 중 가까운 쪽
            sim = max((ds(h) for h in votes if h), default=0)
            shift = h1 is not None and sim < 0.75
            pair = sm(h1, hf) if (h1 and hf) else None
            agree = pair is not None and pair >= AGREE and max(ds(h1), ds(hf)) < OFF
            spots = consensus(spoken, h1, hf)          # 대본 글(숫자 표기)과 맞대야 받아쓰기의 '30%'와 어긋나지 않는다
            # 11/13 PD: 국소 자리(spots)가 0이고 대본 숫자도 두 귀 다 들었는데 문장 전체 일치율만 낮은 줄 = 숫자 말↔숫자 표기 차이뿐
            #   (N-3 2:14 '연봉 8천.'↔'연봉8000' 0.80·2:13 '열아홉 명'↔'19명'·2:15 '백 명'↔'100명' — 두 귀 모두 맞게 들음, readback_1113pd3.log).
            #   숫자 글자·숫자 말 글자를 양쪽에서 빼고도 일치율이 OFF 밑이면 그대로 잡는다.
            if agree and not spots and not any(h is not None and miss(h) for h in (h1, hf)):
                _nn = lambda t: re.sub(r'[^가-힣]', '', t or '').translate({ord(c): None for c in _NUMCH})
                if max(sm(_nn(spoken), _nn(h1)), sm(_nn(spoken), _nn(hf))) >= OFF: agree = False
            if spots: agree = True
            failed = h1 is None or hf is None
            flag = ('숫자 ' if wrong >= 2 else '') + ('길이 ' if slow else '') + (f'밀림의심({sim:.2f}) ' if shift else '')                 + (f'합의오독({pair:.2f}/{max(ds(h1), ds(hf)):.2f} ' + ' '.join(f'{a}→{b}/{c}' for a, b, c in spots[:3]) + ') ' if agree else '') + ('받아쓰기 실패' if failed else '')
            out.append({'at': at, 'text': l['text'], 'say': l['say'], 'audio': l['audio'], 'heard': votes, 'models': models,
                        'sim': round(sim, 2), 'pair': pair and round(pair, 2), 'flag': flag.strip(), **({'batch2': True} if batch else {})})
            if flag.strip(): bad.append(f'{at} {flag.strip()} | {l["text"][:30]} | 들림 {(hf or h1 or "")[:40]}')
            fails = fails + 1 if (h1 is None if batch else failed) else 0   # 10/18 PD: 묶음 모드에서 둘째 묶음 하나가 비면(C-2 묶음 5) 그 20줄 때문에 뒤 75줄을 못 보고 멈추던 것 — 연속 실패는 첫 모델(줄마다 요청)로만 센다
            if len(out) % 10 == 0: save()
            if fails >= 5 and not offline: print('  받아쓰기 5줄 연속 실패(429·503 추정) — 여기서 멈춤, 다음 회차 --resume'); save(); bad.append('중단'); break
            if not offline: time.sleep(2)
        if fails >= 5 and not offline: break
    save()
    if only: json.dump(out, open(os.path.join(ep, 'check', 'voice_readback_part.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'받아쓰기 대조 {len(out)}문장 · 걸린 문장 {len(bad)}'); [print('  ' + b) for b in bad]
    return not bad

def signed_ok(ep):
    """10/29 PD(today.md 요청): 녹음은 편집 서명된 원고로만 — script.md 바이트 sha256 = script.md.edit.json sha, say_v*.txt가 있으면 say_sha와 같은 파일도 있어야."""
    p = os.path.join(ep, 'script.md.edit.json')
    try: d = json.load(open(p, encoding='utf-8'))
    except Exception: return '편집 통과 표시(script.md.edit.json) 없음·못 읽음 — firemap-editor 서명 뒤 녹음'
    if (d.get('sha') or '').lower() != hashlib.sha256(open(os.path.join(ep, 'script.md'), 'rb').read()).hexdigest():
        return 'script.md가 편집 서명 뒤 바뀜(sha 다름) — 재서명 뒤 녹음'
    sys.path.insert(0, HERE); import aitell
    f, prob = aitell.signed_say(ep)
    return prob if prob and 'say_sha' in prob else ''

if __name__ == '__main__':
    cmd, ep = sys.argv[1], os.path.abspath(sys.argv[2]); mr = int(sys.argv[sys.argv.index('--maxreq') + 1]) if '--maxreq' in sys.argv else 9
    if cmd in ('make', 'retake', 'fixcut', 'cutat') and '--dry' not in sys.argv:
        _sg = signed_ok(ep)
        if _sg: sys.exit('녹음 안 함 — ' + _sg)
        _ug = unit_gate(ep)   # B-62: 한 줄이라도 단위 읽기표가 없으면 아무 줄도 받지 않는다(반쯤 받은 편이 남지 않게)
        if _ug: sys.exit('녹음 안 함 — 단위 읽기표 없음(B-62): ' + ' · '.join(_ug[:8]) + (f' 외 {len(_ug) - 8}' if len(_ug) > 8 else '') + ' → 편 say.json에 "920m"→"920미터"·"㎡"→"제곱미터"')
    cap = int(sys.argv[sys.argv.index('--cap') + 1]) if '--cap' in sys.argv else 0
    if cmd == 'readback': sys.exit(0 if readback(ep, sys.argv[3].split(',') if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else None, resume='--resume' in sys.argv, batch='--batch' in sys.argv, offline='--offline' in sys.argv) else 1)
    elif cmd == 'fixcut': fixcut(ep, int(sys.argv[3]), mr, dry='--dry' in sys.argv, cap=cap)
    elif cmd == 'cutat': cutat(ep, int(sys.argv[3]), [float(x) for x in sys.argv[4].split(',')], mr, cap)
    elif cmd == 'plan' or (cmd == 'make' and '--dry' in sys.argv): make(ep, mr, dry=True, cap=cap)   # 11/30 PD: make --dry가 서명 검사만 건너뛰고 실제 녹음하던 구멍
    elif cmd == 'make':
        n = sum(len(x['lines']) for x in sections(ep)); cap_n = CHIRP_MAX_LINES if is_chirp(lock(ep)) else MAX_LINES
        try: _pa = json.load(open(os.path.join(ep, 'meta.json'), encoding='utf-8')).get('publishAt') or '9'
        except Exception: _pa = '9'
        import research_gate
        if _pa >= research_gate.TOC_FROM and not os.path.exists(os.path.join(ep, 'voice.json')):   # 10/19 사장님: 목차 근거 없는 대본은 녹음 전에 막는다(새 편만)
            _tb = research_gate.toc_check(ep)
            if _tb: sys.exit('녹음 안 함 — 목차 맞대기 관문: ' + ' · '.join(_tb))
        if n > cap_n and '--over' not in sys.argv:   # 10/6 순돌이: 무료 한도 한 창(16:00 초기화)에 약 100줄 — 넘으면 이틀에 나눠 녹음돼 목소리가 달라진다(R-1 +8.3%). RULES '하루 녹음 한도 안 길이'
            sys.exit(f'말하는 줄 {n}줄 > {cap_n}줄 — 한 창에 다 녹음되지 않음. 대본을 줄인 뒤 녹음(결제 연결 전까지)')
        make(ep, mr, first=int(sys.argv[sys.argv.index('--first') + 1]) if '--first' in sys.argv else 0, cap=cap,
             gate=float(sys.argv[sys.argv.index('--gate') + 1]) if '--gate' in sys.argv else 0.0,
             budget=int(sys.argv[sys.argv.index('--budget') + 1]) if '--budget' in sys.argv else 0)
    elif cmd == 'retake': retake(ep, sys.argv[3].split(','), int(sys.argv[sys.argv.index('--takes') + 1]) if '--takes' in sys.argv else 1,
                                         float(sys.argv[sys.argv.index('--tol') + 1]) if '--tol' in sys.argv else 0.25, nat='--nat' in sys.argv)
    elif cmd == 'check': sys.exit(0 if check(ep, sys.argv[3] if len(sys.argv) > 3 else None) else 1)
