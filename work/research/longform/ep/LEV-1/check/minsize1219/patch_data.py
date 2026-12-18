# 12/19 글자 새 기준(제목 103·나머지 54px) — LEV-1 판 고침. 정보는 빼지 않고 눈금 3개·판 나누기·두 줄 제목
import sys
p = sys.argv[1]; s = open(p, encoding='utf-8').read()
R = [
# 2 card238
("G['card238'] = dict(title='TQQQ 상장일에 산 돈은 238.1배가 됐다',", "G['card238'] = dict(title=['TQQQ 상장일에 산 돈은', '238.1배가 됐다'],"),
("col('TQQQ', 238.1, '238.1배', True)], max=250, step=50, unit='배'),\n                    source=SRC_Y)", "col('TQQQ', 238.1, '238.1배', True)], max=250, step=125, unit='배'),\n                    source=SRC_Y)"),
# 3 line1985
("G['line1985'] = dict(title='나스닥100 지수는 1985년 112에서 2026년 26,726까지 올랐다',\n                     sub=f'1985년 10월 1일부터 2026년 11월 27일까지 종가, 거래일 {NDAYS:,}일. 세로축 단위는 만', chart='line',",
 "G['line1985'] = dict(title=['나스닥100 지수는 1985년 112에서', '2026년 26,726까지 올랐다'],\n                     sub=['1985년 10월 1일부터 2026년 11월 27일까지 종가,', f'거래일 {NDAYS:,}일. 세로축 단위는 만'], chart='line',"),
("ticks=yt(1990, 2000, 2010, 2020)), y=dict(max=4, step=1),", "ticks=yt(1990, 2000, 2010, 2020)), y=dict(max=4, step=2),"),
# 5 eq1 — '처음 100'은 부제 '100을 넣었을 때'에 있음 → 칸 3개
("G['eq1'] = dict(title='지수가 하루 +10%, 다음 날 −10%면 TQQQ는 9%를 잃는다',", "G['eq1'] = dict(title=['지수가 하루 +10%, 다음 날 −10%면', 'TQQQ는 9%를 잃는다'],"),
("list=dict(head=['처음', '하루 +10%', '다음 날 −10%', '결과'], nameW=460, rows=[\n                    row('나스닥100 지수', ['100', '110', '99', '−1%']), row('TQQQ', ['100', '130', '91', '−9%'], hl=3)],",
 "list=dict(head=['하루 +10%', '다음 날 −10%', '결과'], nameW=460, rows=[\n                    row('나스닥100 지수', ['110', '99', '−1%']), row('TQQQ', ['130', '91', '−9%'], hl=2)],"),
# 6 eq3 — '+10%'는 제목·부제로, '처음 100'은 부제로 → 칸 4개
("G['eq3'] = dict(title='지수가 사흘 내리 10% 오르면 TQQQ는 119.7% 오른다', sub='100을 넣었을 때, 산수 예, 비용 뺌', chart='list',\n                list=dict(head=['처음', '첫날 +10%', '둘째 날 +10%', '셋째 날 +10%', '결과'], nameW=460, rows=[\n                    row('나스닥100 지수', ['100', '110', '121', '133.1', '+33.1%']), row('TQQQ', ['100', '130', '169', '219.7', '+119.7%'], hl=4)],",
 "G['eq3'] = dict(title=['지수가 사흘 내리 10% 오르면', 'TQQQ는 119.7% 오른다'], sub='100을 넣었을 때, 날마다 +10%, 산수 예, 비용 뺌', chart='list',\n                list=dict(head=['첫날', '둘째 날', '셋째 날', '결과'], nameW=440, rows=[\n                    row('나스닥100 지수', ['110', '121', '133.1', '+33.1%']), row('TQQQ', ['130', '169', '219.7', '+119.7%'], hl=3)],"),
# 8 cost
("G['cost'] = dict(title='비용이 없었다면 357배, 실제 TQQQ는 238.1배였다', sub='2010년 2월 11일부터 2026년 11월 27일까지 몇 배가 됐나. 1년 비용 TQQQ 2.42%, QLD 1.22%', chart='barv',",
 "G['cost'] = dict(title=['비용이 없었다면 357배,', '실제 TQQQ는 238.1배였다'], sub=['2010년 2월 11일부터 2026년 11월 27일까지 몇 배가 됐나.', '1년 비용 TQQQ 2.42%, QLD 1.22%'], chart='barv',"),
("col('실제 TQQQ', 238.1, '238.1배', True)], max=400, step=100, unit='배',", "col('실제 TQQQ', 238.1, '238.1배', True)], max=400, step=200, unit='배',"),
# 10 since2010 — 이름 '나스닥100 지수'가 칸을 넘음 → 이름 '나스닥100', '지수'는 sub로
("G['since2010'] = dict(title='2010년 상장일부터는 TQQQ가 QQQ의 13.8배 남았다',", "G['since2010'] = dict(title=['2010년 상장일부터는', 'TQQQ가 QQQ의 13.8배 남았다'],"),
("barv=dict(cols=[col('나스닥100 지수', 15.1, '15.1배', sub='배당 뺌'), col('QQQ', 17.2, '17.2배', sub='배당 넣음'),\n                                      col('QLD', 87.4, '87.4배'), col('TQQQ', 238.1, '238.1배', True)], max=250, step=50, unit='배'), source=SRC_Y)",
 "barv=dict(cols=[col('나스닥100', 15.1, '15.1배', sub='지수, 배당 뺌'), col('QQQ', 17.2, '17.2배', sub='배당 넣음'),\n                                      col('QLD', 87.4, '87.4배'), col('TQQQ', 238.1, '238.1배', True)], max=250, step=125, unit='배'), source=SRC_Y)"),
# 14 peak2000
("G['peak2000'] = dict(title='2000년 고점에 산 TQQQ, 원금의 29%가 남았다',", "G['peak2000'] = dict(title=['2000년 고점에 산 TQQQ,', '원금의 29%가 남았다'],"),
("y=dict(max=7, step=1, unit='배', ref=dict(v=1, label='원금 1')),", "y=dict(max=8, step=4, unit='배', ref=dict(v=1, label='원금 1')),"),
# 16 peak2021
("G['peak2021'] = dict(title='2021년 고점에 샀다면 TQQQ가 QQQ보다 적게 남았다',", "G['peak2021'] = dict(title=['2021년 고점에 샀다면', 'TQQQ가 QQQ보다 적게 남았다'],"),
# 17 peak2007
("G['peak2007'] = dict(title='2007년 고점에 산 TQQQ는 49.98배가 됐다',", "G['peak2007'] = dict(title=['2007년 고점에 산 TQQQ는', '49.98배가 됐다'],"),
("col('TQQQ', 49.98, '49.98배', True)], max=50, step=10, unit='배',", "col('TQQQ', 49.98, '49.98배', True)], max=50, step=25, unit='배',"),
# 18 three — 날짜 이름을 말과 같은 꼴로(이름 칸 안)
("G['three'] = dict(title='고점에 산 세 번, TQQQ 결과는 모두 달랐다',", "G['three'] = dict(title=['고점에 산 세 번,', 'TQQQ 결과는 모두 달랐다'],"),
("row('2000-03-10 고점', ['0.29배', '지수 5.83배']), row('2007-10-31 고점', ['49.98배', '지수 11.94배']), row('2021-11-19 고점', ['1.16배', 'QQQ 1.66배'])]),",
 "row('2000년 3월 고점', ['0.29배', '지수 5.83배']), row('2007년 10월 고점', ['49.98배', '지수 11.94배']), row('2021년 11월 고점', ['1.16배', 'QQQ 1.66배'])]),"),
# 22 card736 — 막대 6개 칸(228px)에 72px '33.4%'가 1px 넘침 → 값은 숫자만, 단위는 세로축 맨 위 '100%'
("G['card736'] = dict(title='오래 보유할수록 늘었다, 20년 보유하면 TQQQ가 지수보다 적게 남은 날 73.6%',\n                    sub='1985년 10월부터 거래일마다 샀다고 보고, 1년부터 20년까지 보유 기간별로 TQQQ가 나스닥100 지수보다 적게 남은 날', chart='barv',\n                    barv=dict(cols=[col(a, v, b, a == '20년') for a, b, v in HOLD], max=100, step=25, unit='%',",
 "G['card736'] = dict(title=['20년 보유하면 TQQQ가 지수보다', '적게 남은 날이 73.6%였다'],\n                    sub=['1985년 10월부터 거래일마다 샀다고 보고,', '보유 기간별로 TQQQ가 나스닥100 지수보다 적게 남은 날(%)'], chart='barv',\n                    barv=dict(cols=[col(a, v, b.rstrip('%'), a == '20년') for a, b, v in HOLD], max=100, step=50, unit='%',"),
# 23 bands → 두 판(견본 minsize_1219 s23a·s23b): ① 닷컴 붕괴·금융위기 ② 2010년 뒤 음영
("G['bands'] = dict(title='20년을 보유하면 언제 샀든 닷컴 붕괴나 금융위기를 한 번은 겪었다', sub='나스닥100 지수 종가가 그날까지 가장 높았던 종가의 몇 %였나, 1985년 10월부터 2026년 11월까지', chart='line',\n                  line=dict(x=dict(min=1985.75, max=2027.0, ticks=yt(1990, 2000, 2010, 2020)), y=dict(max=100, step=25, unit='%'),",
 "G['bands'] = dict(title=['20년을 보유하면 언제 샀든', '닷컴 붕괴나 금융위기를 한 번은 겪었다'], sub=['나스닥100 지수 종가가 그날까지 가장 높았던 종가의 몇 %였나,', '1985년 10월부터 2026년 11월까지'], chart='line',\n                  line=dict(x=dict(min=1985.75, max=2027.0, ticks=yt(1990, 2000, 2010, 2020)), y=dict(max=100, step=50, unit='%'),"),
("                  source='Yahoo Finance ^NDX 일봉, 1985-10-01 → 2026-11-27')\nG['tworow']",
 "                  source='Yahoo Finance ^NDX 일봉, 1985-10-01 → 2026-11-27')\n"
 "# 12/19 글자 54px: 높이 222px 칸에 주석 셋이 안 들어가 두 판으로(견본 s23a·s23b) — ① 53·54줄 닷컴 붕괴·금융위기 ② 55줄 2010년 뒤 음영 + 주석\n"
 "_an = G['bands']['line'].pop('annots'); _sh = G['bands']['line'].pop('shade')\n"
 "G['bands2'] = json.loads(json.dumps(G['bands']))\n"
 "G['bands']['line']['annots'] = [{**_an[0], 'dx': -300, 'dy': -100}, {**_an[1], 'dx': 40, 'dy': 30}]\n"
 "G['bands2']['line']['shade'] = _sh; G['bands2']['line']['annots'] = [{**_an[2], 'v': 10, 'dx': -25, 'dy': -10, 'at': 0}]\n"
 "G['tworow']"),
# 24 tworow
("G['tworow'] = dict(title=['2010년 2월 뒤에 샀다면,', '10년 보유해도 TQQQ가 QQQ보다 적게 남은 날은 없었다'],\n                   sub='거래일마다 샀다고 보고 TQQQ가 비교 상대보다 적게 남은 날. 1985년부터는 나스닥100 지수, 2010년부터는 QQQ와 비교', chart='barv',",
 "G['tworow'] = dict(title=['2010년 2월 뒤에 샀다면 10년 보유해도', 'TQQQ가 QQQ보다 적게 남은 날은 없었다'],\n                   sub=['거래일마다 샀다고 보고 TQQQ가 비교 상대보다 적게 남은 날.', '1985년부터는 나스닥100 지수, 2010년부터는 QQQ와 비교'], chart='barv',"),
("col('10년 보유', 0, '0%', True, sub='2010년부터')], max=40, step=10, unit='%',", "col('10년 보유', 0, '0%', True, sub='2010년부터')], max=40, step=20, unit='%',"),
# 26 mdd — 3줄 + 줄 sub가 칸을 넘침 → '1억 원 → 1,710만 원'(63줄 말)은 부제 둘째 줄로
("G['mdd'] = dict(title='가장 크게 빠졌을 때 TQQQ는 −99.97%, 지수는 −82.9%였다', sub='1985년 10월부터, 고점에서 바닥까지 빠진 폭', chart='list',\n                list=dict(nameW=460, rows=[row('나스닥100 지수', '−82.9%', sub='1억 원 → 1,710만 원'), row('QLD', '−98.6%'), row('TQQQ', '−99.97%', hl=True)]),",
 "G['mdd'] = dict(title=['가장 크게 빠졌을 때 TQQQ는', '−99.97%, 지수는 −82.9%였다'], sub=['1985년 10월부터, 고점에서 바닥까지 빠진 폭.', '지수에 넣은 1억 원은 1,710만 원이 됐다'], chart='list',\n                list=dict(nameW=460, rows=[row('나스닥100 지수', '−82.9%'), row('QLD', '−98.6%'), row('TQQQ', '−99.97%', hl=True)]),"),
# 27 under
("G['under'] = dict(title='20년 보유해도 TQQQ가 원금보다 적게 끝난 날이 23.9%였다',", "G['under'] = dict(title=['20년 보유해도 TQQQ가 원금보다', '적게 끝난 날이 23.9%였다'],"),
("col('나스닥100 지수', 0, '0%')], max=30, step=10, unit='%',", "col('나스닥100 지수', 0, '0%')], max=30, step=15, unit='%',"),
# 29 dots
("G['dots'] = dict(title='오래 보유할수록 QLD가 TQQQ보다 더 남은 날이 늘었다, 20년이면 78.9%',", "G['dots'] = dict(title=['20년 보유하면 QLD가 TQQQ보다', '더 남은 날이 78.9%였다'],"),
("col('20년 보유', 78.9, '78.9%', True)], max=100, step=25, unit='%'),", "col('20년 보유', 78.9, '78.9%', True)], max=100, step=50, unit='%'),"),
# 30 qlvtq
("G['qlvtq'] = dict(title='QLD와 TQQQ, 언제 샀나에 따라 갈렸다', chart='list', list=dict(nameW=560, rows=[\n    row('2000-03-10 고점', 'QLD도 가장 낮을 때 원금의 1.4%'), row('2010-02-11 상장일부터', 'TQQQ가 QLD보다 2.72배 많이 남음'),\n    row('2021-11-19 고점', 'QLD 1.57배, TQQQ 1.16배', hl=True)]),",
 "G['qlvtq'] = dict(title=['QLD와 TQQQ,', '언제 샀나에 따라 갈렸다'], chart='list', list=dict(nameW=560, rows=[\n    row('2000년 3월 고점', 'QLD도 가장 낮을 때 원금의 1.4%'), row('2010년 상장일부터', 'TQQQ가 QLD보다 2.72배 많이 남음'),\n    row('2021년 11월 고점', 'QLD 1.57배, TQQQ 1.16배', hl=True)]),"),
# 33 rule → 두 판(76~79줄 / 80~82줄)
("G['rule'] = dict(title='해외 레버리지 ETF를 사기 전에 정해진 것', chart='list', list=dict(nameW=520, rows=[\n    row('사전교육', '금융투자협회 1시간, 2025년 12월 시행'), row('기본예탁금', '처음 사는 사람 1천만 원, 2026년 5월 22일 시행'),\n    row('이미 거래하던 사람', '빼고 새로 시작하는 사람부터'), row('1천만 원에 들어가는 돈', '원화, 외화 예수금. 주식은 일정 비율만'),\n    row('외화', '그날 매매기준율로 환산')]),\n                 source=",
 "G['rule'] = dict(title=['해외 레버리지 ETF는', '사전교육 1시간, 기본예탁금 1천만 원'], chart='list', list=dict(nameW=520, rows=[\n    row('사전교육', '금융투자협회 1시간, 2025년 12월 시행'), row('기본예탁금', '1천만 원, 2026년 5월 22일 시행'),\n    row('누구부터', '처음 사는 사람, 이미 거래하던 사람은 빼고')]),\n                 source=_RULE_SRC)\n"
 "G['rule1b'] = dict(title=['1천만 원에는 예수금과', '주식 일부까지 쳐 준다'], chart='list', list=dict(nameW=520, rows=[\n    row('예수금', '원화, 외화 모두'), row('갖고 있는 주식', '일정 비율만'), row('외화', '그날 매매기준율로 원화 환산')]),\n                 source=_RULE_SRC)\n_RULE_SRC0 = dict(source="),
# 34 rule2 → 두 판(83~85줄 / 86~88줄)
("G['rule2'] = dict(title='종목 하나를 2배, 3배로 따라가는 ETF는 현금 3천만 원', chart='list', list=dict(nameW=520, rows=[\n    row('기본예탁금', '현금 3천만 원. 주식, ETF 인정 안 됨'), row('시행', '2026년 7월 31일, 이미 가진 사람도 더 살 때'),\n    row('사전교육', '1시간 더, 2026년 5월 22일부터'), row('해외 거래 해 본 사람', '이 교육은 면제'),\n    row('TQQQ, QLD', '지수 상품이라 1천만 원 기준', hl=True)]),\n                  source='금융위원회 보도자료 2026-07-24. 금융투자협회 규정 2026년 4월 개정')",
 "G['rule2'] = dict(title=['종목 하나를 2배, 3배로', '따라가는 ETF는 현금 3천만 원'], chart='list', list=dict(nameW=520, rows=[\n    row('기본예탁금', '현금 3천만 원'), row('주식, ETF', '쳐 주지 않음'), row('시행', '2026년 7월 31일'), row('이미 가진 사람', '더 살 때는 적용')]),\n                  source=_RULE2_SRC)\n"
 "G['rule3'] = dict(title=['이런 상품은 사전교육도 1시간 더,', 'TQQQ와 QLD는 1천만 원 기준'], chart='list', list=dict(nameW=520, rows=[\n    row('사전교육', '1시간 더, 2026년 5월 22일부터'), row('해외 거래 해 본 사람', '이 교육은 면제'),\n    row('TQQQ, QLD', '지수 상품이라 1천만 원 기준', hl=True)]),\n                  source=_RULE2_SRC)"),
# 36 who — 이름이 칸을 넘음: 제목에 '한 번에'가 있어 이름에서 뺌
("G['who'] = dict(title='목돈을 한 번에 넣었다면, 산 날이 결과를 크게 갈랐다',", "G['who'] = dict(title=['목돈을 한 번에 넣었다면,', '산 날이 결과를 크게 갈랐다'],"),
("row('2000년 3월 고점에 한 번에', 'TQQQ 원금의 29%', hl=True), row('2021년 11월 고점에 한 번에', 'TQQQ 1.16배, QQQ 1.66배'),\n    row('2010년 2월 상장일에 한 번에', 'TQQQ 238.1배'),",
 "row('2000년 3월 고점', 'TQQQ 원금의 29%', hl=True), row('2021년 11월 고점', 'TQQQ 1.16배, QQQ 1.66배'),\n    row('2010년 2월 상장일', 'TQQQ 238.1배'),"),
]
for a, b in R:
    assert s.count(a) == 1, ('없음/여럿', a[:80], s.count(a)); s = s.replace(a, b)
# rule 출처 상수(두 판이 같이 씀) — G['rule'] 앞에 둔다
src1 = "'금융위원회 보도자료 2026-01-30. 금융투자협회 규정 2026년 4월 개정(2026-05-22 시행). 자세한 적용은 쓰는 증권사 안내'"
k = "_RULE_SRC0 = dict(source=" + src1 + ")\n"
assert s.count(k) == 1, 'rule src'; s = s.replace(k, '')
pre = "_RULE_SRC = " + src1 + "\n_RULE2_SRC = '금융위원회 보도자료 2026-07-24. 금융투자협회 규정 2026년 4월 개정'\nG['rule'] = dict("
s = s.replace("G['rule'] = dict(", pre, 1)
open(p, 'w', encoding='utf-8').write(s)
print('ok', len(R))
