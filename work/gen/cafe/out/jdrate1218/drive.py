# jdrate1218 관문 한 번 돌리기(발행 안 함): 경쟁 글 → bench·compare·understand → gates.py(코드) + checklist(LLM).
#   py -3.12 work/gen/cafe/out/jdrate1218/drive.py [--skip-prep]
import json, os, sys, time
D = os.path.dirname(os.path.abspath(__file__)); CAFE = os.path.dirname(os.path.dirname(D))
sys.path.insert(0, CAFE); sys.stdout.reconfigure(encoding='utf-8')
import pack as P, gates as G, checklist as CL, rm as RMmod
PKG = os.path.join(D, 'pkg'); TOPIC = '주담대 금리 고정형 변동형'
title = open(os.path.join(PKG, 'title.txt'), encoding='utf-8').read().strip()
order = [l.strip() for l in open(os.path.join(PKG, 'order.txt'), encoding='utf-8') if l.strip().endswith('.txt') and l.strip()[:1] == 'c']
body = '\n\n'.join(open(os.path.join(PKG, f), encoding='utf-8').read() for f in order)
t0 = time.time()
if '--skip-prep' not in sys.argv:
    rel = [{'url': u} for u in ('https://blog.naver.com/economic_stories/224498807297', 'https://blog.naver.com/ss327327/224417314364',
                                'https://blog.naver.com/ggong_mom/224499205818', 'https://blog.naver.com/byc2864/224435440625', 'https://blog.naver.com/ki2708/224519825041')]
    comps = P.competitors(TOPIC, '주담대 금리 고정금리 변동금리', rel)
    print('경쟁 글', len(comps), [c.get('url') for c in comps], f'{time.time() - t0:.0f}s')
    P.bench(D, PKG, comps, title, ['00.png', '01.png', '02.png']); print('bench', f'{time.time() - t0:.0f}s')
    P.compare(D, comps, body, '한국은행 ECOS 121Y006·722Y001·721Y001 원문 값과 금감원 비교공시 202611 값만 씀(facts.txt), 상환액은 그 금리로 원리금균등 식 계산')
if '--skip-prep' not in sys.argv or '--understand' in sys.argv:   # 본문을 고치면 이해 시험은 고친 본문으로 다시
    ok = P.understand(D, title, body); print('understand', ok, f'{time.time() - t0:.0f}s')
e = json.load(open(os.path.join(D, 'raw', 'ecos.json'), encoding='utf-8'))
full = json.load(open(os.path.join(D, 'raw', 'ecos_jd_full.json'), encoding='utf-8'))
bond = json.load(open(os.path.join(D, 'raw', 'ecos_bond.json'), encoding='utf-8'))
fin = json.load(open(os.path.join(D, 'raw', 'finlife_mortgage.json'), encoding='utf-8'))
NM = {'BECBLA0302': '예금은행 주택담보대출 금리(신규취급액, 연%)', 'BECBLA030201': '주택담보대출 고정형 금리(신규취급액, 연%)',
      'BECBLA030202': '주택담보대출 변동형 금리(신규취급액, 연%)', 'BECBLA03': '가계대출 금리(신규취급액, 연%)', 'base': '한국은행 기준금리(연%)'}
off = RMmod.OfficialRM()
lines = []
for k, rows in e.items():
    for r in rows: lines.append(f'{NM.get(k, k)} {r[0][:4]}년 {int(r[0][4:])}월 {float(r[1]):.2f}%')
lines += [f'예금은행 주택담보대출 금리(신규취급액) {t[:4]}년 {int(t[4:])}월 {float(v):.2f}%' for t, v, _ in full if t >= '2011' and t < '2013']
off.add('https://ecos.bok.or.kr/', '한국은행 경제통계시스템 121Y006 예금은행 가중평균금리(신규취급액)·722Y001 기준금리', lines)
bl = [f'{nm} {t[:4]}년 {int(t[4:])}월 월평균 {float(v):.3f}% ({float(v):.2f}%)' for nm, rows in bond.items() for t, v, _ in rows]
off.add('https://ecos.bok.or.kr/', '한국은행 경제통계시스템 721Y001 시장금리(월평균) 국고채 5년·국고채 3년·CD 91일', bl)
fl = [f"{x['은행']} {x['상품']} {x['담보']} {x['상환방식']} {x['금리유형']} 2026년 10월 취급 평균 {x['대출평균']:.2f}% (202611 공시)" for x in fin if x.get('대출평균') is not None]
off.add('https://finlife.fss.or.kr/', '금융감독원 금융상품통합비교공시 주택담보대출(은행, 202611 공시, 전월 취급 평균금리)', fl)
calc = [l.split('|')[1].strip() + ' — ' + l.split('|')[2].strip() for l in open(os.path.join(D, 'facts.txt'), encoding='utf-8') if l.startswith('|') and '원문' not in l.split('|')[1] and '---' not in l]
calc += ['2026년 10월 4.98%는 2012년 3월 5.00% 뒤 14년 7개월 만에 가장 높은 값(2012년 4월~2026년 9월 모두 4.98% 미만)',
         '2025년 10월 3.98% → 2026년 10월 4.98%: 1년 새 1.00%p 상승, 같은 기간 기준금리 상승 0.50%p의 두 배',
         '2026년 10월 고정형 5.13% − 변동형 4.90% = 0.23%p, 2025년 10월 고정형 3.97% < 변동형 4.11%(고정형이 0.14%p 낮음), 2026년 4월 고정형 4.34% > 변동형 4.28%로 처음 앞섬',
         '3억원 30년 원리금균등: 3.98% 월 142만 9천원, 4.98% 월 160만 7천원, 차이 17만 8천원 · 30년 이자 2억 1,436만원 → 2억 7,845만원, 6,408만원 늘어남',
         '아파트 분할상환 변동금리 상품 24개(은행 16곳) 10월 취급 평균 4.70%~5.83%, 차이 1.13%p, 5% 아래 10개, 5.5% 이상 3개 · 3억 30년 월 155만 6천원~176만 6천원, 차이 21만원',
         '2026년 11월 월평균 국고채 5년물 3.77%(10월 4.02%보다 0.25%p 낮음), CD 91일물 3.37%(10월 3.25%보다 0.12%p 높음) — 11월 주담대 금리 통계는 아직 공표 전',
         '아파트 분할상환 고정금리 상품 15개 10월 취급 평균 4.82%~5.96%, 5% 아래 1개']
off.add('https://ecos.bok.or.kr/', '원문 값으로 계산(원리금균등 M=P·r/(1-(1+r)^-n), 1년 변화, 순위)', calc, kind='계산')
r = G.run(PKG)
cl = CL.run(PKG, TOPIC, off, scored=False)
res = r + [('checklist', cl['fail'])]
n = 0
for name, bad in res:
    print(('통과 ' if not bad else '걸림 ') + name + ('' if not bad else ' — ' + ' / '.join(str(b)[:200] for b in bad)))
    n += bool(bad)
print(f'관문 {len(res)}개 중 걸림 {n} · {time.time() - t0:.0f}s')
json.dump({'at': time.strftime('%Y-%m-%d %H:%M'), 'gates': res}, open(os.path.join(D, 'gates_run.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
