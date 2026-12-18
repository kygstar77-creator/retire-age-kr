# LEV-1 판 재료(12/18 v2.1) — 옛 종이 판 22장(research/visual/LEV-1-shots/lev1boards.py PNG)을 대신한다.
# 판 글자는 전부 props 문자열로 두고(lfrender text가 본다) 그림은 video/src/parts/lev1kit.tsx(LBoard)가 그린다.
# 숫자: loop/slot1216 Yahoo 일봉(yh_*_1208.json)·calib 방식 연 비용(3배 2.42%·2배 1.22%)으로 다시 내고, 대본·research.md 값과 다르면 멈춘다.
# 생김새: sample_1218 견본(바탕 #f6f7f9·흰 카드·주황은 핵심 숫자 하나·오름 빨강/내림 파랑·그림자 없음). 로고·앱 화면 복사·목표가·권유 없음.
# lev1props.py가 import해서 쓴다(따로 돌리면 판 이름과 글자만 찍는다).
import json, os, sys, datetime as dt
EP = os.path.dirname(os.path.abspath(__file__))
SL = os.path.normpath(os.path.join(EP, '..', '..', 'loop', 'slot1216'))
U = dt.timezone.utc


def load(s, adj=True):
    r = json.load(open(os.path.join(SL, f'yh_{s}_1208.json'), encoding='utf-8'))['chart']['result'][0]
    a = r['indicators']['adjclose'][0]['adjclose'] if adj else r['indicators']['quote'][0]['close']
    return [(dt.datetime.fromtimestamp(t, U).date(), x) for t, x in zip(r['timestamp'], a) if x], r


N, _ = load('NDX', False)
TQ, rT = load('TQQQ'); QL, _ = load('QLD'); QQ, _ = load('QQQ')
LAST = N[-1][0]
assert LAST == dt.date(2026, 11, 27), LAST


def simc(k, cost):
    v = [1.0]
    for i in range(1, len(N)): v.append(v[-1] * max(0.0, 1 + k * (N[i][1] / N[i - 1][1] - 1) - cost / 252))
    return list(zip([d for d, _ in N], v))


def from_(series, st):
    xs = [(d, v) for d, v in series if d >= st]; b = xs[0][1]; return [(d, v / b) for d, v in xs]


def mult(series, a):
    xs = [(d, v) for d, v in series if d >= a]; return xs[-1][1] / xs[0][1]


def calib(k, real):   # calib.py와 같은 방식: 2010-02-11 → 끝 배수가 실제와 같아지는 1년 비용(이분법 40번)
    t0 = real[0][0]; target = mult(real, t0); lo, hi = 0.0, 0.2
    for _ in range(40):
        c = (lo + hi) / 2; lo, hi = (c, hi) if mult(simc(k, c), t0) > target else (lo, c)
    return c


COST = {3: calib(3, TQ), 2: calib(2, [x for x in QL if x[0] >= TQ[0][0]])}
assert f'{COST[3]:.2%}' == '2.42%' and f'{COST[2]:.2%}' == '1.22%', COST
S1, S2, S3 = simc(1, 0), simc(2, COST[2]), simc(3, COST[3])


def chk(name, got, want, nd):
    assert round(got, nd) == want, (name, got, want)


def yf(d): return round(d.year + (d.timetuple().tm_yday - 1) / 365.25, 4)


def pts(series, every=6, lo=None):
    xs = series[::every] + ([series[-1]] if (len(series) - 1) % every else [])
    return [[yf(d), round(max(v, lo) if lo else v, 5)] for d, v in xs]


D0, T0, P00, P07, P21 = dt.date(1985, 10, 1), dt.date(2010, 2, 11), dt.date(2000, 3, 10), dt.date(2007, 10, 31), dt.date(2021, 11, 19)
assert N[0][0] == D0, N[0][0]
NDAYS = len(N)
c00 = {k: from_(s, P00) for k, s in (('n', S1), ('q', S2), ('t', S3))}
chk('2000 나스닥100', c00['n'][-1][1], 5.83, 2); chk('2000 QLD', c00['q'][-1][1], 3.5, 2); chk('2000 TQQQ', c00['t'][-1][1], 0.29, 2)
chk('2000 나스닥100 바닥', min(v for _, v in c00['n']), 0.175, 3)
c07 = {k: from_(s, P07) for k, s in (('n', S1), ('t', S3))}
chk('2007 나스닥100', c07['n'][-1][1], 11.94, 2); chk('2007 TQQQ', c07['t'][-1][1], 49.98, 2)
chk('TQQQ 상장 이후', mult(TQ, T0), 238.1, 1); chk('QLD', mult(QL, T0), 87.4, 1); chk('QQQ', mult(QQ, T0), 17.2, 1)
chk('나스닥100 지수 2010', mult(N, T0), 15.1, 1)
chk('지수 하루 등락 3배 그대로(비용 0)', mult(simc(3, 0), T0), 357.0, 1)
HOLD = [('1년', '30.2%', 30.2), ('3년', '28.7%', 28.7), ('5년', '33.4%', 33.4), ('10년', '37.4%', 37.4), ('15년', '58.5%', 58.5), ('20년', '73.6%', 73.6)]
_hw = open(os.path.join(SL, 'hold_win_out_1208.txt'), encoding='utf-8').read()
for _, _, v in HOLD: assert str(v) in _hw, ('hold_win_out에 없음', v)
# 손품 화면: TQQQ 실제 가격(수정 종가), 고점 대비
tq = from_(TQ, TQ[0][0])
pk_v, dd, mdd = 0, [], (0, None)
for d, v in TQ:
    pk_v = max(pk_v, v); x = v / pk_v - 1; dd.append((d, x))
    if d >= P21 and (mdd[1] is None or x < mdd[0]): mdd = (x, d)
chk('TQQQ 2021→2022 낙폭', -mdd[0] * 100, 81.7, 1)
LOW21 = mdd[1]; assert LOW21 == dt.date(2022, 12, 28), LOW21
_p21 = dict(TQ)[P21]
REC21 = next(d for d, v in TQ if d > LOW21 and v >= _p21); assert REC21 == dt.date(2024, 12, 4), REC21
CLOSE = [c for c in rT['indicators']['quote'][0]['close'] if c][-1]
assert f'{CLOSE:.2f}' == '48.85', CLOSE


def ret(series, yrs):
    end_d, end_v = series[-1]; tgt = end_d.replace(year=end_d.year - yrs)
    st = [v for d, v in series if d <= tgt][-1]; return end_v / st - 1


SON_RET = {}
for yrs in (1, 3, 5, 10):
    SON_RET[f'{yrs}년'] = [f'{ret(s, yrs) * 100:+,.1f}%'.replace('-', '−') for s in (QQ, QL, TQ)]
assert SON_RET['10년'] == ['+486.4%', '+1,251.0%', '+1,835.3%'], SON_RET

SRC_Y = '자료: Yahoo Finance 일봉(수정 종가) · 환율·세금 뺀 달러 기준'
CALC = '2010년 2월 전 QLD·TQQQ는 지수 하루 등락 2배·3배에서 1년 비용 1.22%·2.42%를 뺀 계산값'
NDXS = pts(S1, 6)

B = {}
B['names'] = dict(part='rows', title='나스닥100을 따라가는 ETF 셋', big=True, rows=[
    dict(k='QQQ', v='나스닥100 지수 그대로', at=0),
    dict(k='QLD', v='하루 등락 2배', at=1),
    dict(k='TQQQ', v='하루 등락 3배', at=1, on=True)], source='')
B['card238'] = dict(part='card', title='TQQQ 상장일에 샀다면', big='238.1', unit='배', label=['TQQQ 상장일(2010년 2월 11일)에 산 돈,', '2026년 11월 27일 종가'],
                    viz=dict(type='vbars', bars=[dict(name='QQQ', txt='17.2배', v=17.2), dict(name='QLD', txt='87.4배', v=87.4), dict(name='TQQQ', txt='238.1배', v=238.1, on=True)]),
                    source=SRC_Y + ' · 2010-02-11 → 2026-11-27')
B['line1985'] = dict(part='line', title='나스닥100 지수 1985년 10월 → 2026년 11월', log=True, xr=[1985.75, 2027.0],
                     series=[dict(name='나스닥100 지수', pts=NDXS, color='ink', w=5)],
                     fade=dict(x1=yf(T0), txt='2010년 2월 전 QLD·TQQQ는 계산값'),
                     xticks=[1990, 2000, 2010, 2020], note=f'거래일 {NDAYS:,}일 · 거래일마다 그날 샀다고 보고 비교', source='자료: Yahoo Finance ^NDX 일봉 · 1985-10-01 → 2026-11-27')
B['eq1'] = dict(part='eq', title='지수가 하루 +10%, 다음 날 −10%라면', steps=['처음', '하루 +10%', '다음 날 −10%'], rows=[
    dict(name='나스닥100 지수', vals=['100', '110', '99'], ans='−1%', at=1),
    dict(name='TQQQ', vals=['100', '130', '91'], ans='−9%', at=2, on=True)],
                chips=[dict(txt='잃은 폭이 아홉 배', at=3), dict(txt='‘음의 복리’', at=4)], source='산수 예 · 비용 뺌')
B['eq3'] = dict(part='eq', title='사흘 내리 +10%라면', steps=['처음', '첫날 +10%', '둘째 날 +10%', '셋째 날 +10%'], rows=[
    dict(name='나스닥100 지수', vals=['100', '110', '121', '133.1'], ans='+33.1%', at=0, late=40),
    dict(name='TQQQ', vals=['100', '130', '169', '219.7'], ans='+119.7%', at=0, late=70, on=True)],
                chips=[dict(txt='꾸준히 오를 때는 세 배보다 더, 오르내릴 때는 덜', at=1)], source='산수 예 · 비용 뺌')
B['cost'] = dict(part='vbars', title='2010년 2월부터 지금까지', bars=[
    dict(name='지수 하루 등락 × 3 그대로(비용 0)', txt='357배', v=357.0, at=0),
    dict(name='실제 TQQQ', txt='238.1배', v=238.1, at=0, on=True)],
                 chips=[dict(txt='1년 비용 TQQQ 2.42%', at=1), dict(txt='QLD 1.22%', at=2), dict(txt='2010년 전 계산값에도 같은 비용', at=3),
                        dict(txt='금리가 높던 때는 실제 비용이 더 컸을 수 있음', at=4)],
                 source='자료: Yahoo Finance 일봉 · 비용 = 357배가 238.1배로 줄어드는 1년 비용(계산값) · 2010-02-11 → 2026-11-27')
B['since2010'] = dict(part='hbars', title='TQQQ 상장일에 사서 지금까지', rows=[
    dict(name='나스닥100 지수(배당 뺌)', txt='15.1배', v=15.1, at=0),
    dict(name='QQQ(배당 넣음)', txt='17.2배', v=17.2, at=1),
    dict(name='QLD', txt='87.4배', v=87.4, at=1),
    dict(name='TQQQ', txt='238.1배', v=238.1, at=2, on=True)],
                      chips=[dict(txt='TQQQ = QQQ의 13.8배', at=2)], source=SRC_Y + ' · 2010-02-11 → 2026-11-27')
B['sonpum'] = dict(part='sonpum', name='TQQQ', tags=['해외 ETF', '레버리지'], desc='나스닥100 지수의 하루 등락을 3배로 따라가는 ETF · 2010-02-11 상장',
                   price='48.85', priceSub='달러 · 2026-11-27 종가', tabs=['1년', '3년', '5년', '10년', '상장 이후'], tab=4,
                   chart=dict(pts=pts(tq, 4), end='238.1배', band=[yf(P21), yf(LOW21)], bandTxt='−81.7%', bandSub='2021-11 → 2022-12', xticks=[2010, 2014, 2018, 2022, 2026],
                              unit='수정 종가 · 상장일 = 1배'),
                   under=dict(title='고점 대비', sub='그날까지 가장 높았던 가격에서 얼마나 내려와 있었나', pts=[[yf(d), round(x, 4)] for d, x in dd[::4]], low='−81.7%', lowAt=yf(LOW21)),
                   table=dict(title='기간별 수익률', sub='2026-11-27 기준 · 수정 종가', cols=['QQQ', 'QLD', 'TQQQ'],
                              rows=[dict(k=k, v=v) for k, v in SON_RET.items()] + [dict(k='상장일부터', v=['17.2배', '87.4배', '238.1배'], x=True)]),
                   facts=[dict(k='고점 → 바닥', v='2021-11-19 → 2022-12-28'), dict(k='빠진 폭', v='−81.7%', down=True), dict(k='그 고점에 산 돈 원금 회복', v='2024-12-04', at=2),
                          dict(k='1년에 빠진 비용(계산값)', v='2.42%')],
                   source='가격: Yahoo Finance 수정 종가(분배금 다시 넣음·액면분할 반영) · 2026-11-27까지 · 계산·비교 자료이며 매수·매도 권유가 아닙니다')
L00 = [dict(name='나스닥100 지수', pts=pts(c00['n'], 4), color='ink2', w=4, end='5.83배', at=1),
       dict(name='QLD', pts=pts(c00['q'], 4), color='grey', w=4, end='3.5배', at=2),
       dict(name='TQQQ', pts=pts(c00['t'], 4), color='accent', w=6, end='?', at=0)]
B['peak2000'] = dict(part='line', title='2000년 3월 10일 고점에 샀다면', xr=[yf(P00), 2027.0], yr=[0, 6.5], base=dict(y=1, txt='원금'), series=L00,
                     marks=[dict(x=yf(dt.date(2002, 10, 7)), y=0.175, txt='나스닥100 지수 2002년 10월 원금의 17.5%', at=0, side='right', ly=2.4),
                            dict(x=yf(dt.date(2015, 7, 16)), y=1.0, txt='나스닥100 지수 2015년 7월 원금 회복', at=0, side='left', ly=3.6),
                            dict(x=yf(dt.date(2020, 8, 24)), y=1.0, txt='QLD 2020년 8월 원금 회복', at=2, color='grey', side='left', ly=4.6),
                            dict(x=yf(dt.date(2009, 3, 9)), y=0.0, txt='TQQQ 2009년 3월 원금 거의 0', at=3, color='accent', side='left', ly=2.0)],
                     fade=dict(x1=yf(T0), txt='2010년 2월 전은 계산값'), xticks=[2000, 2010, 2020], markSolo=True, source='자료: Yahoo Finance ^NDX 일봉 · ' + CALC)
B['card29'] = dict(part='card', title='2000년 3월 10일 고점에 샀다면', big='29%', pre='원금의', label=['2000년 3월 10일 고점에 TQQQ가 있었다면,', '2026년 11월 27일에 남은 돈'],
                   viz=dict(type='lines', series=[dict(name='QLD', pts=pts(c00['q'], 8), color='grey', w=4, end='3.5배'),
                                                  dict(name='나스닥100 지수', pts=pts(c00['n'], 8), color='ink2', w=4, end='5.83배'),
                                                  dict(name='TQQQ', pts=pts(c00['t'], 8), color='accent', w=6, end='원금의 29%')],
                            xr=[yf(P00), 2027.0], yr=[0, 6.5], base=dict(y=1, txt='원금'), fade=dict(x1=yf(T0), txt='2010년 2월 전은 계산값'), xticks=[2000, 2010, 2020]),
                   source='자료: Yahoo Finance ^NDX 일봉 · ' + CALC + ' · 2000-03-10 → 2026-11-27')
B['peak2021'] = dict(part='table', title='2021-11-19 고점에 샀다면 · 실제 가격', cols=['', '가장 낮을 때', '지금'], rows=[
    dict(k='QQQ', v=['원금의 64.9%', '1.66배'], at=0),
    dict(k='QLD', v=['원금의 36.3%', '1.57배'], at=3),
    dict(k='TQQQ', v=['원금의 18.3%', '1.16배'], at=0, on=True)], source=SRC_Y + ' · 2021-11-19 → 2026-11-27')
B['peak2007'] = dict(part='vbars', title='2007-10-31 고점에 샀다면', bars=[
    dict(name='나스닥100 지수', txt='11.94배', v=11.94, at=1), dict(name='TQQQ', txt='49.98배', v=49.98, at=1, on=True)],
                     chips=[dict(txt='금융위기 때 TQQQ 원금의 5.1%', at=0)], note='2010년 2월 전은 계산값', source='자료: Yahoo Finance ^NDX 일봉 · ' + CALC)
B['three'] = dict(part='three', title='고점에 산 세 경우 · TQQQ', cols=[
    dict(when='2000-03-10', big='원금의 29%', sub='26년 지나도 원금 회복 못 함'),
    dict(when='2007-10-31', big='49.98배', sub='나스닥100 지수 11.94배'),
    dict(when='2021-11-19', big='1.16배', sub='QQQ 1.66배')], source='2010년 2월 전은 계산값 · 2021-11-19는 실제 가격')
B['note'] = dict(part='sentence', text='지나간 날짜 가운데 몇 %', sub='앞으로의 확률이 아닙니다')
B['card736'] = dict(part='card', title='1985년 10월부터 거래일마다 샀다면', big='73.6%', label=['20년 들고 있었을 때 TQQQ가', '나스닥100 지수보다 적게 남은 날'],
                    viz=dict(type='hbars', head='들고 있던 기간', rows=[dict(name=a, txt=b, v=v, on=(a == '20년')) for a, b, v in HOLD], max=100, tail='막대 끝 = 100%'),
                    chips=[dict(txt='QLD는 10년 31.8% · 20년 32.5%', at=4)],
                    source='1985-10-01 ~ 2026-11-27 매 거래일에 샀다고 보고 비교 · 2010년 2월 전 TQQQ는 계산값 · FRED로 다시 계산하면 20년 73.8%')
B['bands'] = dict(part='line', title='20년이면 어느 날 샀든 들어가는 두 번', log=True, xr=[1985.75, 2027.0], series=[dict(name='나스닥100 지수', pts=NDXS, color='ink', w=5)],
                  bands=[dict(x0=yf(P00), x1=yf(dt.date(2002, 10, 7)), txt='닷컴 붕괴', at=0), dict(x0=yf(P07), x1=yf(dt.date(2009, 3, 9)), txt='금융위기', at=0),
                         dict(x0=yf(T0), x1=2027.0, txt='2010년 뒤: 이만큼 빠진 때 없음', at=2, soft=True)],
                  xticks=[1990, 2000, 2010, 2020], source='자료: Yahoo Finance ^NDX 일봉 · 1985-10-01 → 2026-11-27')
B['tworow'] = dict(part='groups', title='TQQQ가 나스닥100보다 적게 남은 날', legend=['1985년부터 산 날', '2010년부터 산 날(실제 가격)'], groups=[
    dict(name='1년 들고', bars=[dict(txt='30.2%', v=30.2), dict(txt='24.1%', v=24.1, at=1)]),
    dict(name='10년 들고', bars=[dict(txt='37.4%', v=37.4), dict(txt='0%', v=0, at=2, on=True)], big=True)],
                   chips=[dict(txt='어느 해부터 본 숫자인가', at=5)], source='2010년부터 = 실제 TQQQ·QQQ 가격 · 1985년부터의 2010년 전 TQQQ는 계산값')
B['mdd'] = dict(part='vbars', title='1985년부터 가장 크게 빠진 폭', neg=True, bars=[
    dict(name='나스닥100 지수', txt='−82.9%', v=82.9, at=0), dict(name='QLD', txt='−98.6%', v=98.6, at=2), dict(name='TQQQ', txt='−100.0%', v=100.0, at=2, on=True)],
                chips=[dict(txt='1억 원 → 1,710만 원', at=1)], note='2010년 2월 전은 계산값', source='자료: Yahoo Finance ^NDX 일봉 · ' + CALC)
B['under'] = dict(part='vbars', title='20년 들고 원금보다 적게 끝난 날', bars=[
    dict(name='TQQQ', txt='23.9%', v=23.9, at=1, on=True), dict(name='나스닥100 지수', txt='0%', v=0, at=2)],
                  note='FRED 나스닥100 자료로 다시 계산하면 TQQQ 29.4%', source='1985-10-01부터 거래일마다 산 날 · 2010년 2월 전 TQQQ는 계산값')
B['dots'] = dict(part='dots', title='QLD가 TQQQ보다 더 남은 날', grids=[dict(lab='10년 들고', txt='52.2%', v=52.2, at=0), dict(lab='20년 들고', txt='78.9%', v=78.9, at=1, on=True)],
                 note='점 하나 = 산 날 1%', source='1985-10-01부터 거래일마다 산 날 · 2010년 2월 전은 계산값')
B['qlvtq'] = dict(part='rows', title='QLD와 TQQQ, 언제부터 들었나', rows=[
    dict(k='2000-03-10 고점', v='QLD도 가장 낮을 때 원금의 1.4%', at=0),
    dict(k='2010-02-11 상장일부터', v='TQQQ가 QLD보다 2.72배 많이 남음', at=2),
    dict(k='2021-11-19 고점', v='QLD 1.57배 · TQQQ 1.16배', at=3, on=True)], source='2000년은 계산값 · 2010년 뒤는 실제 가격')
B['rule'] = dict(part='rows', title='해외 레버리지 ETF를 사기 전에', rows=[
    dict(k='사전교육', v='금융투자협회 1시간 · 2025년 12월 시행', at=0),
    dict(k='기본예탁금', v='처음 사는 사람 1천만 원 · 2026년 5월 22일 시행', at=1),
    dict(k='이미 거래하던 사람', v='빼고 새로 시작하는 사람부터', at=3),
    dict(k='1천만 원에 들어가는 돈', v='원화·외화 예수금 · 주식은 일정 비율만', at=4),
    dict(k='외화', v='그날 매매기준율로 환산', at=5)],
                 source='금융위원회 보도자료 2026-01-30 · 금융투자협회 규정 2026년 4월 개정(2026-05-22 시행) · 자세한 적용은 쓰는 증권사 안내')
B['rule2'] = dict(part='rows', title='종목 하나를 2배·3배로 따라가는 ETF', rows=[
    dict(k='기본예탁금', v='현금 3천만 원 · 주식·ETF 인정 안 됨', at=0),
    dict(k='시행', v='2026년 7월 31일 · 이미 가진 사람도 더 살 때 같은 기준', at=1),
    dict(k='사전교육', v='1시간 더 · 2026년 5월 22일부터', at=3),
    dict(k='해외에서 거래해 본 적 있으면', v='이 교육은 면제', at=4),
    dict(k='TQQQ·QLD', v='지수 상품이라 1천만 원 기준', at=5, on=True)],
                  source='금융위원회 보도자료 2026-07-24 · 금융투자협회 규정 2026년 4월 개정')
B['who'] = dict(part='twocol', title='오늘 숫자가 말하는 것', cols=[
    dict(h='한 번에 넣은 목돈', b='산 날이 고점 근처였는지가 결과를 크게 갈랐다', at=1),
    dict(h='매달 나눠 넣는 돈', b='오늘 숫자에 없음', at=2, off=True)], source='한 번에 사서 그대로 둔 경우 · 환율·세금 뺀 달러 기준')
B['check'] = dict(part='sentence', text='레버리지 ETF 수익 숫자를 볼 때', sub='언제부터 본 숫자인지 먼저')
B['summary'] = dict(part='rows', title='오늘 숫자 세 줄', rows=[
    dict(k='1985년부터 산 날', v='20년 들고 TQQQ가 나스닥100보다 적게 남은 날 73.6%', at=0),
    dict(k='고점에 산 날', v='2000년 3월: 원금의 29% · 2007년 10월: 49.98배', at=0),
    dict(k='2010년 2월 뒤 산 날', v='10년 들고 적게 남은 날 0%', at=0, on=True)], source='Yahoo Finance 과거 시세 · 지난 가격으로 계산한 결과이며 앞으로의 수익이 아닙니다')

SCREEN_VALUES = [f'거래일 {NDAYS:,}일(1985-10-01 → 2026-11-27, Yahoo ^NDX 일봉 줄 수)', 'TQQQ 2026-11-27 종가 48.85달러(Yahoo 종가)',
                 'TQQQ 2021-11-19 고점 → 바닥 2022-12-28, 그 고점 가격 회복 2024-12-04(수정 종가)',
                 '기간별 수익률(수정 종가, n년 = 끝날에서 n년 전 그날 또는 그 앞 거래일) QQQ·QLD·TQQQ: ' + ' / '.join(f'{k} ' + ' · '.join(v) for k, v in SON_RET.items()),
                 '들고 있던 기간별 TQQQ가 적게 남은 날(hold_win_out_1208): 3년 28.7% · 5년 33.4% · 15년 58.5%',
                 '산수 예 칸 값: 100 → 110 → 99, 100 → 130 → 91',
                 '표시 위치(calib_out_1208 8~13행): 2000-03-10 고점 뒤 나스닥100 지수 바닥 2002-10-07·원금 회복 2015-07-16, QLD 원금 회복 2020-08-24, TQQQ 바닥 2009-03-09 · 금융위기 띠 2007-10-31 → 2009-03-09']

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    print('판', len(B), list(B)); print(*SCREEN_VALUES, sep='\n')
