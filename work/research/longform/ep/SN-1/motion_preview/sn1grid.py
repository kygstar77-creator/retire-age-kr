# SN-1 371칸 격자(MonthGrid) 재료 — 2026-12-06 motion
# 칸 값: calc.py res[10]를 그대로 다시 돌려 얻고 calc_out_1203.txt·script.md 숫자와 assert(새 숫자 0)
# 글자: script.md 화면 지시·말에서 assert · 줄 길이: voice.json 있으면 그 frames, 없으면 어림
# 12/8: 새 심사관 못함 고침 — open 첫 프레임 큰 물음(hero) · s27 덩어리 확대(zoom 1.85)·날짜 큰 글 · two_grids 사이 '뒤집힌 시작 달 0번'·연도 글자 36·주황 옅게 · trap2 8배 위 잘림(물결)·끝값 64
# 12/7: two_grids(5장 격자 두 장, MonthGrid twin)·trap2(7장 배수 막대 줄, MonthGrid sorted) 더함
# 출력: sn1_grid.json {cells, uses:{…}} (PD SN1.tsx에 part 'grid'로) + _sn1_<쓰임>.json(미리보기 SN1Grid)
import json, os, re, sys, io, contextlib, importlib.util
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); E = os.path.dirname(H)
S = open(os.path.join(E, 'script.md'), encoding='utf-8').read()
C = open(os.path.join(E, 'calc_out_1203.txt'), encoding='utf-8').read()
VJ = os.path.join(E, 'voice.json'); VL = {}
if os.path.exists(VJ):
    V = json.load(open(VJ, encoding='utf-8')); VL = {l['text']: l['frames'] for s in V['sections'] for l in s['lines']}
SAY = [l[2:].strip() for l in S.splitlines() if l.startswith('- ')]
cwd = os.getcwd(); spec = importlib.util.spec_from_file_location('sn1calc', os.path.join(E, 'calc.py')); M = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(M)
os.chdir(cwd)
rows = M.res[10]
assert len(rows) == 371 and rows[0][0] == (1986, 1) and rows[-1][0] == (2016, 11)
# 칸 차례가 1986-01부터 빈 달 없이 이어지는지
for i, r in enumerate(rows): assert r[0] == (1986 + i // 12, 1 + i % 12), r[0]
cells = ''.join('N' if r[1] > r[2] else 'S' for r in rows)
nN, nS = cells.count('N'), cells.count('S')
assert (nN, nS) == (344, 27) and '[10년] 시작 371번 ((1986, 1)~(2016, 11)) · 나스닥100 더 남음 344 · S&P500 더 남음 27' in C
sidx = [i for i, v in enumerate(cells) if v == 'S']
assert sidx == list(range(sidx[0], sidx[0] + 27)) and rows[sidx[0]][0] == (1998, 11) and rows[sidx[-1]][0] == (2001, 1)
assert 'S&P500이 이긴 시작 달 덩어리: 1998-11~2001-01(27)' in C
assert len(rows) - 1 - sidx[-1] == 190 and '그 뒤에서 시작한 190번도 전부 나스닥100이 더 남겼어요.' in S
j = sidx[-1]; assert f'{rows[j][1]:.2f}' == '0.88' and f'{rows[j][2]:.2f}' == '0.94' and cells[j + 1] == 'N'
assert '2001-01 시작 · 나스닥100 0.88배 · S&P500 0.94배' in S
# 화면 지시 그대로
for t in ["1986년 1월부터 2016년 11월까지 371칸", "가로 열두 칸(1월~12월), 세로 31줄(1986~2016)", "칸이 해마다 한 줄씩 주황으로 채워짐 — 1986년 줄부터 아래로",
          "화살표 '내가 처음 산 달은 몇 번 칸?' · 주황 글자", "회색 칸 27개만 밝아짐 — 1998년 끝 줄부터 2001년 1월 칸까지 한 덩어리", "2001년 1월 칸과 2월 칸을 나란히 확대 — 왼쪽 회색, 오른쪽 주황"]:
    assert t in S, t
Q = "10년 뒤, 어느 쪽이 더 남았을까?"; assert f"가운데 큰 글 '{Q}'" in S or f"가운데 큰 글 '{Q.replace('어느 쪽이', '누가')}'" in S   # copywriter 12/6 22:09 '누가=사람' 3/3 → '어느 쪽이'(말 12행과 같음, 대본 11행은 editor 몫)
assert '[자막: 1998-11 ~ 2001-01 시작]' in S and '27번뿐이었고' in S
assert '어느 쪽이 더 남았을까요?' in S and '371번' in S and '시작할 수 있었던 371개 달' in S
for t in ('나스닥100이 더 남긴 건 344번이었어요.', 'S&P500이 더 남긴 건 27번입니다.', '27번이 한 덩어리로 붙어 있어요.', '2001년 1월에 시작한 쪽은 S&P500이 조금 더 남겼습니다.'): assert t in SAY, t

krw = ''.join('N' if r[3] > r[4] else 'S' for r in rows)
assert all(r[3] is not None for r in rows) and krw == cells and '원화(DEXKOUS) 371번: 손해 나스닥100 29 · S&P500 48 · 승패 뒤집힘 0' in C
assert "왼쪽 '달러', 오른쪽 '원화' · 칸 색이 똑같음" in S and '[자막: 원화로 다시 센 승패 · 5·10·15·20년 모두 뒤집힌 시작 달 0번]' in S
assert '뒤집힌 시작 달 0번' in S   # 12/8 두 격자 사이 큰 답 = 자막 167행 글자
assert sum(v > 8 for v in [r[1] for r in rows]) == 28   # 12/8 trap2 cap 8배: 잘리는 막대 28개(물결)
for t in ('371번 전부를 원화로 다시 세어 봤습니다.', '승자가 바뀐 시작 달은 한 번도 없었어요.'): assert t in SAY, t


so_ = sorted(rows, key=lambda r: r[1]); srt = [round(r[1], 4) for r in so_]; win = ''.join('S' if r[2] > r[1] else 'N' for r in so_)
assert win.count('S') == 27 and f'{srt[0]:.2f}' == '0.43' and f'{srt[-1]:.2f}' == '21.06' and '0.43배' in S and '21.06배' in S
assert len(srt) == 371 and f'{srt[185]:.2f}' == '3.78' and '배수 가운데 나스닥100 3.78' in C
assert "줄 세운 371개 배수 막대 · 가운데 막대 하나만 주황 '가운데 값도 한 칸일 뿐'" in S and '[자막: 10년 배수 가운데 값 · 나스닥100 3.78배' in S and '원금' in S


def ln(start, n):
    i = next(j for j, t in enumerate(SAY) if t.startswith(start)); out = []
    for t in SAY[i:i + n]:
        out.append({'text': t, 'audio': None, 'frames': VL.get(t) or round((len(t) / 7.3 + 0.35) * 30), 'cap': None})
    return out
base = dict(y0=1986, cells=cells, monthLabel='월', yearEvery=5)
src = 'FRED NASDAQ100 · Yahoo ^GSPC 월말 종가 · 자체 계산'
uses = {
  # 0장 끝 4줄 앞: 빈 격자가 왼쪽 위부터 켜짐 + 큰 물음
  'open': ('S&P500 vs 나스닥100 · 10년 묻은 시작 달 1986-01 ~ 2016-11', ln('S&P500과 나스닥100, 아무 달', 7),
           dict(seed='sn1o', blank=True, steps=[dict(at=0.9, mode='draw', dur=260), dict(at=4, mode='light', dur=150), dict(at=5, mode='only', val='S')], big=[dict(at=0, text=Q, hero=True), dict(at=4, text='371번', pre='시작 달'), dict(at=5, text='27번', pre='S&P500이 이긴 달')])),
  # 2장: 회색 격자 → 해마다 한 줄씩 주황 → 344·27 → 화살표 물음
  'fill': ('10년 묻기 371번 · 주황 = 나스닥100 더 남음 · 회색 = S&P500 더 남음', ln('그 달 하나하나에서', 10),
           dict(seed='sn1f', blank=True, steps=[dict(at=-1, mode='draw', dur=1), dict(at=2.1, mode='fill', dur=150), dict(at=7, mode='find', text='내가 처음 산 달은 몇 번 칸?')],
                big=[dict(at=3, text='번', pre='나스닥100', accent=True, count=dict(to=nN, from_='N')), dict(at=4, text='27번', pre='S&P500', gray=True)])),
  # 3장: 회색 27칸만 밝게 + 덩어리 동그라미 → 2001년 1월·2월 칸 확대
  's27': ('S&P500이 더 남긴 27번', ln('격자를 다시 보면', 8),
          dict(seed='sn1s', steps=[dict(at=-1, mode='fill', dur=1), dict(at=0.4, mode='only', val='S', zoom=1.85), dict(at=5, mode='pair', pair=[j, j + 1], pairText=['2001년 1월', '2월'])],
               big=[dict(at=1, text='27번', pre='1998-11 ~ 2001-01', gray=True, preZ=84)])),
  # 5장(12/7): 격자 두 장 '달러'·'원화' — 원화 칸은 calc.py res[10]의 원화 배수(r[3]·r[4])로 새로 칠함, 달러 칸과 같음을 assert(뒤집힘 0)
  'two_grids': ('10년 묻기 371번 · 주황 = 나스닥100 더 남음 · 회색 = S&P500 더 남음', ln('371번 전부를 원화로', 3),
          dict(seed='sn1t', yz=36, soft=True, twin=dict(labels=['달러', '원화'], cells=krw, at=0.15, dur=60, mid=dict(pre='뒤집힌 시작 달', text='0번', at=1)))),
  # 7장 trap2(12/7): 나스닥100 10년 배수 371개를 줄 세움, 가운데(186번째) 3.78배만 주황
  'trap2': ('줄 세운 371개 배수 막대 · 나스닥100 · 짙은 회색 = S&P500 더 남음', ln('또 하나, 평균이나', 3),
          dict(seed='sn1b', sorted=dict(vals=srt, win=win, ends=['0.43배', '21.06배'], mid=185, midText='3.78배', note='가운데 값도 한 칸일 뿐', base='원금', atMid=0, atNote=2, cap=8))),
}
# count.from_ → from(파이썬 예약어 피함)
for u in uses.values():
    for b in u[2].get('big', []):
        if 'count' in b: b['count'] = {'to': b['count']['to'], 'from': b['count']['from_']}
out = {'title': 'SN-1 371칸 격자', 'source': src, 'cells': cells, 'uses': {}}
for k, (title, lines, d) in uses.items():
    data = {**base, **d}; fr = sum(l['frames'] for l in lines) + 12
    if k == 'two_grids': src = 'FRED NASDAQ100 · DEXKOUS · Yahoo ^GSPC 월말 종가 · 자체 계산'
    else: src = 'FRED NASDAQ100 · Yahoo ^GSPC 월말 종가 · 자체 계산'
    s = {'key': k, 'kind': 'mo', 'title': title, 'sub': None, 'chapter': '', 'source': src, 'data': data, 'lines': lines, 'frames': fr}
    out['uses'][k] = s
    json.dump({'s': s}, open(os.path.join(H, f'_sn1_{k}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
json.dump(out, open(os.path.join(H, 'sn1_grid.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('cells', len(cells), 'N', nN, 'S', nS, '2001-01 idx', j, {k: v['frames'] for k, v in out['uses'].items()})
