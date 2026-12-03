# 조회수 높은 영상 학습 루프 ② — 경쟁 통계 후보 → optimize.py 변형으로 실측 시험 → 우리 채널 실측으로 확정(rules)·버림(rejected) (2026-12-03).
#   py -3.12 work/gen/craft/craftloop.py cycle [--max 40]   # outlier collect → stats → rules.json candidates → seed → settle (한 번 돈다)
#   py -3.12 work/gen/craft/craftloop.py seed               # 아직 시험 줄에 안 선 CRAFT 후보를 optimize 갈래로 세움
#   py -3.12 work/gen/craft/craftloop.py settle             # optimize 판정을 rules.json에 옮김
#   py -3.12 work/gen/craft/craftloop.py status
# 길(새 판정 규칙은 짓지 않는다 — 판정은 optimize.py 것을 그대로 쓴다):
#   1. outlier.py: 경쟁 위·아래 영상 차이가 유의한 특징 → rules.json candidates(CRAFT-*), 근거 수치와 check 칸(특징·방향·잘된 쪽 중앙값).
#   2. seed: 후보 문장을 optimize 갈래(롱폼 → longform_script, 쇼츠 → shorts_pick)의 지시문으로 add_arm 하고 reserve 맨 앞에 넣는다.
#      reserve → 실측 줄(candidates, N_LIVE=2)로 오르는 순서·Thompson 배정·판정은 optimize.prescreen/instruction_for/decide 그대로.
#      reserve 맨 앞인 이유: OPRO 제안은 근거가 없고, 이 후보는 경쟁 통계 근거가 있다(LOLA: 정보 있는 사전 판정이 적은 표본에서 대부분을 한다 — survey-improve 0절).
#   3. 실측: run.py가 이 지시문으로 만든 편을 retention.py가 공개 48시간 뒤 재고(learn/<편>.json left_at_30s) optimize.collect가 갈래에 붙인다.
#   4. settle: optimize.decide가 P(후보 > 현재) ≥ 0.9로 현재로 바꾼 갈래 → 그 후보를 rules로 올린다(plan.rules_text가 다음 편부터 프롬프트에 넣고,
#      scriptcheck.check가 check 칸을 관문으로 쓴다). P ≤ 0.1로 버린 갈래 → rejected로 옮긴다(근거와 함께, 다시 seed 안 함).
# RET-*(retention.py) 후보는 '어디서 빠졌나' 진단이지 지시문이 아니라서 seed하지 않는다.
import datetime, json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
CRAFT = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.dirname(CRAFT); WORK = os.path.dirname(GEN)
sys.path.insert(0, CRAFT); sys.path.insert(0, GEN); sys.path.insert(0, WORK)
import optimize as O
RULES = os.path.join(GEN, 'rules.json')
TASK_FOR = {'long': 'longform_script', 'shorts': 'shorts_pick'}
KST = datetime.timezone(datetime.timedelta(hours=9))


def now(): return datetime.datetime.now(KST).isoformat(timespec='minutes')


def _load(): return json.load(open(RULES, encoding='utf-8'))


def _save(R):
    R['updated'] = now(); tmp = RULES + '.tmp'
    json.dump(R, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(tmp, RULES)


def seed():
    R = _load(); done = []
    rejected = {r['id'] for r in R.get('rejected', [])}
    for c in R.get('candidates', []):
        if c.get('source') != 'gen/craft/outlier.py' or c.get('arm') or c['id'] in rejected or c.get('stale'): continue
        task = TASK_FOR[c.get('format', 'long')]
        if str(c.get('tag', '')).startswith('title_'):   # 12/3 legacy B4: 제목 꼴 후보는 제목 갈래로(점수 = 노출 클릭률). 쇼츠 제목 갈래는 없다 → 넣지 않음
            if c.get('format', 'long') != 'long': continue
            task = 'yt_title'
        S = O.load(task)
        a = O.add_arm(S, c['text'], S['step'], f"rules.json 후보 {c['id']} (gen/craft/outlier.py 경쟁 통계)")
        S.setdefault('reserve', [])
        if a not in S['candidates'] and a not in S['reserve'] and a != S.get('current'): S['reserve'].insert(0, a)
        O.save(task, S)
        c['arm'] = {'task': task, 'id': a, 'seeded': now()}; done.append((c['id'], task, a[:8]))
    if done: _save(R)
    return done


def settle():
    R = _load(); R.setdefault('rules', []); R.setdefault('rejected', []); moved = []
    for c in list(R.get('candidates', [])):
        arm = c.get('arm')
        if not arm: continue
        S = O.load(arm['task']); A = S['arms'].get(arm['id'])
        if not A: continue
        n = sum(1 for s in A['scores'] if s.get('source') == 'gen')
        post = O.posteriors(arm['task'], S); m, sd = post.get(arm['id'], (None, None))
        if A.get('dropped') is not None:
            c = dict(c, kind='rejected', rejected=now(), evidence=c.get('evidence', []) + [f"우리 실측 {n}편: optimize.decide P(후보>현재)={A['dropped']} ≤ {O.P_DROP} → 버림 ({arm['task']})"])
            R['candidates'].remove(next(x for x in R['candidates'] if x['id'] == c['id'])); R['rejected'].append(c); moved.append((c['id'], '버림'))
        elif S.get('current') == arm['id'] and n:
            r = {k: v for k, v in c.items() if k not in ('kind', 'stale')}
            r['evidence'] = [f"우리 실측 {n}편({arm['task']}): 사후 평균 {m:.3f}±{sd:.3f}, optimize.decide P(후보>이전 현재) ≥ {O.P_SWITCH} → 현재 지시문 ({now()[:10]})"] + c.get('evidence', [])
            r['promoted'] = now(); r['date'] = now()[:10]
            R['candidates'].remove(next(x for x in R['candidates'] if x['id'] == c['id'])); R['rules'].append(r); moved.append((c['id'], '확정'))
    if moved: _save(R)
    return moved


def status():
    R = _load()
    for c in R.get('candidates', []):
        if c.get('source') != 'gen/craft/outlier.py': continue
        arm = c.get('arm'); st = '줄 안 섬'
        if arm:
            S = O.load(arm['task']); A = S['arms'].get(arm['id'], {})
            where = '현재' if S.get('current') == arm['id'] else '실측 줄' if arm['id'] in S['candidates'] else 'reserve' if arm['id'] in S.get('reserve', []) else '?'
            st = f"{arm['task']} {arm['id'][:8]} {where} · 실측 {sum(1 for s in A.get('scores', []) if s.get('source') == 'gen')}편"
        print(f"{c['id']:28} {st:40} {c['text']}")
    print('확정(rules) 중 CRAFT:', [r['id'] for r in R.get('rules', []) if r.get('source') == 'gen/craft/outlier.py'], '· 버림:', [r['id'] for r in R.get('rejected', [])])


if __name__ == '__main__':
    a = sys.argv[1:]; cmd = a[0] if a else 'status'
    if cmd == 'cycle':
        import outlier
        outlier.collect(int(a[a.index('--max') + 1]) if '--max' in a else 40)
        outs = [outlier.stats(f) for f in ('long', 'shorts')]
        for o in outs: outlier.report(o)
        print('candidates', outlier.update_rules(outs))
        print('seed', seed()); print('settle', settle()); status()
    elif cmd == 'seed': print(seed())
    elif cmd == 'settle': print(settle())
    else: status()
