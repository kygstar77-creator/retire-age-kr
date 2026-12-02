# 발행 글 실측 → optimize(OPRO + Thompson, work/gen/optimize.py) 되먹임. 카페 = cafe_post, 블로그 = blog_post.
#   py -3.12 work/gen/cafe/feedback.py            → 잇기(link) → 모으기(record) → 판정(decide) → 실측 줄 채우기(prescreen)·없으면 OPRO step
#   py -3.12 work/gen/cafe/feedback.py --dry      → 모은 값만 보여 주고 상태 파일은 안 건드림
# optimize.py는 다른 직원이 고치는 중이라 이 파일에서 갈래만 덧붙인다(O.TASKS·O.EXEMPLARS setdefault) — optimize.py는 고치지 않는다.
# 모으는 것(전부 공개·로그인 없음, 이미 저장소에 있는 길):
#   카페: ArticleListV2dot1(optimize._cafe_list·cafestudy.articles와 같은 주소) readCount=점수, commentCount·likeItCount=extra.
#         사흘 지난 글만(cafestudy.FRESH_MS). 카페 인기글 지표가 조회·댓글·좋아요(카페 도움말 21851·5064).
#   블로그: m.blog.naver.com/api/blogs/<id>/post-list — sympathyCnt=점수, commentCnt=extra, readCount는 null(12/3 실측: 공개 안 됨).
#         색인 여부는 work/perf_log.json(perf.py quoted_found) 최근 값을 extra로. 글별 조회수·검색 유입은 로그인 통계에만 있어 못 모은다.
# 점수 변환은 optimize.observations의 카페 꼴(log(값) ÷ 기준 글들 log 중앙값)을 그대로 쓰고, 기준 글 = 같은 매체 사흘 지난 글 전부.
#   새 숫자 문턱은 없다(판정은 optimize.decide의 P_SWITCH·P_DROP 그대로).
import json, os, re, sys, time, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.dirname(HERE); WORK = os.path.dirname(GEN)
sys.path.insert(0, WORK)
if GEN not in sys.path: sys.path.append(GEN)
import optimize as O
BLOGID = 'kygstar7777'   # perf.py BLOGID
CLUB = '31789001'        # optimize._cafe_list·perf.py CLUBID


def register():
    O.TASKS.setdefault('blog_post', dict(
        what='블로그 글 지시문(gen/cafe/blog.py 절 쓰기·첫머리·제목 프롬프트 끝에 덧붙임)',
        score='블로그 글 공감 수(post-list sympathyCnt), 올린 지 사흘 지난 글만 — 글별 조회·유입은 공개 안 됨(로그인 통계뿐)',
        buckets=O.INF, instruction_pos='Q_end'))
    O.EXEMPLARS.setdefault('blog_post', exemplars_blog)


def _get(u, ref):
    return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X)', 'Referer': ref}), timeout=20).read().decode('utf-8', 'ignore'))


def cafe_list(pages=10):
    import cafestudy
    out, now = {}, time.time() * 1000
    for pg in range(1, pages + 1):
        d = cafestudy.get(f'https://apis.naver.com/cafe-web/cafe2/ArticleListV2dot1.json?search.clubid={CLUB}&search.queryType=lastArticle&search.page={pg}&search.perPage=20')
        lst = (((d or {}).get('message') or {}).get('result') or {}).get('articleList') or []
        if not lst: break
        for a in lst:
            ts = a.get('writeDateTimestamp') or now
            out[str(a.get('articleId'))] = {'read': a.get('readCount') or 0, 'comment': a.get('commentCount') or 0, 'like': a.get('likeItCount') or 0,
                                            'title': a.get('subject') or '', 'mature': now - ts >= cafestudy.FRESH_MS}
    return out


def blog_list(pages=10):
    import cafestudy
    out, now = {}, time.time() * 1000
    for pg in range(1, pages + 1):
        try: d = _get(f'https://m.blog.naver.com/api/blogs/{BLOGID}/post-list?categoryNo=0&itemCount=30&page={pg}', f'https://m.blog.naver.com/{BLOGID}')
        except Exception: break
        items = (d.get('result') or {}).get('items') or []
        if not items: break
        for x in items:
            out[str(x['logNo'])] = {'sympathy': x.get('sympathyCnt') or 0, 'comment': x.get('commentCnt') or 0, 'title': x.get('titleWithInspectMessage') or '',
                                    'mature': now - (x.get('addDate') or now) >= cafestudy.FRESH_MS}
    return out


def indexed_by_title():
    f = os.path.join(WORK, 'perf_log.json')
    if not os.path.exists(f): return {}
    d = json.load(open(f, encoding='utf-8')); out = {}
    for day in sorted(d):
        for r in (d[day].get('blog') or []) + (d[day].get('recheck') or []):
            if r.get('indexed') is not None: out[r['title']] = (r['indexed'], day)
    return out


def _published_id(unit, medium):
    """out/<unit>/pkg(_blog)/published.txt 또는 research/<unit>/pkg/published.txt의 주소 → 글 번호."""
    pat = r'cafe\.naver\.com/firemap/(\d+)' if medium == 'cafe' else rf'blog\.naver\.com/{BLOGID}/(\d+)'
    for p in ([os.path.join(HERE, 'out', unit, 'pkg', 'published.txt'), os.path.join(WORK, 'research', unit, 'pkg', 'published.txt')] if medium == 'cafe' else
              [os.path.join(HERE, 'out', unit, 'pkg_blog', 'published.txt'), os.path.join(WORK, 'research', unit, 'pkg', 'published.txt')]):
        if os.path.exists(p):
            m = re.search(pat, open(p, encoding='utf-8').read())
            if m: return m.group(1)
    return None


def link_all(task, dry=False):
    medium = 'cafe' if task == 'cafe_post' else 'blog'
    S = O.load(task); n = 0
    for x in S['assign']:
        if not x.get('ext'):
            e = _published_id(x['unit'], medium)
            if e: x['ext'] = e; n += 1
    if n and not dry: O.save(task, S)
    return n


def _checklist_mean(unit, medium):
    f = os.path.join(HERE, 'out', unit, 'pkg' if medium == 'cafe' else 'pkg_blog', 'checklist.json')
    return json.load(open(f, encoding='utf-8')).get('mean') if os.path.exists(f) else None


def collect(task, dry=False):
    """배정된 편마다 실측을 record(점수 + extra). 기준 글(S['cafe_ref'] — observations가 읽는 칸)은 같은 매체 사흘 지난 글 전부."""
    medium = 'cafe' if task == 'cafe_post' else 'blog'
    S = O.load(task); got = []
    lst = cafe_list() if medium == 'cafe' else blog_list()
    idx = indexed_by_title() if medium == 'blog' else {}
    key = 'read' if medium == 'cafe' else 'sympathy'
    S['cafe_ref'] = [v[key] for v in lst.values() if v['mature']]   # blog_post도 이 칸 — observations()가 카페 꼴 분기에서 이 이름으로 읽는다
    S['ref_about'] = f'{medium} {key}, 사흘 지난 글 {len(S["cafe_ref"])}개'
    for x in S['assign']:
        r = lst.get(str(x.get('ext') or ''))
        if not r or not r['mature']: continue
        extra = {'comment': r['comment'], 'checklist_mean': _checklist_mean(x['unit'], medium)}
        if medium == 'cafe': extra['like'] = r['like']
        else: extra['indexed'] = idx.get(r['title'], (None, None))[0]
        if not dry: O.record(task, x['unit'], r[key], 'gen', S, **extra)
        got.append((x['unit'], r[key], extra))
    if not dry: O.save(task, S)
    return got, len(S['cafe_ref'])


def exemplars_blog():
    """OPRO few-shot = 우리 블로그 글 중 사흘 지난 글. 문제 = 그 제목의 블로그 글 쓰기, 결과 = 공감·댓글·색인."""
    idx = indexed_by_title()
    return [{'ep': k, 'question': f'Write our Naver blog post titled "{v["title"]}".',
             'outcome': f'Measured: {v["sympathy"]} likes, {v["comment"]} comments' + (f', indexed in Naver search: {idx[v["title"]][0]}' if v['title'] in idx else '') + '.',
             'score': v['sympathy']} for k, v in blog_list().items() if v['mature']]


def cycle(task, dry=False):
    """optimize.cycle과 같은 순서(collect → decide → prescreen → 비면 step), collect만 이 파일 것(extra를 지키려고 — O.collect는 extra 없이 갈아 끼운다)."""
    n = link_all(task, dry)
    got, nref = collect(task, dry)
    if dry: return {'linked': n, 'measured': got, 'ref': nref}
    msg = O.decide(task); S = O.load(task); new = None
    if S.get('reserve') and len(S['candidates']) < O.N_LIVE:
        O.prescreen(task, S, O.EXEMPLARS[task]()[:O.NUM_FEW_SHOT]); O.save(task, S)
    if not S['candidates'] and not S.get('reserve'):
        try: new = O.step(task)
        except SystemExit as e: new = str(e)
    return {'linked': n, 'measured': got, 'ref': nref, 'decide': msg, 'step': new and (new if isinstance(new, str) else new[3])}


register()

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    dry = '--dry' in sys.argv
    for t in ('cafe_post', 'blog_post'):
        print(t, json.dumps(cycle(t, dry), ensure_ascii=False, default=str)[:1500])
