# LEV-1 판 재료(12/18 v3 디자인 채택) — 옛 종이 판 22장(research/visual/LEV-1-shots/lev1boards.py PNG)을 대신한다.
# 판 글자는 전부 props 문자열로 두고(lfrender text가 본다) 그림은 video/src/parts/lev1kit.tsx(LBoard)가 그린다.
# 숫자: loop/slot1216 Yahoo 일봉(yh_*_1208.json)·calib 방식 연 비용(3배 2.42%·2배 1.22%)으로 다시 내고, 대본·research.md 값과 다르면 멈춘다.
# 생김새: design_1218/tokens.md(사장님 12/18 "추천안으로 가자") — 흰 바탕·주황 띠·결론 제목·출처 왼쪽 아래, 카드·알약·꼬리표 없음. 손품 화면만 옛 꼴 유지(코디 12/18). 로고·앱 화면 복사·목표가·권유 없음.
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

# 12/18 디자인 채택(design_1218/tokens.md): 판은 흰 바탕 한 장, 제목 = 결론 한 문장, 부제 = 무엇을·단위·기간, 출처는 왼쪽 아래(부품이 '출처: '를 붙임).
# 화면 글자에 '·' 잇기 없음(쉼표·마침표), 알약 칩 없음(notes = 점·지시선 없는 짧은 덧말, 박자 at). 그래프는 parts/gfx 부품(Line·BarV)과 lev1kit의 로그선·아래 막대.
SRC_Y = 'Yahoo Finance 일봉(수정 종가). 환율, 세금 뺀 달러 기준'
CALC = '2010년 2월 전 QLD, TQQQ는 지수 하루 등락 2배, 3배에서 1년 비용 1.22%, 2.42%를 뺀 계산값'
NDXP = pts(N, 6)   # 나스닥100 지수 종가 그대로(로그 눈금)

# 최대 낙폭(소수 둘째 자리) — pre_calc_out 7~9행 −82.9%·−98.6%·−100.0%를 같은 식으로 다시 냄. TQQQ는 0이 아니라 −99.97%(코디 12/18: −100.0%는 전액으로 읽힘)
def mdd_of(series):
    pk, w = 0, 0
    for _, v in series:
        pk = max(pk, v); w = min(w, v / pk - 1)
    return w * 100
MDD = [mdd_of(s) for s in (S1, S2, S3)]
assert [f'{x:.2f}' for x in MDD] == ['-82.90', '-98.61', '-99.97'], MDD
# 2010-02-11 뒤 실제 가격으로 10년 들고 TQQQ < QQQ인 날(real_hold.py와 같은 식) — 0이어야 '없었다'
import bisect
_T, _Q = {d.isoformat(): v for d, v in TQ}, {d.isoformat(): v for d, v in QQ}
_days = sorted(k for k in _T if k >= '2010-02-11' and k in _Q)
_n = _w = 0
for _s in _days:
    _e = f'{int(_s[:4]) + 10}{_s[4:]}'
    if _e > _days[-1]: break
    _t = _days[bisect.bisect_left(_days, _e)]; _n += 1; _w += _T[_t] / _T[_s] < _Q[_t] / _Q[_s]
assert (_n, _w) == (1711, 0), (_n, _w)
assert f'{N[0][1]:.2f}' == '112.14' and f'{N[-1][1]:,.2f}' == '26,726.39', (N[0], N[-1])

# ── 12/18 gfx 부품으로(gfxgate: 옛 칸 lb 금지) — 장면 하나 = GfxSceneProps(work/video/src/parts/gfx/README.md).
# 제목 = 결론 한 문장, 부제 = 무엇을·단위·기간, 출처 = 왼쪽 아래('출처: '는 부품이 붙임). 주황은 화면에 하나. 막대는 0에서(음수 막대 없음 → 낙폭은 list).
# annots[].at = 그 장면 몇 번째 말 줄(+late 프레임) — lev1props.gx()가 프레임으로 바꾼다. 손품 화면만 lev1kit LSonpum(B['sonpum']).
B = {}
G = {}
def col(name, v, label, hl=False, sub=None):
    return {k: x for k, x in dict(name=name, sub=sub, v=v, label=label, hl=hl or None).items() if x is not None}
def row(name, value, hl=False, sub=None):
    return {k: x for k, x in dict(name=name, value=value, sub=sub, hl=hl or None).items() if x is not None}
def yt(*ys): return [dict(t=float(y), label=str(y)) for y in ys]
NDXM = [[t, round(v / 10000, 5)] for t, v in NDXP]   # 지수 종가를 만 단위로(세로축 0, 1, 2, 3만)
_pk, _ddl = 0, []
for _d, _v in N:
    _pk = max(_pk, _v); _ddl.append((_d, _v / _pk * 100))
DD_LOW = [round(dict(_ddl)[dt.date(2002, 10, 7)], 3), round(dict(_ddl)[dt.date(2009, 3, 9)], 3)]
assert f'{100 - DD_LOW[0]:.2f}' == '82.90', DD_LOW   # 닷컴 바닥 = 최대 낙폭
DDP = pts(_ddl, 6)
G['names'] = dict(title='나스닥100을 따라가는 ETF 셋', chart='list', list=dict(rows=[
    row('QQQ', '나스닥100 지수 그대로'), row('QLD', '하루 등락 2배'), row('TQQQ', '하루 등락 3배', hl=True)], nameW=460),
    source='각 ETF 운용사 상품 설명')
G['card238'] = dict(title=['TQQQ 상장일에 산 돈은', '238.1배가 됐다'], sub='2010년 2월 11일에 넣은 1이 2026년 11월 27일 종가로 몇 배가 됐나', chart='barv',
                    barv=dict(cols=[col('QQQ', 17.2, '17.2배'), col('QLD', 87.4, '87.4배'), col('TQQQ', 238.1, '238.1배', True)], max=250, step=125, unit='배'),
                    source=SRC_Y)
G['line1985'] = dict(title=['나스닥100 지수는 1985년 112에서', '2026년 26,726까지 올랐다'],
                     sub=['1985년 10월 1일부터 2026년 11월 27일까지 종가,', f'거래일 {NDAYS:,}일. 세로축 단위는 만'], chart='line',
                     line=dict(x=dict(min=1985.75, max=2027.0, ticks=yt(1990, 2000, 2010, 2020)), y=dict(max=4, step=2),
                               series=[dict(name='지수', end='26,726', pts=NDXM, tone='g1')],
                               annots=[dict(t=NDXM[0][0], v=NDXM[0][1], text='1985년 10월 112', dx=140, dy=-190, at=0, late=30)]),
                     source='Yahoo Finance ^NDX 일봉, 1985-10-01 → 2026-11-27')
G['eq1'] = dict(title=['지수가 하루 +10%, 다음 날 −10%면', 'TQQQ는 9% 줄어든다'], sub='100을 넣었을 때, 비용을 빼고 계산한 예', chart='list',
                list=dict(head=['하루 +10%', '다음 날 −10%', '결과'], nameW=460, rows=[
                    row('나스닥100 지수', ['110', '99', '−1%']), row('TQQQ', ['130', '91', '−9%'], hl=2)],
                    note='잃은 폭이 아홉 배, ‘음의 복리’'), source='자체 계산(산수 예)')
G['eq3'] = dict(title=['지수가 사흘 내리 10% 오르면', 'TQQQ는 119.7% 오른다'], sub='100을 넣었을 때, 날마다 +10%, 비용을 빼고 계산한 예', chart='list',
                list=dict(head=['첫날', '둘째 날', '셋째 날', '결과'], nameW=440, rows=[
                    row('나스닥100 지수', ['110', '121', '133.1', '+33.1%']), row('TQQQ', ['130', '169', '219.7', '+119.7%'], hl=3)],
                    note='꾸준히 오를 때는 세 배보다 더, 오르내릴 때는 덜'), source='자체 계산(산수 예)')
G['cost'] = dict(title=['비용이 없었다면 357배,', '실제 TQQQ는 238.1배였다'], sub='2010년 2월 11일부터 2026년 11월 27일까지 몇 배가 됐나', chart='barv',
                 barv=dict(cols=[col('지수 하루 등락 × 3', 357.0, '357배', sub='비용 0'), col('실제 TQQQ', 238.1, '238.1배', True)], max=400, step=200, unit='배'),
                 source='Yahoo Finance 일봉. 1년 비용(계산값): 357배가 238.1배가 되는 비용')
G['cost2'] = dict(title=['1년 비용은 TQQQ 2.42%,', 'QLD 1.22%였다'], chart='list', list=dict(nameW=460, rows=[
    row('TQQQ', '1년 2.42%', hl=True), row('QLD', '1년 1.22%'), row('2010년 전', '계산값에도 같은 비용'), row('금리가 높던 때', '실제 비용이 더 컸을 수 있음')]),
                  source=G['cost']['source'])
# 12/19 코디: 238.1배와 한 판이면 15.1배 막대가 12px — 대사 박자대로 나눈다(줄 1·2 = 지수·QQQ·QLD, 줄 3 'TQQQ는 그 QQQ의 13.8배' = QQQ·TQQQ). 숫자·대사 그대로
G['since2010'] = dict(title=['2010년 상장일에 샀다면', 'QLD는 87.4배가 됐다'], sub='2010년 2월 11일에 넣은 1이 2026년 11월 27일 종가로 몇 배가 됐나', chart='barv',
                      barv=dict(cols=[col('나스닥100', 15.1, '15.1배', sub='지수, 배당 뺌'), col('QQQ', 17.2, '17.2배', sub='배당 넣음'),
                                      col('QLD', 87.4, '87.4배', True)], max=100, step=50, unit='배'), source=SRC_Y)
G['since2010t'] = dict(title=['2010년 상장일에 샀다면', 'TQQQ는 QQQ의 13.8배가 됐다'], sub=G['since2010']['sub'], chart='barv',
                       barv=dict(cols=[col('QQQ', 17.2, '17.2배', sub='배당 넣음'), col('TQQQ', 238.1, '238.1배', True)], max=250, step=125, unit='배'), source=SRC_Y)
chk('13.8배', 238.1 / 17.2, 13.8, 1)
B['sonpum'] = dict(part='sonpum', name='TQQQ', tags=['해외 ETF', '레버리지'], desc='나스닥100 지수의 하루 등락을 3배로 따라가는 ETF, 2010-02-11 상장',
                   price='48.85', priceSub='달러, 2026-11-27 종가', tabs=['1년', '3년', '5년', '10년', '상장 이후'], tab=4,
                   chart=dict(pts=pts(tq, 4), end='238.1배', band=[yf(P21), yf(LOW21)], bandTxt='−81.7%', bandSub='2021-11 → 2022-12', xticks=[2010, 2014, 2018, 2022, 2026],
                              unit='수정 종가, 상장일 = 1배'),
                   under=dict(title='고점 대비', sub='그날까지 가장 높았던 가격보다 얼마나 낮았나', pts=[[yf(d), round(x, 4)] for d, x in dd[::4]], low='−81.7%', lowAt=yf(LOW21)),
                   table=dict(title='기간별 수익률', sub='2026-11-27 기준, 수정 종가', cols=['QQQ', 'QLD', 'TQQQ'],
                              rows=[dict(k=k, v=v) for k, v in SON_RET.items()] + [dict(k='상장일부터', v=['17.2배', '87.4배', '238.1배'], x=True)]),
                   facts=[dict(k='고점 → 바닥', v='2021-11-19 → 2022-12-28'), dict(k='빠진 폭', v='−81.7%', down=True), dict(k='그 고점에 산 돈 원금 회복', v='2024-12-04', at=2),
                          dict(k='1년에 빠진 비용(계산값)', v='2.42%')],
                   source='가격: Yahoo Finance 수정 종가(분배금 다시 넣음, 액면분할 반영), 2026-11-27까지. 계산과 비교 자료이며 매수, 매도 권유가 아닙니다')
# 판 9+10 한 장(코디 12/18, 견본 cmp_b_lev1): 표시 넷을 한 화면에 — 글이 서로 안 겹치게 왼쪽 위 빈 곳에 층층이
G['peak2000'] = dict(title=['2000년 고점에 산 TQQQ,', '원금의 29%가 남았다'], sub='2000년 3월 10일에 넣은 1이 2026년 11월 27일까지 몇 배가 됐나, 일별', chart='line',
                     line=dict(x=dict(min=yf(P00), max=2027.0, ticks=yt(2000, 2005, 2010, 2015, 2020, 2025)), y=dict(max=8, step=4, unit='배', ref=dict(v=1, label='원금 1')),
                               series=[dict(name='나스닥100 지수', end='5.83배', pts=pts(c00['n'], 4), tone='g1'), dict(name='QLD', end='3.5배', pts=pts(c00['q'], 4), tone='g2'),
                                       dict(name='TQQQ', end='0.29배', pts=pts(c00['t'], 4), tone='acc')],
                               shade={'from': yf(P00), 'to': yf(T0), 'label': '2010년 2월 전은 계산값'},
                               annots=[dict(t=yf(dt.date(2002, 10, 7)), v=0.175, text='나스닥100 지수 2002년 10월 원금의 17.5%', dx=40, dy=-318, at=0),
                                       dict(t=yf(dt.date(2015, 7, 16)), v=1.0, text='나스닥100 지수 2015년 7월 원금 회복', dx=-300, dy=-323, at=0, late=60),
                                       dict(t=yf(dt.date(2020, 8, 24)), v=1.0, text='QLD 2020년 8월 원금 회복', dx=-200, dy=-383, at=2),
                                       dict(t=yf(dt.date(2009, 3, 9)), v=0.0, text='TQQQ 2009년 3월 원금이 거의 다 사라짐', dx=40, dy=-260, at=3)]),
                     source='Yahoo Finance ^NDX 일봉. ' + CALC)
# 12/19 글자 54px: 주석 넷이 한 판에서 겹침 → 말 줄마다 판 하나(주석 자리는 선이 낮은 왼쪽 위 빈 곳, 그림 x 290~1400 · y 442~776 기준)
_p0 = G['peak2000']['line']; _p0['series'][0]['name'] = '지수'; _a0 = _p0.pop('annots')
_p0['y']['ref']['label'] = ''   # 12/19 최종 렌더 겹침 관문: 54px 축 글자에서 '원금 1'이 눈금 '0'과 겹침(1배 간격 42px < 글자 66px) — 점선만 남기고 원금은 주석('원금 회복')·부제('넣은 1')가 말한다
for _k in ('peak2000b', 'peak2000c'): G[_k] = json.loads(json.dumps(G['peak2000']))
_p0['annots'] = [{**_a0[0], 'text': '지수 2002년 10월 원금의 17.5%', 'dx': 15, 'dy': -211}, {**_a0[1], 'text': '지수 2015년 7월 원금 회복', 'dx': -635, 'dy': -71}]
G['peak2000b']['line']['annots'] = [{**_a0[2], 'dx': -697, 'dy': -126, 'at': 0}]
G['peak2000c']['line']['annots'] = [{**_a0[3], 'dx': -372, 'dy': -208, 'at': 0}]
G['peak2021'] = dict(title=['2021년 고점에 샀다면', 'TQQQ가 QQQ보다 적게 남았다'], sub='2021년 11월 19일에 넣은 1, 실제 가격', chart='list',
                     list=dict(head=['가장 낮을 때', '지금'], nameW=460, rows=[
                         row('QQQ', ['원금의 64.9%', '1.66배']), row('QLD', ['원금의 36.3%', '1.57배']), row('TQQQ', ['원금의 18.3%', '1.16배'], hl=1)]),
                     source=SRC_Y + ', 2021-11-19 → 2026-11-27')
G['peak2007'] = dict(title=['2007년 고점에 산 TQQQ는', '49.98배가 됐다'], sub='2007년 10월 31일에 넣은 1이 2026년 11월 27일까지 몇 배가 됐나', chart='barv',
                     barv=dict(cols=[col('나스닥100 지수', 11.94, '11.94배'), col('TQQQ', 49.98, '49.98배', True)], max=50, step=25, unit='배',
                               note='금융위기 때 TQQQ 원금의 5.1%'), source='Yahoo Finance ^NDX 일봉. ' + CALC)
# 판 13: 0.29와 49.98은 막대로 못 견줌 → 작은 표 3줄(코디 12/18). 2000·2007은 QQQ 실제 값이 아니라 지수 계산값이라 칸마다 이름을 붙인다
G['three'] = dict(title=['고점에 산 세 번,', 'TQQQ 결과는 모두 달랐다'], sub='고점에 넣은 1이 2026년 11월 27일까지 몇 배가 됐나', chart='list',
                  list=dict(head=['산 뒤 TQQQ', '같은 때 나스닥100'], nameW=480, rows=[
                      row('2000년 3월 고점', ['0.29배', '지수 5.83배']), row('2007년 10월 고점', ['49.98배', '지수 11.94배']), row('2021년 11월 고점', ['1.16배', 'QQQ 1.66배'])]),
                  source='Yahoo Finance 일봉. 2010년 2월 전 TQQQ는 계산값, 2021-11-19는 실제 가격')
G['note'] = dict(title='지난 결과일 뿐, 앞으로도 그렇다는 보장은 없다', chart='ask',   # 값 없는 판 = ask 배치(코디 12/18)
                 source='Yahoo Finance ^NDX 일봉, 1985-10-01 → 2026-11-27')
G['card736'] = dict(title=['20년 보유하면 TQQQ가 지수보다', '못한 날이 73.6%였다'],
                    sub='1985년 10월부터 거래일마다 산 날 중 TQQQ가 지수보다 못한 날(%)', chart='barv',
                    barv=dict(cols=[col(a, v, b.rstrip('%'), a == '20년') for a, b, v in HOLD], max=100, step=50, unit='%', note='QLD는 10년 31.8%, 20년 32.5%'),
                    source='1985-10-01 ~ 2026-11-27 매 거래일. 2010년 2월 전 TQQQ는 계산값. FRED로 다시 계산하면 20년 73.8%')
# 옛 로그선 띠 판 → 고점 대비 남은 몫(0~100%): gfx Line은 0부터 보통 눈금이라 지수 그대로면 두 번 무너진 게 안 보인다
G['bands'] = dict(title=['20년을 보유하면 언제 샀든', '닷컴 붕괴나 금융위기를 한 번은 겪었다'], sub=['나스닥100 지수 종가가 그날까지 가장 높았던 종가의 몇 %였나,', '1985년 10월부터 2026년 11월까지'], chart='line',
                  line=dict(x=dict(min=1985.75, max=2027.0, ticks=yt(1990, 2000, 2010, 2020)), y=dict(max=100, step=50, unit='%'),
                            series=[dict(name='나스닥100 지수', pts=DDP, tone='g1')],
                            shade={'from': yf(T0), 'to': 2027.0},   # 이름표는 선과 겹쳐서(위 100% 근처) 아래 빈 곳 주석으로
                            annots=[dict(t=yf(dt.date(2002, 10, 7)), v=DD_LOW[0], text='닷컴 붕괴', dx=-160, dy=-60, at=0, late=30),
                                    dict(t=yf(dt.date(2009, 3, 9)), v=DD_LOW[1], text='금융위기', dx=60, dy=-60, at=0, late=50),
                                    dict(t=yf(T0) + 0.6, v=10, text='2010년 뒤, 새로 이만큼 빠진 때 없음', dx=0, dy=-10, dot=False, at=2)]),
                  source='Yahoo Finance ^NDX 일봉, 1985-10-01 → 2026-11-27')
# 12/19 글자 54px: 높이 222px 칸에 주석 셋이 안 들어가 두 판으로(견본 s23a·s23b) — ① 53·54줄 닷컴 붕괴·금융위기 ② 55줄 2010년 뒤 음영 + 주석
_an = G['bands']['line'].pop('annots'); _sh = G['bands']['line'].pop('shade')
G['bands2'] = json.loads(json.dumps(G['bands']))
G['bands']['line']['annots'] = [{**_an[0], 'dx': -300, 'dy': -100}, {**_an[1], 'dx': 40, 'dy': 30}]
G['bands2']['line']['shade'] = _sh; G['bands2']['line']['annots'] = [{**_an[2], 'v': 10, 'dx': -25, 'dy': -10, 'at': 0}]
# 12/19 코디(심사 '말은 TQQQ, 화면은 지수 낙폭선'): 장면 27(bands)에만 같은 식의 TQQQ 선(2010년 2월 전 계산값 S3)을 함께
_pk3, _dd3 = 0, []
for _d, _v in S3:
    _pk3 = max(_pk3, _v); _dd3.append((_d, _v / _pk3 * 100))
chk('TQQQ 닷컴 바닥', 100 - min(v for _, v in _dd3), 99.97, 2)
G['bands']['line']['series'] = [dict(name='', end='지수', pts=DDP, tone='g1'), dict(name='', end='TQQQ', pts=pts(_dd3, 6), tone='acc')]   # 선 이름표: 두 선이 무엇인지 · 12/19 편집: 끝 숫자(86%·28%) 뺌 — TQQQ 28%(2000-03-27 계산값 최고가 대비)가 3·7장 '원금의 29%/0.29배'(2000-03-10 산 날 대비)와 기준이 달라 한 이야기에 숫자 둘로 보임, 이 판 요점은 닷컴·금융위기 낙폭
G['bands']['sub'] = ['그날까지 가장 높았던 종가의 몇 %였나, 1985년 10월부터.', '2010년 2월 전 TQQQ는 계산값']
G['bands']['source'] = 'Yahoo Finance ^NDX 일봉, 1985-10-01 → 2026-11-27. ' + CALC
G['bands']['line']['annots'][0].update(dx=60, dy=-180)   # '닷컴 붕괴' 글자가 1990년대 TQQQ 선 위에 얹혀 → 2003~2008년 위 빈 곳으로
G['tworow'] = dict(title=['2010년 2월 이후 사서 10년 보유했다면', 'TQQQ가 QQQ보다 못한 날은 없었다'],
                   sub='1985년부터는 나스닥100 지수, 2010년부터는 QQQ보다 못한 날', chart='barv',
                   barv=dict(cols=[col('1년 보유', 30.2, '30.2%', sub='1985년부터'), col('1년 보유', 24.1, '24.1%', sub='2010년부터'),
                                   col('10년 보유', 37.4, '37.4%', sub='1985년부터'), col('10년 보유', 0, '0%', True, sub='2010년부터')], max=40, step=20, unit='%'),
                   source='2010년부터 = 실제 TQQQ, QQQ 가격. 1985년부터의 2010년 전 TQQQ는 계산값')
# 편집 12/18: 말(82.9%·98.6%)과 맞춤, TQQQ만 −99.97%
# 12/19 코디: '1억 원 → 1,710만 원'(말 63줄)을 부제에서 강조값으로, 계산값 표시는 부제에 짧게. 주황은 한 판에 하나 → 1,710만 원(−99.97%는 제목이 말함)
chk('1억 → 1,710만', 1e8 * DD_LOW[0] / 100 / 1e4, 1710, 0)
G['mdd'] = dict(title=['가장 크게 빠졌을 때 TQQQ는', '−99.97%, 지수는 −82.9%였다'], sub='1985년 10월부터 고점에서 바닥까지, QLD와 TQQQ는 계산값', chart='list',
                list=dict(nameW=520, rows=[row('나스닥100 지수', '−82.9%'), row('지수에 넣은 1억 원', '1,710만 원', hl=True), row('QLD', '−98.6%'), row('TQQQ', '−99.97%')]),
                source='Yahoo Finance ^NDX 일봉. ' + CALC)
G['under'] = dict(title=['20년 보유해도 TQQQ가', '손해를 본 날이 23.9%였다'], sub='1985년 10월부터 거래일마다 사서 20년 보유했을 때, 원금보다 적게 끝난 날', chart='barv',
                  barv=dict(cols=[col('TQQQ', 23.9, '23.9%', True), col('나스닥100 지수', 0, '0%')], max=30, step=15, unit='%',
), source='1985-10-01부터 거래일마다 산 날. 2010년 2월 전 TQQQ는 계산값. FRED 나스닥100 자료로 다시 계산하면 TQQQ 29.4%')
G['dots'] = dict(title=['20년 보유하면 QLD가 TQQQ보다', '나았던 날이 78.9%였다'], sub='1985년 10월부터 거래일마다 산 날 가운데 QLD가 TQQQ보다 나았던 날', chart='barv',
                 barv=dict(cols=[col('10년 보유', 52.2, '52.2%'), col('20년 보유', 78.9, '78.9%', True)], max=100, step=50, unit='%'),
                 source='1985-10-01부터 거래일마다 산 날. 2010년 2월 전은 계산값')
G['qlvtq'] = dict(title=['QLD와 TQQQ,', '언제 샀나에 따라 갈렸다'], chart='list', list=dict(nameW=560, rows=[
    row('2000년 3월 고점', 'QLD도 가장 낮을 때 원금의 1.4%'), row('2010년 상장일부터', 'TQQQ가 QLD의 2.72배'),
    row('2021년 11월 고점', 'QLD 1.57배, TQQQ 1.16배', hl=True)]), source='2000년은 계산값. 2010년 뒤는 실제 가격')
_RULE_SRC = '금융위원회 보도자료 2026-01-30. 금융투자협회 규정 2026년 4월 개정(2026-05-22 시행). 자세한 내용은 증권사 안내 참고'
_RULE2_SRC = '금융위원회 보도자료 2026-07-24. 금융투자협회 규정 2026년 4월 개정'
G['rule'] = dict(title=['해외 레버리지 ETF는', '사전교육 1시간, 기본예탁금 1천만 원'], chart='list', list=dict(nameW=440, rows=[
    row('사전교육', '금융투자협회 1시간, 2025년 12월 시행'), row('기본예탁금', '1천만 원, 2026년 5월 22일 시행'),
    row('누구부터', '처음 사는 사람, 이미 거래하던 사람은 빼고')]),
                 source=_RULE_SRC)
G['rule1b'] = dict(title=['1천만 원에는 예수금과', '주식 일부까지 쳐 준다'], chart='list', list=dict(nameW=520, rows=[
    row('예수금', '원화, 외화 모두'), row('갖고 있는 주식', '일정 비율만'), row('외화', '그날 매매기준율로 원화 환산')]),
                 source=_RULE_SRC)
G['rule2'] = dict(title=['종목 하나를 2배, 3배로', '따라가는 ETF는 현금 3천만 원'], chart='list', list=dict(nameW=520, rows=[
    row('기본예탁금', '현금 3천만 원'), row('주식, ETF', '쳐 주지 않음'), row('시행', '2026년 7월 31일'), row('이미 가진 사람', '더 살 때는 적용')]),
                  source=_RULE2_SRC)
G['rule3'] = dict(title=['이런 상품은 사전교육도 1시간 더,', 'TQQQ와 QLD는 1천만 원 기준'], chart='list', list=dict(nameW=520, rows=[
    row('사전교육', '1시간 더, 2026년 5월 22일부터'), row('해외 거래 해 본 사람', '이 교육은 면제'),
    row('TQQQ, QLD', '지수 상품이라 1천만 원 기준', hl=True)]),
                  source=_RULE2_SRC)
# 12/19 코디: 언제까지 잰 값인지 부제 첫머리에(머리글 줄은 4줄 표가 칸을 넘쳐 gfxgate가 막음), 단위는 원금 대비 배수 하나로(29% → 0.29배)
G['who'] = dict(title=['목돈을 한 번에 넣었다면,', '언제 샀느냐에 따라 결과가 크게 달랐다'], sub='2026년 11월 27일 기준, 한 번에 사서 그대로 둔 경우', chart='list', list=dict(nameW=560, rows=[
    row('2000년 3월 고점', 'TQQQ 0.29배, 지수 5.83배', hl=True), row('2021년 11월 고점', 'TQQQ 1.16배, QQQ 1.66배'),
    row('2010년 2월 상장일', 'TQQQ 238.1배'), row('이 계산에 없는 것', '매달 나눠 사기, 환율, 세금')]),   # 12/19 새 심사관 7장 '못함'(두 줄·'오늘 숫자에 없음') → 말 '산 날이 갈랐다'의 실제 값
                source='한 번에 사서 그대로 둔 경우. 환율, 세금 뺀 달러 기준')
# 12/19 코디: 7장 s43 실사(코인 시세 두 모니터) → 우리 그래프. TQQQ 실제 가격이 2026-11-27에서 끝나고 오른쪽은 비워 둔다(대사 '지난 숫자로 알 수 없고요')
_tq10 = from_(TQ, T0); chk('TQQQ 2010 끝', _tq10[-1][1], 238.1, 1)
G['future'] = dict(title=['2010년 뒤 숫자만 보고', '앞으로를 짐작할 수는 없다'], sub='2010년 2월 11일에 넣은 1이 몇 배가 됐나, 실제 TQQQ', chart='line',
                   line=dict(x=dict(min=yf(T0), max=2040.0, ticks=yt(2010, 2020, 2030, 2040)), y=dict(max=450, step=150, unit='배'),
                             series=[dict(name='TQQQ', end='238.1배', pts=pts(_tq10, 4), tone='acc')],
                             shade={'from': yf(LAST), 'to': 2040.0, 'label': '이 뒤는 아무도 모른다', 'dash': True}),
                   source='Yahoo Finance TQQQ 일봉(수정 종가), 2010-02-11 → 2026-11-27')
G['check'] = dict(title='레버리지 ETF 수익 숫자는, 언제부터 본 숫자인지 먼저', chart='ask',
                  source='TQQQ, QLD 지난 가격: Yahoo Finance 과거 시세(수정 종가)')
G['summary'] = dict(title=['TQQQ는 산 날에 따라', '결과가 크게 갈렸다'], chart='list', list=dict(nameW=460, rows=[
    row('1985년부터 산 날', '20년 보유, 지수보다 못한 날 73.6%'), row('고점에 산 날', '2000년 원금의 29%, 2007년 49.98배'),
    row('2010년 뒤 산 날', '10년 보유, QQQ보다 못한 날 없음', hl=True)]),
                    source='Yahoo Finance 과거 시세. 지난 가격으로 계산한 결과이며 앞으로의 수익이 아닙니다')

SCREEN_VALUES = [f'거래일 {NDAYS:,}일(1985-10-01 → 2026-11-27, Yahoo ^NDX 일봉 줄 수)', 'TQQQ 2026-11-27 종가 48.85달러(Yahoo 종가)',
                 'TQQQ 2021-11-19 고점 → 바닥 2022-12-28, 그 고점 가격 회복 2024-12-04(수정 종가)',
                 '기간별 수익률(수정 종가, n년 = 끝날에서 n년 전 그날 또는 그 앞 거래일) QQQ·QLD·TQQQ: ' + ' / '.join(f'{k} ' + ' · '.join(v) for k, v in SON_RET.items()),
                 '보유 기간별 TQQQ가 지수보다 못한 날(hold_win_out_1208): 3년 28.7% · 5년 33.4% · 15년 58.5%',
                 '산수 예 칸 값: 100 → 110 → 99, 100 → 130 → 91',
                 '표시 위치(calib_out_1208 8~13행): 2000-03-10 고점 뒤 나스닥100 지수 바닥 2002-10-07·원금 회복 2015-07-16, QLD 원금 회복 2020-08-24, TQQQ 바닥 2009-03-09 · 금융위기 띠 2007-10-31 → 2009-03-09']

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    print('판', len(B), list(B)); print(*SCREEN_VALUES, sep='\n')
