# 네이버 블로그·카페 발행기 — 화면 조작(computer-use) 없이 Playwright 전용 브라우저로 올린다.
# 사장님 웨일·크롬과 완전히 별개의 브라우저 프로필(NAVER_PROFILE)을 쓰므로 PC를 같이 써도 안 섞이고,
# 예약 루틴이 무인으로 돌릴 수 있다(화면 권한이 필요 없다).
#
#   python work/naverpost.py login              # 창을 띄운다. 사장님이 네이버에 로그인하면 닫는다(비밀번호는 사람이 친다)
#   python work/naverpost.py check              # 로그인 유지 여부
#   python work/naverpost.py blog  <pkg폴더>     # order.txt 순서대로 블로그 발행, 마지막 줄에 URL 출력
#   python work/naverpost.py cafe  <pkg폴더>     # 카페 발행
#   python work/naverpost.py pending           # 아직 안 올라간 묶음 목록(JSON 한 줄씩, 오래된 순)
#   python work/naverpost.py shot  <url> <파일>  # 디버그: 페이지 스크린샷
#   python work/naverpost.py editimg <글번호> <img폴더> [--apply]  # 공개된 카페 글 사진만 같은 자리에서 교체(기본 dry)
#   python work/naverpost.py edit <글번호> <txt> [--apply]  # 공개된 카페 글 본문만 수정(사진 자리 유지, 기본 dry) — work/cafeedit.py
#   python work/naverpost.py edittitle <글번호> <제목.txt> [--apply]  # 제목만 수정(본문·사진 그대로, 숫자 같아야 함, 기본 dry)
#
# pkg/order.txt 형식(글쓰기 회차가 만든다):
#   제목: title.txt
#   b00.txt / img/b1.png ... 한 줄에 하나, 순서대로
#   카테고리: 경제지식      (블로그)
#   태그: a, b, c           (블로그)
#   게시판: 자유게시판       (카페)
#   attach: <파일 경로>      (카페, 선택) 파일 첨부. 한 줄에 하나, 여러 줄 가능. 경로는 사진과 같은 규칙(pkg/.. → pkg)
#   visibility: members     (카페, 선택) 멤버공개. 없으면 지금처럼 전체공개
import sys, os, re, time, json, io, subprocess, datetime, urllib.parse
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout

PROFILE = os.environ.get('NAVER_PROFILE', r'C:\Users\강영준\Documents\naver_profile')
STATE = os.path.join(PROFILE, 'storage_state.json')   # 로그인 쿠키(세션 쿠키 포함). 프로필만으로는 창을 닫으면 사라진다
BLOG_ID = 'kygstar7777'
CAFE_ID = '31789001'
SHOTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'research', '_shots')
os.makedirs(SHOTS, exist_ok=True)

LOCK = os.path.join(PROFILE, '.firemap.lock')   # 같은 프로필을 두 회차가 동시에 열면 크로미움이 죽는다 → 잠금 파일로 순서를 정한다(최대 15분 대기)

def _alive(pid):
    """잠금을 쥔 프로세스가 아직 살아 있나. 죽은 프로세스가 남긴 잠금 때문에 회차가 통째로 날아갔다(2026-09-23 18:32 실제 발생)."""
    try: pid = int(pid)
    except Exception: return False
    if os.name == 'nt':
        import ctypes
        h = ctypes.windll.kernel32.OpenProcess(0x1000, False, pid)   # PROCESS_QUERY_LIMITED_INFORMATION
        if not h: return False
        ctypes.windll.kernel32.CloseHandle(h); return True
    try: os.kill(pid, 0); return True
    except OSError: return False

def acquire_lock(wait_sec=900):
    t0 = time.time()
    while True:
        try:
            if os.path.exists(LOCK):
                # 주인이 죽었으면 바로 버린다. 나이만 보면 죽은 잠금을 30분이나 기다리다 회차를 놓친다.
                try: owner = open(LOCK, encoding='utf-8').read().strip()
                except Exception: owner = ''
                # 2026-11-03 16:44: 주인이 살아 있으면 나이로 버리지 않는다. 카페 칸 안 jitter는 잠금을 쥔 채 최대 52분 쉬는데,
                #   30분 규칙 때문에 check가 16:00부터 발행 대기 중이던 midtax1103(PID 987388)의 잠금을 지웠다. 나이 규칙은 주인을 모를 때만.
                # 2026-11-24 18:20: 16:00 발행이 72분 멈춘 뒤 남긴 잠금(PID 297284)에 check가 15분 대기로 걸렸다.
                #   정상 보유 최장 = 칸 안 jitter 52분 + 발행 20분쯤 → 2시간 넘은 잠금은 주인이 살아 보여도(멈춤·PID 재사용) 버린다.
                age = time.time() - os.path.getmtime(LOCK)
                if not _alive(owner) or (not owner and age > 1800) or age > 7200:
                    print(f'죽은 잠금 제거 (PID {owner or "?"})'); os.remove(LOCK)
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(fd, str(os.getpid()).encode()); os.close(fd); return True
        except FileExistsError:
            if time.time() - t0 > wait_sec: raise RuntimeError(f'브라우저 프로필 잠금 대기 {wait_sec//60}분 초과')
            time.sleep(10)

def release_lock():
    try: os.remove(LOCK)
    except Exception: pass

def launch(p, headless):
    acquire_lock()
    import atexit; atexit.register(release_lock)
    ctx = p.chromium.launch_persistent_context(
        PROFILE, headless=headless, viewport={'width': 1400, 'height': 1000}, locale='ko-KR')
    # 2026-09-30: '--disable-blink-features=AutomationControlled'(자동화 숨기기)를 뺐다. 네이버 이용약관(2025-07-10 시행)은
    #   "어뷰징(남용) 행위를 막기 위한 네이버의 기술적 조치를 무력화하려는 일체의 행위"를 금지한다(research/naver-policy.md).
    if os.path.exists(STATE):
        try: ctx.add_cookies(json.load(open(STATE, encoding='utf-8'))['cookies'])
        except Exception as e: print('쿠키 불러오기 실패:', e)
    return ctx

def shot(page, name):
    """디버그용 스크린샷. 실패해도 하던 일을 멈추지 않는다.

    2026-09-27: 공지 글 제목을 고치는 중에 Page.captureScreenshot 이 프로토콜 오류를 내며
    터졌고, 그 예외가 등록까지 통째로 날렸다. 제목·본문은 이미 다 들어간 상태였다.
    사진 한 장 못 찍은 것 때문에 글이 안 올라가면 안 된다."""
    path = os.path.join(SHOTS, name + '.png')
    try:
        page.screenshot(path=path, full_page=False)
        return path
    except Exception as e:
        print(f'스크린샷 실패({name}) — 넘어간다: {repr(e)[:80]}', flush=True)
        return ''

def logged_in(page, deep=True):
    """쿠키도 화면도 못 믿는다. **쓰기 권한이 살아 있는지**를 본다.

    2026-09-24: 쿠키 이름만 보다가 만료를 놓쳤다 → 글쓰기 화면을 열어 보게 고쳤다.
    2026-09-25: 그것도 못 잡았다. 화면은 멀쩡히 열리고 제목·본문·사진까지 다 들어가는데
    **등록을 누르는 순간**에만 "로그인이 필요합니다" 대화상자와 서버 500이 떴다.
    그래서 카페가 10시간 넘게 "글은 다 쓰는데 등록만 안 되는" 상태로 멈춰 있었다.
    이제 카페 글쓰기 권한 API를 직접 두드려 본다 — 로그인이 풀리면 여기서 바로 드러난다."""
    names = {c['name'] for c in page.context.cookies('https://www.naver.com')}
    if not ('NID_AUT' in names and 'NID_SES' in names): return False
    if not deep: return True
    try:
        r = page.request.get(
            f'https://apis.naver.com/cafe-web/cafe-editor-api/v1/cafes/{CAFE_ID}/menus/write-info',
            headers={'Referer': f'https://cafe.naver.com/ca-fe/cafes/{CAFE_ID}/articles/write'})
        if r.status in (401, 403): return False
        if r.status < 400: return True
        # 이 경로가 바뀌었을 수 있다. 그때는 글쓰기 화면으로 되짚는다(예전 방식).
        page.goto(f'https://blog.naver.com/{BLOG_ID}/postwrite', wait_until='domcontentloaded')
        page.wait_for_timeout(4000)
        return 'nidlogin' not in page.url and 'nid.naver.com' not in page.url
    except Exception as e:
        print('로그인 실검사 실패:', repr(e)[:90]); return True   # 못 재면 막지 않는다

# 카페 선택 옵션(2026-10-12 회원 자료 글): 엑셀 파일 첨부 + 멤버공개.
# 공식 카페 API에는 이미지 칸만 있고, 이 발행기는 늘 전체공개를 골랐다(research/growth/cafe-resource-1012/publish-check.md).
# order.txt에 이 줄이 없으면 아무것도 바뀌지 않는다(2026-10-12 기준 order.txt 372개 중 이 줄이 있는 것 0개).
_OPT_RE = re.compile(r'^(attach|visibility)\s*[:：]\s*(.+)$', re.I)
_VIS = {'members': 'members', 'member': 'members', '멤버공개': 'members', 'public': 'public', '전체공개': 'public'}
ATTACH_MAX = 50 * 1024 * 1024   # 글쓰기 화면 '파일 불러오기' 창 문구 "파일당 50MB까지 첨부 가능합니다"(2026-10-12 캡처)

def _unquote(v):
    return v.strip().strip('"').strip("'").strip()

def pkg_options(pkg):
    """order.txt의 선택 옵션. {'attach': [절대경로, ...], 'visibility': 'members'|'public'} 중 있는 것만.
    파일이 없거나 50MB를 넘거나 공개 값이 낯설면 ValueError — 발행 전에 멈춘다(엉뚱하게 전체공개로 나가지 않게)."""
    out = {}
    for line in open(os.path.join(pkg, 'order.txt'), encoding='utf-8').read().splitlines():
        m = _OPT_RE.match(line.strip())
        if not m: continue
        key, raw = m.group(1).lower(), m.group(2).strip()
        if key == 'visibility':
            v = _VIS.get(_unquote(raw).lower())
            if not v: raise ValueError(f'visibility 값을 모른다: {raw} (members 또는 public)')
            out['visibility'] = v
            continue
        vals = [raw]
        if raw.startswith('['):
            try: vals = [str(x) for x in json.loads(raw)]
            except Exception: vals = [x for x in raw.strip('[]').split(',')]
        for tok in (_unquote(x) for x in vals):
            if not tok: continue
            path = tok if os.path.isabs(tok) else os.path.normpath(os.path.join(pkg, '..', tok))
            if not os.path.isabs(tok) and not os.path.exists(path):
                alt = os.path.normpath(os.path.join(pkg, tok))
                if os.path.exists(alt): path = alt
            if not os.path.isfile(path): raise ValueError('첨부 파일 없음: ' + path)
            if os.path.getsize(path) > ATTACH_MAX: raise ValueError(f'첨부 파일이 50MB를 넘는다: {path}')
            out.setdefault('attach', []).append(path)
    return out

def read_pkg(pkg):
    order = open(os.path.join(pkg, 'order.txt'), encoding='utf-8').read().splitlines()
    title = open(os.path.join(pkg, 'title.txt'), encoding='utf-8').read().strip()
    seq, meta = [], {}
    meta.update(pkg_options(pkg))
    for line in order:
        s = line.strip()
        if not s or s.startswith('제목'): continue
        if _OPT_RE.match(s): continue
        m = re.match(r'^(카테고리|태그|게시판)\s*[:：]\s*(.+)$', s)
        if m: meta[m.group(1)] = m.group(2).split('·')[0].strip(); continue   # '자유게시판 · 전체공개' 같은 꼬리 제거
        if s.startswith('블로그 발행') or s.startswith('카페 발행'): continue
        tok = s.split()[0]
        if re.search(r'\.(png|jpe?g|webp)$', tok, re.I):
            path = tok if os.path.isabs(tok) else os.path.normpath(os.path.join(pkg, '..', tok))
            # 묶음 안(pkg/img/…)에만 사진이 있는 경우도 받아 준다. 예전 묶음은 research/<주제>/img 에 두었다.
            if not os.path.isabs(tok) and not os.path.exists(path):
                alt = os.path.normpath(os.path.join(pkg, tok))
                if os.path.exists(alt): path = alt
            if not os.path.exists(path): raise FileNotFoundError('사진 없음: ' + path)
            seq.append(('img', path))
        elif tok.endswith('.txt'):
            seq.append(('text', md_tables_to_lines(open(os.path.join(pkg, tok), encoding='utf-8').read().strip())))
    # 2026-09-30 쿠팡 파트너스: 네이버 게시물 운영정책(2026.7.7)은 사전 허락 없는 자동화 게시물을 제한하고, 광고 링크 반복은
    # 저품질 신호다(work/research/coupang-policy.md 체크리스트 6). 이 무인 발행 경로로는 쿠팡 링크 글을 올리지 않는다.
    if any(k == 'text' and 'coupang' in v.lower() for k, v in seq):
        raise ValueError('쿠팡 링크 글은 네이버 무인 발행 금지(coupang-policy.md 6) — 링크를 빼고 다시')
    return title, seq, meta

# 원고의 마크다운 표('| 연도 | 잠정실적 |', '|---|---|')는 편집기가 표로 바꾸지 않는다. 그대로 치면
# 휴대폰에서 막대기 문자 덩어리로 보인다 — 2026-09-27 확인: 카페 글 114편 중 13편(124·114·110·104 …).
# 표 그림이 바로 아래 따로 들어가므로 글 표를 지우고 싶어지지만, 네이버 AI 브리핑은 그림 속 글자를
# 못 읽어서 글로도 남겨야 인용된다. 그래서 지우지 않고 사람이 읽는 줄로 바꾼다.
#   | 연도 | 잠정실적 | 확정실적 |          2022: 잠정실적 10월 7일(금), 확정실적 10월 27일
#   | 2022 | 10월 7일(금) | 10월 27일 |  →
# 읽어 들이는 자리(read_pkg)에서 바꾸므로 발행·본문 검증·수정·발행 뒤 검증이 모두 같은 글을 본다.
_MD_ROW = re.compile(r'^\s*\|.*\|\s*$')
_MD_SEP = re.compile(r'^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)*\|?\s*$')

def _cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]

def md_tables_to_lines(text):
    lines = text.splitlines(); out = []; i = 0
    while i < len(lines):
        if _MD_ROW.match(lines[i]):
            block = []
            while i < len(lines) and (_MD_ROW.match(lines[i]) or _MD_SEP.match(lines[i])):
                block.append(lines[i]); i += 1
            rows = [_cells(l) for l in block if not _MD_SEP.match(l)]
            has_head = any(_MD_SEP.match(l) for l in block) and len(rows) >= 2
            head, body = (rows[0], rows[1:]) if has_head else (None, rows)
            for r in body:
                if head and len(head) == len(r) and len(r) >= 2:
                    rest = ', '.join(f'{h} {v}'.strip() for h, v in zip(head[1:], r[1:]) if v)
                    out.append(f'{r[0]}: {rest}' if rest else r[0])
                else:
                    out.append(' · '.join(c for c in r if c))
            continue
        out.append(lines[i]); i += 1
    return chr(10).join(out)

def ensure_plain(frame):
    # 취소선·굵게 같은 서식 버튼이 켜져 있으면 끈다(첫 실행에서 취소선이 켜진 채 본문이 들어갔다)
    for name in ('strikethrough', 'bold', 'italic', 'underline'):
        try:
            b = frame.locator(f'button[data-name="{name}"]').first
            if b.count() and ('selected' in (b.get_attribute('class') or '') or b.get_attribute('aria-pressed') == 'true'):
                b.click(); frame.page.wait_for_timeout(100)
        except Exception: pass

def click_last_paragraph(frame):
    # 사진을 넣은 뒤에는 포커스가 업로드용 iframe에 남아 locator.click()으로는 글자가 안 들어간다(2026-09-22 실측: 카페 글 9편이 본문 없이 발행).
    # 마지막 '글 문단'(사진 설명 문단 제외)의 화면 좌표를 실제 마우스로 클릭해야 입력이 들어간다.
    page = frame.page
    para = frame.locator('.se-component.se-text .se-text-paragraph').last
    if not para.count(): para = frame.locator('.se-text-paragraph').last
    try: para.evaluate("e => e.scrollIntoView({block: 'center'})"); page.wait_for_timeout(200)
    except Exception: pass
    bb = para.bounding_box()
    if bb: page.mouse.click(bb['x'] + min(20, bb['width'] / 2), bb['y'] + bb['height'] / 2)
    else: para.click(force=True)
    # 2026-10-15 카페 281: 왼쪽 20px을 누르면 커서가 그 문단 **두세 글자 뒤**에 선다. 마지막 문단이 비어 있지 않으면
    # 새 글이 그 사이에 끼어든다(주소 줄이 맨 끝에 남았을 때 'tps'·'://y'·'ou'가 문단마다 떨어져 나간 길).
    # End로 문단 끝에 커서를 둔다. 빈 문단이면 아무 일도 없다.
    page.keyboard.press('End')
    page.wait_for_timeout(250)

# ---------- 주소 줄 ----------
# 2026-10-15 사장님 "tps, y, ou 이런 건 왜 적힌 거야" — 카페 208·257·265·269·276·281.
# 원인(재현함, 링크 카드 응답을 4초 늦추면 281과 똑같은 조각 'ht·tps·://y·ou·tu.·be·/rVg0pQVo_wk'이 나온다):
#   주소 줄 뒤 Enter를 치면 편집기가 1~4초 뒤에야 링크 카드(유튜브 미리보기)를 붙인다. 그 사이 다음 글을 계속 치면
#   카드가 늦게 붙으면서 주소 문단이 본문 맨 끝으로 밀려나고, 이어 쓰기(click_last_paragraph)가 그 주소 문단의
#   두세 글자 뒤를 눌러 새 글을 끼워 넣는다. 쓸 때마다 주소가 두세 글자씩 잘려 다음 덩어리 머리에 붙는다.
#   편집기 화면 글자 수는 그대로라 verify_body(글자 수)는 통과했다. 화면(DOM)도 멀쩡해 보이고 저장되는 문서(모델)만 깨진다.
# 고침: 주소 줄을 친 뒤에는 카드가 다 붙을 때까지 기다리고(wait_link_card), 마지막 문단 끝을 다시 잡는다.
#   등록 전에는 화면이 아니라 편집기가 실제로 저장할 문서(getDocumentData)를 읽어 주소를 검사한다(url_problems).
URL_RE = re.compile(r'https?://[A-Za-z0-9\-._~:/?#\[\]@!$&\'*+,;=%]+')
CARD_SEL = '.se-component.se-oembed, .se-component.se-oglink'
EDITOR_JS = "(() => { const E = window.SmartEditor && SmartEditor._editors; if (!E) return null; const k = Object.keys(E)[0]; return k ? E[k] : null; })()"

def _editor_busy(frame):
    try: return bool(frame.evaluate(f"() => {{ const ed = {EDITOR_JS}; return !!(ed && ed.isDocumentProcessing && ed.isDocumentProcessing()); }}"))
    except Exception: return False

def wait_link_card(frame, before, cap_ms=20000):
    """주소 줄 Enter 뒤: 편집기가 링크 카드를 다 붙일 때까지 기다린다. 카드가 안 생기는 주소도 있어
    '처리 중'이 꺼진 채 2.5초가 지나면 그만 기다린다. 카드가 붙었으면 True."""
    page = frame.page; t0 = time.time()
    while True:
        page.wait_for_timeout(250)
        n = frame.locator(CARD_SEL).count(); busy = _editor_busy(frame); el = (time.time() - t0) * 1000
        if not busy and (n > before or el >= 2500): break
        if el >= cap_ms:
            print(f'링크 카드 대기 {cap_ms // 1000}초 넘음(처리 중={busy}) — 계속 간다, 등록 전 검사가 막는다'); break
    page.wait_for_timeout(600)
    return frame.locator(CARD_SEL).count() > before

MODEL_PARAS_JS = """() => { const ed = %s; if (!ed || !ed.getDocumentData) return null;
  const d = ed.getDocumentData(); const comps = ((d && d.document) || d || {}).components || [];
  const out = [];
  for (const c of comps) { if (c['@ctype'] !== 'text') continue;
    for (const p of (c.value || [])) { const nodes = p.nodes || [];
      out.push({t: nodes.map(n => n.value || '').join(''),
                links: nodes.filter(n => n.link && n.link.url).map(n => [n.link.url, n.value || ''])}); } }
  return out; }""" % EDITOR_JS

def model_paras(frame):
    """편집기가 등록할 때 실제로 보낼 문서의 글 문단 [(글, [(주소, 링크 글자)…])…]. 편집기를 못 찾으면 None."""
    try: r = frame.evaluate(MODEL_PARAS_JS)
    except Exception as e: print('편집기 문서 읽기 실패:', repr(e)[:80]); return None
    if r is None: return None
    return [(x['t'], [tuple(l) for l in x['links']]) for x in r]

def html_paras(content_html):
    """올라간 글(contentHtml)의 문단을 model_paras와 같은 꼴로."""
    import html as _h
    zw = '​‌‍﻿'; out = []
    for x in re.findall(r'<p class="se-text-paragraph[^>]*>(.*?)</p>', content_html or '', re.S):
        links = [(_h.unescape(u), _h.unescape(re.sub(r'<[^>]+>', '', a)).strip(zw))
                 for u, a in re.findall(r'<a href="([^"]+)"[^>]*>(.*?)</a>', x, re.S)]
        out.append((_h.unescape(re.sub(r'<[^>]+>', '', x)).strip(zw), links))
    return out

def url_problems(paras, seq):
    """주소가 깨졌나. 하나라도 걸리면 그 글은 내보내지 않는다(문제 목록을 돌려준다, 없으면 []).
    1) 자동 링크는 링크 글자 = 주소다. 다르면 잘린 조각이다('tps' → https://youtu.be/…).
    2) 원고의 주소가 본문에 온전히(앞뒤에 주소 글자가 더 붙지 않은 채) 원고만큼 있어야 한다.
    3) 주소 줄과 옆 줄이 한 문단으로 붙었으면 실패(280: 'https://youtu.be/ez-tLgkdZfI그런데 이 세금은…').
    4) 원고에 없는 문단의 머리·꼬리에 주소 줄 조각(h·ht·htt·tps·://·ou …)이 붙었으면 실패('영표는 이렇게…', '상:')."""
    zw = '​‌‍﻿'
    clean = lambda s: re.sub(r'[\s' + zw + r']+', '', s or '')
    probs = []
    src_lines = [HEAD_RE.sub('', l).strip() for k, v in seq if k == 'text' for l in (v or '').splitlines() if l.strip()]
    src_set = {clean(l) for l in src_lines}
    url_lines = [clean(l) for l in src_lines if URL_RE.search(l)]
    for t, links in paras:
        for u, a in links:
            if a.strip(zw) != u: probs.append(f'잘린 링크 "{a[:20]}" → {u[:40]}')
    body = [t.strip(zw + ' \t') for t, _ in paras]
    for u in sorted({m.group(0).rstrip('.,)') for l in src_lines for m in URL_RE.finditer(l)}):
        want = sum(l.count(u) for l in src_lines)
        got = sum(len(re.findall(r'(?<![A-Za-z0-9/])' + re.escape(u) + r"(?![A-Za-z0-9\-_~/?#\[\]@!$&'*+=%])", t)) for t in body)
        if got < want: probs.append(f'주소가 온전히 없음({got}/{want}) {u[:50]}')
    joined = {clean(a) + clean(b) for a, b in zip(src_lines, src_lines[1:]) if URL_RE.search(a) or URL_RE.search(b)}
    for t in body:
        c = clean(t)
        if not c or c in src_set: continue
        if c in joined: probs.append(f'주소 줄과 옆 줄이 한 문단으로 붙음: "{t[:40]}"'); continue
        for l in src_set:
            if not l or l == c: continue
            extra = c[:-len(l)] if c.endswith(l) else c[len(l):] if c.startswith(l) else None
            if extra and len(extra) <= 15 and any(extra in ul for ul in url_lines):
                probs.append(f'문단에 주소 조각 "{extra}" 붙음: "{t[:30]}"'); break
        else:
            if len(c) <= 15 and any(c in ul for ul in url_lines):
                probs.append(f'주소 조각만 남은 문단 "{t[:20]}"')
    return probs

def body_text_len(frame):
    # 빈 편집기의 안내문 '내용을 입력하세요.'는 글자로 세지 않는다(첫 조각 검증이 -3자로 틀렸던 원인)
    return frame.evaluate("() => [...document.querySelectorAll('.se-component.se-text .se-text-paragraph')].map(e=>e.innerText).filter(t=>t.trim()!=='내용을 입력하세요.').join('').replace(/[\\s\\u200b]+/g,'').length")

HEAD_RE = re.compile(r'^\s*#{1,6}\s+')

def type_text(frame, text):
    # 원고의 '## 소제목'은 마크다운이라 편집기가 모른다. 2026-09-27 확인: 9/25부터 카페·블로그 11편이
    # '## 기간은 늘린 만큼…'처럼 샵 기호를 그대로 달고 나갔다. 샵을 떼고 굵게 넣는다.
    page = frame.page
    want = len(re.sub(r'\s+', '', ' '.join(HEAD_RE.sub('', l) for l in text.splitlines())))
    for attempt in range(2):
        before = body_text_len(frame)
        click_last_paragraph(frame); ensure_plain(frame)
        for para in text.splitlines():
            if HEAD_RE.match(para):
                page.keyboard.press('Control+B'); page.keyboard.insert_text(HEAD_RE.sub('', para))
                page.keyboard.press('Control+B'); page.wait_for_timeout(120)
            elif para.strip(): page.keyboard.insert_text(para); page.wait_for_timeout(120)
            cards = frame.locator(CARD_SEL).count() if URL_RE.search(para) else None
            page.keyboard.press('Enter'); page.wait_for_timeout(120)
            if cards is not None:   # 주소 줄: 링크 카드가 다 붙은 뒤 마지막 문단 끝을 다시 잡고 잇는다(위 '주소 줄' 설명)
                wait_link_card(frame, cards); click_last_paragraph(frame)
        got = body_text_len(frame) - before
        if got >= want * 0.9: return
        print(f'본문 입력 확인 실패({got}/{want}자) — 다시 시도' if attempt == 0 else f'본문 입력 실패({got}/{want}자)')
    raise RuntimeError('본문 글자가 편집기에 안 들어감')

def insert_image(frame, path, photo_button):
    page = frame.page
    click_last_paragraph(frame)
    before = frame.locator('.se-component.se-image').count()
    # 10/2 08:30 xcn1: 본문 끝 URL이 링크 카드가 된 뒤 '글감' 검색창이 떠서 사진 버튼 클릭이 안 먹었다(15초 시간 초과).
    # 한 번 실패하면 창을 닫고 맨 끝 문단을 다시 잡은 뒤 한 번 더 누른다.
    for attempt in range(2):
        try:
            with page.expect_file_chooser(timeout=15000) as fc:
                photo_button.click()
            break
        except Exception:
            if attempt: raise
            print('사진 버튼이 안 먹었다 — 떠 있는 창을 닫고 다시 누른다')
            close_popups(frame)
            try:
                x = frame.locator('button[class*="close"]:visible').last
                if x.count(): x.click(); page.wait_for_timeout(400)
            except Exception: pass
            page.keyboard.press('Escape'); page.wait_for_timeout(300)
            click_last_paragraph(frame); page.keyboard.press('Control+End'); page.wait_for_timeout(400)
    fc.value.set_files(path)
    for _ in range(40):                    # 이미지 컴포넌트가 하나 늘 때까지 기다린다(최대 20초)
        page.wait_for_timeout(500)
        if frame.locator('.se-component.se-image').count() > before: break
    page.wait_for_timeout(800)

def close_popups(frame):
    page = frame.page
    page.keyboard.press('Escape'); page.wait_for_timeout(300)
    for sel in ['.se-help-panel-close-button', 'button.se-help-panel-close-button', '[class*="help"] button[class*="close"]',
                '.se-popup-button-cancel', 'button:has-text("취소")']:
        try:
            b = frame.locator(sel).first
            if b.count() and b.is_visible(timeout=800): b.click(); page.wait_for_timeout(400)
        except Exception: pass


def norm(t): return re.sub(r'[\s\W_]+', '', t or '')

UA = {'User-Agent': 'Mozilla/5.0', 'Referer': 'https://cafe.naver.com/'}

def live_pairs(kind, pages=1):
    """올라가 있는 글의 (norm(제목), URL) 목록. 방금 올린 글까지 잡혀야 한다.
    블로그는 RSS를 쓰지 않는다. RSS가 늦게 갱신돼 22분 전에 올린 글이 안 보였고
    그 사이 같은 글이 한 번 더 올라갔다(2026-09-24 07:13·07:35 국채금리 글, 사장님이 화면으로 잡아 줌).
    PostTitleListAsync는 로그인 없이 되고 방금 올린 글도 바로 보인다."""
    import urllib.request, urllib.parse
    out = []
    try:
        for pg in range(1, pages + 1):
            if kind == 'blog':
                u = (f'https://blog.naver.com/PostTitleListAsync.naver?blogId={BLOG_ID}'
                     f'&viewdate=&currentPage={pg}&categoryNo=0&parentCategoryNo=&countPerPage=30')
                # 이 응답은 제대로 된 JSON이 아니다(제목에 \' 같은 escape가 섞여 json.load가 깨진다). 짝만 뽑아 쓴다.
                s = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20).read().decode('utf-8', 'ignore')
                got = re.findall(r'"logNo":"(\d+)","title":"([^"]*)"', s)
                if not got:
                    if pg == 1: raise RuntimeError('글 목록에서 제목을 못 뽑음')
                    break
                out += [(norm(urllib.parse.unquote_plus(t)), f'https://blog.naver.com/{BLOG_ID}/{no}') for no, t in got]
            else:
                u = (f'https://apis.naver.com/cafe-web/cafe2/ArticleListV2dot1.json?search.clubid={CAFE_ID}'
                     f'&search.queryType=lastArticle&search.page={pg}&search.perPage=50')
                arts = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20))['message']['result']['articleList']
                if not arts: break
                out += [(norm(a.get('subject', '')), f'https://cafe.naver.com/ca-fe/cafes/{CAFE_ID}/articles/{a.get("articleId")}') for a in arts]
    except Exception as e:
        print(('블로그 글목록' if kind == 'blog' else '카페 API') + ' 실패:', repr(e)[:150])
    return out

def live_map(kind): return dict(live_pairs(kind))

def dup_titles(kind, pages=4):
    """같은 제목으로 두 번 올라간 글. 0이어야 한다. 값이 있으면 발행기가 또 중복을 냈다는 뜻."""
    seen = {}
    for t, u in live_pairs(kind, pages):
        seen.setdefault(t, set()).add(u)
    return {t: sorted(us) for t, us in seen.items() if len(us) > 1}

# 제목이 달라도 같은 대상을 또 쓰는 것을 잡는다.
# 2026-09-24: 03:46 "상계주공9단지 2,830세대 매매 5억 4,000부터…"와
# 13:21 "상계주공9단지 8월 실거래 12건…"이 같은 날 나갔다. 제목 완전일치 검사로는 안 잡힌다.
# 사장님 "상계주공만 왜 글을 쓰는 거야?"
_STOP = set('서울 아파트 오피스텔 전세 월세 배당 실거래 매매 단지 수익률 기준 이유 경우 확인 계산 비교 정리'.split())

# 약어는 대상이 아니다. 이걸 안 빼면 'ISA 연금저축'과 'ISA 배당'이 같은 대상으로 잡힌다.
_NOTICKER = {'ETF', 'API', 'GDP', 'CPI', 'PPI', 'FOMC', 'EPS', 'PER', 'PBR', 'ROE', 'ISA', 'IRP',
             'DSR', 'LTV', 'DTI', 'REIT', 'IPO', 'ETN', 'TDF', 'MMF', 'CMA', 'FED', 'EU', 'US'}
# 2026-11-22 youtube-loop(콘텐츠 본부장, write-b 16:45 결정 요청): 운용사 상표는 티커가 아니다 — 'TIGER 미국배당다우존스'가
# 'TIGER 미국S&P500'(#462)과 같은 대상으로 막혔다. 상품 이름이 같으면 head_key·already_up이 따로 잡는다.
_NOTICKER |= {'TIGER', 'KODEX', 'ACE', 'RISE', 'SOL', 'PLUS', 'HANARO', 'KOSEF', 'KIWOOM', 'ARIRANG', 'KBSTAR', 'TIMEFOLIO'}

def subject_keys(title):
    """제목에서 '같은 대상'으로 볼 만한 말만 뽑는다 — 아파트 단지명과 종목 티커.
    동네·구 이름은 넣지 않는다. 히트맵 시리즈가 매일 구 이름을 달고 나가는데 그걸 막으면 안 된다.
    잘못 막는 쪽보다 못 막는 쪽이 낫다 — 잘못 막으면 발행이 멈춘다."""
    ks = set()
    for w in re.findall(r'[가-힣A-Za-z][가-힣A-Za-z0-9]+', title or ''):
        # 2026-09-29 23시: '단지는'·'단지별' 같은 보통 낱말이 단지명으로 잡혀, 제목에 '단지'만 있으면
        # 서로 다른 동네 글끼리 "같은 대상 이미 씀"으로 막혔다(dogok0930). 앞에 이름이 붙은 것만 단지명이다.
        if w.startswith('단지'): continue
        if re.search(r'주공|자이|래미안|푸르지오|아이파크|힐스테이트|편한세상|캐슬|더샵|센트레빌|리버뷰|단지', w):
            ks.add(w)                                            # 아파트 단지
        elif re.fullmatch(r'[A-Z]{2,5}', w) and w not in _NOTICKER:
            ks.add(w)                                            # 종목·ETF 티커
    return ks

# 카페 매일 코너 머리말 — "[미국 증시 시황] 나스닥 …". 2026-09-27 카페를 24개 고정 코너로 바꿨다.
# 매일 같은 코너가 같은 머리말로 나가는 것이 정상이라, 중복 가드가 머리말끼리 겹친다고 막으면
# 둘째 날부터 매일 코너가 전부 멈춘다. 머리말은 떼고 비교하고, 같은 코너끼리는 비교하지 않는다.
# 같은 날 같은 코너가 두 번 나가는 것은 already_up(정확한 제목)과 편성기(코너당 하루 1칸)가 막는다.
CORNER_HEAD = re.compile(r'^\s*\[([^\]]{2,14})\]\s*')

def strip_corner(title):
    """(코너 이름 또는 None, 머리말을 뗀 제목)"""
    m = CORNER_HEAD.match(title or '')
    return (m.group(1).strip(), (title or '')[m.end():]) if m else (None, title or '')

def head_key(title, n=8):
    """제목 앞머리(숫자·공백 뺀 앞 n글자). 숫자만 바꾼 같은 글을 잡는다.
    2026-09-24: '재산세 계산기는 9만 9천원인데 고지서는 29만 9천원'과
    '재산세 계산기는 26만원인데 고지서는 62만원'이 한 시간 간격으로 나갔다.
    단지명도 티커도 안 겹쳐서 subject_keys로는 안 잡혔다. 앞머리는 '재산세계산기는'으로 같다.
    코너 머리말은 떼고 본다 — 머리말이 앞머리를 차지하면 모든 코너 글이 같은 앞머리가 된다."""
    _, body = strip_corner(title)
    s = re.sub(r'[\s\d,%·\-~]+', '', body)
    return s[:n]

# 2026-11-23 회의 11/22 21:43 지시(verify R3): 운용사 상표를 _NOTICKER로 뺀 뒤로는 같은 상품을 어순만 바꾼 제목
# ('KODEX 미국배당커버드콜액티브 분배금 …' ↔ '분배금 … KODEX 미국배당커버드콜액티브')을 못 잡는다(head_key는 앞 8글자만).
# 상표 + 바로 뒤 상품 이름 전체를 열쇠로 지난 30일 글과 견준다. 'TIGER 미국S&P500'과 'TIGER 미국배당다우존스'는 다른 열쇠다.
_BRANDS = ('TIGER', 'KODEX', 'ACE', 'RISE', 'SOL', 'PLUS', 'HANARO', 'KOSEF', 'KIWOOM', 'ARIRANG', 'KBSTAR', 'TIMEFOLIO')

def product_keys(title):
    """제목 속 국내 ETF 상품 이름 전체('KODEX미국배당커버드콜액티브'). 상표만 있고 뒤 이름이 없으면 넣지 않는다."""
    ks = set()
    for m in re.finditer(r'(?<![A-Za-z])(' + '|'.join(_BRANDS) + r')\s*([가-힣A-Za-z0-9&]+)', title or ''):
        name = re.sub(r'(은|는|이|가|을|를|의|와|과|도|만|으로|로)$', '', m.group(2))
        if len(name) >= 3: ks.add(m.group(1) + name)
    return ks

def _raw_recent_days(kind, days=30, pages=4):
    """카페 지난 <days>일 글 (제목, URL). 블로그는 _raw_recent 그대로."""
    if kind != 'cafe': return _raw_recent(kind)
    key = ('cafe-days', days)
    if key in _RECENT_CACHE: return _RECENT_CACHE[key]
    import urllib.request
    out, cut = [], (time.time() - days * 86400) * 1000
    try:
        for p in range(1, pages + 1):
            u = (f'https://apis.naver.com/cafe-web/cafe2/ArticleListV2dot1.json?search.clubid={CAFE_ID}'
                 f'&search.queryType=lastArticle&search.page={p}&search.perPage=50')
            arts = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20))['message']['result']['articleList']
            for a in arts:
                if (a.get('writeDateTimestamp') or 0) >= cut:
                    out.append((a.get('subject', ''), f'https://cafe.naver.com/ca-fe/cafes/{CAFE_ID}/articles/{a.get("articleId")}'))
            if not arts or (arts[-1].get('writeDateTimestamp') or 0) < cut: break
    except Exception as e: print('지난 30일 글 읽기 실패:', repr(e)[:120])
    if out: _RECENT_CACHE[key] = out
    return out

def same_product_30d(kind, title, recent=None):
    """지난 30일 글 중 같은 ETF 상품 이름이 든 것 [(제목, URL, [겹친 것])]. recent는 시험용."""
    mine = product_keys(title)
    if not mine: return []
    hits = []
    for raw, url in (recent if recent is not None else _raw_recent_days(kind)):
        if norm(raw) == norm(title): continue
        both = mine & product_keys(raw)
        if both: hits.append((raw, url, ['같은 상품 ' + ', '.join(sorted(both))]))
    return hits

def same_subject_today(kind, title):
    """최근 글 중 같은 대상·같은 주제를 다룬 것. 있으면 [(제목, URL, 겹친 것)]."""
    corner, _ = strip_corner(title)
    mine = subject_keys(title)
    hk = head_key(title)
    hits = list(same_product_30d(kind, title))
    seen_urls = {u for _, u, _ in hits}
    for raw, url in _raw_recent(kind):
        if norm(raw) == norm(title): continue      # 같은 글(재발행)은 already_up이 따로 잡는다
        if url in seen_urls: continue
        if corner and strip_corner(raw)[0] == corner:
            continue                                # 같은 매일 코너는 매일 나가는 게 정상이다
        both = mine & subject_keys(raw)
        if both: hits.append((raw, url, sorted(both)))
        elif len(hk) >= 6 and head_key(raw) == hk: hits.append((raw, url, [f'제목 앞머리 "{hk}"']))
    return hits

_RECENT_CACHE = {}

def _raw_recent(kind, n=24):
    """원제목 그대로의 최근 글 (제목, URL).

    한 번 실행하는 동안은 캐시를 쓴다. pending이 묶음마다 이걸 부르면서
    같은 목록을 예닐곱 번씩 다시 받아 오고 있었다(2026-09-25 20시 회차)."""
    if (kind, n) in _RECENT_CACHE: return _RECENT_CACHE[(kind, n)]
    import urllib.request, urllib.parse
    out = []
    try:
        if kind == 'blog':
            u = (f'https://blog.naver.com/PostTitleListAsync.naver?blogId={BLOG_ID}'
                 f'&viewdate=&currentPage=1&categoryNo=0&parentCategoryNo=&countPerPage=30')
            s = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20).read().decode('utf-8', 'ignore')
            out = [(urllib.parse.unquote_plus(t), f'https://blog.naver.com/{BLOG_ID}/{no}')
                   for no, t in re.findall(r'"logNo":"(\d+)","title":"([^"]*)"', s)]
        else:
            u = (f'https://apis.naver.com/cafe-web/cafe2/ArticleListV2dot1.json?search.clubid={CAFE_ID}'
                 f'&search.queryType=lastArticle&search.page=1&search.perPage={n}')
            out = [(a.get('subject', ''), f'https://cafe.naver.com/ca-fe/cafes/{CAFE_ID}/articles/{a.get("articleId")}')
                   for a in json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20))['message']['result']['articleList']]
    except Exception as e: print('최근 글 읽기 실패:', repr(e)[:120])
    if out: _RECENT_CACHE[(kind, n)] = out
    return out

def cafe_boards():
    """카페에 실제로 있는 게시판 이름. 없는 게시판을 고르려다 회차가 날아가는 것을 막는다.
    2026-09-25 확인: 파이어맵 카페에는 '자유게시판' 하나뿐인데 묶음들이 '미국주식·배당' 같은
    이름을 달고 있었다. 글감 편성이 카페 구조보다 앞서 나간 것이다."""
    import urllib.request, html as _html
    try:
        u = f'https://apis.naver.com/cafe-web/cafe2/SideMenuList?cafeId={CAFE_ID}'
        d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20))
        ms = d.get('message', {}).get('result', {}).get('menus') or []
        # 이 API는 이름을 HTML 엔티티로 준다('질문&middot;고민'). 그대로 쓰면 화면의 '질문·고민'과
        # 글자가 달라 사람 자리 차단도, 게시판 클릭도 빗나간다(2026-09-26 게시판 9개로 늘린 뒤 확인).
        return [_html.unescape(m['menuName']) for m in ms
                if m.get('menuType') == 'B' and m.get('menuName')]
    except Exception as e:
        print('게시판 목록 조회 실패:', repr(e)[:90]); return []

AUTHFAIL = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'research', '_naver_auth_fail.txt')

def note_auth_fail(msg):
    """글쓰기 API가 인증으로 막힌 것을 남긴다. 다음 회차가 글을 다 쓴 뒤에야 알아채면 한 시간이 날아간다."""
    try:
        io.open(AUTHFAIL, 'w', encoding='utf-8').write(time.strftime('%Y-%m-%d %H:%M') + ' ' + msg[:300])
    except Exception: pass

def auth_fail_seen(hours=6):
    """최근 <hours>시간 안에 인증 실패가 있었으면 그 줄. 로그인에 성공하면 지운다."""
    try:
        if not os.path.exists(AUTHFAIL): return None
        if time.time() - os.path.getmtime(AUTHFAIL) > hours * 3600: return None
        return io.open(AUTHFAIL, encoding='utf-8').read().strip()
    except Exception: return None

def alert_login(reason):
    """로그인이 막혔다는 걸 사장님 휴대폰으로 알린다(텔레그램).
    회차는 스스로 멈춘 걸 알릴 수 없고, 계기판은 사장님이 봐야 보인다.
    2026-09-25: 로그인이 13시간 막혀 블로그·카페 0편이었는데 아무도 몰랐다.
    같은 내용을 매시 보내면 알림이 무뎌지므로 6시간에 한 번만 보낸다."""
    stamp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'research', '.login_alert')
    if os.environ.get('FIREMAP_NO_ALERT') == '1':   # 12/3 gen/watch.py 시험 실행: 로그인 판정은 하되 사장님 휴대폰으로는 안 보낸다
        print('알림 안 보냄(FIREMAP_NO_ALERT=1):', str(reason)[:120]); return
    try:
        if os.path.exists(stamp) and time.time() - os.path.getmtime(stamp) < 6 * 3600: return
    except Exception: pass
    msg = ('[파이어맵] 네이버 로그인이 막혔습니다 - ' + str(reason)[:200] +
           '  /  PC에서 `py -3.12 work/naverpost.py login` 한 번만 해주시면 대기 원고가 바로 나갑니다.')
    # 보냈는지 확인하고 나서 도장을 찍는다. 예전에는 returncode를 안 봐서 tgreport가 죽어도
    # 도장이 찍혔고, 그러면 6시간 쿨다운이 재시도를 막아 아무도 모르는 채로 하루가 간다
    # (2026-09-26 확인). 실패했으면 도장을 안 찍어 다음 회차가 다시 보낸다.
    try:
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tgreport.py'),
                            'send', msg], timeout=60, capture_output=True)
        if r.returncode != 0:
            print('알림 실패(tgreport 종료코드 %s):' % r.returncode, (r.stderr or b'').decode('utf-8', 'ignore')[:200])
            return
        io.open(stamp, 'w', encoding='utf-8').write(time.strftime('%Y-%m-%d %H:%M'))
    except Exception as e:
        print('알림 실패:', e)

def already_up(kind, title):
    """이 제목이 이미 올라가 있으면 그 URL. 발행 직전과 실패 직후에 둘 다 본다."""
    return live_map(kind).get(norm(title))

def published_titles():
    return set(live_map('blog')), set(live_map('cafe'))

def slot_of(pkg):
    """카페 코너 묶음이 올라갈 시각(pkg/slot.txt "YYYY-MM-DD HH"). 없으면 None.

    2026-09-28 06시 실측: 공지·대문·글 끝에 "매일 같은 시간에 올라와요"라고 적어 놓고,
    [오늘의 투표](10시 코너)가 05:28에, [금리·환율](19시 코너)가 23:29에 나갔다.
    회차가 대기열에서 '가장 오래된 묶음'을 올리고 이번 시각 코너는 새로 써서 뒤에 붙이니,
    대기 3개만큼 약 3시간씩 밀린 것이다. 코너는 제 시각에만 나가야 한다."""
    f = os.path.join(pkg, 'slot.txt')
    if not os.path.exists(f): return None
    try: return datetime.datetime.strptime(open(f, encoding='utf-8').read().strip()[:13], '%Y-%m-%d %H')
    except Exception: return None

def ledger_mismatch(pkg, now=None):
    """칸 장부(research/slots.json)와 발행 코드가 읽는 pkg/slot.txt의 시각이 다르면 경고 한 줄. 같으면 ''.

    2026-10-09 21:41 회의(레드팀): schdacct1007은 장부상 10/10 16:10 칸인데 slot.txt는 옛 칸 '2026-10-07 12'
    그대로였다. 발행 코드는 slot.txt만 보므로 시각이 지난(late) 묶음으로 잡혀 10/10 08:10 첫 회차에 나갈 뻔했다
    (SCHD 7일 규칙 14:30 전). 회의·write가 장부만 고치고 slot.txt를 안 고치면 아무도 몰랐다.
    지난 칸은 보지 않는다(이미 나갔거나 장부가 정리할 몫)."""
    try:
        item = os.path.basename(os.path.dirname(os.path.abspath(pkg)))
        sl = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'research', 'slots.json'), encoding='utf-8'))
    except Exception:
        return ''
    now = now or datetime.datetime.now()
    ats = [x['at'] for x in sl.get('slots', [])
           if x.get('item') == item and not x.get('skip') and x.get('at', '') >= (now - datetime.timedelta(hours=1)).strftime('%Y-%m-%d %H:%M')]
    t = slot_of(pkg)
    mine = t.strftime('%Y-%m-%d %H') if t else None
    if ats:
        if mine is None:
            return '두 시각 다름: 장부 %s · slot.txt 없음(아무 때나 나감)' % ats[0][5:]
        if mine not in [a[:13] for a in ats]:
            return '두 시각 다름: 장부 %s · slot.txt %s' % (ats[0][5:], mine[5:] + '시')
        return ''
    if t and t >= now - datetime.timedelta(hours=1):
        return '장부에 칸 없음: slot.txt %s시만 있음' % mine[5:]
    return ''

def slot_state(pkg, now=None):
    """'early'(아직 그 시각 전) · 'now'(그 시각 안) · 'late'(지남) · None(시각 없음)."""
    t = slot_of(pkg)
    if not t: return None
    now = now or datetime.datetime.now()
    if now < t: return 'early'
    if now < t + datetime.timedelta(hours=1): return 'now'
    return 'late'

def is_stock_block(block):
    """막혀 있어도 재고로 세는 묶음인가 — 하루 상한·코너 시각 전·오늘 블로그 시각 전은 '오늘/내일 나갈' 재고다.
    감시기와 계기판이 각자 판정하다 어긋났다(2026-10-01 21:5x: 감시기 카페 4, 계기판 1 → 일감표 2번 거짓 알림).
    기준을 여기 하나로 둔다."""
    b = str(block or '')
    return b.startswith('하루 상한 도달') or bool(re.match(r'보류: (코너 시각 전|오늘 블로그 시각 전)', b))

def list_pending():
    """work/research/*/pkg 중 아직 안 올라간 묶음. order.txt 첫 줄로 블로그/카페를 가른다."""
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'research')
    blog_t, cafe_t = published_titles()
    out = []
    for d in sorted(os.listdir(base)):
        pkg = os.path.join(base, d, 'pkg')
        if not os.path.exists(os.path.join(pkg, 'order.txt')) or not os.path.exists(os.path.join(pkg, 'title.txt')): continue
        if os.path.exists(os.path.join(pkg, 'published.txt')): continue
        first = open(os.path.join(pkg, 'order.txt'), encoding='utf-8').readline()
        kind = 'cafe' if '카페' in first else 'blog'
        title = open(os.path.join(pkg, 'title.txt'), encoding='utf-8').read().strip()
        if norm(title) in (cafe_t if kind == 'cafe' else blog_t):
            open(os.path.join(pkg, 'published.txt'), 'w', encoding='utf-8').write('already published (title matched)\n'); continue
        row = {'kind': kind, 'pkg': pkg, 'title': title, 'mtime': os.path.getmtime(os.path.join(pkg, 'order.txt'))}
        # 2026-09-27: 시효 있는 묶음(voo0928 배당락 9/28, mdiv0927 분배금 매수 마감 9/28)을 회차가 매번
        # 손으로 앞세웠다. 오래된 순만 보면 시효가 지나 버린다. pkg/deadline.txt("YYYY-MM-DD HH:MM")가
        # 있으면 마감 이른 순으로 맨 앞에 두고, 마감이 지났으면 expired로 표시해 발행 회차가 거른다.
        dl = os.path.join(pkg, 'deadline.txt')
        if os.path.exists(dl):
            try:
                row['deadline'] = open(dl, encoding='utf-8').read().strip()[:16]
                row['expired'] = datetime.datetime.strptime(row['deadline'], '%Y-%m-%d %H:%M') < datetime.datetime.now()
            except Exception: row.pop('deadline', None)
        row['slot'] = slot_state(pkg)
        # 2026-09-28 17시: divtax0928은 facts 첫 줄에 "K18 카페 18시 슬롯용"이라 적어 놓고 slot.txt가 없어
        # 코너가 아닌 대타 묶음으로 떠 있었다. 코너용으로 쓴 흔적이 있는데 slot.txt가 없으면 알린다.
        if kind == 'cafe' and row['slot'] is None:
            try:
                head = open(os.path.join(pkg, 'facts.txt'), encoding='utf-8').read(400)
                m = re.search(r'K(\d\d)[^\n]{0,20}?(\d\d)시 슬롯', head)
                if m: row['warn'] = 'slot.txt 없음 — facts에 K%s(%s시) 코너용이라 적혀 있다' % (m.group(1), m.group(2))
            except Exception: pass
        out.append(row)
    # 순서: 이번 시각 코너 → 시효 있는 묶음 → 시각 지난 코너 → 나머지 → 시효 지남 → 시각 전 코너(보류)
    def order(x):
        st = x.get('slot')
        if st == 'now': return (0, '')
        if st == 'early': return (9, str(x['mtime']))
        if x.get('deadline') and not x.get('expired'): return (1, x['deadline'])
        if st == 'late': return (2, str(x['mtime']))
        if x.get('expired'): return (4, str(x['mtime']))
        return (3, str(x['mtime']))
    out.sort(key=order)
    return out

def pending_check(pkg):
    """이 묶음에 남아 있는 검증 지적. 없으면 ''.

    readcheck·selfcheck는 글을 쓴 회차가 돌리는데, 지적이 남은 채로 대기에 들어가는 일이 있다.
    2026-09-26 08시 실측: reitdiv0926이 00:02부터 [제목] 2건·[본문말투] 2건을 단 채 8시간 누워 있었고,
    발행 회차가 파일을 직접 열어 보고서야 알았다. 목록에 띄워 두면 쓰는 회차가 바로 안다."""
    out = []
    for name, tag in (('check_read.txt', '읽기'), ('check_self.txt', '자체')):
        f = os.path.join(pkg, name)
        if not os.path.exists(f):
            out.append(tag + ' 안 돌림'); continue
        body = open(f, encoding='utf-8').read()
        lines = [ln for ln in body.splitlines()
                 if ln.strip() and not ln.startswith('#') and '지적 없음' not in ln]
        if not lines: continue
        if tag == '자체':
            # 2026-10-09 회의: write 로그는 'selfcheck 사실 0'인데 여기는 '자체 6건'(schdacct1007)이라 두 말이 엇갈렸다.
            # selfcheck는 [사실]·[말투]·[표]·[중복]을 한 파일에 적는데 줄 수만 셌기 때문이다. 6건은 말투1·표2·중복3이었다.
            # 막을 거리는 [사실]이고 나머지는 참고라 갈래별로 보여 준다.
            kinds = {}
            for ln in lines:
                m = re.match(r'\[([^\]]+)\]', ln)
                k = m.group(1) if m else '기타'
                kinds[k] = kinds.get(k, 0) + 1
            parts = ['사실 %d' % kinds.pop('사실', 0)] + ['%s %d' % kv for kv in kinds.items()]
            out.append('자체 %d건(%s)' % (len(lines), '·'.join(parts)))
        else:
            out.append('%s %d건' % (tag, len(lines)))
    # 종목·배당 묶음은 주가·환율이 글에 박힌다. 2026-09-30 22시: main0929가 9/25 종가·9/28 환율로
    # 이틀째 대기 중이었다 — 발행 회차가 모르고 올리면 "지금 주가"가 닷새 전 값이 된다.
    try:
        axis = open(os.path.join(pkg, 'axis.txt'), encoding='utf-8').read().strip()
        age = (time.time() - os.path.getmtime(os.path.join(pkg, 'facts.txt'))) / 86400
        if axis in ('종목', '배당현금흐름') and age >= 2:
            out.append('시세 %d일 전 — 발행 전 재조회' % age)
    except Exception:
        pass
    w = ledger_mismatch(pkg)
    if w: out.append(w)
    # 경쟁 비교 파일. 2026-10-09 audit: 10/9 카페 6편 중 5편이 compare.md 없이 나갔다
    # (비교는 facts의 toprank 한 줄뿐). 관문 규칙은 compare.md인데 아무도 안 봤다.
    if not any(os.path.exists(os.path.join(d, 'compare.md'))
               for d in (pkg, os.path.dirname(os.path.abspath(pkg)))):
        out.append('compare.md 없음')
    return ' · '.join(out)

_DAY_LEFT = {}

def day_left(kind):
    """오늘 이 매체에 더 올릴 수 있는 편수. 상한이 없거나 못 세면 None.

    2026-09-26 실측: 카페 네 편이 새벽 3시 반까지 다 나가 상한에 걸렸는데,
    04·05·06·07·08·09·10시 일곱 회차가 그걸 모르고 매번 묶음을 고르고 검증하고
    발행까지 들어가서야 DAY_CAP에 튕겼다. 상한은 브라우저 없이 HTTP로 세는 값이라
    pending 목록에서 미리 알려 줄 수 있다 — 회차가 "오늘 카페는 끝"을 보고
    대기 묶음 쌓기로 바로 넘어가면 된다.
    한 번 실행하는 동안은 캐시를 쓴다(pending이 묶음마다 부른다)."""
    cap = DAY_CAP.get(kind)
    if cap is None or os.environ.get('NAVER_FORCE') == '1':
        return None
    if kind not in _DAY_LEFT:
        n = published_today(kind)
        _DAY_LEFT[kind] = None if n is None else cap - n
    return _DAY_LEFT[kind]

def blog_hour_today(day=None):
    """오늘 블로그를 올릴 시각(시). 오늘은 쉬는 날이면 None.

    2026-09-30 전체 회의 배정: 블로그는 하루 0~1편, 발행 시각을 매일 다르게.
    상한 1편만 두면 자정 넘어 첫 회차(00~01시)가 매일 올린다 — 9/30도 00:35였다.
    날짜로 씨앗을 잡아 하루 안에서는 모든 회차가 같은 시각을 보게 한다.
    다섯 날 중 하루꼴은 쉰다. 새벽 2~7시는 블로그를 안 올리므로 8~22시에서 고른다."""
    import random
    day = day or datetime.date.today()
    r = random.Random('blog-' + day.isoformat())
    if r.random() < 0.2:
        return None
    return r.randint(8, 22)

def blog_time_block():
    """블로그를 지금 올리면 안 되는 이유. 없으면 ''."""
    if os.environ.get('NAVER_FORCE') == '1': return ''
    h = blog_hour_today()
    if h is None: return '보류: 오늘은 블로그 쉬는 날(무작위 시각 규칙)'
    if datetime.datetime.now().hour < h: return '보류: 오늘 블로그 시각 전(%d시 이후)' % h
    return ''

UNDERSTAND_FROM = datetime.datetime(2026, 10, 15, 12, 0)
FRESH_FROM = datetime.datetime(2026, 10, 16, 22, 30)
PREPUB_CAFE_FROM = datetime.datetime(2026, 10, 20, 0, 0)   # 카페 올리기 전 확인(research_gate.prepublish_check) 시작 — 10/19 사장님 '최신성'
# D-11(10/19): 금리·특판·분배금 글은 발행 당일 확인 + '바뀐 것:'에 숫자 — 특판은 하루 만에 '[마감]'(티끌 서울서초신협 4.5% [마감], 월재연 '[판매중]' 말머리)
SAME_DAY_TOPIC = re.compile(r'금리|특판|분배금')

def corner_expiry(t, title):
    """A-46(10/19): 시황·금리·환율 코너 시효 = 칸 시각 뒤 다음 공식 기준가 시각. 국내(금리·환율·코스피)는 다음 평일 15:30(국내 종가),
    미국 시황은 다음 미국 장 마감(뉴욕 16:00 = 한국 서머타임 05:00·아니면 06:00). 공휴일은 모름(평일만 셈). 근거: 시세는 다음 기준가까지 유효."""
    from zoneinfo import ZoneInfo
    kst = ZoneInfo('Asia/Seoul')
    if re.search(r'미국|뉴욕|나스닥|S&P|다우', title):
        ny = ZoneInfo('America/New_York')
        x = t.replace(tzinfo=kst).astimezone(ny)
        c = x.replace(hour=16, minute=0, second=0, microsecond=0)
        if c <= x: c += datetime.timedelta(days=1)
        while c.weekday() >= 5: c += datetime.timedelta(days=1)
        return c.astimezone(kst).replace(tzinfo=None)
    c = t.replace(hour=15, minute=30, second=0, microsecond=0)
    if c <= t: c += datetime.timedelta(days=1)
    while c.weekday() >= 5: c += datetime.timedelta(days=1)
    return c
def fresh_research_block(pkg):
    """10/16 사장님 "자료조사 계속 하면서 올리는 거지? 조사한 거 재탕만 하는 거 아니지?" — 실측: 10/13~16 카페 37편 중 9편은
    facts.txt '[오늘 찾은 것]'에 날짜가 없었다(영상 조사를 옮긴 짝 글). 이 시각 뒤 만든 묶음은 발행 7일 안에 원문을 다시 확인한 기록이 있어야 나간다."""
    order = os.path.join(pkg, 'order.txt')
    if not os.path.exists(order) or datetime.datetime.fromtimestamp(os.path.getmtime(order)) < FRESH_FROM:
        return ''
    # 기준 리뉴얼 D-09·A-47(10/19): 7일은 근거 없는 숫자이고, 10/20 0시부터 prepublish_check(발행 1일 안·금리 글 당일)가 같은 일을 더 엄하게 한다 → 하나로 합침.
    if datetime.datetime.now() >= PREPUB_CAFE_FROM:
        return ''
    f = os.path.join(pkg, 'facts.txt')
    t = open(f, encoding='utf-8').read() if os.path.exists(f) else ''
    m = re.search(r'\[오늘 찾은 것\](.*?)(?:\n\[|\Z)', t, re.S)
    days = [datetime.date.fromisoformat(x) for x in re.findall(r'(20\d\d-\d\d-\d\d)', m.group(1))] if m else []
    if not days or (datetime.date.today() - max(days)).days > 7:
        return "보류: facts.txt '[오늘 찾은 것]'에 7일 안 원문 확인 날짜 없음(재탕 방지)"
    return ''

def understand_block(pkg):
    """10/15 사장님 "유튜브도 카페도 쉽게 설명해 주고 쉽게 이해되게 써야 할 거 아니야".
    10/15 12:00 이후 만든 묶음은 research/<글>/understand.md('판정: 통과')가 있어야 나간다.
    처음 보는 심사관(경제 모르는 58세 역할)이 제목·대표 이미지·본문을 한 문장으로 다시 말해 뜻이 맞았다는 기록이다."""
    order = os.path.join(pkg, 'order.txt')
    if not os.path.exists(order) or datetime.datetime.fromtimestamp(os.path.getmtime(order)) < UNDERSTAND_FROM:
        return ''
    f = os.path.join(os.path.dirname(os.path.abspath(pkg)), 'understand.md')
    if not os.path.exists(f):
        return '보류: understand.md 없음(이해 시험 안 함)'
    v = re.findall(r'^\s*\**판정\**\s*[:：](.*)$', open(f, encoding='utf-8').read(), re.M)
    if not v or '통과' not in v[-1] or re.search(r'미달|보류|미통과|틀림', v[-1]):
        return "보류: understand.md 마지막 '판정: 통과' 없음"
    return ''

def private_video_links(pkg):
    """본문에 걸린 유튜브 영상 중 아직 공개(public)가 아닌 것. 2026-10-14 순돌이: R-1·H-1 짝 글이
    영상 공개(11:30) 전 칸(10:40·09:10)에 잡혀 있었다 — 그대로 나가면 '비공개 동영상' 링크가 된다."""
    ids = set()
    for f in os.listdir(pkg):
        # 2026-10-17 write-b: f[:1]=='c'가 check_gemini.txt까지 읽어, 검증 기록 속 옛 영상 주소로 h1gapcafe1017이 하루 막혔다
        if re.fullmatch(r'c\d+\.txt', f):
            ids |= set(re.findall(r'(?:youtu\.be/|watch\?v=)([\w-]{11})', open(os.path.join(pkg, f), encoding='utf-8').read()))
    if not ids: return []
    try:
        import ytupload
        items = ytupload.service().videos().list(part='status', id=','.join(sorted(ids))).execute().get('items', [])
    except Exception as e:
        print('  (영상 공개 확인 실패, 건너뜀: %s)' % str(e)[:60]); return []
    pub = {x['id'] for x in items if x['status'].get('privacyStatus') == 'public'}
    return sorted(ids - pub)

def pending_block(kind, pkg, title, check_dup=True):
    """이 묶음을 지금 올리면 거부당할 이유. 없으면 ''.

    발행 쪽 관문(사진 수·같은 대상 중복)은 브라우저를 띄운 뒤에야 도는데,
    거기서 거부되면 그 회차는 브라우저 잠금 대기 13분을 그냥 버린다.
    2026-09-25 20시 회차가 avgo0925로 그걸 두 번 겪었다(사진 2장 → 같은 대상 중복).
    둘 다 브라우저 없이 셀 수 있는 것이라 pending이 미리 세어 준다."""
    hold = os.path.join(pkg, 'hold.txt')
    if os.path.exists(hold):
        # 2026-09-27 01시: peak0926(2021 고점 대비 구별)이 00:48 블로그(5년 전 대비 구별)와 같은 계산인데
        # 단지명·티커·제목 앞머리가 안 겹쳐 same_subject_today가 못 잡았다. 회차가 판단해 보류를 걸면 남는다.
        return '보류: ' + open(hold, encoding='utf-8').read().strip()[:80]
    if slot_state(pkg) == 'early':
        return '보류: 코너 시각 전(%s시에 올린다)' % slot_of(pkg).strftime('%m-%d %H')
    # 2026-09-30 07시: 하루 상한(카페 5편)이 새벽에 차서 [미국 증시 시황](usmkt0930)이 제 시각에 못 나갔다.
    # 시각 지난 코너는 순서 2번이라 다음 날 대타로 올라간다 — 어제 장 얘기가 "오늘 시황"으로 나간다.
    # 그날 숫자가 생명인 코너(시황·오늘의·금리·환율)는 12시간 지나면 버린다.
    # A-46(10/19): '12시간'(9/30 사고 때 정한 값) → 다음 공식 기준가 시각까지(corner_expiry). 10/20 칸부터 본문에 '(○/○ 15:30 종가)'처럼 기준가 시각.
    t = slot_of(pkg)
    if t and re.search(r'^\[[^\]]*(시황|오늘의|금리·환율)', title):
        exp = corner_expiry(t, title) if t >= PREPUB_CAFE_FROM else t + datetime.timedelta(hours=12)
        if datetime.datetime.now() > exp:
            return '보류: 코너 시효 지남(%s시 코너, 다음 기준가 %s 지남)' % (t.strftime('%m-%d %H'), exp.strftime('%m-%d %H:%M'))
        if t >= PREPUB_CAFE_FROM:
            body = ''.join(open(os.path.join(pkg, f), encoding='utf-8').read() for f in os.listdir(pkg) if re.fullmatch(r'c\d+\.txt', f))
            if not re.search(r'\d{1,2}/\d{1,2}\s*(\d{1,2}:\d\d|종가|마감|기준)', body):
                return "보류: 시황·금리 코너 본문에 기준가 시각 없음 — '(○/○ 15:30 종가)'처럼(A-46)"
    left = day_left(kind)
    if kind == 'blog' and (left is None or left > 0) and blog_time_block():
        return blog_time_block()
    if left is not None and left <= 0:
        return '하루 상한 도달(오늘 %d편/상한 %d편) — 내일 올린다' % (DAY_CAP[kind] - left, DAY_CAP[kind])
    ub = understand_block(pkg)
    if ub: return ub
    fb = fresh_research_block(pkg)
    if fb: return fb
    if kind == 'cafe':  # 표지 관문(visual 10/17) — 10/17 10:00 이후 만든 묶음만: cafecover.py 표지 + cover_review '100px 읽힘'·'최근 10장 옆 구별'
        import editgate
        vb = editgate.cover_check(pkg)
        if vb: return '보류: ' + vb[0]
    order = os.path.join(pkg, 'order.txt')
    if os.path.exists(order) and datetime.datetime.fromtimestamp(os.path.getmtime(order)) >= datetime.datetime(2026, 10, 17, 0, 30):
        import research_gate   # 기준 리뉴얼 A-01·A-02·A-04(10/19): 10/20 0시 뒤 만든 묶음부터 '한계' 칸·대조 줄마다 출처·질문 3개+주소
        _new = datetime.datetime.fromtimestamp(os.path.getmtime(order)) >= datetime.datetime(*research_gate.CAFE_RENEW_FROM)
        rb = research_gate.research_check(os.path.join(os.path.dirname(os.path.abspath(pkg)), 'research.md'), strict=_new)
        if rb: return '보류: ' + rb[0]
    if kind == 'cafe' and os.path.exists(order) and datetime.datetime.fromtimestamp(os.path.getmtime(order)) >= datetime.datetime(*__import__('research_gate').CAFE_BENCH_FROM):
        import research_gate   # 10/19 사장님 '카페도 똑같이' — 경쟁 글 보고 제목·표지·구성·사진 따라 한 표
        cb = research_gate.cafe_bench_check(os.path.join(os.path.dirname(os.path.abspath(pkg)), 'bench.md'))
        if cb: return '보류: ' + cb[0]
    if kind == 'cafe' and datetime.datetime.now() >= PREPUB_CAFE_FROM:   # 10/19 사장님 '올리기 전에 자료조사 새로 — 최신성'(카페는 오늘 밤 칸이 비지 않게 10/20 0시 발행분부터)
        import research_gate
        _new = os.path.exists(order) and datetime.datetime.fromtimestamp(os.path.getmtime(order)) >= datetime.datetime(*research_gate.CAFE_RENEW_FROM)
        _sd = bool(SAME_DAY_TOPIC.search(title))   # D-11 금리·특판·분배금: 당일 확인 + '바뀐 것:' 숫자
        pb = research_gate.prepublish_check(os.path.join(os.path.dirname(os.path.abspath(pkg)), 'research.md'), days=0 if _sd else 1, strict=_new, need_num=_sd)
        if pb: return '보류: ' + pb[0]
    priv = private_video_links(pkg)
    if priv:
        return '보류: 아직 공개 안 된 영상 링크(%s) — 공개 뒤 칸으로' % ','.join(priv)
    need = 4 if kind == 'blog' else 3
    have = sum(1 for ln in open(os.path.join(pkg, 'order.txt'), encoding='utf-8')
               if ln.strip().startswith('img/'))
    if have < need:
        return f'사진 {have}/{need}장'
    if check_dup:
        dup = same_subject_today(kind, title)
        if dup:
            return '같은 대상 이미 씀(%s)' % ','.join(str(k) for _, _, keys in dup[:1] for k in keys)
    return ''

# ---------- 블로그 ----------
def verify_body(frame, seq, label):
    """등록 직전 검증: 묶음의 글자 수·사진 수가 편집기에 실제로 들어갔는지. 모자라면 등록하지 않는다."""
    total = body_text_len(frame); want = sum(len(re.sub(r'\s+', '', re.sub(r'(?m)^\s*#{1,6}\s+', '', v))) for k, v in seq if k == 'text')
    imgs = frame.locator('.se-component.se-image').count(); want_img = sum(1 for k, _ in seq if k == 'img')
    print(f'{label} 본문 {total}/{want}자, 사진 {imgs}/{want_img}장')
    if total < want * 0.9 or imgs < want_img: raise RuntimeError(f'{label} 본문이 덜 들어감 — 등록하지 않음')
    # 글자 수만 보면 주소가 잘려 흩어져도 통과한다(2026-10-15 카페 281 'verify OK 2221자'). 편집기가 실제로
    # 저장할 문서를 읽어 주소를 본다. 원고에 주소가 없으면 할 일이 없다.
    if any(k == 'text' and URL_RE.search(v or '') for k, v in seq):
        paras = model_paras(frame)
        if paras is None: paras = frame.evaluate("() => [...document.querySelectorAll('.se-component.se-text .se-text-paragraph')].map(p => [p.innerText, [...p.querySelectorAll('a[href]')].map(a => [a.href, a.innerText])])"); print(f'{label} 편집기 문서를 못 읽어 화면 글로 주소 검사')
        bad = url_problems(paras, seq)
        if bad:
            for b in bad[:12]: print('  주소 문제:', b)
            raise RuntimeError(f'{label} 주소가 깨짐 {len(bad)}곳 — 등록하지 않음')
        print(f'{label} 주소 검사 통과')

def find_blog_url_by_title(title, tries=6, gap=15):
    """RSS에서 이 제목의 글을 찾아 주소를 준다. 발행 클릭 뒤 화면이 안 넘어갈 때 실제 등록 여부 확인용."""
    import urllib.request
    UA = {'User-Agent': 'Mozilla/5.0'}
    key = re.sub(r'\s+', '', title)[:14]
    for _ in range(tries):
        try:
            x = urllib.request.urlopen(urllib.request.Request(
                f'https://rss.blog.naver.com/{BLOG_ID}.xml', headers=UA), timeout=20).read().decode('utf-8', 'ignore')
            for it in re.findall(r'<item>(.*?)</item>', x, re.S):
                t = re.search(r'<title>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</title>', it, re.S)
                l = re.search(r'<link>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</link>', it, re.S)
                if t and l and key and key in re.sub(r'\s+', '', t.group(1)):
                    n = re.search(BLOG_ID + r'/(\d+)', l.group(1))
                    return f'https://blog.naver.com/{BLOG_ID}/{n.group(1)}' if n else l.group(1).split('?')[0]
        except Exception as e:
            print('RSS 확인 실패:', e)
        time.sleep(gap)
    return None


CAFE_NICK = '파이어맵'   # 카페에 글을 쓰는 우리 계정의 별명. 가드가 남의 글을 우리 발행으로 세지 않게 쓴다

MIN_GAP_MIN = 20   # 같은 매체에 이 시간 안에 또 올리지 않는다(한 회차 1편 규칙을 코드로 강제). 45분이었으나 늦게 끝난 회차가 다음 회차까지 막아 0편이 나와(2026-09-23 16시) 20분으로

# 매체별 최소 간격. 총량 상한(DAY_CAP)이 있는 매체는 간격도 총량에서 끌어와야 한다.
# 왜 필요한가(2026-09-26 06시 확인): 카페는 하루 4편 상한인데 간격은 20분이라,
# 00:54 · 01:15 · 02:28 · 03:36 — 네 편이 새벽 세 시간 만에 다 나갔다.
# 그래서 04시부터 자정까지 스무 시간은 상한에 막혀 구조적으로 0편이 됐고,
# 계기판은 그 스무 시간 내내 "카페 발행 빵꾸"를 일감 1순위로 띄웠다.
# 상한을 지키면서 하루에 펴려면 간격이 상한에서 나와야 한다.
#   24시간 ÷ 4편 = 6시간. 300분으로 두면 네 편이 최소 15시간에 걸쳐 퍼지고,
#   마지막 편이 자정에 밀려 4편을 못 채우는 일도 없다.
# 읽히는 시간대가 언제인지는 아직 정하지 않았다 — 우리 카페 글 74편을 시간대로 갈라 보니
# 밴드마다 12~27편뿐이라 표본 30개 미만으로 결론 내지 않는다는 규칙에 걸린다.
# 여기서 정하는 것은 "어느 시각이 좋다"가 아니라 "한 구간에 몰아 쓰지 않는다"까지다.
# 그때 상한 4편과 간격 300분을 한 커밋에서 같이 박아 뒀다(2908e7d). 그 뒤 사장님 지시로
# 상한만 24편으로 되돌리고 간격 300분은 그대로 뒀더니, 상한은 24인데 간격이 하루 4.8편에서
# 막는 상태가 됐다. 2026-09-26 14시 실측: 카페 마지막 발행이 03:36이고 그 뒤 열 시간 동안
# 08·09·10시 회차가 전부 카페 0편이었다. 숫자 두 개를 손으로 맞춰 두면 이렇게 어긋난다.
# 그래서 간격을 상한에서 계산한다 — 손으로 고칠 값은 DAY_CAP 하나뿐이다.
def gap_min(kind):
    """이 매체에 연달아 올릴 때 지킬 최소 간격(분). 상한이 있으면 거기서 끌어온다.

    상한을 하루에 펴려면 이상적인 간격은 1440÷상한이지만(24편이면 60분),
    회차가 정각보다 조금 일찍 끝나면 그 자리에서 막힌다. 절반을 쓰면
    몰아쓰기는 막으면서 회차 시각이 흔들리는 것은 받아 준다(24편 → 30분)."""
    cap = DAY_CAP.get(kind)
    if not cap: return MIN_GAP_MIN
    return max(MIN_GAP_MIN, int(24 * 60 / cap / 2))

def last_published_minutes(kind):
    """가장 최근 발행이 몇 분 전인지. 블로그는 RSS pubDate, 카페는 API writeDateTimestamp. 못 재면 None."""
    import urllib.request, email.utils
    UA = {'User-Agent': 'Mozilla/5.0', 'Referer': 'https://cafe.naver.com/'}
    try:
        if kind == 'blog':
            s = urllib.request.urlopen(urllib.request.Request(f'https://rss.blog.naver.com/{BLOG_ID}.xml', headers=UA), timeout=20).read().decode('utf-8', 'ignore')
            # 채널 <pubDate>는 피드를 만든 시각(=지금)이라 <item> 뒤쪽만 본다. 안 그러면 항상 '0분 전'이 되어 블로그 발행이 영구히 막힌다(2026-09-23 확인)
            items = s.split('<item>', 1)
            if len(items) < 2: return None
            ts = max(email.utils.parsedate_to_datetime(d).timestamp() for d in re.findall(r'<pubDate>(.*?)</pubDate>', items[1]))
        else:
            # lastArticle은 카페 '전체' 최신 글이라 회원 글까지 섞인다. 우리 글만 골라야 한다.
            # 2026-09-25 11:37: 회원 글이 아니라 우리 글이 10분 전이어서 막힌 것은 맞았지만,
            # 카페에 회원이 늘면 남이 쓴 글 때문에 우리 발행이 막혀 0편이 난다. 글쓴이로 걸러 둔다.
            u = f'https://apis.naver.com/cafe-web/cafe2/ArticleListV2dot1.json?search.clubid={CAFE_ID}&search.queryType=lastArticle&search.page=1&search.perPage=30'
            arts = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20))['message']['result']['articleList']
            ours = [a for a in arts if a.get('writerNickname') == CAFE_NICK]
            if not ours: return None          # 최근 30편에 우리 글이 없다 = 최근에 안 올렸다
            ts = max(a['writeDateTimestamp'] for a in ours) / 1000
        return (time.time() - ts) / 60
    except Exception as e:
        print('최근 발행 시각 확인 실패:', e); return None

# 거부하는 대신 남은 시간만큼 기다렸다 올린다(기본 동작. --nowait 로만 끈다).
# 왜 필요한가(2026-09-24 07시): 앞 회차가 07:13에 블로그를 올려서 07:14 발행이 거부됐고,
# 20분 뒤로 잡아 07:33에 다시 걸었더니 '20분 전'으로 또 경계에 걸렸다. 회차마다 사람이
# 시각을 계산해 재시도를 거는 방식은 이렇게 한 번씩 빗나간다. 기다리는 쪽이 0편을 막는다.
WAIT_MAX_MIN = 25   # 이보다 더 기다려야 하면 회차를 넘긴다

# 하루에 몇 편까지. 카페는 매시 1편이라 24편이 정상이고 그 위로만 닫는다.
# 간격 20분만 있고 총량이 없어 산술적으로 72편까지 열려 있던 것을 막는 용도다.
#
# 한때 4편으로 조였다가 사장님 지시로 되돌렸다(2026-09-26) — "카페는 매일 24편 발행하는 거 그대로 해".
# 내가 근거를 잘못 붙였다. "많이 올려서 색인이 빠졌다"고 했는데 카페 색인은 멀쩡했다.
#   9/17  9편 발행 · 카페탭 색인 2/2      9/23 18편 · 2/2
#   9/22 10편 발행 · 카페탭 색인 2/2      9/24 21편 · 2/2
# 21편 올린 날도 색인된다. 처음 "0/8"로 본 것은 통합검색으로 재고 다음을 카페탭으로 잰 탓이다.
# 탭을 바꿔 놓고 날짜 차이로 읽었다.
#
# 발행량과 조회수 사이 상관은 따로 있다(카페 70곳, work/cafestudy.py) — 하루 5편 미만 조회 74,
# 20편 넘음 조회 2. 다만 그 카페들은 글쓴이도 적어(19명 대 68명) 양 탓인지 사람 탓인지 못 가른다.
# 색인 근거로는 쓸 수 없다.
DAY_CAP = {'cafe': 6, 'blog': 1}   # 11/1 사장님 '카페 글 발행하는 것도 하루 6회로 줄이고 퀄리티를 올려줘' — 간격 gap_min 1440/6/2=120분. 이전: 10/13 사장님 '카페 글 발행 12편으로' — 간격은 gap_min이 1440/12/2=60분으로 계산(회차는 90분마다). 이전:   # 카페 5→8(10/2 사장님 '오늘부터 8편, 퀄리티도 높이고' — 관문 그대로, X-CAFE-VOL). 카페 24→5(9/30): 가지 1~2단계 카페 2주 글 수 중앙 73~92편(하루 5~7편)을 글쓴이 32~36명이 나눠 씀(cafebench.py) — 우리는 운영자 혼자 24편. 카페 운영정책 '기계적 패턴 글 도배' 제재(주의=검색 제외)   # 블로그 3→1(9/30 네이버 정책 조사: 공식 권고는 패턴을 멈추는 것, 색인 회복 전까지 0~1편)
# 2026-09-30 블로그 3편 상한: 9/24 발행분부터 새 글이 전부 검색에 안 들어간다(메모리 blog-noindex-since-0923).
#   공개·색인허용·RSS·중복·제목·구조 가설은 전부 배제됐고, 남은 후보는 네이버 공식 제한 기준 4번
#   "기계적으로 대량 생산한 경우"(하루 18~20편 자동 발행과 시점이 겹침 — 원인 확정 아님). 사장님 "블로그 저품질도 알아서 잘 고쳐 봐".
#   되살아나는지 perf.py 색인으로 매일 보고, 색인이 돌아오고 2주 유지되면 한 단계씩(3→5→8) 올린다.

def published_today(kind):
    """오늘 우리가 올린 편수. 못 세면 None(막지 않는다)."""
    import urllib.request, email.utils
    UA = {'User-Agent': 'Mozilla/5.0', 'Referer': 'https://cafe.naver.com/'}
    today = time.strftime('%Y-%m-%d')
    try:
        if kind == 'blog':
            s = urllib.request.urlopen(urllib.request.Request(
                f'https://rss.blog.naver.com/{BLOG_ID}.xml', headers=UA), timeout=20).read().decode('utf-8', 'ignore')
            body = s.split('<item>', 1)
            if len(body) < 2: return None
            n = 0
            for d in re.findall(r'<pubDate>(.*?)</pubDate>', body[1]):
                try:
                    if time.strftime('%Y-%m-%d', time.localtime(
                            email.utils.parsedate_to_datetime(d).timestamp())) == today: n += 1
                except Exception: pass
            return n
        n, seen = 0, set()
        for pg in range(1, 6):                      # 한 번에 20편만 주므로 쪽을 넘긴다
            u = (f'https://apis.naver.com/cafe-web/cafe2/ArticleListV2dot1.json?search.clubid={CAFE_ID}'
                 f'&search.queryType=lastArticle&search.page={pg}&search.perPage=20')
            arts = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20))\
                       ['message']['result']['articleList']
            if not arts: break
            stop = False
            for a in arts:
                if a.get('articleId') in seen: stop = True; continue
                seen.add(a.get('articleId'))
                ts = (a.get('writeDateTimestamp') or 0) / 1000
                if not ts: continue
                if time.strftime('%Y-%m-%d', time.localtime(ts)) != today:
                    stop = True; continue           # 어제 글까지 내려왔다 — 더 볼 것 없다
                if a.get('writerNickname') == CAFE_NICK: n += 1
            if stop: break
        return n
    except Exception as e:
        print(f'{kind} 오늘 편수 확인 실패:', e); return None

def stop_flag(kind):
    """감사 담당(firemap-audit)이 문제를 찾으면 research/STOP_naver(또는 STOP_blog·STOP_cafe)를 만든다. 있으면 발행하지 않는다(2026-09-30)."""
    for n in ('STOP_naver', f'STOP_{kind}'):
        f = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'research', n)
        if os.path.exists(f): return open(f, encoding='utf-8', errors='ignore').read().strip() or n
    return ''

def day_guard(kind):
    sf = stop_flag(kind)
    if sf: raise RuntimeError('감사 정지 스위치가 켜져 있다 — ' + sf[:200])
    if kind == 'blog' and blog_time_block(): raise RuntimeError(blog_time_block())
    cap = DAY_CAP.get(kind)
    if cap is None or os.environ.get('NAVER_FORCE') == '1': return
    n = published_today(kind)
    if n is None: return
    print(f'{kind} 오늘 {n}편 (상한 {cap}편)', flush=True)
    if n >= cap:
        raise RuntimeError(
            f'{kind} 오늘 이미 {n}편 올렸다 — 하루 {cap}편까지만 올린다. '
            f'많이 올릴수록 안 읽힌다(하루 5편 미만 카페 조회 74 vs 20편 넘는 카페 조회 2). 내일 올린다')

def jitter(kind, pkg=None):
    """발행 시각을 흩뜨린다. 매시 정각에 올리면 사람이 쓴 글로 안 보인다.

    네이버 공식(2016-07-12 '블로그 검색 저품질 관련 잘못된 소문 Top'):
      "정확하게 일정한 시간 간격을 두고 글을 쓰면 오히려 어뷰징으로 오판될 수 있습니다."
    같은 글에서 붙여넣기 자체는 괜찮다고 하면서도 조건을 달았다 —
      "글 작성 시각 간격과 글 길이를 고려해 평균적인 타자 속도를 계산합니다."
      "그 포스팅이 스팸 문서로 분류될 만큼 다량의 반복적 포스팅이 아니라면 문제가 되지 않습니다."
    우리는 매시 정각 · 붙여넣기 · 하루 24편으로 세 조건이 전부 겹쳤다(2026-09-24).
    그래서 회차마다 0~17분을 무작위로 쉰다. 정각에 몰리지 않게 하는 것이 목적이다."""
    if os.environ.get('NAVER_FORCE') == '1': return
    import random
    s = random.randint(0, 17 * 60)
    # 2026-10-09 audit 요청: 10/8 카페 간격 91·109·118·117·123분(변동계수 0.09, naver-policy A3 경고선 0.3),
    # 최근 5편 중 4편이 :23~:27. 회차가 칸 시각 :10에 시작해 늘 비슷한 분에 올렸다.
    # 카페 코너 칸 안(slot 'now')이면 그 시간이 끝나기 8분 전까지 아무 때나 고른다 — '매일 이 시간에' 약속은 지킨다.
    if kind == 'cafe' and pkg and slot_state(pkg) == 'now':
        room = int((slot_of(pkg) + datetime.timedelta(minutes=52) - datetime.datetime.now()).total_seconds())
        if room > 17 * 60: s = random.randint(0, room)
    # 2026-09-28 03시: 회차가 `timeout 900`으로 감싸 돌렸는데 15분 16초를 뽑아 쉬는 중에 죽었다.
    # 출력엔 에러가 없고 published.txt만 없어 한참 헤맸다. 잠금 대기 15분 + 여기 17분 + 발행이라
    # 바깥에서 시간 제한을 걸려면 35분 넘게 준다(아니면 백그라운드로 돌린다).
    print(f'{kind} 발행 전 {s//60}분 {s%60}초 쉰다(정각 몰림 방지) — 바깥 timeout은 60분 이상(카페 칸 안이면 칸 시각 +52분까지 — 11/3 16:10 칸 48분 31초)', flush=True)
    time.sleep(s)

def alive(page):
    """쉬는 동안 탭이 죽었으면 새 탭을 연다. 2026-09-27 12시 카페: jitter로 16분 31초를 쉬는 사이
    열어 둔 탭이 'Page crashed'로 죽어 발행이 통째로 실패했다. 쉬는 건 파이썬이지만 탭은 그동안 열려 있다."""
    try:
        page.evaluate('1'); return page
    except Exception:
        print('쉬는 동안 탭이 죽었다 — 새 탭으로 연다', flush=True)
        return page.context.new_page()

def rate_guard(kind, wait=False):
    # 카페 간격은 NAVER_FORCE로도 못 끈다 — 10/2 15:48·15:49 순돌이가 강제로 2편을 1분 간격에 올림, 사장님 "카페는 몇 분 간격으로 내지 마!"
    if os.environ.get('NAVER_FORCE') == '1' and kind != 'cafe': return
    gap = gap_min(kind)
    m = last_published_minutes(kind)
    if m is None or m >= gap: return
    left = gap - m
    if wait and left <= WAIT_MAX_MIN:
        print(f'{kind} 직전 발행이 {m:.0f}분 전 — {left:.1f}분 기다렸다 올린다', flush=True)
        time.sleep(left * 60 + 30)          # 경계에서 또 걸리지 않게 30초 더
        return
    raise RuntimeError(f'{kind} 직전 발행이 {m:.0f}분 전 — {gap}분 안에는 같은 매체에 다시 올리지 않는다'
                       f'(하루 {DAY_CAP.get(kind, "?")}편을 한 구간에 몰아 쓰지 않으려는 것). 다음 회차에 올린다')

# 블로그 글 끝에 카페로 가는 자리. 2026-09-26까지 블로그 글 517편 중 카페 링크가 든 글은 0편이었다.
# 카페 활동점수 항목에 '검색으로 들어옴'이 있는데 가지1단계 카페는 2주에 626, 우리는 1이다.
# 사람이 없어도 우리가 혼자 움직일 수 있는 항목이 이것뿐이라 통로를 낸다.
# 문구는 한 줄로 둔다 — 매 글에 긴 안내가 붙으면 글마다 같은 덩어리가 반복된다.
CAFE_URL = 'https://cafe.naver.com/firemap'
CAFE_TAIL = f'파이어맵 카페 {CAFE_URL}'

def with_cafe_tail(seq):
    """본문 맨 끝에 카페 주소 한 줄. 이미 있으면 그대로 둔다."""
    if any(k == 'text' and CAFE_URL in (v or '') for k, v in seq): return seq
    return list(seq) + [('text', CAFE_TAIL)]

def post_blog(page, pkg, wait=False):
    # 2026-09-30: 카페만 day_guard를 부르고 블로그는 안 불러 상한 1편이 코드로 안 막혀 있었다.
    day_guard('blog'); jitter('blog'); rate_guard('blog', wait)
    page = alive(page)
    title, seq, meta = read_pkg(pkg)
    if meta.get('attach') or meta.get('visibility'):
        raise RuntimeError('attach·visibility는 카페 전용 옵션이다 — 블로그로 올리지 않는다')
    seq = with_cafe_tail(seq)
    page.goto(f'https://blog.naver.com/{BLOG_ID}/postwrite', wait_until='domcontentloaded')
    page.wait_for_timeout(6000)
    frame = page.main_frame
    for f in page.frames:
        if f != page.main_frame and 'postwrite' in f.url.lower(): frame = f
    close_popups(frame)
    t = frame.locator('.se-documentTitle .se-text-paragraph, .se-title-text').first
    t.click(); page.keyboard.insert_text(title); page.wait_for_timeout(300)
    photo = frame.locator('button[data-name="image"]').first
    for kind, val in seq:
        if kind == 'text': type_text(frame, val)
        else: insert_image(frame, val, photo)
    verify_body(frame, seq, '블로그')
    page.screenshot(path=os.path.join(SHOTS, 'blog_body.png'), full_page=True)
    # 발행 패널: 오른쪽 위 발행 버튼은 class가 publish_btn__..., 예약 버튼은 reserve_btn__... 라 구분한다
    frame.locator('button[class^="publish_btn"]').first.click(); page.wait_for_timeout(2500)
    shot(page, 'blog_publish_panel')
    # 패널 항목은 클래스명이 난수라 화면 문구로 잡는다(2026-09-22 패널 스크린샷 기준)
    want = meta.get('카테고리')
    if want:
        try:
            lbl = frame.get_by_text('카테고리', exact=True).first; box = lbl.bounding_box()
            if not frame.get_by_text(want, exact=True).first.is_visible(timeout=800):
                page.mouse.click(box['x'] + box['width'] + 200, box['y'] + box['height'] / 2); page.wait_for_timeout(700)
                frame.get_by_text(want, exact=True).last.click(); page.wait_for_timeout(500)
        except Exception as e: print('카테고리 선택 실패:', repr(e)[:120])
    try:
        frame.get_by_text('전체공개', exact=True).first.click(); page.wait_for_timeout(300)
    except Exception as e: print('전체공개 선택 실패:', repr(e)[:120])
    tags = [x.strip() for x in meta.get('태그', '').split(',') if x.strip()][:30]
    if tags:
        try:
            tagbox = frame.get_by_placeholder(re.compile('태그 입력')).first
            for tag in tags:
                tagbox.click(); page.keyboard.insert_text(tag); page.keyboard.press('Enter'); page.wait_for_timeout(250)
        except Exception as e: print('태그 입력 실패:', repr(e)[:120])
    shot(page, 'blog_publish_panel2')
    page.on('dialog', lambda d: d.accept())   # 카페와 같은 이유 — 네이티브 확인 창을 안 받으면 자동 취소된다
    # 2026-09-25: 9/24 21:09~9/25 11:30 사이 13시간 동안 블로그가 한 편도 안 나갔는데, 회차 기록에는
    # '발행 클릭 뒤 화면 이동 30초 초과'로만 남았다. 진짜 이유(네이버 글쓰기 API가 IP 확인으로 막음)는
    # 카페 쪽에서 먼저 드러났다 — 카페에만 응답 감시가 걸려 있었기 때문이다. 블로그에도 똑같이 건다.
    # 블로그가 먼저 막히면 note_auth_fail이 안 찍혀 check가 '로그인됨'이라 답하고 알림도 안 갔다.
    apierr = []
    def _watch_blog(resp):
        try:
            if resp.request.method in ('POST', 'PUT') and resp.status >= 400:
                body = resp.text()[:400]
                print('[발행 API]', resp.status, resp.url[:110])
                print('[발행 API 답]', body)
                apierr.append(body)
        except Exception: pass
    page.on('response', _watch_blog)
    frame.get_by_role('button', name=re.compile(r'^\s*발행\s*$')).last.click()
    # 발행 뒤 PostView.naver?...&logNo=NNN 또는 /kygstar7777/NNN 으로 이동한다
    try:
        page.wait_for_url(re.compile(r'logNo=\d+|blog\.naver\.com/' + BLOG_ID + r'/\d+'), timeout=30000)
    except Exception as e:
        # 2026-09-24 18시: 본문 2,172자·사진 6장이 다 들어간 뒤 네이버가 '페이지를 찾을 수 없습니다'를
        # 띄워 이동이 안 됐다. 화면만 보고 실패로 접으면 올라간 글을 두 번 올리거나 회차가 0편이 된다.
        # 실제로 올라갔는지는 RSS가 말해 준다.
        print('발행 후 이동 실패 — RSS로 실제 등록 여부를 확인한다:', repr(e)[:100])
        shot(page, 'blog_after_publish')
        url = find_blog_url_by_title(title)
        if url:
            print('RSS에 등록 확인:', url)
            return url
        for _ in range(10):
            if apierr: break
            page.wait_for_timeout(500)
        auth = [b for b in apierr if '인증 실패' in b or 'IP check' in b or '10004' in b or 'loginStat' in b]
        if auth:
            note_auth_fail(auth[0]); alert_login(auth[0])
            raise RuntimeError('네이버 로그인 IP 불일치 — 사람이 `py -3.12 work/naverpost.py login` 을 다시 해야 한다. '
                               '서버 답: ' + auth[0][:200])
        raise
    m = re.search(r'logNo=(\d+)', page.url) or re.search(BLOG_ID + r'/(\d+)', page.url)
    return f'https://blog.naver.com/{BLOG_ID}/{m.group(1)}' if m else page.url

# ---------- 카페 ----------
# 2026-09-26 게시판을 1개에서 9개로 늘렸다. 자동 발행 글이 아무 데나 가면 안 된다.
#
# 사람 자리는 비워 둔다. 채점 항목이 '글 쓴 사람 수'와 '댓글 쓴 사람 수'인데
# 운영자가 질문·고민 게시판을 채우면 사람이 들어올 자리가 없어진다.
# 공지사항·가입인사도 자동 글이 갈 곳이 아니다.
# 10/18 카페 운영 설계자: 새 회원 게시판 '배당·이자 인증'·'회원 자료실'(cafe-admin-todo-1018.md) — 자료실은 매니저가 --board 회원 자료실로만
HUMAN_ONLY = ('공지사항', '가입인사', '질문·고민', '내 포트폴리오', '출석부', '파이어 이야기', '배당·이자 인증', '회원 자료실')
FALLBACK = '자유게시판'

# 2026-10-13 사장님 분류(경제·정책·돈·주식 3갈래·부동산·시리즈)로 게시판을 나눴다(research/growth/cafe-menu-1013.md '실행 기록').
# 게시판(menuId): 경제 이야기(10) · 연금/세금/보험(8) · 돈 관리(11) · 성장주(12) · 배당주(6) · ETF(7) · 부동산(9) · 시리즈(13) · 자유게시판(1)
# 옛 글 249편 대응표 research/growth/cafe-menu-1013b.csv 와 같은 규칙을 여기 한 곳에 둔다.
#   1) 묶음 order.txt '게시판:' 이 실제 주제 게시판 이름이면 그대로 쓴다.
#   2) '자유게시판'·'자동'·없는 이름이면 제목으로 고른다(아래 표). '자유게시판(고정)' 은 규칙을 건너뛰고 자유게시판.
#   3) 규칙에 안 걸리면 pkg/axis.txt(세금연금·부동산만 씀), 그래도 없으면 자유게시판.
SERIES_HEAD = re.compile(r'^\s*\[[^\]]{2,12}\]')          # [아파트 시황]·[금리·환율]·[오늘의 투표] 같은 연재 머리말
SERIES_NAMES = ('나 vs 남들', '대신 둘러봐 드립니다', '주간 뉴스')
# 제목에 있으면 다른 말보다 먼저 '연금/세금/보험' (세금·제도 글이 종목 이름을 같이 달아도 주제는 세금이다)
POLICY_STRONG = ('공제', '세액공제', '소득공제', '연말정산', '양도세', '양도소득세', '상속세', '증여세', '종부세', '종합부동산세', '재산세', '취득세',
                 '소득세', '금융소득', '종합과세', '분리과세', '비과세', '원천징수', '세제',
                 '국민연금', '기초연금', '퇴직연금', '연금저축', 'IRP', '주택연금', '농지연금', '유족연금', '노령연금', '연금소득',
                 '건강보험', '건보료', '피부양자', '장기요양', '본인부담', '실업급여', '육아휴직', '퇴직금', '고용보험', '조기재취업',
                 '임금피크', '바우처', '노인일자리', '유류분', '고향사랑')
# 나머지는 제목에서 가장 앞에 나온 말의 게시판(사장님 지시: 성장주·배당주·ETF가 애매하면 제목 첫 주제어)
BOARD_WORDS = [
    ('ETF', ('ETF', 'etf', 'JEPI', 'JEPQ', 'SCHD', 'QQQ', 'VOO', 'SPY', 'VYM', 'DGRO', 'QYLD', 'XYLD', 'HDV', 'DIVO',
             'SOXX', 'SMH', 'SOXL', 'TIGER', 'KODEX', 'SOL ', 'ACE ', 'RISE ', '커버드콜', '분배금', '분배율', '월배당', 'S&P500', '나스닥100')),
    ('돈 관리', ('예금', '적금', '파킹통장', '발행어음', 'CMA', '청년도약', '청년미래', '골드', '금 투자', '금값', '예금자보호',
              '신용대출', '마이너스통장', '순자산', '연봉', '실수령', '가계부', '저축', '청약통장')),
    ('부동산', ('부동산', '아파트', '오피스텔', '빌라', '전세', '월세', '주담대', '주택담보', '청약', '분양', '재개발', '재건축',
             '실거래', '매입임대', '임대', 'DSR', 'LTV', '디딤돌', '보금자리', '중개수수료', '계약갱신', '집값', '국민평형', '단지')),
    ('경제 이야기', ('FOMC', '기준금리', '국채', '국고채', '금리', '환율', '원달러', '엔화', '환전', '엔저', '달러 환', '원/엔', '유가', '물가', 'CPI', 'PCE', '점도표',
                 '코스피', '코스닥', '증시', '실적 발표', '실적발표', '경제')),
    ('배당주', ('배당',)),
    ('성장주', ('주가', '내부자', '종목', '실적', '인수', '매출', '성장주', '미국주식', 'AI ')),
]
AXIS_BOARD = {'세금연금': '연금/세금/보험', '부동산': '부동산'}

def board_by_rule(title, axis=''):
    """제목(과 axis)으로 고른 게시판 이름. 아무 규칙에도 안 걸리면 None."""
    t = title or ''
    if SERIES_HEAD.match(t) or any(s in t for s in SERIES_NAMES): return '시리즈'
    if any(w in t for w in POLICY_STRONG): return '연금/세금/보험'
    best = None
    for board, words in BOARD_WORDS:
        for w in words:
            i = t.find(w)
            if i >= 0 and (best is None or i < best[0]): best = (i, board)
    if best: return best[1]
    return AXIS_BOARD.get((axis or '').strip())

def pick_board(want, boards, title='', axis=''):
    """올릴 게시판을 고른다.
    - want 가 실제로 있는 주제 게시판이면 그대로(사람 자리 HUMAN_ONLY 는 제외 — 그건 --board 로만).
    - want 가 '자유게시판'·'자동'·없는 이름이면 제목 규칙(board_by_rule), 그래도 없으면 자유게시판.
    title 을 안 주면 예전과 같다(want 가 있으면 그대로, 없으면 자유게시판)."""
    if not boards: return want
    safe = [b for b in boards if b not in HUMAN_ONLY] or boards
    w = (want or '').strip()
    if w.replace(' ', '') in ('자유게시판(고정)', '자유게시판고정'):
        return FALLBACK if FALLBACK in safe else safe[0]
    if w in safe and w != FALLBACK: return w
    rule = board_by_rule(title or ('' if w in ('자동', FALLBACK) else w), axis)
    if rule and rule in safe: return rule
    if FALLBACK in safe: return FALLBACK
    return safe[0]

def pkg_axis(pkg):
    try: return open(os.path.join(pkg, 'axis.txt'), encoding='utf-8').read().strip()
    except Exception: return ''

# 매일 코너 글 끝에 '매일 받아보는 법' 한 줄. 사장님 2026-09-27: "매일 연동해서 보내줄 수 있으면 더 좋지 신문배달하듯이".
# 네이버 카페 구독은 가입해야 쓸 수 있다(공식 도움말 '구독 서비스 소개': "활동하는 카페에서 … 구독").
# 그래서 이 한 줄이 '읽는 건 공짜, 매일 받아보려면 가입'이라는 가입 이유가 된다. 글은 전체공개 그대로다.
# 버튼 이름은 네이버 공식 도움말('구독 설정/해제 방법') 표현을 그대로 쓴다 — "키워드로 쓴 글" 버튼을 ON.
def _josa(word, with_final, without_final):
    """마지막 글자 받침에 맞는 조사. '아파트 시황'은 / '오늘의 투표'는."""
    ch = (word or ' ').strip()[-1]
    if '가' <= ch <= '힣':
        return with_final if (ord(ch) - 0xAC00) % 28 else without_final
    return with_final

def with_corner_tail(title, seq):
    corner, _ = strip_corner(title)
    if not corner: return seq
    # 본문이 '~해요' 중심이라 그 말투에 맞춘다. 한 문장에 한 동작만 — 처음 쓴 문장은 '가입한 뒤 … 검색하고
    # … 켜 두면 … 모입니다'로 절차 넷을 한 문장에 몰아넣은 설명서 말투였다(사장님 "구어체로 잘 작성하고 있지?").
    # '왼쪽 위'는 네이버 공식 도움말의 버튼 위치 표현 그대로다.
    # 매 글 끝에 붙으니 짧게 두 문장. 세 문장일 때 사장님 "불필요한 말은 빼라고".
    line = (f'{corner}{_josa(corner, "은", "는")} 매일 이 시간에 올라와요. '
            f'가입하고 카페에서 {corner}{_josa(corner, "을", "를")} 검색한 뒤 왼쪽 위 "키워드로 쓴 글"을 켜 두면 매일 받아볼 수 있어요.')
    if any(k == 'text' and '키워드로 쓴 글' in (v or '') for k, v in seq): return seq
    return list(seq) + [('text', line)]

def post_cafe(page, pkg, wait=False):
    if slot_state(pkg) == 'early' and os.environ.get('NAVER_FORCE') != '1':
        raise RuntimeError('코너 시각 전이다 — %s시에 올린다(pkg/slot.txt)' % slot_of(pkg).strftime('%m-%d %H'))
    day_guard('cafe'); jitter('cafe', pkg); rate_guard('cafe', wait)
    page = alive(page)
    title, seq, meta = read_pkg(pkg)
    # "매일 이 시간에 올라와요"는 제 시각에 올라갈 때만 붙인다. 쉬는 시간(jitter) 뒤에 잰다.
    # 시각이 없거나 지난 묶음에 붙이면 거짓말이 된다(2026-09-28 [오늘의 투표] 05:28).
    if slot_state(pkg) == 'now':
        seq = with_corner_tail(title, seq)
    page.goto(f'https://cafe.naver.com/ca-fe/cafes/{CAFE_ID}/articles/write', wait_until='domcontentloaded')
    page.wait_for_timeout(6000)
    frame = page.main_frame
    close_popups(frame)   # 임시등록 복구 팝업 등
    # 게시판 고르기. 묶음이 없는 게시판을 요구하면 드롭다운이 열린 채 멈춰 회차가 통째로 날아간다
    # (2026-09-25: 묶음이 '미국주식·배당'을 달라는데 카페에는 '자유게시판'뿐이라 9.4시간 빵꾸).
    # 실제로 있는 게시판을 API로 먼저 받아 두고, 없으면 첫째 게시판으로 넘어간다.
    # 글이 엉뚱한 판에 가는 것이 안 올라가는 것보다 낫다.
    want = meta.get('게시판', '자유게시판')
    boards = cafe_boards()
    # --board <이름> 은 사람 자리 보호를 일부러 넘는다. 공지사항·가입인사에 운영자가
    # 손으로 한 번 올릴 때만 쓴다. 자동 발행 회차는 이 인자를 주지 않으므로 그대로 막힌다.
    force = None
    if '--board' in sys.argv:
        i = sys.argv.index('--board')
        if i + 1 < len(sys.argv): force = sys.argv[i + 1]
    pick = force if (force and force in boards) else pick_board(want, boards, title, pkg_axis(pkg))
    if force and pick != force:
        print(f'--board "{force}" 가 카페에 없다 → "{pick}" (있는 것: {boards})')
    if pick != want:
        print(f'게시판 "{want}" → "{pick}" 로 올린다(제목 규칙·있는 것 기준) (있는 것: {boards})')
    # 고른 뒤 실제로 닫혔는지 본다. 2026-09-25 06:02 실측: 목록은 열렸는데 항목 클릭이 안 먹어
    # 버튼이 "게시판을 선택해 주세요." 그대로였고, 그 상태로 본문을 2분 동안 다 채운 뒤
    # 등록이 눌리지 않아 30초 이동 실패로만 보였다. 여기서 못 고르면 본문 넣기 전에 멈춘다.
    for i in range(3):
        page.locator('button:has-text("게시판을 선택해 주세요"), .FormSelectButton').first.click(); page.wait_for_timeout(900)
        try: page.get_by_text(pick, exact=True).last.click(timeout=5000)
        except Exception as e: print(f'게시판 항목 클릭 실패({i+1}/3):', repr(e)[:80])
        page.wait_for_timeout(700)
        if not page.locator('button:has-text("게시판을 선택해 주세요")').count(): break
        print(f'게시판이 안 골라졌다 — 다시 연다 ({i+1}/3)')
    else:
        shot(page, 'cafe_board_stuck')
        raise RuntimeError(f'게시판 "{pick}" 을 세 번 눌러도 안 골라졌다 (있는 것: {boards})')
    page.locator('textarea[placeholder*="제목"], input[placeholder*="제목"]').first.fill(title)
    frame = page.main_frame
    photo = page.locator('button[data-name="image"]').first
    for kind, val in seq:
        if kind == 'text': type_text(frame, val)
        else: insert_image(frame, val, photo)
    verify_body(frame, seq, '카페')
    # 선택 옵션(order.txt attach·visibility). 없으면 아래 두 블록은 아무것도 안 한다 — 예전과 같은 길이다.
    files = meta.get('attach') or []
    for f in files:
        attach_file(page, frame, f)
    if files:
        got = frame.locator('.se-component.se-file').count()
        print(f'카페 첨부 파일 {got}/{len(files)}개')
        if got < len(files): raise RuntimeError('첨부 파일이 덜 들어감 — 등록하지 않음')
    shot(page, 'cafe_body')
    if meta.get('visibility') == 'members':
        if not set_cafe_members(page): raise RuntimeError('멤버공개·검색공개 끄기 실패 — 등록하지 않음')
        return submit_cafe(page, title, members=True)
    set_cafe_public(page)
    return submit_cafe(page, title)

def attach_file(page, frame, path):
    """본문 끝에 파일 하나를 첨부한다(도구 막대 '파일' → '내 컴퓨터' → 파일 고르기).
    2026-10-12 글쓰기 화면 시험(등록 안 누름)으로 확인한 것:
      - 도구 막대 button[data-name="file"]을 누르면 바로 파일 창이 아니라 '파일 불러오기' 창이 뜬다(내 컴퓨터 / 네이버 MYBOX).
      - '내 컴퓨터'(button.se-popup-file-source-button-local)를 눌러야 파일 고르기 창이 열린다.
      - 고르면 POST upapi.cafe.naver.com/v1.0/cafes/editor/files 로 올라가고 본문에 .se-component.se-file 이 생긴다.
        파일 이름은 .se-file-name 에 그대로 보인다.
    업로드 응답이 없거나 실패했거나 이름이 본문에 안 보이면 멈춘다 — 파일 없는 자료 글이 나가지 않게."""
    name = os.path.basename(path)
    before = frame.locator('.se-component.se-file').count()
    ups = []
    def _up(resp):
        try:
            if '/editor/files' in resp.url and resp.request.method == 'POST': ups.append(resp.status)
        except Exception: pass
    page.on('response', _up)
    try:
        click_last_paragraph(frame)
        page.locator('button[data-name="file"]').first.click(); page.wait_for_timeout(1000)
        with page.expect_file_chooser(timeout=15000) as fc:
            page.locator('button.se-popup-file-source-button-local, button:has-text("내 컴퓨터")').first.click()
        fc.value.set_files(path)
        for _ in range(120):                   # 업로드 응답과 파일 칸이 생길 때까지(최대 60초)
            page.wait_for_timeout(500)
            if ups and frame.locator('.se-component.se-file').count() > before: break
        page.wait_for_timeout(800)
    finally:
        try: page.remove_listener('response', _up)
        except Exception: pass
    names = [n.strip() for n in frame.locator('.se-component.se-file .se-file-name').all_inner_texts()]
    print(f'파일 첨부: {name} · 업로드 응답 {ups} · 본문 파일 칸 {names}')
    if not ups: raise RuntimeError(f'파일 업로드 응답이 없다: {name}')
    if any(s >= 400 for s in ups): raise RuntimeError(f'파일 업로드 실패({ups}): {name}')
    if frame.locator('.se-component.se-file').count() <= before or name not in names:
        raise RuntimeError(f'본문에 파일 칸이 안 생겼다: {name}')

def set_cafe_members(page):
    """공개 설정을 멤버공개로. 2026-10-12 글쓰기 화면에서 확인: 라디오는 input#member(name=public value=false)와
    input#all(value=true)이고, 새 글은 처음부터 멤버공개가 골라져 있다. '공개 설정' 버튼을 눌러 펼쳐야
    label[for=member]가 보인다. 기본값을 믿지 않고 눌러 고른 뒤 실제 체크 상태로 판정한다.
    그 아래 '검색 · 네이버 서비스공개'(input#permit, 기본 켜짐)는 끈다. 멤버공개·끔 둘 다 확인돼야 True."""
    state = "() => { const m=document.querySelector('input#member[name=public]'), a=document.querySelector('input#all[name=public]'), p=document.querySelector('input#permit'); return {member: !!(m && m.checked), all: !!(a && a.checked), permit: p ? p.checked : null}; }"
    lab = page.locator('label[for="member"]').first
    for i in range(2):
        try:
            if not lab.is_visible():
                page.get_by_text('공개 설정', exact=False).first.click(); page.wait_for_timeout(500)
            lab.click(timeout=5000); break
        except Exception as e:
            print(f'멤버공개 클릭 실패({i+1}/2):', repr(e)[:100])
    page.wait_for_timeout(600)
    # 2026-10-12 순돌이 결정: 멤버공개 글은 '검색·네이버 서비스공개'(input#permit, 기본 켜짐)를 끈다.
    # 화면 안내 "검색 ∙ 네이버 서비스 공개 허용 시 멤버가 아닌 사람도 글을 볼 수 있는 경우가 있습니다." — 켜 두면 회원 전용의 뜻이 없다.
    for i in range(2):
        if page.evaluate(state)['permit'] is not True: break
        try: page.locator('label[for="permit"]').first.click(timeout=5000)
        except Exception as e: print(f'검색·네이버 서비스공개 끄기 클릭 실패({i+1}/2):', repr(e)[:100])
        page.wait_for_timeout(500)
    st = page.evaluate(state)
    ok = st['member'] and not st['all'] and st['permit'] is False
    print('멤버공개:', '선택됨' if (st['member'] and not st['all']) else '선택 실패',
          f'· 검색·네이버 서비스공개 {"꺼짐" if st["permit"] is False else "켜짐(끄기 실패)" if st["permit"] else "못 찾음"}')
    return ok

def set_cafe_public(page):
    """공개 설정을 전체공개로. 라디오(name=public value=true)는 비활성이 아니다 — 2026-09-22 프로브로 확인.
    화면 조작 때는 클릭 지점이 어긋나 안 바뀐 것뿐이었다."""
    already = "() => { const r=document.querySelector('input[name=public][value=\"true\"]'); return !!(r && r.checked); }"
    if page.evaluate(already): print('전체공개: 이미 선택됨'); return True     # 수정 화면에서 이미 전체공개면 라벨이 클릭 불가한 <p>로 바뀐다
    try:
        page.get_by_text('공개 설정', exact=False).first.click(); page.wait_for_timeout(500)
    except Exception: pass
    lab = page.get_by_text('전체공개', exact=True).first
    try: lab.click(timeout=5000)                    # 일반 클릭(앱 상태까지 바뀐다). 프로브로 확인
    except Exception: lab.click(force=True)
    page.wait_for_timeout(600)
    ok = page.evaluate("() => { const r=document.querySelector('input[name=public][value=\"true\"]'); return !!(r && r.checked); }")
    print('전체공개:', '선택됨' if ok else '선택 실패')
    return ok

def submit_cafe(page, title=None, members=False):
    # 2026-09-25: 9시간 넘게 카페·블로그가 "등록 눌렀는데 화면이 안 넘어감"으로 전부 실패했다.
    # 원인은 확인 창이 DOM 요소가 아니라 window.confirm 이었다는 것이다. Playwright는 손잡이를
    # 안 걸어 두면 네이티브 대화상자를 자동으로 '취소'한다 — 그래서 등록이 조용히 없던 일이 되고
    # 화면은 글쓰기 그대로 남아 30초 뒤 이동 실패로만 보였다. 수정 화면(cafe_make_public)에는
    # 이미 손잡이가 있었는데 새 글 등록 쪽에만 빠져 있었다.
    page.on('dialog', lambda d: d.accept())
    # 등록이 왜 안 되는지는 화면이 아니라 서버 답이 말해 준다. 2026-09-25에 확인 창까지 제대로 눌렀는데도
    # 화면이 안 넘어갔다 — 그때 서버가 뭐라고 했는지 아무도 안 봤다. 글쓰기 API 응답을 받아 적는다.
    apierr = []
    def _watch(resp):
        try:
            if 'articles' in resp.url and resp.request.method in ('POST', 'PUT'):
                body = resp.text()[:400]
                print('[등록 API]', resp.status, resp.url[:110])
                print('[등록 API 답]', body)
                if resp.status >= 400: apierr.append(body)
        except Exception: pass
    page.on('response', _watch)
    page.get_by_role('button', name=re.compile(r'^\s*등록\s*$')).first.click()   # '임시등록'이 아니라 '등록'만
    page.wait_for_timeout(1500); shot(page, 'cafe_just_after_submit')   # 눌린 직후 화면(진단용)
    # 2026-10-02 10:3x: 마지막 사진·링크 처리 중에 등록을 누르면 "요청하신 작업이 진행 중입니다. 완료 후 다시
    # 시도해주세요." 안내만 뜨고 등록 API가 아예 안 나간다(e1table1002 1차). 안내가 보이면 기다렸다 다시 누른다.
    for _ in range(6):
        busy = page.get_by_text('작업이 진행 중입니다', exact=False)
        if not (busy.count() and busy.first.is_visible()): break
        print('편집기 처리 중 안내 — 5초 뒤 등록 다시 누름')
        page.wait_for_timeout(5000)
        page.get_by_role('button', name=re.compile(r'^\s*등록\s*$')).first.click()
        page.wait_for_timeout(1500)
    # 전체공개면 "이 글은 전체공개로 설정되어 있어요 ... 계속할까요?" 확인 창이 뜬다(2026-09-22 실측) → 확인
    # 2026-09-25: 예전에는 is_visible(timeout=3000)으로 봤다. Playwright의 is_visible은 즉시 판정이라
    # 창이 뜨기 전에 False가 나오고, 인자를 넘기면 예외가 나 except로 통째로 넘어갔다.
    # 그러면 확인 창이 그대로 남아 등록이 안 되고 30초 뒤 이동 실패로만 보인다. wait_for로 제대로 기다린다.
    # 2026-09-25 06:33 실측(cafe_just_after_submit.png): 확인 창은 window.confirm 이 아니라 화면 안의
    # 상자였다("이 글은 전체공개로 설정되어 있어요 … 계속할까요?" + 취소/확인). 창은 제대로 떴는데
    # 확인 버튼을 .last 로 잡은 것이 화면에 없는 버튼이라 클릭이 시간초과로 죽었고, except: pass 가
    # 그걸 통째로 삼켜 창이 그대로 남았다. 그래서 10시간 동안 '등록 눌렀는데 화면이 안 넘어감'으로만 보였다.
    # 보이는 확인 버튼을 골라 누르고, 실패하면 삼키지 말고 찍어 남긴다.
    # 멤버공개 글(members=True)은 전체공개 확인 창을 기다리지 않는다(2026-10-12 순돌이 결정).
    # 기다리면 창이 안 뜨는 게 정상인데 8초 뒤 '확인 창 처리 실패'가 찍힌다. 혹시 지금 떠 있으면 누르고, 없으면 바로 넘어간다.
    if members:
        try:
            if page.get_by_text('계속할까요', exact=False).count():
                for b in page.get_by_role('button', name=re.compile(r'^\s*확인\s*$')).all():
                    if b.is_visible(): b.click(timeout=5000); print('확인 창 — 확인을 눌렀다(멤버공개)'); break
        except Exception as e:
            print('멤버공개 확인 창 처리 중 오류(넘어감):', repr(e)[:120])
    else:
        try:
            page.get_by_text('계속할까요', exact=False).first.wait_for(state='visible', timeout=8000)
            btns = page.get_by_role('button', name=re.compile(r'^\s*확인\s*$'))
            hit = None
            for i in range(btns.count()):
                if btns.nth(i).is_visible(): hit = btns.nth(i); break
            if hit is None: hit = page.get_by_text('확인', exact=True).last
            hit.click(timeout=5000)
            print('전체공개 확인 창 — 확인을 눌렀다')
            page.wait_for_timeout(2500); shot(page, 'cafe_after_confirm')   # 확인 누른 직후(진단용)
        except Exception as e:
            print('확인 창 처리 실패:', repr(e)[:140]); shot(page, 'cafe_confirm_fail')
    # 등록 뒤 ArticleRead.nhn?...&articleid=NN 또는 .../articles/NN 또는 /firemap/NN 으로 이동한다
    # 2026-09-25 07:05: 10시간 동안 "등록 눌렀는데 화면이 안 넘어감"으로만 적히던 것의 진짜 이유는
    # 서버가 돌려준 이 답이었다 — {"errorCode":"10004","message":"NaverUser 인증 실패 …
    # 'Failure-[401:IP check failure]'"}. 쿠키는 살아 있어 읽기는 되는데 글쓰기 API가 IP를 보고 막는다.
    # 사람이 다시 로그인하는 것 말고는 길이 없다. 30초 시간초과로 뭉뚱그리지 말고 그대로 말한다.
    for _ in range(10):
        if apierr: break
        page.wait_for_timeout(500)
    auth = [b for b in apierr if '인증 실패' in b or 'IP check' in b or '10004' in b]
    if auth:
        shot(page, 'cafe_auth_fail')
        note_auth_fail(auth[0])
        alert_login(auth[0])   # 2026-09-25: 적어 두기만 하면 다음 check 회차까지 아무도 모른다. 막힌 그 자리에서 알린다.
        raise RuntimeError('네이버 로그인 IP 불일치 — 사람이 `py -3.12 work/naverpost.py login` 을 다시 해야 한다. '
                           '서버 답: ' + auth[0][:200])
    # 2026-09-27: 09-26~27 회차마다 여기서 30초 시간초과가 났고 목록으로 확인하면 매번 올라가 있었다.
    # wait_for_url은 load 이벤트를 기다리는데 등록 뒤 이동이 새 탭이나 SPA 전환이면 그 이벤트가 안 온다.
    # 탭 전부의 주소를 직접 본다.
    art = re.compile(r'articleid=\d+|articles/\d+|cafe\.naver\.com/firemap/\d+', re.I)
    try:
        for _ in range(60):
            # 2026-09-29: 등록 뒤 주소가 firemap?iframe_url_utf8=%2Fca-fe%2Fcafes%2F…%2Farticles%2F156 처럼
            # 인코딩돼 있어 매번 30초를 다 쓰고 목록 확인으로 넘어갔다. 풀어서 본다.
            hitp = next((q for q in page.context.pages if art.search(urllib.parse.unquote(q.url or ''))), None)
            if hitp is not None:
                page = hitp; break
            page.wait_for_timeout(500)
        else:
            raise TimeoutError('등록 뒤 30초 동안 어느 탭에도 글 주소가 안 뜸: ' + page.url[:120])
    except Exception as e:
        # 블로그에는 RSS로 실제 등록 여부를 되짚는 길이 있는데 카페에는 없었다(2026-09-25 회차에서 막힘).
        # 화면만 보고 실패로 접으면 이미 올라간 글을 다음 회차가 또 올린다. 목록으로 확인한다.
        print('등록 후 이동 실패 — 카페 목록으로 실제 등록 여부를 확인한다:', repr(e)[:100])
        shot(page, 'cafe_after_submit')
        if title:
            for _ in range(6):
                page.wait_for_timeout(5000)
                try:
                    up = already_up('cafe', title)
                except Exception:
                    up = None
                if up:
                    print('카페 목록에서 등록 확인:', up)
                    return up
        raise
    u = urllib.parse.unquote(page.url)
    m = re.search(r'articleid=(\d+)', u, re.I) or re.search(r'articles/(\d+)', u) or re.search(r'firemap/(\d+)', u)
    return f'https://cafe.naver.com/firemap/{m.group(1)}' if m else page.url

def cafe_make_public(page, article_id):
    """이미 올라간 카페 글을 수정 화면에서 전체공개로 바꿔 다시 등록한다."""
    page.goto(f'https://cafe.naver.com/ca-fe/cafes/{CAFE_ID}/articles/{article_id}', wait_until='domcontentloaded')
    page.wait_for_timeout(5000)
    # '수정'은 새 탭으로 열릴 수 있다 → 새 페이지가 생기면 그쪽을 쓴다
    ctx = page.context; before = set(ctx.pages)
    page.get_by_role('button', name=re.compile(r'^\s*수정\s*$')).first.click()
    page.wait_for_timeout(6000)
    new = [q for q in ctx.pages if q not in before]
    edit = new[0] if new else page
    edit.wait_for_load_state('domcontentloaded'); edit.wait_for_timeout(3000)
    shot(edit, 'cafe_edit_page')
    close_popups(edit.main_frame)
    # 옛 글은 구 SmartEditor(iframe 안, 버튼 '수정완료')로 열린다 → 프레임을 뒤져 처리
    legacy = None
    for fr in edit.frames:
        try:
            if fr.locator('input#all_open').count() and fr.locator('a#cafewritebtn').count():
                legacy = fr; break
        except Exception: pass
    if legacy is not None:
        edit.once('dialog', lambda d: d.accept())            # window.confirm 이면 확인
        legacy.locator('input#all_open').first.click(); edit.wait_for_timeout(300)
        ok = legacy.locator('input#all_open').first.is_checked()
        print('전체공개(구 편집기):', '선택됨' if ok else '선택 실패')
        legacy.locator('a#cafewritebtn').first.click()
        # 구 편집기는 iframe 안에서 저장돼 바깥 URL이 안 바뀐다. 저장 프레임이 사라질 때까지만 기다리고 API(openArticle)로 검증한다.
        for _ in range(20):
            edit.wait_for_timeout(1000)
            if not any('m=modify' in fr.url for fr in edit.frames): break
        return f'https://cafe.naver.com/firemap/{article_id}'
    if not set_cafe_public(edit): raise RuntimeError('전체공개 선택 실패')
    return submit_cafe(edit)

def open_cafe_edit(page, article_id):
    """글 보기 → '수정' → 편집 페이지(새 탭이면 그쪽) 반환."""
    page.goto(f'https://cafe.naver.com/ca-fe/cafes/{CAFE_ID}/articles/{article_id}', wait_until='domcontentloaded')
    page.wait_for_timeout(5000)
    ctx = page.context; before = set(ctx.pages)
    page.get_by_role('button', name=re.compile(r'^\s*수정\s*$')).first.click()
    page.wait_for_timeout(6000)
    new = [q for q in ctx.pages if q not in before]
    edit = new[0] if new else page
    edit.wait_for_load_state('domcontentloaded'); edit.wait_for_timeout(3000)
    close_popups(edit.main_frame)
    return edit

def rewrite_saved(article_id, pkg, tries=4):
    """고친 글이 실제로 저장됐나. 로그인 없이 글 API를 읽어 원고의 앞·뒤 문장이 들어 있는지 본다.
    저장 직후엔 늦게 반영될 수 있어 몇 번 기다렸다 다시 읽는다."""
    import urllib.request, html as _html
    title, seq, meta = read_pkg(pkg)
    texts = [v for k, v in seq if k == 'text' and v and v.strip()]
    if not texts: return True, '확인할 글이 없다'
    # 네이버 편집기는 문단 사이에 보이지 않는 문자(U+200B)를 끼운다. \s에 안 걸려서 지우지 않으면
    # 문단을 넘는 비교가 전부 어긋난다 — 저장된 106을 '안 됨'으로 오판했다(2026-09-27).
    norm_ = lambda s: re.sub(r'[\s​‌‍﻿]+', '', _html.unescape(re.sub(r'<[^>]+>', ' ', s or '')))
    first = norm_(texts[0])[:30]
    last = norm_(texts[-1])[-30:]
    u = f'https://apis.naver.com/cafe-web/cafe-articleapi/v2.1/cafes/{CAFE_ID}/articles/{article_id}'
    for i in range(tries):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(
                u + f'?_={int(time.time())}', headers=UA), timeout=20))
            art = (d.get('result') or {}).get('article') or {}
            body = norm_(art.get('contentHtml', ''))
            got_title = (art.get('subject') or '').strip()
            if first in body and last in body:
                return True, f'제목 "{got_title[:30]}" · 본문 앞·끝 문장 일치'
        except Exception as e:
            if i == tries - 1: return False, f'글을 못 읽음 {repr(e)[:80]}'
        time.sleep(8)
    return False, '실제 글에 새 원고 앞·끝 문장이 없다 — 저장이 안 됐다'

def rewrite_cafe(page, article_id, pkg):
    """본문이 빠진 채 올라간 글(2026-09-22 사고)을 같은 글 번호로 고친다: 수정 화면에서 본문을 비우고 묶음 순서대로 다시 넣는다.

    제목도 묶음 것으로 맞춘다. 2026-09-26까지는 본문만 갈아 끼우고 제목은 건드리지 않았다 —
    공지·가입인사 제목을 고치려고 돌렸더니 "성공"이라 찍고는 옛 제목이 그대로 남아 있었다."""
    title, seq, meta = read_pkg(pkg)
    # 재작성은 본문을 통째로 비우고(첨부 파일 칸도 지워진다) 전체공개로 다시 등록한다 → 옵션 글에는 쓰지 않는다.
    if meta.get('attach') or meta.get('visibility') == 'members':
        raise RuntimeError('attach·멤버공개 묶음은 rewrite 미지원 — 전체공개·파일 없음으로 바뀐다')
    edit = open_cafe_edit(page, article_id)
    frame = edit.main_frame
    if not frame.locator('.se-component').count(): raise RuntimeError('새 편집기가 아님(구 편집기 글은 rewrite 미지원)')
    tl = edit.locator('textarea[placeholder*="제목"], input[placeholder*="제목"]').first
    if tl.count():
        before = (tl.input_value() or '').strip()
        if before != title:
            tl.click(); tl.fill(title); edit.wait_for_timeout(300)
            after = (tl.input_value() or '').strip()
            print(f'제목 바꿈: "{before[:30]}" -> "{after[:30]}"' if after == title
                  else f'제목 바꾸기 실패 - 그대로 "{after[:30]}"')
    else:
        print('제목 칸을 못 찾았다 - 본문만 고친다')
    click_last_paragraph(frame)
    edit.keyboard.press('Control+A'); edit.wait_for_timeout(200); edit.keyboard.press('Delete'); edit.wait_for_timeout(800)
    left = frame.locator('.se-component.se-image').count()
    if left: raise RuntimeError(f'본문 비우기 실패(사진 {left}장 남음)')
    photo = edit.locator('button[data-name="image"]').first
    for kind, val in seq:
        if kind == 'text': type_text(frame, val)
        else: insert_image(frame, val, photo)
    verify_body(frame, seq, f'카페 {article_id} 재작성')
    shot(edit, f'cafe_rewrite_{article_id}')
    if not set_cafe_public(edit): raise RuntimeError('전체공개 선택 실패')
    return submit_cafe(edit)

PUBLISHED_JS = """() => { const c = document.querySelector('.se-main-container');
  if (!c) { const v = document.querySelector('.article_viewer');   // 공식 API(cafeapi.py)로 올린 글은 스마트에디터 구조가 없다(2026-10-01 firemap/188)
    if (!v) return {text: 0, img: 0};
    return {text: v.innerText.replace(/[\\s\\u200b]+/g,'').length, img: v.querySelectorAll('img').length, links: v.querySelectorAll('a[href*="firemap.kr"]').length}; }
  const t = [...c.querySelectorAll('.se-component.se-text .se-text-paragraph')].map(e=>e.innerText).join('').replace(/[\\s\\u200b]+/g,'').length;
  return {text: t, img: c.querySelectorAll('.se-component.se-image').length, links: c.querySelectorAll('a[href*="firemap.kr"]').length}; }"""

def verify_published(page, pkg):
    """발행된 실제 페이지의 글자 수·사진 수를 묶음과 대조한다. 편집기 안이 아니라 '올라간 글'을 본다.
    2026-09-22 사고: 편집기 스크린샷만 믿고 9편이 본문 없이 나갔다. 결과는 pkg/verify.txt에 남긴다."""
    title, seq, meta = read_pkg(pkg)
    pub = os.path.join(pkg, 'published.txt')
    if not os.path.exists(pub): return {'ok': False, 'why': 'published.txt 없음'}
    url = open(pub, encoding='utf-8').read().strip().splitlines()[-1]
    m = re.search(r'logNo=(\d+)|kygstar7777/(\d+)', url); c = re.search(r'firemap/(\d+)|articles/(\d+)|articleid=(\d+)', url, re.I)
    if m: page.goto(f'https://m.blog.naver.com/PostView.naver?blogId={BLOG_ID}&logNo={m.group(1) or m.group(2)}', wait_until='domcontentloaded')
    elif c: page.goto(f'https://cafe.naver.com/ca-fe/cafes/{CAFE_ID}/articles/{c.group(1) or c.group(2) or c.group(3)}', wait_until='domcontentloaded')
    else: return {'ok': False, 'why': 'URL 형식 모름 ' + url}
    page.wait_for_timeout(4500)
    best = {'text': -1, 'img': 0}
    for fr in page.frames:
        try:
            r = fr.evaluate(PUBLISHED_JS)
            if r['text'] > best['text']: best = r
        except Exception: pass
    want = sum(len(re.sub(r'\s+', '', re.sub(r'(?m)^\s*#{1,6}\s+', '', v))) for k, v in seq if k == 'text'); want_img = sum(1 for k, _ in seq if k == 'img')
    sent = os.path.join(pkg, 'api_sent.json')   # cafeapi.py가 실제로 보낸 그림 수(API는 3장까지·실패 시 덜어 낸다)
    if os.path.exists(sent):
        try: want_img = min(want_img, int(json.load(open(sent, encoding='utf-8')).get('imgs', want_img)))
        except Exception: pass
    ok = best['text'] >= want * 0.9 and best['img'] >= want_img
    res = {'ok': ok, 'url': url, 'text': best['text'], 'want': want, 'img': best['img'], 'want_img': want_img}
    # 원고에 https://firemap.kr 줄이 있으면 올라간 글에서 실제 링크(<a href>)로 걸렸는지도 본다.
    # 2026-10-17 report: #296 계산기 주소가 글자 문단뿐이라 눌러도 안 갔다(utm cafe 0~1, 체크리스트 50).
    want_link = sum(v.count('https://firemap.kr') for k, v in seq if k == 'text')
    if want_link:
        res['links'], res['want_links'] = best.get('links', 0), want_link
        if not best.get('links'):
            res['ok'] = ok = False
            res['why'] = 'firemap.kr 주소가 링크로 안 걸림(<a href> 0)'
    open(os.path.join(pkg, 'verify.txt'), 'w', encoding='utf-8').write(json.dumps(res, ensure_ascii=False) + '\n')
    if ok: print(ledger_published(pkg, res))
    return res

def ledger_published(pkg, r):
    """verify OK 직후 칸 장부(research/slots.json) 그 칸에 published(주소·발행 시각)를 적는다.
    2026-10-13 회의(X-OPS-7, 교훈 33): 장부 published를 손으로 적다 보니 대부분 비어
    X-OPS-6을 셀 수 없어 종료했다. 칸은 item 이름과 slot.txt 시각으로 찾고, 이미 적힌 칸은 덮지 않는다."""
    try:
        item = os.path.basename(os.path.dirname(os.path.abspath(pkg)))
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'research', 'slots.json')
        pub = os.path.join(pkg, 'published.txt')
        url = open(pub, encoding='utf-8').read().strip().splitlines()[-1]
        hm = time.strftime('%H:%M', time.localtime(os.path.getmtime(pub)))
        sl = json.load(open(path, encoding='utf-8'))
        cands = [x for x in sl.get('slots', []) if x.get('item') == item and not x.get('skip')]
        t = slot_of(pkg)
        if t:
            cands = [x for x in cands if x.get('at', '')[:13] == t.strftime('%Y-%m-%d %H')] or cands
        cands = [x for x in cands if not x.get('published')]
        if not cands: return '장부: 적을 칸 없음(이미 적혔거나 칸 없음)'
        x = cands[0]
        x['published'] = '%s %s verify OK %s자' % (url, hm, r.get('text', ''))
        tmp = path + '.tmp'
        json.dump(sl, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        os.replace(tmp, path)
        return '장부: %s 칸 published 적음' % x['at']
    except Exception as e:
        return '장부: 못 적음 ' + repr(e)[:120]

def auth_failed():
    """글쓰기가 인증으로 막힌 기록이 남아 있나.

    쿠키 파일을 읽어 판정하려 했다가 접었다 — 크롬 쿠키는 암호화돼 있어 값이 안 읽히고,
    그러면 로그인이 멀쩡해도 늘 '풀림'으로 뜬다(2026-09-26 확인).
    믿을 것은 **실제 저장 요청이 받은 응답**이다. note_auth_fail()이 그때 이 파일을 쓰고,
    login 명령이 성공하면 지운다. 화면이 열리는지가 아니라 글이 저장되는지를 본다."""
    try:
        t = open(AUTHFAIL, encoding='utf-8').read().strip()
        return t[:200] if t else ''
    except Exception:
        return ''

def show_alert():
    """색인이 무너졌으면 회차 맨 앞에서 알린다.

    2026-09-24 13:05 회차가 색인 급락(66.7%→16.7%)을 재 놓고 "브레이크 조건에 걸림"이라고만
    적었다. 브레이크가 코드가 아니라 보고 문장이어서 아무것도 멈추지 않았고 사흘이 갔다.
    perf.py가 남긴 경고를 여기서 꺼내 놓는다. 발행을 막지는 않는다 — 막으면 0편이 된다.
    대신 회차가 이것을 보고도 그냥 지나칠 수 없게 맨 앞에 세운다."""
    # perf를 import하지 않는다. perf.py는 모듈 최상단에서 sys.argv[1]을 int()로 읽어
    # 'pending' 같은 인자로 부르면 import만으로 터진다(2026-09-26 확인). 파일만 읽는다.
    try:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'research', '_ALERT.txt')
        lines = [x[2:] for x in open(p, encoding='utf-8').read().splitlines() if x.startswith('- ')]
    except Exception:
        lines = []
    # 로그인이 풀렸으면 그게 먼저다. 2026-09-26: 색인율 0%를 사흘 파고들어 유사문서·발행량·
    # 게시판까지 뒤졌는데 정작 loggedIn=false였다. 글이 안 나가는 중에 잰 색인율로 원인을
    # 논하고 있었던 것이다. 사장님 지적 — "로그인 안돼서 그런 거 아니야?"
    af = auth_failed()
    if af:
        lines = ['글쓰기가 인증으로 막혀 있다 — py -3.12 work/naverpost.py login 부터. '
                 '색인 숫자는 판단에 쓰지 않는다',
                 '마지막 기록: ' + af.replace('\n', ' ')[:140]]
    if not lines: return
    print('!' * 60, flush=True)
    print('브레이크 — 이 회차는 이것부터 본다 (work/research/_ALERT.txt)', flush=True)
    for x in lines: print('  ! ' + x, flush=True)
    print('!' * 60, flush=True)

def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'check'
    # 공개된 카페 글 본문 수정(2026-10-01). 새 글 발행 경로와 따로 cafeedit.py에 있다. 기본 dry, --apply는 editor 통과 표시·하루 3편 상한.
    if cmd in ('edit', 'edit-ok', 'editimg', 'edittitle'):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import cafeedit
        sys.exit(cafeedit.cli((['ok'] if cmd == 'edit-ok' else ['img'] if cmd == 'editimg' else ['title'] if cmd == 'edittitle' else []) + sys.argv[2:]))
    show_alert()
    # pending은 브라우저가 필요 없다 — live_pairs()가 평범한 HTTP로 올라간 제목을 받아 온다.
    # 그런데도 launch()를 거치느라 브라우저 잠금을 잡고 있었다. 2026-09-25 01:55 실측:
    # 잠금 주인이 pending(PID 919404)이었고, 그 뒤에서 blog 발행이 15분을 기다리다 시간 초과로 죽었다.
    # 회차마다 pending을 부르는 루틴이 여럿이라 발행이 계속 굶었다(0편 회차의 원인).
    if cmd == 'pending':
        # --raw 를 주면 옛날처럼 관문 검사 없이 목록만 찍는다.
        check = '--raw' not in sys.argv
        for x in list_pending():
            row = {k: v for k, v in x.items() if k != 'mtime'}
            if check:
                row['block'] = pending_block(x['kind'], x['pkg'], x['title'])
                if x.get('expired') and not row['block']:
                    row['block'] = '보류: 시효 지남(deadline.txt ' + x['deadline'] + ')'
            row['check'] = pending_check(x['pkg'])
            print(json.dumps(row, ensure_ascii=False))
        return
    with sync_playwright() as p:
        if cmd == 'login':
            try: os.path.exists(AUTHFAIL) and os.remove(AUTHFAIL)
            except Exception: pass
            ctx = launch(p, headless=False); page = ctx.new_page()
            page.goto('https://nid.naver.com/nidlogin.login?url=https://www.naver.com/')
            page.wait_for_timeout(2500)
            # '로그인 상태 유지'를 미리 켜 둔다. 이게 꺼져 있으면 네이버가 만료일 없는 **세션 쿠키**를 줘서
            # 브라우저를 닫는 순간 사라진다. 우리는 파일로 되살려 쓰지만 하루이틀이면 풀린다 —
            # 2026-09-25에 카페가 11시간, 전날 블로그가 2시간 멈춘 원인이 전부 이것이었다.
            # 비밀번호는 사람이 친다. 여기서는 체크박스만 건드린다.
            try:
                box = page.locator('#keep, input[name="nvlong"], label:has-text("로그인 상태 유지") input').first
                if box.count():
                    if not box.is_checked():
                        box.check(force=True); page.wait_for_timeout(300)
                    print('로그인 상태 유지: 켬' if box.is_checked() else '로그인 상태 유지: 못 켬(직접 눌러 주세요)')
                else:
                    page.get_by_text('로그인 상태 유지', exact=False).first.click(); page.wait_for_timeout(300)
                    print('로그인 상태 유지: 눌렀다(글자 클릭)')
            except Exception as e:
                print('로그인 상태 유지를 못 켰다 — 창에서 직접 체크해 주세요:', repr(e)[:80])
            print('브라우저 창에서 네이버에 로그인하세요. 로그인이 확인되면 자동으로 닫힙니다(최대 10분).')
            for _ in range(120):
                page.wait_for_timeout(5000)
                if 'nidlogin' not in page.url and logged_in(page):
                    ctx.storage_state(path=STATE)
                    # 알림 쿨다운 도장을 여기서 지운다. 안 지우면 방금 푼 로그인이 6시간 안에 또 막혀도
                    # alert_login이 쿨다운에 걸려 조용히 넘어간다(2026-09-25 11:15 실측:
                    # 10:32에 찍힌 도장이 11:15 로그인 뒤에도 그대로 남아 있었다).
                    try:
                        stamp = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'research', '.login_alert')
                        os.path.exists(stamp) and os.remove(stamp)
                    except Exception: pass
                    print('로그인 확인. 쿠키 저장:', STATE); ctx.close(); return
            print('로그인 확인 실패(시간 초과)'); ctx.close(); sys.exit(1)
        ctx = launch(p, headless=(cmd != 'shot' and os.environ.get('NAVER_HEADED') != '1'))
        page = ctx.new_page()
        pkg = None
        try:
            if cmd == 'check':
                ok = logged_in(page)
                # 발행 쪽(0.6시간)과 같은 창을 쓴다. 여기만 6시간이라 IP 차단이 한 번 나면
                # 풀린 뒤에도 check가 여섯 회차 동안 '로그인 안 됨'을 답했고, 회차 규칙이
                # "로그인 안 됨이면 발행 불가"라 원고가 그만큼 잠겼다(2026-09-26 13시 회차).
                af = auth_fail_seen(hours=0.6)
                if ok and af:
                    # 쿠키는 살아 있어도 글쓰기 API가 IP로 막으면 '로그인됨'은 거짓말이다(2026-09-25).
                    print('로그인 안 됨 — 쿠키는 있는데 글쓰기가 IP 확인에서 막혔다:', af)
                    print('사장님이 `py -3.12 work/naverpost.py login` 을 다시 해야 한다.')
                    alert_login(af)
                    sys.exit(2)
                if not ok: alert_login('쿠키가 만료됐다(로그인 화면으로 넘어간다)')
                print('로그인됨' if ok else '로그인 안 됨'); sys.exit(0 if ok else 2)
            if cmd == 'shot':
                page.goto(sys.argv[2], wait_until='domcontentloaded'); page.wait_for_timeout(5000)
                page.screenshot(path=sys.argv[3], full_page=True); print(sys.argv[3]); return
            if not logged_in(page):
                # 12/3: 발행·verify 길목에서 로그인이 풀린 걸 알아도 종료코드 2만 내고 아무에게도 안 알렸다(알림은 check에만 있었다).
                # LLM 감시 직원이 check를 하루 2번 돌려 메웠는데, 기계(gen/cafe/daily.py)는 check를 안 부른다 — 여기서 바로 알린다(6시간에 한 번).
                print('로그인 안 됨 — python work/naverpost.py login')
                alert_login(f'{cmd} 하려는데 쿠키가 만료됐다(로그인 화면으로 넘어간다)')
                sys.exit(2)
            if cmd == 'verify':                       # python work/naverpost.py verify <pkg> [<pkg> ...]  또는 verify today
                pkgs = sys.argv[2:]
                if pkgs == ['today']:
                    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'research'); day = time.strftime('%Y-%m-%d')
                    pkgs = [os.path.join(base, d, 'pkg') for d in os.listdir(base) if os.path.exists(os.path.join(base, d, 'pkg', 'published.txt'))
                            and time.strftime('%Y-%m-%d', time.localtime(os.path.getmtime(os.path.join(base, d, 'pkg', 'published.txt')))) == day]
                bad = 0
                for pk in pkgs:
                    r = verify_published(page, os.path.abspath(pk)); bad += (not r['ok'])
                    print(('OK  ' if r['ok'] else 'BAD ') + os.path.basename(os.path.dirname(pk)), json.dumps(r, ensure_ascii=False))
                sys.exit(1 if bad else 0)
            if cmd == 'rewrite':                      # python work/naverpost.py rewrite 45 work/research/sidejob/pkg
                aid, pkg = int(sys.argv[2]), os.path.abspath(sys.argv[3])
                import editgate   # 편집 통과 해시 관문(10/2): 통과 뒤 바뀐 원고로 공개 글을 덮지 않는다
                ok_ed, why_ed = editgate.check(pkg)
                if ok_ed is False: editgate.refuse(pkg, why_ed, 'rewrite'); sys.exit(4)
                print(why_ed)
                print(rewrite_cafe(page, aid, pkg))
                # 저장됐는지 실제 글을 다시 읽어 본다. 2026-09-27: 105·106을 같은 방식으로 고쳤는데
                # 둘 다 주소를 찍고 성공처럼 끝났고, 실제로는 106만 저장되고 105는 옛 본문 그대로였다.
                # 편집기 안 글자 수(424/424)는 '넣었다'는 증거일 뿐 '저장됐다'는 증거가 아니다.
                ok, why = rewrite_saved(aid, pkg)
                print(('저장 확인: ' if ok else '저장 안 됨: ') + why)
                if not ok: sys.exit(3)
                return
            if cmd == 'members':                      # python work/naverpost.py members 315 — 회원 자료 글을 멤버공개로 되돌린다
                for aid in sys.argv[2:]:
                    try:
                        edit = open_cafe_edit(page, aid)
                        if not set_cafe_members(edit): raise RuntimeError('멤버공개·검색공개 끄기 실패')
                        print(aid, submit_cafe(edit))
                    except Exception as e: print(aid, '실패:', repr(e)[:200]); shot(page, 'error_members_' + aid)
                return
            if cmd == 'public':                       # python work/naverpost.py public 35 36 37
                # 2026-10-19 report: 회원 자료 2호(#315, 멤버공개 일부러)를 openArticle False라고 전체공개로 바꾼 사고.
                # 회원 자료 글 번호는 research/cafe_members.txt에 두고 여기서 건너뛴다.
                try: _mem = set(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'research', 'cafe_members.txt'), encoding='utf-8').read().split())
                except Exception: _mem = set()
                for aid in sys.argv[2:]:
                    if aid in _mem: print(aid, '건너뜀 — 회원 자료(멤버공개 일부러, research/cafe_members.txt)'); continue
                    try: print(aid, cafe_make_public(page, aid))
                    except Exception as e: print(aid, '실패:', repr(e)[:200]); shot(page, 'error_public_' + aid)
                return
            # 글쓰기 API가 방금 인증으로 막혔으면 원고를 넣기 전에 접는다(2026-09-25).
            # 이날 0편 회차 6번이 전부 같은 모양이었다 — 본문 1,816~2,140자와 사진 4장을
            # 매번 100% 넣고 마지막 '등록'에서만 401 IP check failure로 깨졌다. 편집기 작업이
            # 회차 시간을 먹고, 실패한 묶음이 '오늘 재시도 3회 상한'에 걸려 멀쩡한 원고가 잠겼다
            # (09/25 08시 회차 kodiv). 앞에서 알면 그 시간에 다른 일을 한다.
            # 창을 35분으로 좁게 잡는다 — IP 차단이 저절로 풀리는 경우 한 슬롯만 건너뛰고
            # 다음 시각 회차는 다시 제대로 시도한다(6시간으로 잡으면 풀린 뒤에도 계속 막힌다).
            if cmd in ('blog', 'cafe'):
                af = auth_fail_seen(hours=0.6)
                if af:
                    print('올리지 않는다 — 글쓰기가 인증에서 막힌 지 35분이 안 됐다:', af[:200])
                    print('사장님이 `py -3.12 work/naverpost.py login` 을 한 번 하면 바로 풀린다.')
                    sys.exit(2)
            # 기다리기가 기본이다(2026-09-25 13시 회차). --wait 라는 손잡이는 2026-09-24에
            # 만들어 뒀는데 회차 루틴 어디에도 그 손잡이를 주라는 말이 없어 한 번도 켜지지 않았다.
            # 그래서 앞 회차가 늦게 끝나면 다음 회차가 그대로 거부당해 0편이 됐다 — 오늘만 6회차.
            # 끄고 싶을 때만 --nowait 를 붙인다.
            args = [a for a in sys.argv[2:] if a not in ('--wait', '--nowait')]
            wait = '--nowait' not in sys.argv
            pkg = os.path.abspath(args[0])
            # 선택 옵션(attach·visibility)은 쉬기(jitter) 전에 검사한다. 옵션이 없는 묶음은 그대로 지나간다.
            try:
                _opts = pkg_options(pkg)
            except ValueError as e:
                print('옵션 오류 — 올리지 않는다:', e); sys.exit(4)
            if _opts and cmd == 'blog':
                print('attach·visibility는 카페 전용 옵션이다 — 블로그로 올리지 않는다'); sys.exit(4)
            if _opts:
                print('카페 옵션:', json.dumps(_opts, ensure_ascii=False))
            # 사진이 한 장도 없는 묶음은 올리지 않는다(2026-09-25 13시 회차).
            # cma1007이 order.txt에 img 줄이 하나도 없는 채로 카페에 나갔다 — 사진 0장.
            # 같은 날 나간 다른 카페 글은 모두 3~4장이었으니 규칙이 아니라 묶음 하나가 빠진 것이고,
            # 편집기는 본문만 보고 통과시켜 아무도 몰랐다. 여기서 세는 쪽이 싸다.
            need = 4 if cmd == 'blog' else 3
            have = sum(1 for ln in open(os.path.join(pkg, 'order.txt'), encoding='utf-8')
                       if ln.strip().startswith('img/'))
            if have < need and '--noimg-ok' not in sys.argv:
                print(f'사진이 {have}장뿐이다 — {cmd}는 {need}장 이상 있어야 올린다.')
                print(f'  PYTHONPATH=work py -3.12 work/blogimg.py 로 그림을 만들고 order.txt에 img/ 줄을 넣은 뒤 다시 올린다.')
                print('  그림 없이 올려야 할 이유가 있으면 --noimg-ok 를 붙인다.')
                sys.exit(4)
            # 대표사진 관문 — 사장님 10/2 15:3x "네이버 대표사진 이렇게 긴 거 넣으면 잘리는 거 알아 몰라", "대표사진은 이게 8점이야?"
            # 첫 사진이 목록·검색 썸네일(정사각형으로 잘림)이 된다. 오늘 #190~192는 900x402(2.2:1)라 양옆 숫자가 잘렸다.
            # ① 첫 사진은 정사각형(가로/세로 0.9~1.1)·짧은 변 800px 이상이어야 올린다(지금부터).
            # ② (10/19 D-07로 뺌) 옛 규칙: cover_review.md '평균: N' 3명 평균 7점 이상.
            if cmd == 'cafe' and '--cover-ok' not in sys.argv:
                from PIL import Image as _Im
                _first = next((ln.strip() for ln in open(os.path.join(pkg, 'order.txt'), encoding='utf-8') if ln.strip().startswith('img/')), None)
                _w, _h = _Im.open(os.path.join(pkg, _first)).size
                if not (0.9 <= _w / _h <= 1.1 and min(_w, _h) >= 800):
                    print(f'대표사진(첫 사진 {_first}) {_w}x{_h} — 정사각형 아님·작음. 네이버 목록에서 잘린다. 1080x1080 표지를 첫 사진으로 넣고 다시 올린다.')
                    sys.exit(4)
                # ② D-07(10/19 뺌): '평균: N' 7점 문턱은 근거 없는 자체 점수 — 아래 ③ cover_check(100px 읽힘·최근 10장 옆 구별·경쟁 표지 종류)로 대신.
                # ③ 10/17 10:00 이후 만든 묶음: cafecover.py 표지(주제 사물 그림·주제어 가장 크게)와 cover_review '100px 읽힘'·'최근 10장 옆 구별' 두 줄
                import editgate as _eg
                _vb = _eg.cover_check(pkg)
                if _vb:
                    print('표지 관문 — ' + '; '.join(_vb)); sys.exit(4)
            title = open(os.path.join(pkg, 'title.txt'), encoding='utf-8').read().strip()
            # 읽기 검사에서 지적이 남아 있으면 올리지 않는다.
            # 2026-09-26: check_read.txt에 지적이 다 적혀 있는데도 글이 그대로 나갔다.
            # 지시문에 "고치고 다시 돌린다"고만 써 두니 회차가 검사만 하고 넘어갔다.
            # 사장님 "왜 계속 검사하고 개선하는 거 안 했어?" — 말이 아니라 코드로 막는다.
            if '--skip-read' not in sys.argv:
                rp = os.path.join(pkg, 'check_read.txt')
                if os.path.exists(rp):
                    bad = [l for l in open(rp, encoding='utf-8').read().splitlines()
                           if l.strip() and not l.startswith('지적 없음')]
                    if bad:
                        print(f'읽기 검사 지적 {len(bad)}건이 남아 있다 — 고치고 다시 올린다.')
                        for l in bad[:8]: print('   ' + l.replace('	', ' · ')[:120])
                        print('py -3.12 work/readcheck.py ' + pkg + ' 로 다시 확인한다.')
                        sys.exit(4)
                else:
                    print('읽기 검사를 안 돌렸다 — py -3.12 work/readcheck.py ' + pkg); sys.exit(4)
            # AI 티 검사 — 사장님 10/1 "모든 글을 다 검토해서 사람이 쓴 글로". 기준을 넘으면 편집 통과 표시가 있어야 올린다.
            import aitell
            ok_ai, msg_ai, hits_ai = aitell.gate_pkg(pkg)
            if not ok_ai: aitell.refuse(msg_ai, hits_ai); sys.exit(4)
            print(msg_ai)
            # 편집 통과 해시 관문(10/2) — 통과 표시(.edit.json) 뒤 제목·조각이 바뀌었으면 올리지 않는다. 표시가 없으면 대조만 못 한다고 적는다.
            import editgate
            ok_ed, why_ed = editgate.check(pkg)
            if ok_ed is False: editgate.refuse(pkg, why_ed, cmd); sys.exit(4)
            print(why_ed)
            # 11/14 회의 지시: 주식·ETF·예금 등 상품 이름이 나오는 글은 '권유 아님' 줄이 없으면 올리지 않는다(#419 dfopt1112가 줄 없이 나감).
            _db = editgate.disclaim_check(pkg)
            if _db: print('면책 줄 관문 — ' + '; '.join(_db)); sys.exit(4)
            # 올리기 전에 같은 제목이 이미 올라가 있는지 본다. published.txt가 없어도 글은 올라가 있을 수 있다.
            up = already_up(cmd, title)
            if up:
                open(os.path.join(pkg, 'published.txt'), 'w', encoding='utf-8').write(up + '\n')
                print('이미 올라가 있음 — 다시 올리지 않음'); print('URL', up); return
            # 제목이 달라도 같은 대상을 또 쓰는 것을 막는다. 사장님 2026-09-24 "상계주공만 왜 글을 쓰는 거야?"
            # 그날 03:46 "상계주공9단지 2,830세대 매매…"와 13:21 "상계주공9단지 8월 실거래…"가 같이 나갔다.
            # 일부러 이어 쓰는 연재면 --same-ok 를 붙인다.
            if '--same-ok' not in sys.argv and os.path.exists(os.path.join(pkg, 'hold.txt')):
                print('보류 걸린 묶음 — 올리지 않는다:', open(os.path.join(pkg, 'hold.txt'), encoding='utf-8').read().strip()[:120])
                sys.exit(3)
            if '--same-ok' not in sys.argv:
                dup = same_subject_today(cmd, title)
                if dup:
                    print('같은 대상을 최근에 이미 썼다 — 올리지 않는다. 편성표의 다음 슬롯으로 간다.')
                    for t, u, keys in dup[:3]: print(f'  겹친 말 {keys} · {t[:46]} · {u}')
                    print('이어 쓰는 연재가 맞으면 --same-ok 를 붙여 다시 실행한다.')
                    sys.exit(3)
            url = post_blog(page, pkg, wait) if cmd == 'blog' else post_cafe(page, pkg, wait)
            open(os.path.join(pkg, 'published.txt'), 'w', encoding='utf-8').write(url + '\n')
            print('URL', url)
        except Exception as e:
            # 발행 버튼까지 눌리고 그 뒤(주소 이동 대기 등)에서 터지면 글은 올라가 있다.
            # 이걸 실패로 돌려주면 다음 회차가 같은 글을 또 올린다(2026-09-24 07:13·07:35).
            if pkg and cmd in ('blog', 'cafe'):
                try:
                    t = open(os.path.join(pkg, 'title.txt'), encoding='utf-8').read().strip()
                    up = already_up(cmd, t)
                    if up:
                        open(os.path.join(pkg, 'published.txt'), 'w', encoding='utf-8').write(up + '\n')
                        print('발행 뒤 오류(' + repr(e)[:120] + ') — 글은 올라가 있어 성공으로 처리')
                        print('URL', up); return
                except Exception as e2: print('발행 확인 실패:', repr(e2)[:120])
            # 오류 메시지를 **먼저** 찍는다. 2026-09-25: 브라우저가 이미 닫힌 채로 오류가 나면
            # shot()이 TargetClosedError로 같이 죽어서, 정작 원인인 e가 한 줄도 안 남았다.
            # 로그에 Playwright 내부 traceback만 남고 "왜 실패했나"는 사라져 회차마다 원인을 못 찾았다.
            print('실패:', repr(e)[:300])
            try: print('스크린샷', shot(page, 'error_' + cmd))
            except Exception as e3: print('스크린샷 실패(브라우저가 이미 닫힘):', repr(e3)[:120])
            sys.exit(1)
        finally:
            ctx.close()

if __name__ == '__main__':
    main()
