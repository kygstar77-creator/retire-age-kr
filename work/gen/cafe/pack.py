# 카페 글 묶음 만들기 — STORM·검증이 낸 글을 기존 묶음 꼴(work/research/<글>/pkg: title.txt·cNN.txt·order.txt·img/)과
#   관문이 읽는 조사 파일(research.md·bench.md·compare.md·understand.md·cover_review.md·facts.txt)로 옮긴다.
# 꼴의 출처: work/research/samdiv1103/(pkg·research.md·bench.md·understand.md) — 같은 게시판(배당주) 지난 묶음.
# 관문 규칙의 출처: work/research_gate.py·editgate.py·aitell.py·readcheck.py·naverpost.py(그대로 부른다, 고치지 않는다).
# 여기서 LLM에게 맡기는 글(제목·정리·조사 칸·따라 한 것·이해 시험)은 STORM 밖 덧붙임이다. 숫자는 모두 코드가 공식 원문 문서와 다시 대조해
#   없으면 그 줄을 뺀다(verify._nums — 사장님 12/2 '숫자는 원문 출처 없으면 쓰지 않는다').
import datetime, io, json, os, re, subprocess, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, WORK)
import rm as RMmod
import storm_ko as K
import verify as V
from llm import llm

PY = sys.executable
KST = datetime.timezone(datetime.timedelta(hours=9))
TODAY = datetime.datetime.now(KST).strftime('%Y-%m-%d')
DISCLAIM = '※ 지난 기록을 정리한 정보 글이고, 특정 종목을 사거나 팔라는 뜻이 아닙니다.'   # work/disclaim.py '권유 아님' 꼴(samdiv1103 c05 끝 줄과 같은 말)
# 12/3: 생성형 AI 사용 고지 — 네이버 검색 공식 블로그 223367781299 "생성형 AI를 활용했다면 해당 사실을 문서에 명시할 것을 권고"(selfcheck.py 197행).
#   말은 지난 블로그 고지 줄('자료 수집과 초안 작성에 생성형 AI를 썼다')의 합쇼체. '이 글은'은 selfcheck SELF_TALK라 뺐다.
AI_NOTE = '※ 자료 수집과 초안 작성에 생성형 AI를 함께 썼습니다.'


def official_nums(official):
    return set().union(*[V._nums(' '.join(d['snippets'])) for d in official.docs] or [set()])


def keep_checked(lines, official):
    """숫자가 든 줄은 숫자 전부가 공식 원문 문서에 있을 때만 남긴다(연도·날짜 포함). 버린 줄은 돌려준다."""
    ok_n, keep, drop = official_nums(official), [], []
    for l in lines:
        (keep if V._nums(l) <= ok_n else drop).append(l)
    return keep, drop


def kwvol(word):
    try:
        r = subprocess.run([PY, os.path.join(WORK, 'kwvol.py'), word.replace(' ', '')], capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=60)
        return r.stdout.strip().splitlines()[:3]
    except Exception as e:
        return [f'kwvol 실패 {type(e).__name__}']


def sections_to_cafe(sections):
    """STORM 절('# 제목', '## 소절', [n]) → 카페 조각. '# ' → '## '(frame_check가 '## '·'■'를 소제목으로 센다), 소절 제목은 빼고 본문만, 인용 번호는 뺀다."""
    out = []
    for s in sections:
        lines = []
        for ln in s.split('\n'):
            ln = K.remove_citations(ln).rstrip()
            if re.match(r'#\s', ln): lines.append('## ' + ln[2:].strip()); continue
            if ln.startswith('#'): continue
            if ln.strip(): lines.append(ln.strip())
        if len(lines) > 1: out.append('\n\n'.join(lines))
    return out


def ask_lines(prompt, tag, official, n=None):
    t = llm(prompt, tag)
    ls = [re.sub(r'^\s*(?:[-*•]|\d+[.)])\s*', '', l).strip() for l in t.split('\n') if l.strip()]
    ls = [l for l in ls if len(l) > 3 and not l.startswith('#')]
    keep, drop = keep_checked(ls, official)
    return keep[:n] if n else keep, drop


# ───────── 그림 ─────────
def images(pkg, official, name):
    import blogimg
    os.makedirs(os.path.join(pkg, 'img'), exist_ok=True)
    s = getattr(official, 'series', {}) or {}
    done = []
    texts = {}   # 12/3: 그림에 쓴 글을 img_text.json에 남긴다 — elements.img_text가 '그림 정보를 글로도'(네이버 검색 블로그 224296857688)를 본다
    def _rec(fn, f, *a, **k):
        flat = lambda v: [v] if isinstance(v, str) else [t for x in v for t in flat(x)] if isinstance(v, (list, tuple)) else []
        texts[os.path.basename(f)] = flat(list(a)) + flat([v for kk, v in k.items() if kk in ('sub', 'note')])   # 출처(src) 칸은 뺀다
        json.dump(texts, open(os.path.join(pkg, 'img_text.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        return fn(f, *a, **k)
    class _B:   # blogimg.bignum·table을 부를 때 글을 적어 두고 그대로 넘긴다
        bignum = staticmethod(lambda f, *a, **k: _rec(blogimg.bignum, f, *a, **k))
        table = staticmethod(lambda f, *a, **k: _rec(blogimg.table, f, *a, **k))
        @staticmethod
        def card(f, *a, **k):   # 카드 글(꼬리표·이름·숫자·막대 칸·보조 줄)도 img_text.json에
            _rec(lambda *_a, **_k: None, f, *a, sub=[k.get('sub') or ''] + [f'{n} {x}' for n, _, x in k.get('parts', ())])
            return card(f, *a, **k)
    if s and isinstance(next(iter(s.values())), tuple) and len(next(iter(s.values()))) >= 7:   # DART 배당 해마다
        ys = sorted(y for y in s if s[y][0] not in (None, '-'))
        y = ys[-1]; part = s[y][3] != '사업보고서'
        # 12/3 첫 시험: 경쟁 글 그림 비교에서 표·선 둘 다 '못함'(bench.md) → 첫 본문 그림은 결론 숫자 하나(blogimg.bignum, 9/29 학습)로
        # 12/3 v2: 이 그림이 경쟁 그림보다 '못함' — "무엇을 합산한 금액인지 설명이 부족"(bench.md Gemini 판정) → 누적이면 분기 배당결정 값을 더한 꼴로 보인다
        qs = [(re.search(r'(\d)분기', x['title'])[1], re.search(r'보통주 ([\d,]+)원', x['snippets'][0])[1]) for x in official.docs
              if '배당결정' in x['title'] and f'{y}년' in x['title'] and re.search(r'(\d)분기', x['title']) and re.search(r'보통주 ([\d,]+)원', x['snippets'][0])]
        add = sorted(dict(qs).items())
        ok_sum = part and add and sum(int(v.replace(',', '')) for _, v in add) == int(str(s[y][0]).replace(',', ''))
        # 12/3 v3: 흰 바탕 결론 숫자도 '못함'("어두운 배경과 동전 이미지", "큰 숫자만 보여 맥락이 덜 선명") → 어두운 카드 + 사물 그림 + 분기 값 막대(card)
        last = next((x for x in official.docs if '배당결정' in x['title'] and add and f'{y}년 {add[-1][0]}분기' in x['title']), None)
        pay = last and re.search(r'지급 예정일 \d{4}-\d{2}-\d{2}\((\d+월 \d+일)\)', ' '.join(last['snippets']))
        _B.card(os.path.join(pkg, 'img', '01.png'), f'{y}년 {add[-1][0]}분기 배당' + (f' · 지급 예정일 {pay[1]}' if pay else '') if add else f'{y}년 배당',
                f'{name} {y}년 ' + (f'{add[0][0]}~{add[-1][0]}분기 1주 배당금 합계' if ok_sum else '1주 배당금' + (f'({s[y][6][5:7].lstrip("0")}월 말 기준일까지)' if part else '')),
                f'{s[y][0]}원', parts=[(f'{q}분기', int(v.replace(',', '')), f'{v}원') for q, v in add] if ok_sum else (),
                sub=None if ok_sum else f'{ys[0]}년 {s[ys[0]][0]}원', src='금융감독원 DART 정기보고서 · 배당결정 공시', scene='coins_calendar')
        rows = [[f'{y}년' + ('' if s[y][3] == '사업보고서' else f'({s[y][6][5:7].lstrip("0")}월까지)'), f'{s[y][0]}원', (f'{s[y][1]}%' if s[y][1] not in (None, '-') else '-')] for y in ys]
        tax = next((x for x in official.docs if x['kind'] == '계산' and '세후' in ' '.join(x['snippets'])), None)
        m = tax and re.search(r'1주 ([\d,]+)원 × 100주 = 세전 ([\d,]+)원 .*세금 합계 ([\d,]+)원 · 세후 ([\d,]+)원', ' '.join(tax['snippets']))
        if m:   # 12/3 재실행: 연도별 표가 경쟁 그림보다 '못함'(단순 텍스트 표) → 둘째 그림도 결론 숫자 하나(100주 세후)
            _B.card(os.path.join(pkg, 'img', '02.png'), '100주 기준 · 세금 15.4%', f'마지막 배당 1주 {m[1]}원 · 100주 세후', f'{m[4]}원',
                    parts=[('세후', int(m[4].replace(',', '')), f'{m[4]}원'), ('세금', int(m[3].replace(',', '')), f'{m[3]}원')], sub=f'세전 {m[2]}원',
                    src='DART 배당결정 공시 · 소득세법 제129조 · 지방세법 제103조의13', scene='wallet_coins', wide=True)
            done = ['01.png', '02.png']; return done
        _B.table(os.path.join(pkg, 'img', '02.png'), f'{name} 보통주 1주당 현금배당금', ['연도', '1주 배당금', '연결 배당성향'], rows,
                      note='마지막 해는 보고서 기준일까지 누적', src='금융감독원 DART 정기보고서 「배당에 관한 사항」')
        done = ['01.png', '02.png']
    elif s.get('last'):
        # 12/3 daily 시험(tf1203-1): 표 1장뿐이라 사진 2/3장(naverpost), 그 표는 경쟁 그림보다 '못함'(bench.md: "핵심 수치와 상승률이 크게") →
        # 01 결론 숫자(마지막 값·1년 변화), 02 원문 값 선 그래프. 값은 전부 공식 원문 문서(rm.index_series)에서.
        done = series_images(pkg, official, _rec, ['01.png', '02.png'])
    return done


def series_info(official):
    """rm.index_series가 만든 계산 문서·원문 문서 → (통계 이름, 출처, 계산 줄들, [(시점, 값)])."""
    d = next(x for x in official.docs if x['kind'] == '계산' and '최고·최근' in x['title'])
    nm = d['title'].split(' 최고·최근')[0]
    raw = next((x for x in official.docs if x['title'].startswith(nm + ' 원문 값')), None)
    src = re.search(r'원문 값\((.*)\)$', raw['title']).group(1) if raw else d['title']
    pts = []
    for l in ('\n'.join(raw['snippets']).split('\n') if raw else []):   # OfficialRM.add가 줄들을 한 조각으로 잇는다
        m = re.match(re.escape(nm) + r' (\d{4}-?\d{2}(?:-?\d{2})?) ([\d,.]+)$', l)
        if m: pts.append((m[1], float(m[2].replace(',', ''))))
    return nm, src, d['snippets'][0].split('\n')[1:] if '\n' in d['snippets'][0] else d['snippets'][1:], pts


def series_images(pkg, official, rec, names):
    """지수·가격지수 주제 그림: names[0] 결론 숫자(blogimg.bignum), names[1] 원문 값 선 그래프(blogimg.line), names[2:] 계산 줄 표(blogimg.table)."""
    import blogimg
    nm, src, lines, pts = series_info(official)
    s = official.series; ld, lv = s['last']
    yoy = next((l for l in lines if l.startswith('1년 전')), '')
    top = next((l for l in lines if l.startswith('기간 최고')), '')
    out = []
    lab = f'{nm} {ld}'
    rec(blogimg.bignum, os.path.join(pkg, 'img', names[0]), lab, f'{lv:,.2f}', sub=yoy or top, src=src); out.append(names[0])
    if len(names) > 1 and len(pts) >= 2:   # 눈금 202509 → 25.09(15개가 겹쳤다, 12/3 그림 확인)
        def _line(f, title, xs=None, ys=None, **k): return blogimg.line(f, title, xs, ys, **k)   # 눈금 날짜는 kwargs로 — 그림 글 기록(img_text)엔 제목만
        rec(_line, os.path.join(pkg, 'img', names[1]), f'{nm} 최근 {len(pts)}개 값', xs=[(p[0][2:4] + '.' + p[0][4:6]) if re.fullmatch(r'\d{6}', p[0]) else p[0] for p in pts], ys=[p[1] for p in pts],
            marks=[(len(pts) - 1, lv, f'{lv:,.2f}', 'red')], src=src); out.append(names[1])
    if len(names) > 2:
        rows = []
        for l in lines:
            m = re.match(r'(마지막 값|기간 최고|최고 뒤 가장 낮은 값|1년 전) (\S+) ([\d,.]+)(?: · (.*)| → (.*))?$', l)
            if m: rows.append([m[1], m[2], m[3], m[4] or m[5] or ''])
        if rows:
            rec(blogimg.table, os.path.join(pkg, 'img', names[2]), f'{nm} 원문 값으로 계산', ['항목', '시점', '값', '견줌'], rows, src=src); out.append(names[2])
    return out


def cover_icon(pkg, topic, num, sub, src):
    r = subprocess.run([PY, os.path.join(WORK, 'cafecover.py'), pkg, '--topic', topic, '--num', num, '--sub', sub, '--src', src],
                       capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=300)
    return r.returncode, (r.stdout + r.stderr)[-600:]


def cover(pkg, topic, num, sub, src):
    ill = illust(scene_for(' '.join([topic, num, sub])))   # 12/3: 아이콘 표지가 경쟁 대표 그림보다 '못함'·최근 10장 옆 '구별 안 됨' → 사물 그림(없으면 아이콘 그대로)
    if not ill: return cover_icon(pkg, topic, num, sub, src)
    # 사물 그림이 크면 보조 줄 자리가 없다(주제어 96px 아래로 줄면 cafecover가 거부) → 보조 줄은 출처 줄로 옮긴다
    r = subprocess.run([PY, os.path.join(WORK, 'cafecover.py'), pkg, '--topic', topic, '--num', num, '--sub', '', '--src', sub or src, '--photo', ill],
                       capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=300)
    if r.returncode: return cover_icon(pkg, topic, num, sub, src)   # 그래도 거부하면 아이콘 표지로
    return r.returncode, (r.stdout + r.stderr)[-600:]


def cover_review(pkg):
    """cafecover.py 머리말: cover_100.png·cover_board.png를 보고 두 줄을 적는다 — 사람 대신 Gemini 그림 읽기(STORM 밖)."""
    p100, pb = os.path.join(pkg, 'cover_100.png'), os.path.join(pkg, 'cover_board.png')
    a = llm('첫 그림은 100px로 줄인 카페 글 표지입니다. 읽히는 글자를 그대로 한 줄로 적으세요. 하나도 안 읽히면 "안 읽힘"이라고만 쓰세요.', 'cover-100', [p100]).strip().split('\n')[0]
    # 12/3 v3: cafecover.board()는 새 표지를 맨 오른쪽(빨간 테두리)에 놓는데 '왼쪽 첫 칸이 새 표지'라고 물어 남의 표지를 판정했다 → 그림 배치대로 묻는다
    b = llm('그림은 맨 오른쪽 빨간 테두리 칸이 새 표지이고 그 왼쪽이 최근 표지 10장입니다. 새 표지가 바탕색·그림으로 나머지와 구별되면 무엇으로 구별되는지 한 줄로, '
            '구별 안 되면 "구별 안 됨"이라고만 쓰세요.', 'cover-board', [pb]).strip().split('\n')[0]
    open(os.path.join(pkg, 'cover_review.md'), 'w', encoding='utf-8').write(
        f'# 표지 확인 {TODAY} (Gemini 그림 읽기 — work/gen/cafe/pack.py)\n100px 읽힘: {a}\n최근 10장 옆 구별: {b}\n')
    return a, b


# ───────── 경쟁 글(bench.md·compare.md) ─────────
def competitors(topic, query, related, n=5):
    # 조사 캐시(storm_research.json)의 관련 글엔 og_image·paras가 없을 수 있다(12/3 재실행에서 사진 비교 3장 모두 '못 받음') → 다시 읽는다
    out = [r if r.get('og_image') and r.get('paras') else (RMmod.blog_post(r['url']) or r) for r in related]
    seen = {r['url'] for r in out}
    for h in RMmod.naver_search(query or topic, 15):
        if len(out) >= n: break
        if 'blog.naver.com' in h['url'] and h['url'] not in seen:
            b = RMmod.blog_post(h['url'])
            if b and b['paras']: out.append(b); seen.add(h['url'])
    return out[:n]


def side_by_side(ours, theirs_url, path):
    """우리 그림과 경쟁 글 대표 그림을 나란히(비교 그림). 경쟁 그림은 bench_raw/(gitignore)에만."""
    from PIL import Image
    try:
        b = urllib.request.urlopen(urllib.request.Request(theirs_url, headers=RMmod.MUA), timeout=20).read()
        t = Image.open(io.BytesIO(b)).convert('RGB')
    except Exception:
        return False
    o = Image.open(ours).convert('RGB')
    h = 540; o = o.resize((int(o.width * h / o.height), h)); t = t.resize((int(t.width * h / t.height), h))
    c = Image.new('RGB', (o.width + t.width + 20, h), 'white'); c.paste(o, (0, 0)); c.paste(t, (o.width + 20, 0)); c.save(path)
    return True


def bench(d, pkg, comps, title, imgs):
    raw = os.path.join(d, 'bench_raw'); os.makedirs(raw, exist_ok=True)
    rows = [f"| {i + 1} | {c['title'][:40].replace('|', '/')} | {c['url']} | {c['date'] or '날짜 못 읽음'} · 확인 {TODAY} | {c.get('chars', '?'):,}자 · 사진 {c.get('imgs', '?')}장 |"
            for i, c in enumerate(comps)]
    desc = '\n'.join(f"#{i + 1} 제목: {c['title']} · {c.get('chars', '?')}자 · 사진 {c.get('imgs', '?')}장 · 첫 문단: {(c.get('paras') or [''])[0][:80]} · 끝 문단: {(c.get('paras') or [''])[-1][:80]}"
                     for i, c in enumerate(comps))
    t = llm('\n'.join([f'우리 카페 글 제목: {title}', '경쟁 블로그 글:', desc, '',
                       '우리 글이 경쟁 글에서 무엇을 따라 했는지 다섯 줄로 쓰세요. 줄마다 "항목 | 경쟁 번호(#n) | 따라 한 점" 꼴, 항목은 차례로 제목·표지·구성·사진·끝맺음. '
                       '경쟁 글에 없는 사실은 짓지 마세요.']), 'bench-follow')
    follow = []
    for it in ('제목', '표지', '구성', '사진', '끝맺음'):
        ln = next((l for l in t.split('\n') if it in l.split('|')[0]), '')
        c = [x.strip() for x in ln.strip('|- ').split('|')]
        follow.append(f"| {it} | {c[1] if len(c) > 1 and re.search(r'#?\d', c[1]) else '#1'} | {(c[2] if len(c) > 2 else '확인 안 함').replace('|', '/')} |")
    ph = []
    for k, f in enumerate(imgs):
        c = comps[k % len(comps)]
        p = os.path.join(raw, f'cmp_{k}.png')
        if not (c.get('og_image') and side_by_side(os.path.join(pkg, 'img', f), c['og_image'], p)):
            ph.append(f'| img/{f} | {k % len(comps) + 1} | (경쟁 그림 못 받음) | 비교 안 함 |'); continue
        j = llm('왼쪽은 우리 카페 글 그림, 오른쪽은 같은 주제 경쟁 글 대표 그림입니다. 정보 글 독자가 보기에 우리 그림이 오른쪽과 비교해 '
                '"나음", "같음", "못함" 중 하나로 첫 줄에 쓰고, 둘째 줄에 이유를 한 줄로 쓰세요.', 'bench-photo', [p]).strip().split('\n')
        v = next((x for x in ('나음', '같음', '못함') if x in j[0]), '못함')
        ph.append(f"| img/{f} | {k % len(comps) + 1} | bench_raw/cmp_{k}.png | {v} — {(j[1] if len(j) > 1 else '').strip()[:80]} (Gemini 그림 비교) |")
    open(os.path.join(d, 'bench.md'), 'w', encoding='utf-8').write('\n'.join([
        f'# 경쟁 글 (네이버 통합검색 1페이지 블로그, {TODAY} 확인 — 본문은 cache·bench_raw에만, 커밋 안 함)',
        '| # | 제목 | 주소 | 날짜 | 분량 |', '|---|---|---|---|---|', *rows, '',
        '# 따라 한 것', '| 항목 | 경쟁 # | 따라 한 점(LLM이 경쟁 글 요약을 보고 씀) |', '|---|---|---|', *follow, '',
        '# 사진 비교', '| 우리 사진 | 경쟁 # | 비교 그림 | 품질 판정 |', '|---|---|---|---|', *ph, '']))
    return rows


def compare(d, comps, art, premise):
    t = llm('\n'.join(['경쟁 글:', *[f"{i + 1}. {c['title']} — 첫 문단: {(c.get('paras') or [''])[0][:100]}" for i, c in enumerate(comps[:3])], '', '우리 글:', art[:1500], '',
                       '세 줄만 쓰세요(숫자 쓰지 말 것): "잘하는 것: …"(경쟁 글이), "따라갈 것: …", "다르게 할 것: …"(우리 글이).']), 'compare')
    ls = {k: next((l.split(':', 1)[1].strip() for l in t.split('\n') if l.strip().lstrip('-* ').startswith(k)), '확인 안 함') for k in ('잘하는 것', '따라갈 것', '다르게 할 것')}
    open(os.path.join(d, 'compare.md'), 'w', encoding='utf-8').write('\n'.join([
        f'# 경쟁 상위 3편 비교 {TODAY}', '| 순위 | 제목 | 주소 |', '|---|---|---|',
        *[f"| {i + 1} | {c['title'][:40].replace('|', '/')} | {c['url']} |" for i, c in enumerate(comps[:3])], '',
        *[f'- {k}: {v}' for k, v in ls.items()], '', f'전제: 가능 — {premise}', '']))


def understand(d, title, body):
    """naverpost.understand_block: 처음 보는 심사관 3명이 다시 말하기 → '판정: 통과'. 사람 대신 LLM 독자 3명 + 판정 1번(STORM 밖)."""
    readers = ['48세 직장인, 이 종목 300주', '57세 자영업자(지역가입자), 이 종목 2,000주', '66세 은퇴자, 주식 처음']
    say = []
    for r in readers:
        a = llm('\n'.join([f'당신은 {r}입니다. 경제 용어를 잘 모릅니다. 아래 카페 글을 처음 읽었습니다.', f'제목: {title}', body[:4000], '',
                           '세 줄로 답하세요. 1) 이 글이 말하는 것을 한 문장으로 2) 당신이라면 무엇을 하겠는지 3) 헷갈린 곳(없으면 없음)']), 'understand-reader')
        say.append((r, ' / '.join(l.strip() for l in a.split('\n') if l.strip())[:400]))
    j = llm('\n'.join(['글:', body[:4000], '', '독자 세 명의 다시 말하기:', *[f'- {r}: {s}' for r, s in say], '',
                       '세 독자가 글의 핵심을 맞게 다시 말했고, 아무도 글을 사라·팔라는 권유로 읽지 않았으면 마지막 줄에 [통과], 아니면 [미달]과 이유를 쓰세요.']), 'understand-judge')
    ok = '[통과]' in j and '[미달]' not in j
    open(os.path.join(d, 'understand.md'), 'w', encoding='utf-8').write('\n'.join([
        f'# 이해 시험 {TODAY} (LLM 독자 3명 + 판정 1번 — work/gen/cafe/pack.py, 사람 심사관 아님)',
        *[f'- {r}: {s}' for r, s in say], '', '판정 이유: ' + ' '.join(j.split('\n')[-3:])[:300], '',
        '판정: 통과' if ok else '판정: 미달']))
    return ok


# ───────── research.md ─────────
def research_md(d, item, official, convs, facts_path, kw, verify_rows, today=TODAY):
    srcs = {}
    for l in open(facts_path, encoding='utf-8'):
        for s, u in re.findall(r'\b(S\d+) (https?://\S+)', l): srcs.setdefault(s, u)
    dz = [l.rstrip('\n') for l in open(facts_path, encoding='utf-8').read().split('# 올리기 전 확인')[0].splitlines() if l.startswith('|')]
    qs = []
    for _, ts in convs:
        for t in ts:
            u = next((r['url'] for r in t['results'] if not r.get('official') and re.search(r'kin|cafe|blog', r['url'])), '')
            if u and len(qs) < 6: qs.append(f"- {t['q'][:90]} — 같은 물음이 나온 글 {u}")
    art = '\n'.join(t['a'] for _, ts in convs for t in ts)
    body, drop = ask_lines('\n'.join(['아래 조사 내용으로 다섯 칸을 채우세요. 칸 이름 줄은 "## 왜", "## 그래서", "## 누구라면", "## 함정", "## 한계" 그대로, 칸마다 1~3줄.',
                                       '왜: 숫자가 바뀐 이유가 원문에 있으면 그 이유, 없으면 "원문에 이유 없음". 그래서: 독자가 할 일(신청·확인, 투자 권유 아님). 누구라면: 2갈래 이상.',
                                       '함정: 놓치면 손해 보는 조건 1개 이상. 한계: 확인 못 한 것. ' + K.ADD_NUM, '', art[:5000]]), 'research-md', official)
    secs, cur = {}, None
    for l in body:
        m = re.match(r'#*\s*(왜|그래서|누구라면|함정|한계)\b', l)
        if m: cur = m.group(1); secs[cur] = []; continue
        if cur: secs[cur].append('- ' + l)
    vr = [r for r in verify_rows if r['판정'] != 'Supported']
    secs.setdefault('한계', []).extend([f"- 검증에서 뺀 문장 {len([r for r in vr if '뺌' in r['조치']])}개(SAFE·RARR, verify.json)", '- 숫자가 든 줄 중 공식 원문에 없는 것은 코드가 지웠다(pack.keep_checked)'])
    lines = [f"# 자료조사 — {item['topic']} ({today}, STORM 조사 단계 work/gen/cafe/storm.py)", '',
             '# 원문', *[f'- {s} {u}' for s, u in srcs.items()], f'- 검색수(work/kwvol.py {today}): ' + ' · '.join(kw), '',
             '# 질문', *qs, '']
    for h in ('왜', '그래서', '누구라면', '함정', '한계'):
        lines += [f'# {h}', *(secs.get(h) or ['- 없음']), '']
    lines += ['# 대조', '| 원문 | 원값 | 대본 값 | 출처 |', '|---|---|---|---|', *dz[2:], '']
    newest = next((h for h in RMmod.naver_search(item.get('query') or item['topic'], 5)), None)
    lines += ['# 올리기 전 확인', f'{today} 다시 열어 봄:', *[f'- {s} {u} — {_status(u)}' for s, u in srcs.items()],
              f'기준일: DART·공식 통계 원문 값은 각 보고서 결산 기준일·마지막 공표일 그대로({today} 조회)',
              '바뀐 것: 없음(조사한 날과 같은 날 확인)',
              f"새로 찾은 것: {newest['title'][:60] + ' ' + newest['url'] if newest else '없음'}", '']
    open(os.path.join(d, 'research.md'), 'w', encoding='utf-8').write('\n'.join(lines))
    return drop


def _status(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, headers=RMmod.MUA), timeout=15).status
    except Exception as e: return getattr(e, 'code', type(e).__name__)


def write_pkg(pkg, title, lead, cafe_secs, summary, imgs, board, slot, calc, src_line, basis):
    os.makedirs(pkg, exist_ok=True)
    summary = [s.lstrip('-•* ').strip() for s in summary if '한눈에 정리' not in s and s.strip('-•* ')]
    basis = basis.replace('DART ', '금융감독원 전자공시(DART) ', 1)   # readcheck '설명없음': 처음 나오는 DART를 풀어 쓴다
    parts = [lead] + cafe_secs + ['\n'.join(['## 한눈에 정리', '', *[f'- {s}' for s in summary], '', *([calc, ''] if calc else []),
                                              f'※ 기준일: {basis}. {DISCLAIM[2:]}', f'출처: {src_line}', AI_NOTE])]
    for f in os.listdir(pkg):
        if re.match(r'c\d\d\.txt$', f): os.remove(os.path.join(pkg, f))
    order = ['카페 발행 순서', '제목: title.txt', f'게시판: {board}', 'img/00.png']
    for i, p in enumerate(parts):
        open(os.path.join(pkg, f'c{i:02d}.txt'), 'w', encoding='utf-8').write(p.strip() + '\n')
        order.append(f'c{i:02d}.txt')
        if 1 <= i <= len(imgs): order.append(f'img/{imgs[i - 1]}')
    open(os.path.join(pkg, 'title.txt'), 'w', encoding='utf-8').write(title + '\n')
    open(os.path.join(pkg, 'slot.txt'), 'w', encoding='utf-8').write(slot + '\n')
    open(os.path.join(pkg, 'order.txt'), 'w', encoding='utf-8').write('\n'.join(order) + '\n')
    return '\n\n'.join(parts)


# ───────── 관문 지적으로 고치기 — Self-Refine(Madaan et al., NeurIPS 2023, arXiv 2303.17651 · 코드 github.com/madaan/self-refine, Apache-2.0) ─────────
# 방법만 따른다(원 프롬프트는 과제마다 영어 예시 묶음이라 옮기지 않음 — work/gen/selfrefine/SOURCE.txt):
#   §2 Algorithm 1: fb_t = M(p_fb‖x‖y_t) → stop(fb_t, t)이면 멈춤 → 아니면 y_t+1 = M(p_refine‖x‖y_0‖fb_0‖…‖y_t‖fb_t).
#   다른 점: fb_t를 모델이 아니라 기존 관문 코드(aitell·readcheck)가 낸다 — 걸린 말·문장 그대로라 '구체적 피드백'(§4 표 2: 감정 뒤집기 43.2 vs 일반 피드백 31.2),
#   stop = 그 관문 통과, 이전 회차 기록은 붙이지 않음. 되풀이 상한: 원문 §3.1 '최대 4회' 그대로.
#   고친 뒤 숫자는 다시 코드로 공식 원문과 대조 — 고치다 생긴 새 숫자 줄은 뺀다(SAFE 검증을 되살리는 장치, 원문에 없음).
REFINE = ('아래 카페 글 조각에서 검사기가 지적한 곳만 고치세요. 지적되지 않은 문장과 숫자는 그대로 두세요. 새 숫자·새 사실을 더하지 마세요. '
          '같은 사실을 두 번 쓰지 마세요. 말투는 우리 카페 지난 글처럼 "-요"와 "-습니다"를 절 안에서 고르게 섞고(한 절을 한 말투로만 쓰지 않기), 같은 어미가 세 문장 이어지지 않게 하세요. '
          '"## " 소제목 줄은 그대로 두고, 고친 조각 전체만 내놓으세요(설명 금지).')
# 12/3: 말투 줄을 '"-요"체 하나로' → 위처럼 바꿈. 근거: 최근 발행 카페 15편 88절 실측 — 절마다 합쇼체 0.00~0.60·해요체 0.33~1.00로 섞여 있고
#   samdivstorm1205는 c00이 '-요'만, c01·c03이 합쇼체만이라 절마다 말투가 바뀌었다(elements.register). '-요' 하나로 맞추라는 이 줄 탓인지는 확인 안 함
#   (어느 조각을 고쳤는지 run_log에 안 남음) — 발행 글 실측 쪽에 맞춘다.
REFINE_BLOG = ('아래 네이버 블로그 글 조각에서 검사기가 지적한 곳만 고치세요. 지적되지 않은 문장과 숫자는 그대로 두세요. 새 숫자·새 사실을 더하지 마세요. '
               '같은 사실을 두 번 쓰지 마세요. 말투는 평어체("-다")로만 쓰고 한 줄에 한 문장, 문장 사이는 빈 줄 하나. 같은 어미가 세 문장 이어지지 않게 하세요. '
               '"■ " 소제목 줄은 그대로 두고, 고친 조각 전체만 내놓으세요(설명 금지).')   # 블로그 꼴: research/jamwon1001/pkg b*.txt · 평어체는 사장님 결정(기억)


def refine(pkg, feedback, official, medium='cafe'):
    ok, n = official_nums(official), 0
    head = '■' if medium == 'blog' else '## '
    for f in sorted(os.listdir(pkg)):
        if not re.match(r'[bc]\d\d\.txt$', f): continue
        p = os.path.join(pkg, f); t = open(p, encoding='utf-8').read().strip()
        if re.match(r'(## |■ ?)한눈에 정리', t): continue
        new = re.sub(r'^```\w*\n?|\n?```$', '', llm('\n'.join([REFINE_BLOG if medium == 'blog' else REFINE, '', '검사기 지적:', feedback, '', '조각:', t]), 'Self-Refine').strip()).strip()
        keep = [l for l in new.split('\n') if not l.strip() or l.startswith(head) or V._nums(l) <= ok]
        if not t.startswith(head) and keep and keep[0].startswith(head): keep = keep[1:]   # 첫머리에 소제목을 새로 달지 않는다
        if t.startswith(head):   # 12/3 v2 블로그: 고친 판 맨 앞에 꾸밈 없는 제목 줄("삼성전자 2026년 배당 흐름")이 붙었다 — 소제목 앞의 문장 아닌 줄은 버리고 원래 소제목을 둔다
            while keep and not keep[0].startswith(head) and not re.search(r'[.!?다요]$', keep[0].strip()): keep = keep[1:]
            if not keep or not keep[0].startswith(head): keep = [t.split('\n', 1)[0]] + keep
        out = re.sub(r'\n{3,}', '\n\n', '\n'.join(keep)).strip()
        rest = set().union(set(), *[V._nums(open(os.path.join(pkg, g), encoding='utf-8').read()) for g in os.listdir(pkg) if g != f and re.match(r'[bc]\d\d\.txt$', g)])
        lost = (V._nums(t) & ok) - V._nums(out) - rest   # 12/3 v2 블로그: 고치기에서 2분기 374원이 빠져 '누계 5,347원'의 더한 값이 안 맞게 됐다 — 글 어디에도 안 남는 공식 원문 숫자를 잃은 조각만 그대로 둔다(12/3 v2 재실행: '4분기'의 4 때문에 자료 얘기 문장 지우기가 전부 되돌려졌다)
        if lost: print(f'   {f}: 고친 판이 원문 숫자 {sorted(lost)[:5]}를 잃어 되돌림'); continue
        if len(out) > 40 and out != t: open(p, 'w', encoding='utf-8').write(out + '\n'); n += 1
    return n


# ───────── 코드로 고치기(12/3 순돌이 지시 "LLM에 말로 시켜도 안 고쳐진 건 코드로") ─────────
# elements.py 검사(no_info·fact_repeat·closing_repeat·year_gap·cross_dup)가 잡는 것 가운데 글을 새로 짓지 않고 고칠 수 있는 것만:
#   자료 얘기 머리말 떼기·문장 지우기 / 해마다 값은 사실표 줄 그대로 목록 / 같은 숫자·같은 맺음 세 번째부터 숫자를 잃지 않는(글 다른 곳에 다 있는) 문장만 지우기 /
#   블로그가 카페와 겹치는 문장은 숫자 없으면 지우고, 숫자 있으면 한 문장만 다시 쓰게 해서(숫자 같고 겹침 0일 때만) 바꾼다.
#   첫머리(c00·b00)와 '한눈에 정리'는 지우지 않는다(자료 얘기 줄만 예외).
SENT = re.compile(r'(?<=[.!?])\s+')
LIST_HEAD = ('#', '■', '|', '-', '·', '•', '*', '※', '출처')


def _doc(pkg):
    import elements as EL
    D = []
    for f in sorted(f for f in os.listdir(pkg) if re.match(r'[bc]\d\d\.txt$', f)):
        t = open(os.path.join(pkg, f), encoding='utf-8').read().strip('\n')
        lines = [l if (not l.strip() or l.lstrip().startswith(LIST_HEAD) or EL.is_meta_line(l)) else [s for s in SENT.split(l.strip()) if s.strip()]
                 for l in t.split('\n')]
        D.append({'f': f, 'summ': bool(re.match(r'(## |■ ?)한눈에 정리', t.strip())), 'lead': not D, 'lines': lines})
    return D


def _save(pkg, D):
    for d in D:
        ls = [(' '.join(x for x in l if x) if isinstance(l, list) else l) for l in d['lines']]
        t = re.sub(r'\n{3,}', '\n\n', '\n'.join(l.rstrip() for l in ls if l is not None)).strip()
        open(os.path.join(pkg, d['f']), 'w', encoding='utf-8').write(t + '\n')


def _sents(D, body_only=True):
    """(문서, 줄, 문장 번호, 문장, 문단 번호) — 문단은 빈 줄로 나눈다."""
    pid = 0
    for di, d in enumerate(D):
        if body_only and d['summ']: continue
        pid += 1
        for li, l in enumerate(d['lines']):
            if isinstance(l, str):
                if not l.strip(): pid += 1
                continue
            for si, s in enumerate(l):
                if s is not None: yield di, li, si, s, pid


def _text(D, skip=None):
    return '\n'.join((' '.join(s for j, s in enumerate(l) if s is not None and (di, li, j) != skip) if isinstance(l, list) else (l or ''))
                     for di, d in enumerate(D) for li, l in enumerate(d['lines']))


def _drop(D, di, li, si): D[di]['lines'][li][si] = None


def code_fix(pkg, medium='cafe', cafe_pkg=None, official=None):
    import elements as EL
    log = []
    # ① 자료 얘기: 머리말("제공된 두 시점의 자료를 보면")만 떼고, 문장 전체가 자료 얘기면 지운다. '한눈에 정리' 줄도 본다.
    D = _doc(pkg)
    for d in D:
        for li, l in enumerate(d['lines']):
            if isinstance(l, str):
                if l.lstrip().startswith(('-', '·')) and (EL.NO_INFO.search(l) or EL.DATA_TALK.search(l) or EL.HEARSAY.search(l)):
                    d['lines'][li] = None; log.append('자료 얘기 줄 지움: ' + l.strip()[:50])
                continue
            for si, s in enumerate(l):
                s2 = EL.DATA_CLAUSE.sub('', s)
                if EL.NO_INFO.search(s2) or EL.DATA_TALK.search(s2) or EL.HEARSAY.search(s2): l[si] = None; log.append('자료 얘기 지움: ' + s[:50])
                elif s2 != s: l[si] = s2; log.append('자료 머리말 뗌: ' + s[:40])
    _save(pkg, D)
    # ② 해마다 값: 사이 해를 건너뛰면 본문의 해마다 문장을 지우고 사실표 해마다 줄을 목록으로 둔다(값·말 모두 facts.txt 그대로)
    Y = EL.yearly(pkg)
    if EL.year_gap(EL.load(pkg)):
        D = _doc(pkg); vals = {v.replace(',', '') for r in Y.values() for v in r if v}
        hit, at, want = [], None, set()
        for di, li, si, s, _ in list(_sents(D)):
            if D[di]['lead']: continue
            ys = {int(y) for y in re.findall(r'(?<!\d)(\d{4})년', s)}
            toks = {t.rstrip('원%p').replace(',', '') for t in EL.fact_tokens(s)}
            if ys and ys <= set(Y) and toks <= vals:
                hit.append(s); _drop(D, di, li, si); at = at or (di, li, si)
                if '배당성향' in s: want.add(1)
                if re.search(r'수익률|시가배당률', s): want.add(2)
        if at is None:   # 첫머리만 해를 말했으면 첫 본문 절 끝에 둔다
            di = next(i for i, d in enumerate(D) if not d['lead'] and not d['summ']); at = (di, len(D[di]['lines']), 0)
        if medium == 'blog':
            rows = ['사업보고서 기준 해마다 보통주 1주당 배당금'] + [f'· {y}년 1주당 {r[0]}원' + (f', 연결 배당성향 {r[1]}%' if 1 in want and r[1] else '') +
                                                       (f', 현금배당수익률 {r[2]}%' if 2 in want and r[2] else '') for y, r in sorted(Y.items())]
        else:
            rows = ['연도별 보통주 1주당 현금배당금(DART 사업보고서 기준)'] + [f'- {y}년 {r[0]}원' + (f' · 배당성향 {r[1]}%' if 1 in want and r[1] else '') +
                                                             (f' · 배당수익률 {r[2]}%' if 2 in want and r[2] else '') for y, r in sorted(Y.items())]
        di, li, si = at; L = D[di]['lines']   # 첫 해마다 문장 자리에 둔다 — 그 줄 앞 문장은 위, 뒤 문장은 아래로
        if li < len(L) and isinstance(L[li], list): L[li:li + 1] = [L[li][:si], '', *rows, '', L[li][si:]]
        else: L[li:li] = ['', *rows, '']
        _save(pkg, D); log.append(f'해마다 목록 {len(Y)}줄로 바꿈(지운 문장 {len(hit)})')
    # ③ 같은 숫자 세 번째 문단부터: 그 문장의 숫자가 글 다른 곳에 다 남아 있으면 지운다
    D = _doc(pkg); seen = {}
    for di, li, si, s, pid in list(_sents(D)):
        toks = EL.fact_tokens(s)
        third = [t for t in toks if pid not in seen.get(t, set()) and len(seen.get(t, set())) >= 2]
        if third and not D[di]['lead'] and V._nums(s) <= V._nums(_text(D, (di, li, si))):
            _drop(D, di, li, si); log.append(f'같은 숫자 {third[0]} 세 번째 지움: ' + s[:50])
            L = D[di]['lines'][li]   # 남은 문장에 원·% 값이 하나도 없고 숫자도 다른 데 다 있으면 그 사실을 되풀이하던 문단 — 같이 지운다(12/3 '4분기 배당이 포함된 연간 확정액으로 보면 안 됩니다' 홀로 남음)
            left = [(j, x) for j, x in enumerate(L) if x]
            if left and not any(EL.fact_tokens(x) for _, x in left) and all(V._nums(x) <= V._nums(_text(D, (di, li, j))) for j, x in left):
                for j, x in left: L[j] = None; log.append('그 문단 남은 문장도 지움: ' + x[:50])
            continue
        if third and not D[di]['lead']:   # 다른 숫자가 이 문장에만 있으면 지울 수 없다 → 되풀이한 값만 빼고 다시 쓰게 하고, 코드가 숫자를 맞춰 본다(12/3 v3 '4,601원을 기준으로 하면 100주 … 460,100원')
            want = V._nums(s) - set().union(*(V._nums(x) for x in third))
            for _ in range(3):
                c = llm('\n'.join([f'아래 문장에서 {", ".join(third)}라는 값을 빼고 같은 뜻으로 한 문장만 다시 쓰세요(앞 문단에서 이미 말한 값이라 "이 배당금"처럼 가리키면 됩니다). '
                                   '다른 숫자는 그대로 두고 새 숫자·새 사실은 넣지 마세요. 말투(-요/-습니다)도 그대로. 다시 쓴 문장만 내놓으세요.', '', '문장: ' + s]), 'fact-repeat').strip().strip('"').split('\n')[0].strip()
                if c and V._nums(c) == want and not EL.fact_tokens(c) & set(third):
                    D[di]['lines'][li][si] = c; log.append(f'같은 숫자 {third[0]} 빼고 다시 씀: ' + s[:40]); toks = EL.fact_tokens(c); break
        for t in toks: seen.setdefault(t, set()).add(pid)
    _save(pkg, D)
    # ⑧ 출처 줄 되풀이: 끝 메타에 '출처:' 줄이 있는데 본문 절에도 '출처:' 줄이 또 있으면 본문 쪽을 지운다(12/3 v3 checklist '공식 출처와 계산 기준' 아니오 — 인용이 c02 끝 '출처:' 줄)
    D = _doc(pkg)
    if any(isinstance(l, str) and l.strip().startswith('출처:') for d in D if d['summ'] for l in d['lines']):
        for d in D:
            if d['summ']: continue
            for li, l in enumerate(d['lines']):
                if isinstance(l, str) and l.strip().startswith('출처:'): d['lines'][li] = None; log.append('본문 출처 줄 되풀이 지움: ' + l.strip()[:40])
                elif isinstance(l, list) and len([x for x in l if x]) == 1 and next(x for x in l if x).strip().startswith('출처:'):
                    l[:] = [None] * len(l); log.append('본문 출처 줄 되풀이 지움: ' + ''.join(x for x in l if x)[:40])
        _save(pkg, D)
    # ⑨ 사실표 밖 주장: 직전 checklist(WritingBench·CheckEval)가 '사실 제한' 문항에서 인용한 문장 중 숫자 없는 것은 지운다(Self-Refine 4회에도 '남은 주주환원 재원은 …' 등이 되살아남)
    cj = os.path.join(pkg, 'checklist.json')
    if os.path.exists(cj):
        try: fails = json.load(open(cj, encoding='utf-8')).get('fail', [])
        except Exception: fails = []
        qs = [q for f in fails if f.startswith('[점검]') and '사실' in f.split('→')[0] for q in re.findall(r'"([^"]{8,})"', f)]
        quoted = [x.strip() for q in qs for x in SENT.split(q) if len(x.strip()) >= 8]
        if quoted:
            D = _doc(pkg)
            for di, li, si, s, _ in list(_sents(D)):
                if D[di]['lead'] or re.search(r'\d', s): continue
                if any(s.strip().rstrip('.') in x or x.rstrip('.') in s for x in quoted):
                    _drop(D, di, li, si); log.append('사실표 밖 주장 지움(checklist 인용): ' + s[:50])
            _save(pkg, D)
    # ⑩ 한 문장 숫자 5개 이상(readcheck '숫자과다'와 같은 셈): 숫자는 그대로 두고 여러 문장으로 나누게 하고 코드가 숫자·셈을 맞춰 본다. 안 되면 쉼표마다 목록 줄로(readcheck "표로 빼거나 문장을 나눈다")
    UNIT = re.compile(r'\d[\d,.]*\s*(?:%|원|만원|억원|배|명|건|년|월|일|%p)')
    D = _doc(pkg)
    for di, li, si, s, _ in list(_sents(D)):
        if D[di]['lead'] or len(UNIT.findall(s)) < 5: continue
        new = None
        for _ in range(3):
            c = llm('\n'.join(['아래 문장을 같은 뜻으로 2~3문장으로 나누세요. 한 문장에 숫자는 4개까지. 문장 끝맺음은 서로 다르게(-요와 -습니다를 섞어). 숫자는 하나도 빼거나 더하지 말고, 말투(-요/-습니다)는 그대로. 나눈 문장만 한 줄에 이어서 내놓으세요.', '', '문장: ' + s]),
                    'num-split').strip().strip('"').split('\n')[0].strip()
            parts = [x for x in SENT.split(c) if x.strip()]
            if c and V._nums(c) == V._nums(s) and len(parts) > 1 and all(len(UNIT.findall(x)) < 5 for x in parts) and len({x.rstrip('.!? ')[-2:] for x in parts}) > 1: new = parts; break   # 나눈 문장 맺음이 다 같으면 readcheck 어미반복
        if new: D[di]['lines'][li][si] = ' '.join(new); log.append('숫자 많은 문장 나눔: ' + s[:40])
        elif s.count(', ') >= 2:
            L = D[di]['lines']; row = L[li]
            L[li:li + 1] = [row[:si], *['- ' + x.strip().rstrip('.') for x in s.split(', ')], [x for x in row[si + 1:]]]
            log.append('숫자 많은 문장 목록으로: ' + s[:40]); _save(pkg, D); D = _doc(pkg); break
    _save(pkg, D)
    # ④ 같은 맺음 세 번째부터: 숫자 없는 문장만 지운다(숫자 든 문장은 Self-Refine 지적으로)
    D = _doc(pkg); cnt = {}
    for di, li, si, s, _ in list(_sents(D)):
        k = EL.closing_key(s)
        if not k: continue
        if cnt.get(k, 0) >= 2 and not D[di]['lead'] and V._nums(s) <= V._nums(_text(D, (di, li, si))):
            _drop(D, di, li, si); log.append(f'같은 맺음 ~{k} 세 번째 지움: ' + s[:50]); continue
        cnt[k] = cnt.get(k, 0) + 1
    _save(pkg, D)
    # ⑤ 블로그↔카페 12자 조각 겹침(elements.cross_dup 기준 그대로)
    if cafe_pkg and os.path.exists(os.path.join(cafe_pkg, 'order.txt')):
        cs = EL.shingles(EL.load(cafe_pkg)['body'])
        D = _doc(pkg)
        for d in D:
            for li, l in enumerate(d['lines']):
                items = [(None, l)] if isinstance(l, str) else list(enumerate(l))
                for si, s in items:
                    if not s or not s.strip() or EL.is_meta_line(s) or not (EL.shingles(s) & cs): continue
                    head = s.startswith('■')
                    if not head and not re.search(r'\d', s) and not d['lead']:
                        l[si] = None; log.append('카페와 겹친 문장 지움: ' + s[:50]); continue
                    new = None
                    for _ in range(3):
                        c = llm('\n'.join(['아래 블로그 문장을 같은 뜻·같은 숫자로 평어체("-다") 한 문장으로 다시 쓰세요. 같은 카페 글과 12글자 넘게 이어서 겹치는 말이 없도록 낱말과 순서를 바꾸세요. '
                                           '새 사실·새 숫자 금지. 다시 쓴 문장만 내놓으세요.' if not head else
                                           '아래 블로그 소제목을 같은 뜻으로 다시 쓰세요. 같은 카페 글 소제목과 12글자 넘게 이어서 겹치지 않게. "■ "로 시작하는 한 줄만 내놓으세요.',
                                           '', '문장: ' + s]), 'cross-dup').strip().strip('"').split('\n')[0].strip()
                        if c and V._nums(c) == V._nums(s) and not (EL.shingles(c) & cs) and (not head or c.startswith('■')): new = c; break
                    if new:
                        if si is None: d['lines'][li] = new
                        else: l[si] = new
                        log.append(f'카페와 겹친 문장 다시 씀: {s[:30]} → {new[:30]}')
                    elif not head and not d['lead'] and si is not None and V._nums(s) <= V._nums(_text(D, (D.index(d), li, si))):
                        l[si] = None; log.append('카페와 겹친 문장(못 바꿈) 지움: ' + s[:50])
        _save(pkg, D)
    # ⑥ 그림 글 숫자가 본문에 없으면(elements.img_text — 네이버 검색 블로그 224296857688 '그림 정보를 글로도') 그 숫자가 든 공식 원문 줄의 조각만
    #    그림 바로 앞 조각에 목록 한 줄로 둔다. 12/3 v2 카페: 그림 02 '세후 389,245원'·'세금 70,855원'이 본문에 없어 checklist가 끝까지 막았다.
    itf, odf = os.path.join(pkg, 'img_text.json'), os.path.join(pkg, 'order.txt')
    if official is not None and os.path.exists(itf) and os.path.exists(odf):
        order = [l.strip() for l in open(odf, encoding='utf-8').read().splitlines()]
        have = EL.nums(EL.load(pkg)['body']); D = _doc(pkg)
        src = [l for x in official.docs for l in '\n'.join(x['snippets']).split('\n')]
        for img, ts in json.load(open(itf, encoding='utf-8')).items():
            miss = set().union(set(), *[EL.nums(t) for t in ts]) - have
            if not miss or 'img/' + img not in order: continue
            part = next((o for o in reversed(order[:order.index('img/' + img)]) if re.match(r'[bc]\d\d\.txt$', o)), None)
            line = max(src, key=lambda l: len(EL.nums(l) & miss))
            segs = [re.sub(r'\(파이어맵 계산\)', '', g).strip() for g in line.split(' · ') if EL.nums(g) & miss]
            if not segs or not part: continue
            m = re.search(r'× ([\d,]+주)', line)
            row = ('· ' if medium == 'blog' else '- ') + (f'{m[1]} 기준 ' if m and m[1] not in ' '.join(segs) else '') + ' · '.join(segs)
            d = next(x for x in D if x['f'] == part)
            li = max(range(len(d['lines'])), key=lambda i: len(V._nums(' '.join(x for x in d['lines'][i] if x) if isinstance(d['lines'][i], list) else (d['lines'][i] or '')) & V._nums(line)))
            d['lines'][li + 1:li + 1] = ['', row]; have |= EL.nums(row); log.append(f'그림 {img} 숫자 본문에 둠: {row}')
        _save(pkg, D)
    # ⑦ 블로그 태그는 본문에 있는 말만(elements.tags) — 위에서 문장을 지우거나 다시 써 본문에서 빠진 태그는 뺀다
    if medium == 'blog' and os.path.exists(odf):
        P_ = EL.load(pkg); b = re.sub(r'\s+', '', P_['body'])
        keep = [t for t in P_['tags'] if re.sub(r'\s+', '', t) in b]
        if keep and len(keep) < len(P_['tags']):
            o = open(odf, encoding='utf-8').read()
            open(odf, 'w', encoding='utf-8').write(re.sub(r'(?m)^태그\s*[:：].*$', '태그: ' + ', '.join(keep), o))
            log.append(f'본문에서 빠진 태그 뺌: {sorted(set(P_["tags"]) - set(keep))}')
    return log


def restore(snap, pkg):
    """가장 나았던 판으로 되돌림 — 폴더째 지우면(rmtree) 다른 프로세스가 폴더를 열고 있을 때 WinError 32로 죽고 안이 빈다(12/3 v3). 안의 것만 바꾼다."""
    import shutil
    for n in os.listdir(pkg):
        q = os.path.join(pkg, n); shutil.rmtree(q) if os.path.isdir(q) else os.remove(q)
    shutil.copytree(snap, pkg, dirs_exist_ok=True)

# ───────── 결론 숫자 카드(어두운 바탕 + 주제 사물 그림) ─────────
# 12/3 v2 재실행: 흰 바탕 결론 숫자 그림(blogimg.bignum)·표지가 경쟁 글 대표 그림 3장 모두에 '못함'(bench.md Gemini —
#   "오른쪽은 어두운 배경과 동전 이미지로 배당 주제를 바로 보여 주고 핵심 금액도 강조", "대비와 이미지로 시선을 더 끈다").
# 경쟁 그림 3장(bench_raw/cmp_0~2) 모두 '주제 사물 3D 그림 + 큰 숫자 글자' 꼴 → 그대로 따라 한다:
#   사물 그림은 글자 없는 그림만 생성(숫자를 지어낼 틈이 없다), 숫자·글은 코드가 공식 원문 값으로 얹는다.
# 그림 생성: Gemini 이미지 모델은 무료 한도 0(12/3 429 'limit: 0') → Codex 앱 image_generation(ChatGPT 구독, codexllm.py와 같은 실행 파일).
# 색은 표지(cafecover.py 'navy' 판: 바탕 #0F1B3D · 글 #FFFFFF · 강조 #FFD43B · 보조 #A5B4D4) 그대로.
NAVY, WHITE, YEL, PALE = (15, 27, 61), (255, 255, 255), (255, 212, 59), (165, 180, 212)
ILL_DIR = os.path.join(HERE, 'cache', 'illust')   # 같은 장면은 다시 만들지 않는다(구독 한도)
ILL_STYLE = (' Glossy 3D render illustration, objects centered and filling about 80% of the frame, soft studio light, vivid colors.'
             ' Background: plain flat solid {bg}, completely uniform, no gradient, no floor, no shadow plane.'
             ' Absolutely no text, no letters, no numbers, no currency symbols, no logos, no brand names anywhere.')
ILL_SCENE = {   # 주제어 → 사물 장면(경쟁 그림에 실제로 나온 사물: 동전 더미·달력·지갑 — bench_raw/cmp_0~2)
    'coins_calendar': 'Three stacks of shiny gold coins of increasing height with a small red spiral desk calendar (blank pages) behind them.',
    'wallet_coins': 'An open brown leather wallet with gold coins spilling out of it next to a small white receipt paper with only grey lines.',
    'coins_chart': 'Stacks of gold coins of increasing height from left to right with a simple rising arrow made of glass above them.',
    'house_coins': 'A small white house model with a blue roof standing next to stacks of gold coins.',
}


CARD_PAL = {   # cafecover.py PAL과 같은 색(바탕, 글, 숫자, 보조) + 그림 바탕 말
    'navy': (NAVY, WHITE, YEL, PALE, 'dark navy color #0F1B3D'),
    'yellow': ((255, 212, 59), (15, 27, 61), (15, 27, 61), (63, 58, 30), 'bright yellow color #FFD43B'),
}


def illust(scene, bg='dark navy color #0F1B3D'):
    """글자 없는 주제 사물 그림 PNG 경로(없으면 None — 부른 쪽이 그림 없이 그린다)."""
    import glob as _g, hashlib, shutil
    os.makedirs(ILL_DIR, exist_ok=True)
    prompt = ILL_SCENE[scene] + ILL_STYLE.replace('{bg}', bg)
    f = os.path.join(ILL_DIR, f"{scene}_{hashlib.md5(prompt.encode()).hexdigest()[:8]}.png")
    if os.path.exists(f): return f
    c = _g.glob(os.path.join(os.environ.get('LOCALAPPDATA', ''), 'OpenAI', 'Codex', 'bin', '*', 'codex.exe'))
    if not c: return None
    d = f[:-4] + '_work'; shutil.rmtree(d, True); os.makedirs(d)   # tempfile.mkdtemp 폴더는 3.12 ACL이 codex 샌드박스가 쓴 파일을 못 읽게 막는다(12/3 PermissionError)
    try:
        subprocess.run([max(c, key=os.path.getmtime), 'exec', '--skip-git-repo-check', '--sandbox', 'workspace-write', '--ephemeral', '-C', d, '-'],
                       input='Use your image generation tool to create one square image and save it in the current directory as out.png. Image: ' + prompt,
                       capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=900, cwd=d)
        if os.path.exists(os.path.join(d, 'out.png')): shutil.copy(os.path.join(d, 'out.png'), f); return f
    except Exception as e:
        print('  그림 생성 실패', type(e).__name__, str(e)[:200])
    finally:
        shutil.rmtree(d, True)
    return None


def scene_for(text):
    if re.search(r'부동산|아파트|집값|전세|월세', text): return 'house_coins'
    if re.search(r'세후|세금|실수령|입금', text): return 'wallet_coins'
    if re.search(r'지수|ETF|S&P|나스닥|코스피|상승', text): return 'coins_chart'
    return 'coins_calendar'


def big(d, xy, s, font, fill, bg):
    """큰 숫자: 그림자 + 테두리(경쟁 그림 3장 모두 숫자에 테두리·그림자 — bench_raw/cmp_0~2)."""
    sh = tuple(max(0, c - 40) for c in bg); o = max(4, font.size // 28)
    d.text((xy[0] + o, xy[1] + o), s, font=font, fill=sh, stroke_width=o, stroke_fill=sh)
    d.text(xy, s, font=font, fill=fill, stroke_width=max(2, o // 2), stroke_fill=(255, 255, 255) if sum(bg) < 300 else (15, 27, 61))


def card(path, tag, label, number, sub=None, parts=(), src=None, scene=None, wide=False, pal='navy', W=1080, H=720):
    """어두운 바탕 결론 숫자 카드: 위 알약 꼬리표·이름, 가운데 큰 숫자(폭 전체), 아래 왼쪽 나눔 막대·보조 줄, 아래 오른쪽 주제 사물 그림."""
    import blogimg
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    BGc, INKc, NUMc, SUBc, ill_bg = CARD_PAL[pal]
    im = Image.new('RGB', (W, H), BGc); pad = 64
    ill = illust(scene, ill_bg) if scene else None
    d = ImageDraw.Draw(im); y = pad
    tf = blogimg.F(30, True); tw = d.textlength(tag, font=tf)
    d.rounded_rectangle((pad, y, pad + tw + 48, y + 60), radius=30, fill=NUMc if pal == 'navy' else INKc); d.text((pad + 24, y + 11), tag, font=tf, fill=BGc); y += 92
    lf = blogimg.F(44, True)
    for ln in blogimg.wrap(label, lf, W - pad * 2): d.text((pad, y), ln, font=lf, fill=INKc); y += 60
    y += 10
    # 큰 숫자: 경쟁 그림처럼 굵은 제목 글꼴(BlackHanSans — cafecover 표지와 같은 글꼴), 폭 전체
    bh = os.path.join(WORK, 'video', 'public', 'fonts', 'BlackHanSans.ttf')
    NF = (lambda s: ImageFont.truetype(bh, s)) if os.path.exists(bh) else (lambda s: blogimg.F(s, True))
    size = 200
    while size > 60 and d.textlength(number, font=NF(size)) > W - pad * 2: size -= 6
    sz = int(H * 0.6); gx = W - sz - 16
    if ill and wide:   # 숫자를 폭 전체로 크게 — 그림은 숫자 줄 아래 남는 칸에(12/3 02 '못함': "오른쪽이 큰 숫자로 시선")
        ny = y + int(size * 1.12); sz = min(sz, H - ny - 6); gx = W - sz - 24
        g = Image.open(ill).convert('RGB').resize((sz, sz))
        m = Image.new('L', (sz, sz), 0); ImageDraw.Draw(m).ellipse((sz * 0.04, sz * 0.04, sz * 0.96, sz * 0.96), fill=255)
        im.paste(g, (gx, H - sz - 6), m.filter(ImageFilter.GaussianBlur(sz // 14))); d = ImageDraw.Draw(im)
        big(d, (pad, y), number, NF(size), NUMc, BGc); y = ny; tw_max = gx - pad - 8
    elif ill:   # 이름 줄 아래 오른쪽 그림(가장자리를 바탕색으로 흐려 이음). 숫자·막대는 그림 왼쪽 칸에만 — 12/3 시험: 글이 그림에 닿으면 '핵심 금액이 지갑 그림과 겹쳐 읽기 어렵다'(Gemini)
        g = Image.open(ill).convert('RGB').resize((sz, sz))
        m = Image.new('L', (sz, sz), 0); ImageDraw.Draw(m).ellipse((sz * 0.04, sz * 0.04, sz * 0.96, sz * 0.96), fill=255)
        im.paste(g, (gx, max(y - 10, H - sz - 30)), m.filter(ImageFilter.GaussianBlur(sz // 14)))
        d = ImageDraw.Draw(im)
    if not (ill and wide):
        tw_max = (gx - pad - 8) if ill else W - pad * 2
        while size > 60 and d.textlength(number, font=NF(size)) > tw_max: size -= 6
        big(d, (pad, y), number, NF(size), NUMc, BGc); y += int(size * 1.12)
    if parts:   # 값 비율대로 칸을 나눈 막대 + 칸 이름·값
        tot = sum(v for _, v, _ in parts) or 1; x = pad; cols = [(120, 160, 240), PALE, YEL, (255, 140, 90)] if pal == 'navy' else [(29, 78, 216), (194, 65, 12), (15, 27, 61), (63, 58, 30)]
        for i, (nm, v, txt) in enumerate(parts):
            w = max(8, int(tw_max * v / tot)) if i < len(parts) - 1 else pad + tw_max - x
            d.rectangle((x, y, x + w - 3, y + 30), fill=cols[i % len(cols)]); x += w
        y += 46; sf = blogimg.F(30, True); x = pad
        for i, (nm, _, txt) in enumerate(parts):   # 칸 이름·값은 한 덩어리로(줄을 넘길 때 값만 떨어지지 않게)
            s = ('  ·  ' if i else '') + f'{nm} {txt}'
            if x + d.textlength(s, font=sf) > pad + tw_max: x = pad; y += 42; s = s.lstrip(' ·')
            d.text((x, y), s, font=sf, fill=INKc); x += d.textlength(s, font=sf)
        y += 44
    if sub:
        sf = blogimg.F(30)
        for ln in blogimg.wrap(sub, sf, tw_max): d.text((pad, y + 4), ln, font=sf, fill=SUBc); y += 42
    if src: d.text((pad, H - 44), src, font=blogimg.F(20), fill=SUBc)
    im.save(path); return path
