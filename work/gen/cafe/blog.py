# 네이버 블로그 판 — 카페와 같은 조사(STORM)·공식 원문 사실표·검증(SAFE·RARR)을 쓰고, 글은 블로그 꼴로 새로 쓴다(같은 글을 블로그·카페에 올리지 않는다).
#   py -3.12 work/gen/cafe/blog.py --topic "삼성전자 배당금" --item samdivstorm1205 --dart 00126380 --name 삼성전자 --from 2018
# 발행하지 않는다(naverpost를 부르지 않음). 묶음은 out/<글>/pkg_blog.
# 블로그 꼴의 출처: 요소표 elements.E(제목 100자·태그 30개·태그는 글 요약·소제목·출처·AI 고지·카페와 겹침 0) + 지난 블로그 묶음(research/jamwon1001/pkg:
#   b00.txt…·'■ ' 소제목·한 줄 한 문장·평어체·order.txt '카테고리:'·'태그:'). 평어체·카페 링크 안 넣기는 사장님 결정(기억 9/20).
# 블로그는 9/23 뒤 새 글 무색인(research/STOP_blog, 기억 blog-noindex-since-0923) — 확인된 원인은 아직 없다. 여기서는 그 원인을 짐작해 고치지 않고,
#   확인된 사실(측정은 정상·검색 허용·robots·RSS·중복·AI 고지·제목 꼴·구조는 배제)만 요소표에 남긴다.
import argparse, json, os, re, shutil, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, WORK)
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import llm as L
from llm import llm
import storm, storm_ko as K, verify as V, pack as P, elements as EL, checklist as CL, omnithink as OT, feedback as FB

ADD_BLOG = ('네이버 블로그 글입니다. 말투는 평어체("-다")로만 쓰세요. 한 줄에 한 문장. 카페나 다른 글의 문장을 옮기지 말고 새로 쓰세요.')   # 근거: 위 머리말
DISCLAIM_B = '지난 기록을 정리한 정보 글이고, 특정 종목을 사거나 팔라는 뜻이 아니다.'   # pack.DISCLAIM 평어체
AI_NOTE_B = '자료 수집과 초안 작성에 생성형 AI를 함께 썼다.'   # 지난 블로그 고지 줄(research/*/pkg b*.txt 16편 '이 글은 자료 수집과 초안 작성에 생성형 AI를 함께 썼다.')에서 '이 글은'만 뺌(SELF_TALK)


def _blog(s): return s.replace('네이버 카페 정보글', '네이버 블로그 글').replace('네이버 카페', '네이버 블로그')


def cached(d, name, make):
    f = os.path.join(d, 'raw', name)
    if os.path.exists(f): return json.load(open(f, encoding='utf-8'))
    v = make(); json.dump(v, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); return v


def write_sections(topic, outl, tab, inst=''):
    """storm_ko.write_sections와 같은 순서(절마다 검색 → WriteSection + AgentWrite 차례로), 프롬프트만 블로그 판."""
    secs, cur = [], None
    for ln in outl.split('\n'):
        if re.match(r'#\s', ln): cur = [ln[2:].strip(), []]; secs.append(cur)
        elif cur and ln.startswith('#'): cur[1].append(ln.lstrip('#').strip())
    out = []
    for title, subs in secs:
        if K.SKIP_SEC.match(title): continue
        pick = K.retrieve(tab, [title] + subs, K.D['retrieve_top_k'])
        info = K.limit_words(''.join(f'[{n + 1}]\n' + '\n'.join(tab[i]['snippets']) + '\n\n' for n, i in enumerate(pick)), K.S.WORDS['section_info'])
        k = K.KO['WriteSection']
        sec_outline = '\n'.join(['# ' + title] + ['## ' + s for s in subs])
        ins = '\n'.join([_blog(k['doc']), _blog(K.ADD_READER), K.ADD_NUM, ADD_BLOG, K.mid(topic)] + ([inst] if inst else []) +   # 12/17 원론 금지(RULES.md 5-1)
                        ['', k['info'] + info, k['topic'] + topic, k['section'] + sec_outline, k['output']])
        txt = llm(K.AGENTWRITE.replace('$INST$', ins).replace('$PLAN$', outl).replace('$TEXT$', '\n\n'.join(out) or '(아직 없음)')
                  .replace('$STEP$', f"'{title}' 절"), 'blog-WriteSection+AgentWrite')
        txt = K.clean_section(txt)
        txt = re.sub(r'\[(\d+)\]', lambda m: f'[{pick[int(m.group(1)) - 1] + 1}]' if 0 < int(m.group(1)) <= len(pick) else '', txt)
        if txt: out.append(txt)
    return out


def lead(topic, sections, inst=''):
    """storm_ko.polish의 WriteLeadSection 블로그 판 + 요소표 meta_lead 요구 줄(WritingBench C.6 '소개·개요만 내놓으면 실패')."""
    k = K.KO['WriteLeadSection']
    t = llm('\n'.join([_blog(k['doc']), _blog(K.ADD_READER), K.ADD_NUM, ADD_BLOG, EL.REQ['meta_lead'], K.mid(topic)] + ([inst] if inst else []) +   # 12/17 원론 금지(RULES.md 5-1)
                      ['', k['topic'] + topic, k['draft_page'] + '\n\n'.join(sections), k['lead_section']]), 'blog-WriteLeadSection')
    t = t.split('첫머리:')[-1].split('The lead section:')[-1]
    return '\n'.join(l for l in t.strip().split('\n') if not l.startswith('#')).strip()


def one_per_line(text):
    """블로그 꼴: 한 줄 한 문장, 문장 사이 빈 줄(jamwon1001 b*.txt)."""
    out = []
    for ln in text.split('\n'):
        ln = ln.strip()
        if not ln: continue
        if ln.startswith(('■', '|', '-')): out.append(ln); continue
        out += [s.strip() for s in re.split(r'(?<=[.!?])\s+', ln) if s.strip()]
    return '\n\n'.join(out)


def category(title, topic, us=None):
    """지난 블로그 묶음(order.txt '카테고리:') 중 제목 글자 두 개 묶음이 가장 많이 겹치는 10편의 다수결. 없으면 '경제지식'(가장 많이 쓴 경제 갈래, 46편)."""
    import glob, collections, rm as RMmod
    rows = []
    for o in glob.glob(os.path.join(EL.RESEARCH, '*', 'pkg', 'order.txt')):
        try:
            t = open(o, encoding='utf-8').read(); m = re.search(r'^카테고리\s*[:：]\s*(.+)$', t, re.M)
            tf = os.path.join(os.path.dirname(o), 'title.txt')
            if m and os.path.exists(tf):
                tt = open(tf, encoding='utf-8').read(); rows.append((RMmod.overlap(title + ' ' + topic, tt), m.group(1).strip(), tt))
        except Exception: pass
    if not us: rows = [r for r in rows if r[1] != '미국주식']   # 12/3 v2 손 읽기: 삼성전자 글이 '미국주식'으로 갔다(제목 낱말 겹침 다수결) — 미국 기호(--us) 없는 글은 미국주식에 안 넣는다
    # 12/3 b17: '삼성전자 배당금' 블로그가 '부동산'으로 갔다('입금·확인' 같은 낱말 겹침) → 주제 낱말(첫 낱말=종목명 빼고) 앞 두 자가 제목에 든 지난 글이 있으면 그 글들로만 다수결
    keys = [w[:2] for w in topic.split()[1:] if len(w) >= 2]
    same = [r for r in rows if any(k in r[2] for k in keys)]
    rows = [r[:2] for r in (same or rows)]
    top = [c for s, c in sorted(rows, reverse=True)[:10] if s > 0]
    return collections.Counter(top).most_common(1)[0][0] if top else '경제지식'


def kwvol(words):
    vol = {}
    for i in range(0, len(words), 5):
        try:
            r = subprocess.run([sys.executable, os.path.join(WORK, 'kwvol.py')] + [w.replace(' ', '') for w in words[i:i + 5]], capture_output=True, text=True,
                               encoding='utf-8', errors='replace', timeout=90)
            for m in re.finditer(r'^\s*([\d,]+)\s+\(PC.*?\)\s+(.+)$', r.stdout, re.M): vol[m.group(2).strip()] = int(m.group(1).replace(',', ''))
        except Exception: pass
    return vol


def tags(title, body, inst=''):
    """태그 = 글을 요약하는 말(HB 15425), 30개 이하(HB 15541). 후보는 LLM, 본문에 그대로 있는 말만 남기고 월 검색수(kwvol) 큰 순."""
    t = llm('\n'.join(['아래 네이버 블로그 글의 태그 후보를 한 줄에 하나씩 쓰세요. 글 내용을 요약하는 말만, 본문에 실제로 나오는 낱말이나 붙여 쓴 말로. 띄어쓰기 없이.',
                       '', '제목: ' + title, '글:', body[:4000]]), 'blog-tags')
    b = re.sub(r'\s+', '', body)
    cand = list(dict.fromkeys(re.sub(r'^[\s\-*•#\d.)]+', '', x).strip() for x in t.split('\n')))
    cand = [c for c in cand if 2 <= len(c) <= 20 and c in b]
    vol = kwvol(cand)
    return sorted(cand, key=lambda c: -vol.get(c, 0))[:30], vol


def images(pkg, official, name):
    """블로그 그림 — 카페와 다른 그림(같은 그림 재사용 = elements.img_reuse): 00 해마다 표, 01 마지막 배당 100주 세후 숫자. 그림 글은 img_text.json."""
    import blogimg
    os.makedirs(os.path.join(pkg, 'img'), exist_ok=True)
    s = getattr(official, 'series', {}) or {}; texts, done = {}, []
    if s and isinstance(next(iter(s.values())), tuple) and len(next(iter(s.values()))) >= 7:
        ys = sorted(y for y in s if s[y][0] not in (None, '-'))
        rows = [[f'{y}년' + ('' if s[y][3] == '사업보고서' else f'({s[y][6][5:7].lstrip("0")}월까지)'), f'{s[y][0]}원'] for y in ys]
        ttl = f'{name} 보통주 1주당 현금배당금'
        blogimg.table(os.path.join(pkg, 'img', '00.png'), ttl, ['연도', '1주 배당금'], rows, note='마지막 해는 보고서 기준일까지 누적', src='금융감독원 DART 정기보고서')
        texts['00.png'] = [ttl] + [x for r in rows for x in r]; done.append('00.png')
        tax = next((x for x in official.docs if x['kind'] == '계산' and '세후' in ' '.join(x['snippets'])), None)
        m = tax and re.search(r'1주 ([\d,]+)원 × 100주 = 세전 ([\d,]+)원 .*세금 합계 ([\d,]+)원 · 세후 ([\d,]+)원', ' '.join(tax['snippets']))
        if m:
            lab, num, sub = f'100주를 가졌다면 마지막 배당 세후', f'{m[4]}원', f'1주 {m[1]}원 · 세전 {m[2]}원에서 15.4% {m[3]}원'
            blogimg.bignum(os.path.join(pkg, 'img', '01.png'), lab, num, sub=sub, src='DART 배당결정 공시 · 소득세법 제129조 · 지방세법 제103조의13')
            texts['01.png'] = [lab, num, sub]; done.append('01.png')
            # 12/3: 블로그는 사진 4장이 naverpost 관문(need=4) — 03 세금 계산 순서(계산 문서 값 그대로)
            st = [(f'1주 {m[1]}원 × 100주', f'세전 {m[2]}원'), ('세금 15.4%(소득세 14% + 지방소득세는 소득세의 10%)', f'{m[3]}원'), ('세후', f'{m[4]}원')]
            blogimg.steps(os.path.join(pkg, 'img', '03.png'), '100주 배당 세금 계산 순서', st, src='소득세법 제129조 · 지방세법 제103조의13')
            texts['03.png'] = ['100주 배당 세금 계산 순서'] + [x for r in st for x in r]; done.append('03.png')
        if len(ys) >= 2:   # 02 해마다 1주 배당금 선 그래프(00 표와 같은 원문 값)
            blogimg.line(os.path.join(pkg, 'img', '02.png'), f'{name} 1주 배당금 흐름', [f'{y}' for y in ys],
                         [float(str(s[y][0]).replace(',', '')) for y in ys], marks=[(len(ys) - 1, float(str(s[ys[-1]][0]).replace(',', '')), f'{s[ys[-1]][0]}원', 'red')],
                         src='금융감독원 DART 정기보고서')
            texts['02.png'] = [f'{name} 1주 배당금 흐름']; done.append('02.png')
    elif s.get('last'):   # 지수·가격지수 주제: 결론 숫자·선 그래프·계산 표(pack.series_images) + 최고 대비 숫자
        def rec(fn, f, *a, **k):
            texts[os.path.basename(f)] = [x for x in a if isinstance(x, str)] + [v for kk, v in k.items() if kk in ('sub', 'note') and isinstance(v, str)]
            return fn(f, *a, **k)
        done = P.series_images(pkg, official, rec, ['00.png', '01.png', '02.png'])
        nm, src, lines, _ = P.series_info(official)
        top = next((l for l in lines if l.startswith('기간 최고')), '')
        mm = re.search(r'기간 최고 (\S+) ([\d,.]+) · 마지막 값은 최고 대비 ([+-][\d.]+%)', top)
        if mm:
            rec(blogimg.bignum, os.path.join(pkg, 'img', '03.png'), f'{nm} 기간 최고({mm[1]}) 대비 마지막 값', mm[3], sub=f'기간 최고 {mm[2]}', src=src); done.append('03.png')
    json.dump(texts, open(os.path.join(pkg, 'img_text.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return sorted(done)


def write_pkg(pkg, title, lead_t, secs, summary, imgs, cat, tg, src_line, basis, method=''):
    os.makedirs(pkg, exist_ok=True)
    for f in os.listdir(pkg):
        if re.match(r'b\d\d\.txt$', f): os.remove(os.path.join(pkg, f))
    def sec(t):
        lines = []
        for ln in t.split('\n'):
            if re.match(r'##\s', ln): lines.append('■ ' + ln[3:].strip())
            elif ln.strip(): lines.append(ln)
        return one_per_line('\n'.join(lines))
    summary = [s.lstrip('-•* ').strip() for s in summary if '한눈에 정리' not in s and s.strip('-•* ')]
    parts = [one_per_line(lead_t)] + [sec(s) for s in secs] + ['\n\n'.join(['■ 한눈에 정리', *summary]),
             '\n'.join([f'- 기준일: {basis}', *([f'- 계산: {method}'] if method else []), f'- 출처: {src_line}', f'- {DISCLAIM_B}', f'- {AI_NOTE_B}'])]
    # 12/3 블로그 v28: 끝 묶음(기준일·계산·출처·고지)을 Self-Refine·code_fix가 고쳐 '- (금융감독원 DART) · 삼성전자 · 법 제103조의13'처럼 망가졌다 → 원본을 두고 code_fix가 되돌린다
    try: json.dump({'f': f'b{len(parts) - 1:02d}.txt', 'text': parts[-1].strip() + '\n'}, open(os.path.join(os.path.dirname(os.path.abspath(pkg)), 'raw', 'blog_meta.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    except Exception as e: print('   blog_meta 저장 예외:', repr(e)[:120])
    order = ['블로그 발행 순서', '제목: title.txt', f'카테고리: {cat}', f'태그: {", ".join(tg)}']
    for i, p in enumerate(parts):
        open(os.path.join(pkg, f'b{i:02d}.txt'), 'w', encoding='utf-8').write(p.strip() + '\n'); order.append(f'b{i:02d}.txt')
        if 1 <= i <= len(imgs): order.append(f'img/{imgs[i - 1]}')
    open(os.path.join(pkg, 'title.txt'), 'w', encoding='utf-8').write(title + '\n')
    open(os.path.join(pkg, 'order.txt'), 'w', encoding='utf-8').write('\n'.join(order) + '\n')


def gates(pkg, cafe_pkg, topic, official, scored=False):   # scored: WritingBench 1~10점은 처음·끝만(run.py와 같음)
    """블로그에 맞는 기존 관문(readcheck·aitell·editgate) + checklist(WritingBench·인과·elements) + 카페와 겹침."""
    import aitell, editgate
    res = []
    r = subprocess.run([sys.executable, os.path.join(WORK, 'readcheck.py'), pkg], capture_output=True, text=True, encoding='utf-8', errors='replace')
    cr = os.path.join(pkg, 'check_read.txt')
    res.append(('readcheck', [l for l in open(cr, encoding='utf-8').read().splitlines() if l.strip() and not l.startswith('지적 없음')] if os.path.exists(cr) else []))
    ok, msg, _ = aitell.gate_pkg(pkg); res.append(('aitell.gate_pkg', [] if ok else [msg]))
    e_ok, why = editgate.check(pkg); res.append(('editgate.check', [] if e_ok is not False else [why]))
    res.append(('editgate.disclaim_check', editgate.disclaim_check(pkg)))
    cl = CL.run(pkg, topic, official, scored=scored); res.append(('checklist', cl['fail']))
    cd, v = EL.cross_dup(pkg, cafe_pkg) if cafe_pkg and os.path.exists(os.path.join(cafe_pkg, 'order.txt')) else ([], 0)
    res.append(('blog↔cafe', cd))
    return res, cl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topic', required=True); ap.add_argument('--item', required=True); ap.add_argument('--query')
    ap.add_argument('--out', default=os.path.join(HERE, 'out')); ap.add_argument('--cafe-pkg')
    ap.add_argument('--dart'); ap.add_argument('--name'); ap.add_argument('--from', dest='first', type=int, default=2018); ap.add_argument('--us')
    a = ap.parse_args()
    t0 = time.time(); d = os.path.join(a.out, a.item); pkg = os.path.join(d, 'pkg_blog'); os.makedirs(os.path.join(d, 'raw'), exist_ok=True)
    cafe_pkg = a.cafe_pkg or os.path.join(d, 'pkg')
    item = {'topic': a.topic, 'query': a.query or a.topic}
    if a.dart: item['dart'] = (a.dart, a.name or a.topic.split()[0], a.first)
    if a.us: item['us'] = a.us
    print('① 조사(카페와 같은 STORM 조사·공식 원문)'); official, convs, related = storm.research(item, d)
    if not official.docs: raise SystemExit('공식 원문 사실표가 비었다 — 멈춤')
    FB.register()
    arm, inst = FB.O.instruction_for('blog_post', a.item)
    print('   지시문(optimize blog_post)', arm[:8], repr(inst[:80]))
    _, outl = cached(d, 'outline.json', lambda: list(K.outline(a.topic, convs)))
    print('② 개요 넓히기(OmniThink)'); outl_b = cached(d, 'blog_outline.json', lambda: OT.run(a.topic, official, outl, d, 'blog')[0])
    tab = K.info_table(convs)
    for doc in official.docs:
        if not any(x['url'] == doc['url'] and x['title'] == doc['title'] for x in tab): tab.append(doc)
    print('③ 절 쓰기(블로그)'); secs = cached(d, 'blog_sections.json', lambda: write_sections(a.topic, outl_b, tab, inst))
    print('④ 첫머리'); lead_t = cached(d, 'blog_polish.json', lambda: lead(a.topic, secs, inst))
    print('⑤ 검증(SAFE·RARR)')
    blog_secs = P.sections_to_cafe(secs)[:4]
    full = K.remove_citations(lead_t) + '\n\n' + '\n\n'.join(blog_secs)
    vv = cached(d, 'blog_verified.json', lambda: dict(zip(('text', 'rows'), V.verify(full, official, os.path.join(d, 'verify_blog.json')))))
    parts = [p.strip() for p in vv['text'].split('\n## ')]
    lead_v, secs_v = parts[0], ['## ' + p for p in parts[1:] if len(p.split('\n', 1)) > 1 and len(p.split('\n', 1)[1].strip()) > 40]
    print('   사실', len(vv['rows']), '· 뺌·고침', sum(1 for r in vv['rows'] if r['조치'] != '유지'))
    print('⑥ 묶음')
    body = vv['text']
    tc, _ = P.ask_lines('\n'.join([f'주제: {a.topic}', '글:', body[:3000], '', '네이버 블로그 글 제목 후보 5개를 한 줄에 하나씩. 100자 이하(블로그 도움말 15514), '
                                   '같은 낱말 두 번 쓰지 않기, 숫자는 글에 있는 값만, 숫자는 한 제목에 하나까지("3분기"의 3도 숫자), 과장·단정 금지, 장식 기호 금지.', '제목이 묻거나 약속하는 답(숫자·결론)은 아래 첫 문단에 이미 있는 것만 쓴다. 첫 문단:\n' + lead_v[:600]] + ([inst] if inst else [])), 'blog-title', official)
    cafe_title = open(os.path.join(cafe_pkg, 'title.txt'), encoding='utf-8').read().strip() if os.path.exists(os.path.join(cafe_pkg, 'title.txt')) else ''
    import readcheck   # 12/3 v2: 제목 숫자 3개로 readcheck에 끝까지 걸렸다 — 고를 때 같은 함수로 거른다
    title = next((t.strip('"\' ') for t in tc if len(t) <= 100 and t.strip('"\' ') != cafe_title and not EL.DECOR.search(t) and not readcheck.title_check(t.strip('"\' '))), a.topic)
    summ, _ = P.ask_lines('\n'.join(['글:', body, '', '글 끝 "한눈에 정리" 4~6줄. 줄마다 한 가지, 글에 있는 사실만, 평어체("-다"). ' + K.ADD_NUM]), 'blog-summary', official, 6)
    summ = [l for l in summ if not (EL.NO_INFO.search(l) or EL.HEARSAY.search(l))]   # 12/3 v2: '한눈에 정리'는 Self-Refine이 건너뛰어 '모은 정보에 없습니다' 줄이 끝까지 남았다 — 같은 검사로 뺀다
    name = item.get('dart', ('', a.topic))[1]
    imgs = images(pkg, official, name)
    s = getattr(official, 'series', {}) or {}
    if item.get('dart') and s:
        y = max(s); basis = f"금융감독원 전자공시(DART) {s[y][3]}(결산 기준일 {s[y][6]}) {P.TODAY} 조회"
        src_line = P.dart_src(name, official)
    else:
        basis = f'공식 통계 {P.TODAY} 조회'; src_line = ' · '.join(sorted({x['title'].split('(')[-1].rstrip(')') for x in official.docs}))
    tg, vol = tags(title, body)
    cat = category(title, a.topic, a.us)
    # 12/3 카페 v10과 같은 이유(checklist '계산 기준 명시') — 사실표 계산 줄의 세율 그대로
    tx = next((x for x in official.docs if x['kind'] == '계산' and '세후' in ' '.join(x['snippets'])), None)
    tr = tx and re.search(r'× ([\d,]+주) = 세전 .*?소득세 ([\d.]+%)', ' '.join(tx['snippets']))
    method = f'{tr[1]} 세후 금액은 세전(1주 배당금 × {tr[1]})에서 소득세 {tr[2]}와 지방소득세를 뺀 값(소득세법 제129조 · 지방세법 제103조의13, 파이어맵 계산)' if tr else ''
    write_pkg(pkg, title, lead_v, secs_v, summ, imgs, cat, tg, src_line, basis, method)
    print('   코드로 고치기', len(P.code_fix(pkg, 'blog', cafe_pkg, official)), '곳')   # pack.code_fix — 카페와 겹친 문장까지
    print('   제목', title, '· 카테고리', cat, '· 태그', len(tg))
    print('⑦ 관문(블로그) + checklist + 카페와 겹침')
    def show(res):
        for n, b in res: print(('   통과 ' if not b else '   걸림 ') + n + ('' if not b else ' — ' + ' / '.join(str(x)[:160] for x in b[:6])))
    res, cl = gates(pkg, cafe_pkg, a.topic, official, True); show(res)
    bad = lambda r: sum(len(b) for _, b in r)
    best = (bad(res), res); snap = os.path.join(d, 'raw', 'pkg_blog_best'); shutil.rmtree(snap, True); shutil.copytree(pkg, snap)
    n_ref = 0
    for rnd in range(4):   # Self-Refine 최대 4회(pack.refine 블로그 판)
        fb = [str(x) for _, b in res for x in b]
        if not fb: break
        n_ref = rnd + 1
        print(f'⑧ 고치기 {rnd + 1}회 지적 {len(fb)} · 고친 조각', P.refine(pkg, '\n'.join(fb), official, 'blog'), '· 코드로 고치기', len(P.code_fix(pkg, 'blog', cafe_pkg, official, bases=(snap,))))
        res, cl = gates(pkg, cafe_pkg, a.topic, official); show(res)
        if bad(res) < best[0]: best = (bad(res), res); shutil.rmtree(snap, True); shutil.copytree(pkg, snap)
    if bad(res) > best[0]:
        print('   가장 나았던 판으로 되돌림'); P.restore(snap, pkg); res, cl = gates(pkg, cafe_pkg, a.topic, official)
    if n_ref: cl = CL.run(pkg, a.topic, official, scored=True)   # 고친 뒤 최종 글 점수(되먹임 extra checklist_mean)
    print(f'걸림 {sum(1 for _, b in res if b)}/{len(res)} · WritingBench 평균 {cl["mean"]} · LLM 호출 {len(L.CALLS)} · {round(time.time() - t0)}초')
    P.save_base(pkg, sum(1 for _, b in res if b), a.item + ' 블로그')   # 12/4: 관문을 더 많이 통과한 판을 다음 달리기의 기준판으로(pack.keep_backed)
    json.dump({'gates': res, 'calls': L.CALLS, 'arm': arm}, open(os.path.join(d, 'raw', 'blog_run_log.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__': main()
