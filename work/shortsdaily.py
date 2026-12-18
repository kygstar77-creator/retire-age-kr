# 쇼츠 하루 2~3편 발행 — 2026-09-29 사장님 "그럼 그렇게 해"
#   py -3.12 work/shortsdaily.py status                      오늘 올린 편수·마지막 발행·쓴 원고 목록
#   py -3.12 work/shortsdaily.py check   <spec.json>          숫자 대조·글 길이만 본다(만들지 않음)
#   py -3.12 work/shortsdaily.py whole   <spec.json>          렌더 + 전체 영상 점검 5개(소리·빈 곳 40%·멈춤 5초·제목 숫자·눈 점검) + 3초 판
#   py -3.12 work/shortsdaily.py publish <spec.json>          대조 → 영상 → 전체 영상 점검 → 유튜브 공개 → 기록
#   py -3.12 work/shortsdaily.py feed [일수=14]              공개 48시간 쇼츠 피드 유입 50 미만 편(11/19)
#   py -3.12 work/shortsdaily.py d7                          편별 공개 뒤 7일 조회·구독 증가를 log.jsonl에 채운다(ytanalytics 토큰)
#
# 왜 하루 3편까지인가(work/research/shorts-research.md):
#   - 유튜브 스팸 정책 원문: "자동화 도구나 AI를 사용해 최소한의 수정만 거친 유사 콘텐츠를 대량으로 생성하는 행위",
#     "콘텐츠를 반복적으로 또는 템플릿을 사용해 제작하는 행위" — 삭제·경고 대상.
#   - 경쟁 최대가 하루 4.6편(어른의금융수업), 추천 신호에 업로드 빈도는 없다.
# 숫자 규칙: 영상·제목·설명에 나오는 숫자는 전부 spec의 facts 파일(원고 조사 사실표)에 있어야 한다. 없으면 올리지 않는다.
import sys, os, re, json, time, datetime
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
OUT = os.path.join(HERE, 'research', 'cardshorts'); os.makedirs(OUT, exist_ok=True)
LOG = os.path.join(OUT, 'log.jsonl')
def _cadence_gap_h(default=2):
    """E-08(기준 리뉴얼 10/19): 쇼츠 최소 간격 = slots.json cadence.shorts 가장 짧은 칸 간격(시간, 내림). 경쟁 974편: 간격과 조회는 상관없음
    (2시간 안 0.99·2~5시간 1.01·5~12시간 0.94·12시간+ 1.01배) — 숫자는 칸 시각에서만 나온다. 못 읽으면 2."""
    try:
        c = json.load(open(os.path.join(HERE, 'research', 'slots.json'), encoding='utf-8'))['cadence']['shorts']
        m = sorted(int(x[:2]) * 60 + int(x[3:5]) for x in c)
        g = [b - a for a, b in zip(m, m[1:])] + [m[0] + 1440 - m[-1]]
        return max(1, min(g) // 60)
    except Exception:
        return default
DAY_CAP, MIN_GAP_H = min(1, int(os.environ.get('SHORTS_DAY_CAP', '1'))), _cadence_gap_h()   # 11/1 사장님 '쇼츠는 하루 하나씩'(17:20) · 이전 10/19 '쇼츠는 하루 3편으로 늘려' — 07:20·17:20·19:20(10/19 E 갈래: 셋째 칸 17:20)   # 기본 하루 1편(10/9 X-YT-FREQ 판정: 48h 중앙 107<180·관문 미달 공개 → 되돌림, research/experiments/judge_1009.md; 10/2~10/8은 2편)   # 2026-09-30 정책 조사 뒤 3편→2편: 유튜브 "frequently sharing content that doesn't resonate ... affect your channel's overall performance", 업로드 빈도는 성장과 "not correlated" (research/longform/yt-policy-algorithm.md)
CAFE = 'https://cafe.naver.com/firemap'

def log_rows():
    if not os.path.exists(LOG): return []
    return [json.loads(l) for l in open(LOG, encoding='utf-8') if l.strip()]

def today_rows():
    d = time.strftime('%Y-%m-%d'); return [r for r in log_rows() if r['at'][:10] == d]

NUM = re.compile(r'\d[\d,]*(?:\.\d+)?')
def nums(text):
    return {n.replace(',', '').rstrip('.') for n in NUM.findall(text or '')}

def card_text(c):
    """B형 카드 한 장의 화면 글자 전부(막대 길이용 숫자 rows[i][1]는 화면에 안 찍혀서 뺀다)."""
    out = list(c.get('q', [])) + list(c.get('head', [])) + list(c.get('points', [])) + list(c.get('lines', []))
    out += [c.get('label', ''), c.get('big', '')]                   # hero 전면판(10/7)
    out += [c.get('small', ''), c.get('note', ''), c.get('unit_label', '')]
    out += [f'{l} {v:,}{u}' for l, v, u in c.get('steps', [])]
    out += [f'{l} {txt}' for l, _, txt in c.get('rows', [])]
    return ' '.join(x for x in out if x)

def spec_text(spec):
    parts = [spec.get('chip', ''), ' '.join(spec.get('title', [])), ' '.join(spec.get('sub', [])),
             ' '.join(spec.get('points', [])), spec.get('yt_title', ''), spec.get('yt_desc', '')]
    parts += [f'{l} {v}' for l, v, _ in spec.get('bars', [])]
    parts += spec.get('cover', [])                                   # 표지 글자도 사실표 대조(2026-10-03)
    parts += [card_text(c) for c in spec.get('cards', [])]          # B형 카드 글자(2026-10-06)
    cc = spec.get('cover_chart') or {}
    parts += [cc.get('big', ''), cc.get('span', '')]
    return ' '.join(parts)

_BHS_CMAP = None
def bhs_missing(texts):
    """제목체(BlackHanSans)에 글자가 없어 카드에 빈칸으로 찍히는 글자(2026-10-06: '자가·전세'가 '자가   전세'로, 10/3·10/5 두 번).
    cardshort.py가 BHS로 그리는 글만 본다 — 제목 줄·표지·표지 큰 글자. fontTools가 없으면 못 잼(빈 목록)."""
    global _BHS_CMAP
    if _BHS_CMAP is None:
        try:
            from fontTools.ttLib import TTFont
            _BHS_CMAP = set(TTFont(os.path.join(HERE, 'fonts', 'BlackHanSans.ttf')).getBestCmap())
        except Exception: _BHS_CMAP = False
    if not _BHS_CMAP: return []
    out = []
    for t in texts:
        for ch in t or '':
            if not ch.isspace() and ord(ch) not in _BHS_CMAP and ch not in out: out.append(ch)
    return out

def check(spec):
    """(문제 목록). 날짜·연도·순번 같은 숫자는 사실표에 없어도 된다(ALLOW)."""
    bad = []
    fp = spec.get('facts')
    if not fp or not os.path.exists(fp): return ['facts 파일 없음: %s' % fp]
    facts = open(fp, encoding='utf-8').read()
    have = nums(facts)
    # 사실표에 '1억 2,000만원'처럼 적혀 있고 spec엔 '12000'로 쓰는 일은 막는다 — 적힌 모양 그대로 쓴다.
    allow = set(spec.get('allow', [])) | {'1', '2', '3', '4', '5', '12', '2026'}
    for n in sorted(nums(spec_text(spec)) - have - allow):
        bad.append('사실표에 없는 숫자: ' + n)
    for i, c in enumerate(spec.get('cards', []), 1):   # B형: 카드 한 장에 숫자 3개까지(계기판은 한 번에 숫자 하나라 뺀다) · 장마다 6~10초 · 합 25~40초
        if c.get('kind') != 'gauge':
            ns = nums(' '.join(list(c.get('head', [])) + list(c.get('points', [])) + list(c.get('lines', [])) + [c.get('note', ''), c.get('label', ''), c.get('big', '')] + [f'{l} {x}' for l, _, x in c.get('rows', [])]))  # 줄 이름(라벨)도 화면 숫자
            if len(ns) > 3: bad.append(f'카드 {i}에 숫자 {len(ns)}개(3개까지): ' + ', '.join(sorted(ns)))
        if not 6 <= c.get('sec', 0) <= 10: bad.append(f'카드 {i} 길이 {c.get("sec")}초(6~10초)')
    if spec.get('cards'):
        tot = sum(c.get('sec', 0) for c in spec['cards'])
        if not 25 <= tot <= 40: bad.append(f'카드 합 {tot}초(25~40초)')
    bhs_cards = [x for c in spec.get('cards', []) for x in list(c.get('q', [])) + list(c.get('head', [])) + [c.get('label', ''), c.get('big', '')] + [r[2] for r in c.get('rows', [])]]
    bhs_cards += [f'{v:,}{u}' for c in spec.get('cards', []) for _, v, u in c.get('steps', [])]
    cc = spec.get('cover_chart') or {}
    for ch in bhs_missing(bhs_cards + list(spec.get('title', [])) + list(spec.get('cover', [])) + [cc.get('big', '')]):
        bad.append("카드 제목 글꼴에 '%s'(U+%04X) 글자가 없어 빈칸으로 나옴 — '와'·','로 바꾸기" % (ch, ord(ch)))
    t = spec.get('yt_title', '')
    if not t: bad.append('yt_title 없음')
    if len(t) > 70: bad.append('yt_title 70자 넘음(%d)' % len(t))
    for w in ('사세요', '사지 마', '팔아라', '무조건', '당장', '폭탄', '패가망신', '지우세요'):
        if w in t or w in spec.get('yt_desc', ''): bad.append('쓰지 않는 말: ' + w)
    tags = spec.get('hashtags', [])
    if not 3 <= len(tags) <= 5: bad.append('해시태그는 3~5개(지금 %d)' % len(tags))
    if not spec.get('source'): bad.append('출처 줄 없음')
    # ── 유튜브 정책 관문(research/longform/yt-policy-algorithm.md §5, 2026-09-30) ──
    # C7 + A-26(10/19): 단정·보장 9개 — 자본시장법 시행령 제102조의2제2호·금소법 시행령 제20조①4호·유튜브 사기 정책 2801973(ytlong.BANNED와 같음)
    for w in ('추천 종목', '수익 보장', '원금 보장', '전문가인 제가', '제가 추천', '!!',
              '확정 수익', '손실 없', '100% 수익', '반드시 오', '절대 안 떨어', '확실한 수익', '급등 예정', '단기간에 부자', '누구나 월'):          # C7
        if w in t or w in spec.get('yt_desc', '') or w in ' '.join(spec.get('points', [])): bad.append('쓰지 않는 말: ' + w)
    if re.search(r'[A-Z]{5,}', t) and not re.search(r'(SCHD|JEPQ|JEPI|QQQM|TQQQ|SPYI|QQQI|NVIDIA|KODEX|TIGER)', t): bad.append('영어 대문자 단어로 외치는 제목')
    foot = spec.get('foot', '')                                                                   # C13
    if re.search(r'https?://|\.com|\.kr|naver', foot): bad.append('카드 화면에 외부 주소(foot) — 쇼츠에선 빼기')
    rows = log_rows()
    if rows and spec.get('layout', 'bars') == rows[-1].get('layout'): bad.append('직전 편과 같은 틀(layout) — 바꿔야 함')   # C3
    last10 = [r.get('layout') for r in rows[-10:]] + [spec.get('layout', 'bars')]
    # 틀이 bars·rank 둘뿐이라 편 수가 홀수면 번갈아 써도 한쪽이 절반을 넘는다(2026-10-03 e1_micron_q4: 7편 중 4 = 어느 쪽을 골라도 위반).
    # → 한 틀이 다른 틀보다 2편 이상 많을 때만 위반.
    mx = max(last10.count(x) for x in set(last10))
    if len(last10) >= 6 and mx / len(last10) > 0.5 and mx - (len(last10) - mx) > 1: bad.append('최근 10편 중 한 틀이 절반 넘음')
    def g3(x): x = re.sub(r'\s|#\S+', '', x); return {x[i:i + 3] for i in range(len(x) - 2)}           # C4
    me = g3(t)
    for r in rows[-30:]:
        o = g3(r.get('title', ''))
        if me and o and len(me & o) / len(me | o) >= 0.6: bad.append('최근 제목과 너무 비슷함: ' + r.get('title', '')[:30])
    import hashlib                                                                                 # C2
    aseed = hashlib.md5((t + spec.get('facts', '')).encode('utf-8')).hexdigest()
    if spec.get('music', True) and aseed in {r.get('audio_seed') for r in rows[-30:]}: bad.append('배경음이 최근 30편과 같음')
    if 'music' not in spec: bad.append('spec에 "music": true/false를 적어야 함 — 음악 실험 중(직전 편과 반대로, experiments.md)')
    return bad

GAP_WARN = 0.2   # 읽히는 칸의 20% 넘게 비면 경고(막지는 않는다 — 사실이 아니라 화면 문제)

def warn(spec):
    """공개를 막지 않는 화면 경고. 2026-10-06: 카드 아래 약 23% 빈칸이 세 편에서 반복(backlog)."""
    out = []
    try:
        import cardshort
        g = cardshort.bottom_gap(spec)
        if g and g[1] > GAP_WARN:
            out.append(f'카드 아래 {g[1]:.0%} 빈칸(글 끝 y={g[0]}, 읽히는 칸 끝 {cardshort.SAFE_B}) — 점(points) 한 줄을 더하거나 막대·순위 줄을 늘린다')
    except Exception as e:
        out.append(f'빈칸 재기 실패: {e}')
    return out

def channel_today():
    """채널 전체의 오늘(한국 시간) 공개 쇼츠 수 — 이 로그 말고 다른 루틴(동네 쇼츠 등)이 올린 것까지 센다.
    2026-09-30: 한도를 이 파일 로그로만 세면 firemap-youtube-loop의 동네 쇼츠가 빠져 하루 3편을 넘길 수 있었다. 못 재면 None."""
    try:
        import ytupload
        yt = ytupload.service()
        up = yt.channels().list(part='contentDetails', mine=True).execute()['items'][0]['contentDetails']['relatedPlaylists']['uploads']
        ids = [i['contentDetails']['videoId'] for i in yt.playlistItems().list(part='contentDetails', playlistId=up, maxResults=15).execute()['items']]
        kst = datetime.timezone(datetime.timedelta(hours=9)); today = datetime.datetime.now(kst).date(); n = 0
        for v in yt.videos().list(part='snippet,status,contentDetails', id=','.join(ids)).execute()['items']:
            at = datetime.datetime.fromisoformat(v['snippet']['publishedAt'].replace('Z', '+00:00')).astimezone(kst)
            m = re.match(r'PT(?:(\d+)M)?(?:(\d+)S)?$', v['contentDetails']['duration'])
            secs = (int(m[1] or 0) * 60 + int(m[2] or 0)) if m else 999
            st = v['status']   # 10/10: 예약 공개(private+publishAt)는 공개되는 날로 센다 — m1clip 3편을 10/11~13 19:20에 예약해 둔 것이 '오늘 4편'으로 잡혔다
            if st.get('publishAt'): at = datetime.datetime.fromisoformat(st['publishAt'].replace('Z', '+00:00')).astimezone(kst)
            if at.date() == today and (st['privacyStatus'] == 'public' or st.get('publishAt')) and secs <= 180: n += 1
        return n
    except Exception as e:
        print('  (채널 쇼츠 수를 못 잼 — 로그로만 센다:', str(e)[:80], ')'); return None

def gate():
    for nm in ('STOP_youtube', 'STOP_shorts'):   # 감사 담당(firemap-audit)의 정지 스위치(2026-09-30)
        f = os.path.join(HERE, 'research', nm)
        if os.path.exists(f): return '감사 정지 스위치: ' + (open(f, encoding='utf-8', errors='ignore').read().strip() or nm)[:200]
    rows = today_rows(); ch = channel_today(); n = ch if ch is not None else len(rows)   # 채널을 잴 수 있으면 채널 값(로그는 올린 시각이라 예약분을 오늘로 셈)
    if n >= DAY_CAP: return f'오늘 채널 전체 {n}편 — 하루 {DAY_CAP}편까지(동네 쇼츠 포함)'
    if rows:
        last = datetime.datetime.fromisoformat(rows[-1]['at'])
        gap = (datetime.datetime.now() - last).total_seconds() / 3600
        if gap < MIN_GAP_H: return f'마지막 발행 {gap:.1f}시간 전 — {MIN_GAP_H}시간 간격'
    return ''

WHOLE_MARK = '전체 영상 점검: 통과'

def whole_measure(mp4):
    """전체 영상 점검(10/10 순돌이 지시 — rate30_b가 첫 프레임만 보고 나갔다)의 기계 몫.
    소리 · 빈 곳(3초 간격) · 가장 길게 멈춘 화면 + 3초 간격 프레임 판(<spec>_sheet.png).
    빈 곳은 emptyscan과 같은 60px 칸 셈이지만, 바탕색을 프레임에서 가장 흔한 무늬 없는 칸 색으로 잡는다
    (카드 쇼츠는 어두운 바탕이라 emptyscan의 밝은 바탕 목록으로 재면 0%가 나온다)."""
    import subprocess, tempfile, glob, imageio_ffmpeg, numpy as np
    from PIL import Image
    FF = imageio_ffmpeg.get_ffmpeg_exe()
    run = lambda a: subprocess.run([FF, '-hide_banner'] + a, capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
    has_a = any('Audio:' in l for l in run(['-i', mp4]).splitlines()); vol = None
    if has_a:
        m = re.search(r'mean_volume:\s*(-?[\d.]+)', run(['-i', mp4, '-vn', '-af', 'volumedetect', '-f', 'null', '-']))
        vol = float(m.group(1)) if m else None
    sheet = os.path.splitext(mp4)[0] + '_sheet.png'
    subprocess.run([FF, '-v', 'error', '-y', '-i', mp4, '-vf', 'fps=1/3,scale=270:480,tile=6x3', '-frames:v', '1', sheet], check=True)
    tmp = tempfile.mkdtemp()
    subprocess.run([FF, '-v', 'error', '-i', mp4, '-vf', 'fps=1,scale=540:960', os.path.join(tmp, '%03d.png')], check=True)
    arr = [np.asarray(Image.open(f).convert('RGB')).astype(np.float32) for f in sorted(glob.glob(os.path.join(tmp, '*.png')))]
    still = best = 0
    for i in range(1, len(arr)):   # 이웃 1초 프레임 차이 0.3 미만 = 같은 그림
        still = still + 1 if float(np.abs(arr[i] - arr[i - 1]).mean()) < 0.3 else 0; best = max(best, still)
    def empty(a):
        H, W, _ = a.shape; c = W // 18; ny, nx = H // c, W // c
        t = a[:ny * c, :nx * c].reshape(ny, c, nx, c, 3).transpose(0, 2, 1, 3, 4).reshape(ny, nx, -1, 3)
        flat = t.std(2).max(2) < 3; col = t.mean(2)
        if not flat.any(): return 0.0
        vals, cnt = np.unique(np.round(col[flat] / 8), axis=0, return_counts=True); bg = vals[cnt.argmax()] * 8
        return float((flat & (np.abs(col - bg).max(2) < 10)).mean())
    em = [empty(a) for a in arr[::3]]
    return {'audio': has_a, 'mean_volume': vol, 'still_longest_s': best, 'empty_max': round(max(em), 3) if em else 0.0,
            'empty_each_3s': [round(x, 2) for x in em], 'sheet': sheet}

def whole_check(spec, sp, mp4):
    """전체 영상 점검 5개 — 막는 줄 목록. 기계 4개(소리·빈 곳 40%·멈춤 5초·제목 숫자가 화면에) +
    눈 1개(질문에 답하는 그림): 판을 본 사람이 review.md에 WHOLE_MARK 줄을 mp4보다 나중에 적어야 통과."""
    bad = []; m = whole_measure(mp4)
    json.dump(m, open(os.path.splitext(mp4)[0] + '_whole.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('전체 영상 점검:', json.dumps({k: v for k, v in m.items() if k != 'empty_each_3s'}, ensure_ascii=False))
    if not m['audio'] or m['mean_volume'] is None or m['mean_volume'] < -50: bad.append(f'소리 없음(평균 {m["mean_volume"]} dB) — 음악이나 목소리')
    if m['empty_max'] > 0.40: bad.append(f'빈 곳 최대 {m["empty_max"]:.0%} > 40% (3초마다 {m["empty_each_3s"]})')
    if m['still_longest_s'] > 5: bad.append(f'멈춘 화면 {m["still_longest_s"]}초 > 5초')
    # B형은 카드 글자만 화면에 — 계기판 steps는 2초씩 스쳐 가는 값이라 뺀다(rate30_b: 제목 '최고 5.25%'가 steps에만 있어 3초 판에 한 번도 안 찍힘)
    if spec.get('cards'): screen = spec.get('chip', '') + ' ' + ' '.join(card_text({k: v for k, v in c.items() if k != 'steps'}) for c in spec['cards'])
    else: screen = spec_text({k: v for k, v in spec.items() if k not in ('yt_title', 'yt_desc')})
    miss = sorted(nums(spec.get('yt_title', '')) - nums(screen))
    if miss: bad.append('제목 숫자가 화면에 안 나옴: ' + ', '.join(miss))
    rv = os.path.join(os.path.splitext(sp)[0], 'review.md')
    if not (os.path.exists(rv) and WHOLE_MARK in open(rv, encoding='utf-8').read() and os.path.getmtime(rv) > os.path.getmtime(mp4)):
        bad.append(f'눈 점검 없음: {os.path.relpath(m["sheet"], HERE)}을 보고 {os.path.relpath(rv, HERE)}에 "{WHOLE_MARK} — 답하는 그림: …" (렌더보다 나중)')
    return bad

A49_FROM = '2026-11-21'   # 11/19 youtube-loop 판정(registry A-49): 권장 → 쇼츠 관문. 이날부터 올리는 세로 영상만(이미 예약된 편 소급 없음)
A49_RE = re.compile(r'A-49:\s*답 첫 등장\s*([\d.]+)\s*초.*?곁가지\s*(\d+)\s*줄')   # 11/25: '3.5초(말)·4.6초(칸) · 곁가지' 꼴도 읽음
# 11/25 benchmark-loop 지시(shorts-gap-1125.md N1·0~3초) — 이날부터 올리는 편은 review.md에 두 줄 더:
#   '끝 줄: <마지막 말 줄 그대로>' → aitell.A97_SHAPE('왜/이유' 뒤 '자료에 없') 걸리면 곁가지 1줄로 셈(h2s_jamsil·h2s_banpo·h5s_half 3편 재발)
#   '0~3초 큰 글자: <글자> · 답 숫자 예|아니오' → 아니오는 막지 않고 경고(답 0초 2편 31% 1.39·1.11 vs 질문 먼저 3편 0.38~0.74, 표본 5편)
A49B_FROM = '2026-11-26'
A49_END_RE = re.compile(r'^끝 줄:\s*(\S.*)$', re.M)
A49_BIG_RE = re.compile(r'^0~3초 큰 글자:\s*(\S.*?)\s*·\s*답 숫자\s*(예|아니오)', re.M)

def a49_review(mp4):
    """mp4 이름 앞머리와 가장 길게 맞는 research/cardshorts/<편>/review.md (없으면 None)."""
    base = os.path.basename(mp4).lower(); root = os.path.join(HERE, 'research', 'cardshorts'); best = None
    for d in os.listdir(root):
        rv = os.path.join(root, d, 'review.md')
        if base.startswith(d.lower()) and os.path.exists(rv) and (best is None or len(d) > len(best[0])): best = (d, rv)
    return best[1] if best else None

def a49_check(mp4, rv=None):
    """(ok, 메시지). review.md에 'A-49: 답 첫 등장 N초 · 곁가지 N줄' 한 줄이 있어야 하고 답 ≤5초·곁가지 0이어야 한다.
    근거 registry A-49(11/19 판정): 우리 쇼츠 24편 31% 지점 — 곁가지·늦은 답 6편 0.41~0.53 vs 질문 안 18편 0.52~1.46.
    새 녹음 없이 못 고치는 편은 'A-49 예외: <사유>' 줄로 통과(경고) — n3s_family v1 공개처럼 칸을 비우지 않으려고."""
    import datetime as _d
    if _d.date.today().isoformat() < A49_FROM: return True, f'A-49 관문: {A49_FROM}부터'
    rv = rv if (rv and os.path.exists(rv)) else a49_review(mp4)
    if not rv: return False, f'A-49 관문: {os.path.basename(mp4)}에 맞는 research/cardshorts/<편>/review.md 없음'
    t = open(rv, encoding='utf-8').read(); m = A49_RE.search(t)
    if not m: return False, f'A-49 관문: {os.path.relpath(rv, HERE)}에 "A-49: 답 첫 등장 N.N초 · 곁가지 N줄" 줄 없음(대본 줄 시각으로 잰 값)'
    ans, side = float(m[1]), int(m[2])
    note = ''
    if _d.date.today().isoformat() >= A49B_FROM:
        e, b = A49_END_RE.search(t), A49_BIG_RE.search(t)
        if not e: return False, f'A-49 관문: {os.path.relpath(rv, HERE)}에 "끝 줄: <마지막 말 줄>" 없음(A97 곁가지 셈, 11/26~)'
        if not b: return False, f'A-49 관문: {os.path.relpath(rv, HERE)}에 "0~3초 큰 글자: <글자> · 답 숫자 예|아니오" 없음(11/26~)'
        import aitell
        if aitell.A97_SHAPE.search(e[1]): side += 1; note += f' · 끝 줄 A97 곁가지("{e[1][:40]}")'
        if b[2] == '아니오': note += f' · 경고: 0~3초 큰 글자가 답 숫자 아님("{b[1][:30]}")'
    if ans <= 5 and side == 0: return True, f'A-49 관문 통과: 답 {ans}초 · 곁가지 0' + note
    ex = re.search(r'A-49 예외:\s*(\S.{4,})', t)
    if ex: return True, f'A-49 관문 경고(예외 통과): 답 {ans}초 · 곁가지 {side} — {ex[1][:80]}' + note
    return False, f'A-49 관문: 답 {ans}초(≤5) · 곁가지 {side}줄(0) — 줄 순서를 바꾸거나 곁가지 줄을 빼고, 못 하면 "A-49 예외: 사유"' + note


def upload_gates(mp4, rv=None):
    """쇼츠 업로더 공통 관문(12/1 benchmark ②2 지시): A-49(review.md 줄) + 음량(B-42 loudnorm). (ok, [메시지]).
    ytupload.upload만 부르던 것을 cardshorts/*_up.py(videos.insert 직접)도 같은 값으로 막으려고 — 실측 k1s_bottom·sq1s_5yr가 줄 없이 올라감."""
    msgs = []; ok = True
    o, m = a49_check(mp4, rv); msgs.append(m); ok &= o
    sys.path.insert(0, os.path.join(HERE, 'video')); import loudnorm
    o, m = loudnorm.gate(mp4); msgs.append(m); ok &= o
    return ok, msgs

def build_desc(spec):
    """설명란 글. spec "cafe_line": false면 카페 주소 줄을 뺀다(없으면 true — 기존 쇼츠 그대로).
    2026-10-01 F5 sevpay: 계산기 utm 링크 1개 원칙인데 publish가 카페 주소를 자동으로 붙여 링크가 2개가 됐다."""
    cafe = ('금리·예금·연금·부동산 숫자를 매일 정리하는 곳 — 파이어맵 카페\n' + CAFE + '\n\n') if spec.get('cafe_line', True) else ''
    # 10/5 audit xWAnTpGJTHg: source가 '출처 …'로 시작하면 '출처: 출처'가 됐다 — 앞머리 '출처'를 떼고 붙인다
    src = re.sub(r'^\s*출처\s*[:：]?\s*', '', spec['source'])
    return spec['yt_desc'].strip() + '\n\n' + '출처: ' + src + '\n\n' + cafe + ' '.join('#' + h for h in spec['hashtags'])

def render(sp, spec):
    """렌더본이 spec보다 새것이면 그대로 쓴다 — 눈 점검(review.md)이 본 그 파일을 올리려고."""
    mp4 = os.path.splitext(sp)[0] + '.mp4'
    if not (os.path.exists(mp4) and os.path.getmtime(mp4) > os.path.getmtime(sp)):
        import cardshort; cardshort.build(spec, mp4)
    return mp4

def publish(sp):
    spec = json.load(open(sp, encoding='utf-8'))
    bad = check(spec)
    for w in warn(spec): print('경고(막지 않음):', w)
    # 경쟁 비교 관문(10/2 대역): cardshorts/<편>/compete.md에 경쟁 5편 표(| 1 | … | 5 |)가 없으면 공개하지 않는다. 이름은 compete.md 하나로 통일
    cp = os.path.join(os.path.splitext(sp)[0], 'compete.md')
    if not os.path.exists(cp): bad.append('경쟁 비교 없음: ' + os.path.relpath(cp, HERE) + ' (경쟁 5편 표 + 잘된 이유·다른 한 가지)')
    elif len(re.findall(r'^\|\s*\d+\s*\|', open(cp, encoding='utf-8').read(), re.M)) < 5: bad.append('compete.md 경쟁 표가 5편 미만')
    if bad: print('올리지 않는다:'); [print('  -', b) for b in bad]; sys.exit(2)
    g = gate()
    if g and os.environ.get('SHORTS_FORCE') != '1': print('올리지 않는다:', g); sys.exit(3)
    # 같은 사실표라도 주인공(제목 첫 어절 — 종목·제도 이름)이 다르면 다른 편이다(10/3 순돌이 결정: 롱폼 E-1 사실표로 하이닉스·마이크론 각각).
    # 같은 사실표 + 같은 주인공이거나, 한 사실표로 3편째면 막는다(재탕 방지는 그대로).
    subj = lambda t: re.sub(r'[^\w가-힣]', '', (t or '').split()[0]) if t else ''
    same = [r for r in log_rows() if r.get('facts') and r.get('facts') == spec.get('facts')]
    if any(subj(r.get('title')) == subj(spec.get('yt_title')) for r in same) or len(same) >= 2:
        print('올리지 않는다: 이 사실표로 같은 주인공 쇼츠가 있거나 이미 2편 —', spec['facts']); sys.exit(4)
    import ytupload
    mp4 = render(sp, spec)
    wb = whole_check(spec, sp, mp4)   # 전체 영상 점검(10/10) — 미달 공개 금지, SHORTS_FORCE로도 못 넘긴다
    if wb: print('올리지 않는다(전체 영상 점검):'); [print('  -', b) for b in wb]; sys.exit(5)
    desc = build_desc(spec)
    vid = ytupload.upload(mp4, spec['yt_title'], desc, privacy='public', tags=','.join(spec.get('tags', spec['hashtags'])), props=spec)   # 12/18 사장님 금지 말 관문: 말·자막까지
    import hashlib
    row = {'at': datetime.datetime.now().isoformat(timespec='seconds'), 'id': vid, 'title': spec['yt_title'],
           'audio_seed': hashlib.md5((spec['yt_title'] + spec.get('facts', '')).encode('utf-8')).hexdigest(),
           'layout': spec.get('layout', 'bars'), 'music': spec.get('music', True), 'facts': spec.get('facts'), 'spec': sp,
           'd7_views': None, 'd7_subs': None}   # 7일 성과 칸 — `d7`이 공개 10일 뒤 채움
    open(LOG, 'a', encoding='utf-8').write(json.dumps(row, ensure_ascii=False) + '\n')
    print('기록', json.dumps(row, ensure_ascii=False))

def pub_date(r):
    """공개일(한국 날짜). 예약 편은 publishAt, 바로 공개한 편은 at."""
    pa = r.get('publishAt')
    return datetime.date.fromisoformat(pa[:10]) if pa else datetime.date.fromisoformat(r['at'][:10])

FEED_MIN = 50   # 11/19 benchmark-loop 지시: 공개 48시간 쇼츠 피드(SHORTS) 유입 50 미만이면 경보 — 같은 주 c1clip 8편 589~1,233 vs 막힌 3편 0~2

def feed_check(days=14):
    """공개 3~days일 지난 쇼츠의 첫 48시간(공개일·다음날) 쇼츠 피드 유입 조회. 분석 API는 2~3일 늦어 3일 전 편부터 본다.
    분석이 0인데 공개 조회수가 50 이상이면 '측정 지연'으로 넘긴다(경보 아님). 돌려주는 값: [(id, 피드조회, 전체, 제목)] 경보 대상."""
    import ytanalytics, ytupload
    today = datetime.date.today(); cand = []
    for r in log_rows():
        if not r.get('id'): continue
        pub = pub_date(r)
        if 3 <= (today - pub).days <= days: cand.append((r, pub))
    if not cand: return []
    y = ytupload.service(); vc = {}
    ids = [r['id'] for r, _ in cand]
    for i in range(0, len(ids), 50):
        for v in y.videos().list(part='status,statistics', id=','.join(ids[i:i+50])).execute()['items']:
            if v['status']['privacyStatus'] == 'public': vc[v['id']] = int(v['statistics'].get('viewCount', 0))
    out = []
    for r, pub in cand:
        if r['id'] not in vc: continue
        rep = ytanalytics.q('views', dims='insightTrafficSourceType', filters='video==' + r['id'], start=pub.isoformat(), end=(pub + datetime.timedelta(days=1)).isoformat())
        d = {k: int(x) for k, x in rep.get('rows', [])}
        tot = sum(d.values()); sh = d.get('SHORTS', 0)
        if tot == 0 and vc[r['id']] >= FEED_MIN: continue   # 분석 아직 안 참
        if sh < FEED_MIN: out.append((r['id'], sh, tot, r.get('title', '')[:30]))
    return out

def is_public(vid, _c={}):
    if vid not in _c:
        import ytupload
        it = ytupload.service().videos().list(part='status', id=vid).execute()['items']
        _c[vid] = bool(it) and it[0]['status']['privacyStatus'] == 'public'
    return _c[vid]

def d7():
    """2026-09-30 전체 회의 배정: 편별 7일 성과 기준선. 공개일~+6일(7일) 조회·구독 증가를 YouTube Analytics로 잰다.
    분석 API는 2~3일 늦게 차므로 공개 뒤 10일이 지난 편만 채운다(덜 찬 값을 7일치로 적지 않으려고). 채운 편은 다시 안 잰다."""
    import ytanalytics
    rows = log_rows(); today = datetime.date.today(); n = 0
    for r in rows:
        if r.get('d7_views') is not None or not r.get('id'): continue
        pub = pub_date(r)   # 11/19: 예약 공개 편은 올린 날(at)이 아니라 공개일(publishAt) — at으로 재면 공개 전 0을 7일치로 적었다
        if (today - pub).days < 10: print('  아직', r['at'][:10], r['id'], f'({(today - pub).days}일째)'); continue
        if not is_public(r['id']): continue   # 11/19: 비공개(옛 틀 46편 등)는 0을 7일치로 적지 않는다
        rep = ytanalytics.q('views,subscribersGained', filters='video==' + r['id'], start=pub.isoformat(), end=(pub + datetime.timedelta(days=6)).isoformat())
        v, sub = (rep.get('rows') or [[0, 0]])[0]
        r['d7_views'], r['d7_subs'], r['d7_at'] = int(v), int(sub), today.isoformat(); n += 1
        print('  채움', r['id'], '조회', v, '구독', sub, r['title'][:30])
    if n:
        tmp = LOG + '.tmp'; open(tmp, 'w', encoding='utf-8').write(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in rows)); os.replace(tmp, LOG)
    print(f'7일 성과 {n}편 채움')

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'status'
    if cmd == 'status':
        rows = today_rows(); print(f'오늘 {len(rows)}/{DAY_CAP}편', '| 막힘:', gate() or '없음')
        for r in log_rows()[-10:]: print(' ', r['at'], r['layout'], r['id'], r['title'][:40])
    elif cmd == 'check':
        sp_ = json.load(open(sys.argv[2], encoding='utf-8'))
        b = check(sp_); print('\n'.join(b) if b else '문제 없음')
        for w in warn(sp_): print('경고(막지 않음):', w)
    elif cmd == 'publish': publish(sys.argv[2])
    elif cmd == 'whole':   # 렌더 + 전체 영상 점검만(올리지 않음): 판을 보고 review.md에 '전체 영상 점검: 통과 — 답하는 그림: …'
        sp_ = json.load(open(sys.argv[2], encoding='utf-8')); b = whole_check(sp_, sys.argv[2], render(sys.argv[2], sp_))
        print('\n'.join(b) if b else '전체 영상 점검 통과')
    elif cmd == 'desc':   # 올리지 않고 설명란만 찍는다(링크 수 확인용)
        d = build_desc(json.load(open(sys.argv[2], encoding='utf-8'))); links = re.findall(r'https?://\S+', d)
        print(d); print('---\n링크', len(links), '개:', links)
    elif cmd == 'd7': d7()
    elif cmd == 'feed':
        for x in feed_check(int(sys.argv[2]) if len(sys.argv) > 2 else 14): print('쇼츠 피드 48시간 50 미만:', *x)
