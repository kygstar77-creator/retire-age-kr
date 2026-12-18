# jdrate1218 v2(12/18 사장님 '숫자만 드립다 나열' 반려 뒤 다시 씀) 관문 한 번 돌리기(발행 안 함): 경쟁 글 → bench·compare·understand → gates.py(코드) + checklist(LLM).
#   py -3.12 work/gen/cafe/out/jdrate1218/drive_v2.py --skip-prep --understand
import json, os, sys, time
D = os.path.dirname(os.path.abspath(__file__)); CAFE = os.path.dirname(os.path.dirname(D))
sys.path.insert(0, CAFE); sys.stdout.reconfigure(encoding='utf-8')
import pack as P, gates as G, checklist as CL, rm as RMmod
PKG = os.path.join(D, 'pkg_v2'); TOPIC = '주담대 금리 고정형 변동형'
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

# v2 이유 문장의 근거: 2026-12-18 직접 열어 확인한 보도·발표 원문(research.md '# 왜'). 숫자·인과는 원문에 적힌 것만 옮겼다.
NEWS = [
 ('https://economist.co.kr/article/view/ecn202611250037', '이코노미스트 2026-11-26 주담대 고정·변동 금리 차 축소(보도)',
  ['고정형 주담대 금리는 은행채 5년물 등 장기 시장금리를, 변동형은 코픽스 등 단기 금리를 따른다(한국은행 김성준 시장총괄팀장)',
   '10월에는 단기 금리가 오르고 장기 금리는 내려 고정형과 변동형 금리 차이가 9월 0.35%p에서 10월 0.23%p로 좁혀졌다',
   '예금 금리가 오르면 코픽스가 시차를 두고 오른다', '10월 변동형 금리 0.14%p 상승, 10월 코픽스 3.62%']),
 ('https://www.fnnews.com/news/202609210634100886', '파이낸셜뉴스 2026-09-21 고정금리 주담대가 더 비싸진 이유(보도)',
  ['은행채 5년물 금리 2025년 8월 18일 2.844%에서 2026년 9월 15일 4.655%로 1.811%p 상승',
   '코픽스 2025년 7월 2.51%에서 2026년 8월 3.18%로 0.67%p 상승 — 장기 금리가 단기 금리보다 훨씬 많이 올라 고정형이 변동형보다 비싸졌다',
   '금융당국 고정금리 비중 목표 52.5%, 7월 변동형 취급 비중 68.1%']),
 ('https://www.segye.com/newsView/20261117515501', '세계일보 2026-11-17 주담대 변동형 금리가 다시 고정형을 앞질러(보도)',
  ['10월 1일부터 11월 9일 사이 은행채 5년물 금리 4.514%에서 4.057%로 하락, 6개월물 3.782%에서 3.830%로 상승',
   '은행들이 내건 주담대 금리에서 변동형이 다시 고정형보다 높아졌다']),
 ('https://biz.sbs.co.kr/amp/article/20000331352', 'SBS Biz 2026-08-28 주담대 가산금리(보도)',
  ['5대 은행 주담대 평균 가산금리 7월 3.26%, 6월 3.266%로 역대 가장 높았다',
   '가산금리를 내리면 대출 수요가 몰릴 수 있어 은행들이 가산금리를 내릴 이유가 적다']),
 ('https://fsc.go.kr/po010101/86606', '금융위원회 2026-04-01 2026년 가계부채 관리 방안(보도자료)',
  ['2026년 가계대출 증가율 목표 1.5%(2025년 1.7%)', '주택담보대출 증가 목표를 따로 정해 관리', '장기 고정금리 대출로의 전환 유도']),
 ('https://news.tf.co.kr/read/economy/2283501.htm', '더팩트 2026-01-19 대출 금리 상승(보도)',
  ['채권시장이 기준금리 인하가 늦어진다는 전망을 반영해 은행의 자금 조달 비용이 올랐다',
   '주택담보대출 위험가중치 하한 15%에서 20%로 상향 — 은행이 쌓아야 하는 자본 부담이 커지고 그 비용이 가산금리로 넘어갔다']),
 ('https://www.mt.co.kr/finance/2026/09/17/2026091714272658569', '머니투데이 2026-09-17 은행채 금리 급등(보도)',
  ['9월 15일 은행채 5년물(무보증·AAA) 금리 4.656%로 2023년 11월 1일 이후 2년 10개월 만에 가장 높았다',
   '한미 금리차가 벌어질수록 외화자금 유출 우려와 고환율 리스크를 키워 시장 금리 상승을 자극한다(기자 서술)',
   '미국 연준은 9월 16일(현지시간) 기준금리를 25bp 올려 한미 금리차가 1.00%p로 다시 벌어졌다 — 은행채 최고치(15일)는 인상보다 하루 앞선다']),
 ('https://m.ceoscoredaily.com/page/view/2026121517391665349', 'CEO스코어데일리 2026-12-15 11월 코픽스(보도)',
  ['11월 신규취급액 기준 코픽스 3.74%, 10월보다 0.12%p 상승']),
 ('https://biz.sbs.co.kr/amp/article/20000353259', 'SBS Biz 2026-12-16 변동형 주담대 금리 고정형 역전(보도)',
  ['5대 은행 변동형 주담대 금리 연 4.47%~6.62%로 고정형보다 하단은 0.2%p, 상단은 0.38%p 높다',
   '코픽스 오름세에 변동형 금리가 상승하는 사이 고정형 금리 지표인 금융채 5년물 금리가 하락한 영향으로 변동형이 고정형을 역전했다']),
 ('https://www.fnnews.com/news/202611270953161996', '파이낸셜뉴스 2026-11-27 기준금리 인상(보도)',
  ['한국은행 11월 26일 기준금리 3.00%에서 3.25%로 인상']),
]
for u, ti, ls in NEWS: off.add(u, ti, ls, kind='보도')
calc += ['3억원 30년 원리금균등: 고정형 5.13% 월 163만 4천원(1,634,384원), 변동형 4.90% 월 159만 2천원(1,592,180원), 차이 4만 2천원(42,204원)',
         '3억원 30년 원리금균등: 4.98% 월 160만 7천원, 5.98% 월 179만 5천원(1,794,796원) — 금리 1%p 더 오르면 한 달 18만 8천원(187,996원) 더',
         '2026년 9월 고정형 5.11% − 변동형 4.76% = 0.35%p, 2026년 10월 0.23%p로 좁혀짐',
         '한국은행 기준금리 2026년 6월까지 2.50%, 7월 2.75%, 8월 3.00%(여름에 두 번 인상), 11월 3.25%']
off.add('https://ecos.bok.or.kr/', '원문 값으로 계산(원리금균등 M=P·r/(1-(1+r)^-n), 1년 변화, 순위)', calc, kind='계산')
r = G.run(PKG)
cl = CL.run(PKG, TOPIC, off, scored=False)
res = r + [('checklist', cl['fail'])]
n = 0
for name, bad in res:
    print(('통과 ' if not bad else '걸림 ') + name + ('' if not bad else ' — ' + ' / '.join(str(b)[:200] for b in bad)))
    n += bool(bad)
print(f'관문 {len(res)}개 중 걸림 {n} · {time.time() - t0:.0f}s')
json.dump({'at': time.strftime('%Y-%m-%d %H:%M'), 'gates': res}, open(os.path.join(D, 'gates_run_v2.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
