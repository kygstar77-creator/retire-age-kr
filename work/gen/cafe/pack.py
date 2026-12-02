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
    if s and isinstance(next(iter(s.values())), tuple) and len(next(iter(s.values()))) >= 7:   # DART 배당 해마다
        ys = sorted(y for y in s if s[y][0] not in (None, '-'))
        y = ys[-1]; part = s[y][3] != '사업보고서'
        # 12/3 첫 시험: 경쟁 글 그림 비교에서 표·선 둘 다 '못함'(bench.md) → 첫 본문 그림은 결론 숫자 하나(blogimg.bignum, 9/29 학습)로
        blogimg.bignum(os.path.join(pkg, 'img', '01.png'), f'{name} {y}년 1주 배당금' + (f'({s[y][6][5:7].lstrip("0")}월 말 기준일까지)' if part else ''),
                       f'{s[y][0]}원', sub=f'{ys[0]}년 {s[ys[0]][0]}원', src='금융감독원 DART 정기보고서')
        rows = [[f'{y}년' + ('' if s[y][3] == '사업보고서' else f'({s[y][6][5:7].lstrip("0")}월까지)'), f'{s[y][0]}원', (f'{s[y][1]}%' if s[y][1] not in (None, '-') else '-')] for y in ys]
        tax = next((x for x in official.docs if x['kind'] == '계산' and '세후' in ' '.join(x['snippets'])), None)
        m = tax and re.search(r'1주 ([\d,]+)원 × 100주 = 세전 ([\d,]+)원 .*세금 합계 ([\d,]+)원 · 세후 ([\d,]+)원', ' '.join(tax['snippets']))
        if m:   # 12/3 재실행: 연도별 표가 경쟁 그림보다 '못함'(단순 텍스트 표) → 둘째 그림도 결론 숫자 하나(100주 세후)
            blogimg.bignum(os.path.join(pkg, 'img', '02.png'), f'마지막 배당 1주 {m[1]}원 · 100주 세후', f'{m[4]}원',
                           sub=f'세전 {m[2]}원 − 세금 15.4% {m[3]}원', src='DART 배당결정 공시 · 소득세법 제129조 · 지방세법 제103조의13')
            done = ['01.png', '02.png']; return done
        blogimg.table(os.path.join(pkg, 'img', '02.png'), f'{name} 보통주 1주당 현금배당금', ['연도', '1주 배당금', '연결 배당성향'], rows,
                      note='마지막 해는 보고서 기준일까지 누적', src='금융감독원 DART 정기보고서 「배당에 관한 사항」')
        done = ['01.png', '02.png']
    elif s.get('last'):
        d = next(x for x in official.docs if x['kind'] == '계산')
        rows = [[l.split(' ', 2)[0], l] for l in d['snippets'][0].split('\n')[1:]]
        blogimg.table(os.path.join(pkg, 'img', '01.png'), name, ['항목', '값'], [[a, b[len(a):].strip()] for a, b in rows], src=d['title'])
        done = ['01.png']
    return done


def cover(pkg, topic, num, sub, src):
    r = subprocess.run([PY, os.path.join(WORK, 'cafecover.py'), pkg, '--topic', topic, '--num', num, '--sub', sub, '--src', src],
                       capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=300)
    return r.returncode, (r.stdout + r.stderr)[-600:]


def cover_review(pkg):
    """cafecover.py 머리말: cover_100.png·cover_board.png를 보고 두 줄을 적는다 — 사람 대신 Gemini 그림 읽기(STORM 밖)."""
    p100, pb = os.path.join(pkg, 'cover_100.png'), os.path.join(pkg, 'cover_board.png')
    a = llm('첫 그림은 100px로 줄인 카페 글 표지입니다. 읽히는 글자를 그대로 한 줄로 적으세요. 하나도 안 읽히면 "안 읽힘"이라고만 쓰세요.', 'cover-100', [p100]).strip().split('\n')[0]
    b = llm('그림은 왼쪽 첫 칸이 새 표지이고 나머지가 최근 표지 10장입니다. 새 표지가 바탕색·그림으로 나머지와 구별되면 무엇으로 구별되는지 한 줄로, '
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
                                              f'※ 기준일: {basis}. {DISCLAIM[2:]}', f'출처: {src_line}'])]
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
          '같은 사실을 두 번 쓰지 마세요. 말투는 "-요"체 하나로 맞추고, 같은 어미가 세 문장 이어지지 않게 하세요. "## " 소제목 줄은 그대로 두고, 고친 조각 전체만 내놓으세요(설명 금지).')


def refine(pkg, feedback, official):
    ok, n = official_nums(official), 0
    for f in sorted(os.listdir(pkg)):
        if not re.match(r'c\d\d\.txt$', f): continue
        p = os.path.join(pkg, f); t = open(p, encoding='utf-8').read().strip()
        if t.startswith('## 한눈에 정리'): continue
        new = re.sub(r'^```\w*\n?|\n?```$', '', llm('\n'.join([REFINE, '', '검사기 지적:', feedback, '', '조각:', t]), 'Self-Refine').strip()).strip()
        keep = [l for l in new.split('\n') if not l.strip() or l.startswith('## ') or V._nums(l) <= ok]
        if not t.startswith('## ') and keep and keep[0].startswith('## '): keep = keep[1:]   # 첫머리(c00)에 소제목을 새로 달지 않는다
        out = re.sub(r'\n{3,}', '\n\n', '\n'.join(keep)).strip()
        if len(out) > 40 and out != t: open(p, 'w', encoding='utf-8').write(out + '\n'); n += 1
    return n
