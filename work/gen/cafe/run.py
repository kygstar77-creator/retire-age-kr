# 카페 정보글 생성기 — 주제 한 줄 → 묶음. STORM(§3.1~3.4·다듬기) + SAFE·RARR 검증 + AgentWrite 순차 작성.
#   py -3.12 work/gen/cafe/run.py --topic "삼성전자 배당금" --item samdiv_storm1205 --slot "2026-12-05 07" --dart 00126380 --name 삼성전자 --from 2018
#   [--us SCHD] [--query 검색어] [--board 배당주] [--out work/gen/cafe/out]
# 단계 순서: engine.py run() 390·401·419·439행(조사 → 개요 → 글 → 다듬기) 뒤에 검증(verify.py) → 묶음(pack.py) → 관문(gates.py).
# 단계마다 out/<item>/raw/*.json에 남기고, 다시 돌리면 남은 단계만 한다(plan.py cached와 같은 방식).
# 묶음은 work/research가 아니라 out/<item>/pkg — 발행 회차·같은 날 검사(aitell._day_pkgs: slots.json의 research/<글>)가 줍지 않게(시험 묶음).
import argparse, json, os, re, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE); sys.path.insert(0, WORK)
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
import llm as L
import storm, storm_ko as K, verify as V, pack as P, gates as G
import omnithink as OT, checklist as CL, elements as EL, feedback as FB


# 12/3 v2 손 읽기: 제목 "…, 세후 얼마?"인데 첫 문단에 세후 값이 없었다(깨진 약속) — 제목이 약속하는 답은 첫 문단에 있는 것만(elements meta_lead와 같은 뜻)
TITLE_PROMISE = '제목이 묻거나 약속하는 답(숫자·결론)은 아래 첫 문단에 이미 있는 것만 쓴다. 첫 문단:\n'


def cached(d, name, make):
    f = os.path.join(d, 'raw', name)
    if os.path.exists(f): return json.load(open(f, encoding='utf-8'))
    v = make(); json.dump(v, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); return v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--topic', required=True); ap.add_argument('--item', required=True); ap.add_argument('--slot', required=True)
    ap.add_argument('--query'); ap.add_argument('--board', default='배당주'); ap.add_argument('--out', default=os.path.join(HERE, 'out'))
    ap.add_argument('--dart'); ap.add_argument('--name'); ap.add_argument('--from', dest='first', type=int, default=2018); ap.add_argument('--us')
    ap.add_argument('--calc', default='https://firemap.kr/dividend?utm_source=cafe&utm_medium=post&utm_campaign={item}')
    a = ap.parse_args()
    t0 = time.time(); d = os.path.join(a.out, a.item); pkg = os.path.join(d, 'pkg'); os.makedirs(os.path.join(d, 'raw'), exist_ok=True)
    item = {'topic': a.topic, 'query': a.query or a.topic}
    if a.dart: item['dart'] = (a.dart, a.name or a.topic.split()[0], a.first)
    if a.us: item['us'] = a.us
    print('① 조사(STORM §3.1·3.2)'); official, convs, related = storm.research(item, d)
    if not official.docs: raise SystemExit('공식 원문 사실표가 비었다 — 멈춤(사실·숫자는 공식 원문에서만)')
    arm, inst = FB.O.instruction_for('cafe_post', a.item)   # optimize(OPRO+Thompson)가 고른 지시문 — 실측은 feedback.py가 되먹인다
    try:   # 옛 담당 장점(CUTOVER D16·D17): 형식 4종·제목 끝맺음을 Thompson으로 — 실패하면 예외만 찍고 지시문은 그대로
        (os.path.dirname(HERE) in sys.path or sys.path.append(os.path.dirname(HERE))); inst = (inst or '') + __import__('legacy.variants', fromlist=['x']).cafe_text(a.item)
    except Exception as e: print('   legacy.variants 예외:', repr(e)[:200])
    print('   지시문(optimize cafe_post)', arm[:8], repr(inst[:80]))
    print('   관점', len(convs), '· 대화', sum(len(t) for _, t in convs), '턴 · 공식 문서', len(official.docs))
    facts = storm.fill_facts(item, d); print('   사실표', facts)
    print('② 개요(§3.3)'); draft_o, outl = cached(d, 'outline.json', lambda: list(K.outline(a.topic, convs)))
    print('②-2 개요 넓히기(OmniThink)'); outl = cached(d, 'cafe_outline.json', lambda: OT.run(a.topic, official, outl, d, 'cafe')[0])
    tab = K.info_table(convs)
    for doc in official.docs:   # 공식 문서는 대화에 안 나왔어도 정보표에 넣는다(retrieve가 '계산' 문서를 늘 앞에 둔다)
        if not any(x['url'] == doc['url'] and x['title'] == doc['title'] for x in tab): tab.append(doc)
    mid = K.mid(a.topic)   # 12/17 사장님 '원론 금지·중급 이상만'(RULES.md 5-1): 용어 설명 금지·첫 문단 결과 숫자·기준일·가정·반례·조건부 결론 + 주제별(배당·부동산·주식) 요구
    print('③ 절 쓰기(§3.4 + AgentWrite 순차)'); secs = cached(d, 'sections.json', lambda: K.write_sections(a.topic, outl, tab, '\n'.join(x for x in (inst, mid) if x)))
    print('④ 다듬기(첫머리)'); lead, _ = cached(d, 'polish.json', lambda: list(K.polish(a.topic, secs, extra='\n'.join(x for x in (EL.REQ['meta_lead'], inst, mid) if x))))
    print('⑤ 검증(SAFE·RARR)')
    cafe_secs = P.sections_to_cafe(secs)[:4]
    full = K.remove_citations(lead) + '\n\n' + '\n\n'.join(cafe_secs)
    vf = os.path.join(d, 'verify.json')
    def do_verify():
        txt, rows = V.verify(full, official, vf); return {'text': txt, 'rows': rows}
    vv = cached(d, 'verified.json', do_verify)
    parts = [p.strip() for p in vv['text'].split('\n## ')]
    lead_v, secs_v = parts[0], ['## ' + p for p in parts[1:] if len(p.split('\n', 1)) > 1 and len(p.split('\n', 1)[1].strip()) > 40]
    print('   사실', len(vv['rows']), '· 뺌·고침', sum(1 for r in vv['rows'] if r['조치'] not in ('유지',)))
    print('⑥ 묶음')
    body = vv['text']
    title_c, _ = P.ask_lines('\n'.join([f'주제: {a.topic}', '글:', body[:3000], '',
                                        '네이버 카페 정보글 제목 후보 5개를 한 줄에 하나씩. 30자 이내, 물음표는 0~1개, 숫자는 글에 있는 값만, 숫자는 한 제목에 하나까지("3분기"의 3도 숫자). 과장·단정(무조건·반드시·확정) 금지.', TITLE_PROMISE + lead_v[:600]] + ([inst] if inst else [])), 'title', official)
    # 12/3 첫 시험: '실수령'이 든 제목을 editgate.calc_check가 연봉 계산기 주제로 읽었다 → 배당 계산기 말고 다른 계산기 꼴은 거른다
    import editgate
    other = [pt for pt, ph in editgate.CALC if ph != 'dividend']
    import readcheck   # 12/3 v2: '삼성전자 3분기 배당금 4,601원'(숫자 2개)이 readcheck 제목 규칙에 끝까지 걸렸다 — 후보를 고를 때 같은 함수로 거른다
    ok_t = lambda t: len(t) <= 30 and not any(re.search(pt, t) for pt in other) and not readcheck.title_check(t)
    title = next((t.strip('"\' ') for t in title_c if ok_t(t.strip('"\' '))), None)
    if not title:   # 12/17 dry(pair1217-VrAdu8): 후보 5개가 다 'S&P500·나스닥100'(이름 속 숫자 2개)이라 주제 그대로로 떨어졌고, 주제도 readcheck '숫자 2개'에 걸렸다 → 걸린 이유를 주고 한 번 더 받는다
        why = '; '.join(f'{t.strip()} → ' + ', '.join(readcheck.title_check(t.strip('"\' ')) or ['30자 넘음 또는 다른 계산기 주제']) for t in title_c[:5])
        title_c2, _ = P.ask_lines('\n'.join([f'주제: {a.topic}', '첫 문단:', lead_v[:600], '', '아래 제목 후보가 모두 규칙에 걸렸습니다: ' + why,
                                             '규칙을 지킨 네이버 카페 정보글 제목 5개를 한 줄에 하나씩. 30자 이내, 숫자는 한 제목에 하나까지(이름 속 "500"·"100"도 숫자로 센다 — 이름은 하나만 쓰거나 숫자 없는 말로), 쉼표 1개까지, "~다"로 끝내지 않기.',
                                             TITLE_PROMISE + lead_v[:600]]), 'title-retry', official)
        title = next((t.strip('"\' ') for t in title_c2 if ok_t(t.strip('"\' '))), a.topic)
    summ, sdrop = P.ask_lines('\n'.join(['글:', body, '', '글 끝 "한눈에 정리" 4~6줄. 줄마다 한 가지, 글에 있는 사실만. ' + K.ADD_NUM]), 'summary', official, 6)
    summ = [l for l in summ if not (EL.NO_INFO.search(l) or EL.HEARSAY.search(l))]   # 12/3 v2: '한눈에 정리'는 Self-Refine이 건너뛰어 '모은 정보에 없습니다' 줄이 끝까지 남았다 — 같은 검사로 뺀다
    imgs = P.images(pkg, official, item.get('dart', ('', a.topic))[1])
    s = getattr(official, 'series', {}) or {}
    # 12/17 사장님 '출처로 지저분하게 쓰지 마': 끝 한 줄 '기준일 <숫자의 기준 날짜> · 출처 <기관 이름>'(pack.footer). 옛 '공식 통계 <오늘> 조회'는
    #   숫자 날짜가 아니라 checklist '사실표 범위' 아니오(12/17 dry pair1217-VrAdu8 '※ 기준일: 공식 통계 2026-12-17 조회')
    basis = P.basis_day(official, s, bool(item.get('dart')))
    src_line = P.dart_src(item['dart'][1], official) if item.get('dart') and s else P.src_names(official)
    # 12/3 v10: checklist '공식 출처와 계산 기준을 명시하는가 → 아니오'(출처 줄만 있고 세후 값의 계산 기준이 없음) → 사실표 계산 줄의 세율 그대로 한 줄
    tx = next((x for x in official.docs if x['kind'] == '계산' and '세후' in ' '.join(x['snippets'])), None)
    tr = tx and re.search(r'× ([\d,]+주) = 세전 .*?소득세 ([\d.]+%)', ' '.join(tx['snippets']))
    method = f'{tr[1]} 세후 금액은 세전(1주 배당금 × {tr[1]})에서 소득세 {tr[2]}와 지방소득세를 뺀 값(소득세법 제129조 · 지방세법 제103조의13, 파이어맵 계산)' if tr else ''
    P.write_pkg(pkg, title, lead_v, secs_v, summ, imgs, a.board, a.slot, (a.calc.format(item=a.item) if any(re.search(pt, title) for pt, ph in editgate.CALC if ph == 'dividend') else ''), src_line, basis, method)
    print('   코드로 고치기', len(P.code_fix(pkg, 'cafe', official=official)), '곳')   # 자료 얘기·해마다 목록·같은 숫자/맺음 세 번째(pack.code_fix)
    # 표지: 주제어 = 주제 앞 두 낱말, 숫자 줄 = 마지막 해 1주 배당금(공식 원문 값)
    w = a.topic.split()
    num = (f"{max(s)}년 1주 {s[max(s)][0]}원" + ('' if str(s[max(s)][6]).endswith('12-31') else ' 누적') if item.get('dart') and s else '')
    ld = P.last_decision(official)   # 12/3 v5: 표지 숫자 줄 "2026년 1주 5,347원 누적"이 경쟁 표지보다 3번 다 못함, "1주 4,601원"(마지막 배당결정 한 번 값)은 3번 중 2번 나음 → 마지막 배당결정 값
    if item.get('dart') and ld: num = f'{ld[1]}분기 1주 {ld[2]}원'
    # 12/3 v2: 제목 '3분기 배당금 4,601원'인데 표지는 '2026년 1주 5,347원'(9/30까지 누적) — 제목에 공식 원문 숫자가 있으면 표지 숫자 줄도 제목에서 주제어만 뺀 그 말로 맞춘다
    tnum = ' '.join(x for x in title.split() if x not in w).strip()
    # 12/3 v5: 제목 "4분기 배당금과 일정, 공시에서 확인할 내용"의 "4"만 보고 숫자 줄로 썼다(경쟁 표지 비교 못함) → 원·% 값이 든 말일 때만
    # 12/3 v6: 제목 말 "주당 4,601원은?"이 띠 표지에서 경쟁 비교 0/3, 같은 값 "1주 4,601원"은 3/3 나음 → 제목 숫자가 마지막 배당결정 값과 같으면 그대로 둔다
    if EL.fact_tokens(tnum) and V._nums(tnum) <= P.official_nums(official) and not (ld and ld[2] in tnum): num = tnum
    # 12/17: 주석대로 '앞 두 낱말'만 — 주제 전체('노도강/아파트값, 2021년 꼭대기의 몇 %까지 왔을까')를 넣어 cafecover가 '주제어 줄 가로 넘침(1683px)'으로
    #   거부했고 cover_meta.json이 없어 editgate.cover_check에 걸렸다. 중급 주제(12/17 tfbuild MID_TOPICS)는 모두 길어서 매번 같은 일이 난다
    if not num: num = P.cover_num(official)   # 12/17 dry: 제목에 숫자 없는 글은 숫자 줄이 비었다 → 그림 01과 같은 원문 계산 값
    cw = [re.sub(r'[,.?!·:]+$', '', x) for x in w[:2]]
    rc, msg = P.cover(pkg, '/'.join([cw[0], cw[1] if len(cw) > 1 else cw[0]]), num, '금융감독원 DART 원문 그대로' if item.get('dart') else '', 'DART' if item.get('dart') else '', '' if item.get('dart') else P.cover_sub(official))
    if rc and '숫자 줄 가로 넘침' in msg and num:   # 12/17 dry: 제목 '환율 -9.4%, 두 지수 원화 손익은 어땠을까?' 전체가 숫자 줄로 가서 거부 → 숫자 낱말과 그 앞 낱말만
        tk = num.split(); i = next((k for k, x in enumerate(tk) if re.search(r'\d(?:%|원|달러|배)$', x)), next((k for k, x in enumerate(tk) if re.search(r'\d', x)), 0))   # 값 낱말('+2.6%')과 그 앞 이름
        num = re.sub(r'[,.?!]+$', '', ' '.join(tk[max(0, i - 1):i + 1]))
        rc, msg = P.cover(pkg, '/'.join([cw[0], cw[1] if len(cw) > 1 else cw[0]]), num, '금융감독원 DART 원문 그대로' if item.get('dart') else '', 'DART' if item.get('dart') else '', '' if item.get('dart') else P.cover_sub(official))
    print('   표지', rc, msg.strip().splitlines()[-1] if msg.strip() else '')
    if rc == 0: print('   표지 확인', P.cover_review(pkg))
    comps = P.competitors(a.topic, item['query'], related)
    P.bench(d, pkg, comps, title, ['00.png'] + imgs)
    prem = next((l for l in official.docs[-1]['snippets'][0].split('\n')[1:3]), '공식 원문 값으로만 썼다')
    P.compare(d, comps, body, f'공식 원문 값만 씀(facts.txt · {prem[:60]})')
    P.research_md(d, item, official, convs, facts, P.kwvol(a.topic), vv['rows'])
    P.understand(d, title, open(os.path.join(pkg, 'c00.txt'), encoding='utf-8').read() + '\n'.join(
        open(os.path.join(pkg, f), encoding='utf-8').read() for f in sorted(os.listdir(pkg)) if f[:1] == 'c' and f.endswith('.txt') and f != 'c00.txt'))
    print('⑦ 관문(기존 코드 그대로)')
    def gates_all(scored=False, rounds=None):   # 기존 관문(gates.py) + WritingBench·CheckEval 점검(checklist.py — 요소표 코드 검사 포함). 1~10점 채점은 처음·끝만
        r = G.run(pkg); cl = CL.run(pkg, a.topic, official, scored=scored, rounds=rounds); return r + [('checklist', cl['fail'])]
    res = gates_all(True)
    for name, bad in res: print(('   통과 ' if not bad else '   걸림 ') + name + ('' if not bad else ' — ' + ' / '.join(str(b)[:160] for b in bad)))
    import aitell, shutil
    def bad_n(r):   # 비교 기준: 걸린 관문 수, 같으면 AI 티 점수 + readcheck 지적 줄 수(aitell 걸림은 말 한 줄이라 줄 수만으론 나아짐이 안 보임)
        return (sum(1 for n, b in r if b and n.startswith(('aitell', 'readcheck', 'checklist'))),
                aitell.score(aitell.pkg_text(pkg)[0])[0] + sum(len(b) for n, b in r if n.startswith(('readcheck', 'checklist'))))
    best = (bad_n(res), res); snap = os.path.join(d, 'raw', 'pkg_best'); shutil.rmtree(snap, True); shutil.copytree(pkg, snap)
    rnd_n = [0]
    for rnd in range(4):   # Self-Refine(§3.1 최대 4회)(pack.refine) — 글로 고칠 수 있는 관문(aitell·readcheck·checklist)만. 사진·조사 칸 걸림은 그대로 보고
        fb = [str(b) for name, bad in res if name.startswith(('aitell', 'readcheck', 'checklist')) for b in bad]
        if not fb: break
        hits = aitell.score(aitell.pkg_text(pkg)[0])[1]; rnd_n[0] += 1
        print(f'⑧ 고치기 {rnd + 1}회(Self-Refine) 지적 {len(fb) + len(hits)} · 고친 조각', P.refine(pkg, '\n'.join(fb + [str(h) for h in hits]), official),
              '· 코드로 고치기', len(P.code_fix(pkg, 'cafe', official=official, bases=(snap,))))
        res = gates_all(rounds=1)   # 12/17: 고치기 중간 판정은 checklist 1번(고정 질문 목록 checklist_q.json 전부) — 통과는 아래 끝 판정(3번)으로만 정한다
        for name, bad in res: print(('   통과 ' if not bad else '   걸림 ') + name + ('' if not bad else ' — ' + ' / '.join(str(b)[:160] for b in bad)))
        if bad_n(res) < best[0]: best = (bad_n(res), res); shutil.rmtree(snap, True); shutil.copytree(pkg, snap)
    if bad_n(res) > best[0]:   # 고치다 나빠지면(12/3: AI 티 13.8 → 20.5) 가장 나았던 판으로 되돌린다 — 원문에 없는 장치
        print('   가장 나았던 판으로 되돌림'); P.restore(snap, pkg); res = gates_all(True)
    elif rnd_n[0]:   # 12/17: 고친 판이 중간 판정(1번)으로 나았어도 통과·실패는 checklist 3번 판정으로 다시 정한다(운으로 통과한 판을 막음)
        res = gates_all(True); print('   끝 판정(checklist 3번): ' + ', '.join(n for n, b in res if b) if any(b for _, b in res) else '   끝 판정(checklist 3번): 모두 통과')
    # 12/17 순돌이: 고친 뒤 최종 글 점수(되먹임 extra checklist_mean)는 위 끝 판정에서 함께 낸다(scored=True) — 따로 CL.run을 한 번 더 돌리면 checklist 3번 판정이 통째로 거듭됐다(sam16 끝 단계 약 15분)
    print(f'관문 {len(res)}개 중 걸림 {sum(1 for _, b in res if b)} · LLM 호출 {len(L.CALLS)} · claude 막힘: {L._DEAD[:1] or "없음"} · {round(time.time() - t0)}초')
    P.save_base(pkg, sum(1 for _, b in res if b), a.item + ' 카페')   # 12/4: 관문을 더 많이 통과한 판을 다음 달리기의 기준판으로(pack.keep_backed)
    json.dump({'gates': res, 'calls': L.CALLS, 'arm': arm}, open(os.path.join(d, 'raw', 'run_log.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__': main()
