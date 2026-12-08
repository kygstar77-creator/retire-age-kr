# SN-1 장 카드 7장(ChapterAsk) 데이터 — 2026-12-07 motion. MD-1 askprops.py 틀 그대로. 글자는 전부 script.md(v1.8) 말·자막·화면 지시에서 온다(assert).
# 출력 sn1_asks.json: {"asks": {"1": {...}, ... "7"}, "preview": {"cards": [...]}} — PD sn1props ask()가 'asks'[ch]를 data에 더해 쓴다(n·head·end는 sn1props가 채움).
# 8장은 카드 없음(정리 표). 말: 1~7장 모두 말 없는 카드 2.5초(sn1props ASK_SILENT 75 — 첫 줄은 실사·격자 몫).
# 틀 나눔(매 편 같은 틀 피함): 2단 짝 1장(2) · 가로 셋 1장(4) · 세로 목록 5장(1 셋, 3·5 짝 둘, 6 셋, 7 번호 셋) — MD-1과 같은 자리 같은 틀 3장 이하
# 12/7 3차(3장 C·5장 A 못함) 고침: 3장 앞·뒤 → 기간 그대로, 5장 달러 28 보이고 원화만 ?(동그라미 뺌)
# 12/7 2차(3·5 못함) 고침: 3장 둘째 칸 답 모호 → 기준 'S&P500 이긴 수' + 앞·뒤 ?번, 5장 '?' 하나에 답 둘 → 원화 기준 나스닥100·S&P500 ?번, 2장 긴 기준 줄 뺌
# 12/7 새 심사관 1차(1·4·5·6 못함) 고침: 칸마다 '?' 값(1·6), 4장 단위·10년, 5장 식 줄 뺌(2.5초에 못 읽음)·'뒤집힌 ?번'(답 0이라 오해) → 원금 아래 달러·원화, 2장 기준 줄이 제목 되풀이 → 격자 모양 줄, 3장 기준 줄 뺌
# 큰 글자는 장 질문, 값은 전부 '?'(답 숫자는 말이 닿을 때 판·격자가 연다). 기준 줄(top)은 대본 말 그대로.
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(H)
SC = open(os.path.join(EP, 'script.md'), encoding='utf-8').read()
assert SC.startswith('# SN-1 대본 v1.8'), 'script.md 판이 v1.8이 아님 — 글자 다시 대조'
HEADS = [re.sub(r'^\[?\d+\.\s*|\]$', '', h).strip() for h in re.findall(r'^## (.+)$', SC, re.M)][:9]
assert len(HEADS) == 9 and HEADS[7] == '함정', HEADS
NOSP = re.sub(r'\s', '', SC)
# 근거 줄(script.md v1.8):
# 1장 29행 화면 '1986 → 2026' · 26·27행 '미국 큰 회사 500곳' · '나스닥 시장의 큰 회사 100곳'
# 2장 47행 자막 '10년 묻기 371번 · 나스닥100 더 남음 … · S&P500 더 남음 …'
# 3장 78행 자막 'S&P500 이긴 10년 시작 달' · 79·80행 '그 앞에서 시작한 10년' · '그 뒤에서 시작한 190번'
# 4장 117행 화면 '5년' '10년' '15년' '20년' · 119행 'S&P500이 이긴 몫'
# 5장 152·153행 화면·자막 '원화 배수 = 달러 배수 × (끝 달 환율 ÷ 시작 달 환율)' · 167행 '뒤집힌 시작 달 0번'
# 6장 186행 화면 '나스닥100만' · '반반' · 'S&P500만' · 189행 '10년 배수 가운데 값' · 187행 '1억'
# 7장 209·224·228행 화면 '지수 ≠ 내 계좌' · '가운데 값도 한 칸일 뿐' · '아직 10년이 안 됨'
# 12/8 2차(judge_1208mo c_asks 편집자 못함): 3장 기준 줄이 제목 되풀이 → 뺌 · '?' 주황 강조·곧은 구분선은 ChapterAsk bare
A = {
    # 12/8 새 심사관(judge_1207 c_asks 못함 2) 고침: 칸 2줄 이하(7장 함정 번호 셋만 예외 — 대본 함정이 셋), 밑줄 빈칸 뺌(bare), 칸 글자 ≥ 질문 0.68배
    #       1장 '비금융' 빠짐 → 자막 28행 꼴 그대로 '미국 대형주 500'·'나스닥 상장 비금융 대형주 100'
    1: dict(q=HEADS[1], top='1986 → 2026', cells=['미국 대형주 500', '나스닥 상장 비금융 대형주 100'], mark=-1, layout='col'),
    2: dict(q=HEADS[2], cells=['나스닥100 더 남음 ?번', 'S&P500 더 남음 ?번'], mark=-1, layout='col'),   # 12/8 가로 짝은 오른쪽 글자가 세로줄에 붙음 → 세로
    3: dict(q=HEADS[3], cells=['1986-01~1998-10 ?번', '2001-02~2016-11 ?번'], mark=-1, layout='col'),
    4: dict(q=HEADS[4], top='S&P500이 이긴 몫', cells=['5년 ?%', '10년 ?%', '15년 ?%'], mark=-1),
    5: dict(q=HEADS[5], top='원금보다 줄어든 시작 달', cells=['나스닥100 28 → ?번', 'S&P500 28 → ?번'], mark=-1, layout='col'),
    6: dict(q=HEADS[6], top='1억 · 10년 배수 가운데 값', cells=['나스닥100만 ?배', '반반 ?배', 'S&P500만 ?배'], mark=-1),
    7: dict(q=HEADS[7], cells=['지수 ≠ 내 계좌', '가운데 값도 한 칸일 뿐', '아직 10년이 안 됨'], mark=-1, layout='col', num=True),
}
for d in A.values(): d['bare'] = True
SILENT = 75   # 2.5초 = sn1props ASK_SILENT


def chk(s):
    for part in re.split(r'\s*[·?=→]\s*|\s*\+\s*|\s*×\s*', s):
        part = part.strip()
        if part: assert re.sub(r'\s', '', part) in NOSP, f'script.md에 없는 말: {part!r} (in {s!r})'


for ch, d in A.items():
    assert d['q'] == HEADS[ch], (ch, d['q'])
    for k in ('q', 'top', 'foot'):
        if d.get(k): chk(d[k])
    for c in d.get('cells', []): chk(c)
    assert d.get('cells'), (ch, 'cells 없으면 옛 카드로 감')
    d['seed'] = f'sn1ask{ch}'; d['n'] = f'{ch}장'
two = sum(1 for d in A.values() if len(d.get('cells', [])) == 2 and d.get('layout') != 'col')
assert two <= 4, f'2단 짝 {two}장 > 4'
# 앞 편(MD-1)과 같은 틀 순서가 아닌지 — 같은 자리 같은 layout·칸 수가 4장 넘으면 반복 템플릿
MDF = os.path.join(EP, '..', 'MD-1', 'motion_preview', 'md1_asks.json')
if os.path.exists(MDF):
    M = json.load(open(MDF, encoding='utf-8'))['asks']
    sig = lambda d: (d.get('layout', 'row'), len(d.get('cells', [])), bool(d.get('foot')))
    same = sum(1 for k in A if str(k) in M and sig(A[k]) == sig(M[str(k)]))
    assert same <= 3, f'MD-1과 같은 자리 같은 틀 {same}장'
    print('MD-1과 같은 자리 같은 틀', same, '장')
prev = [{'data': {**A[ch], 'end': SILENT}, 'frames': SILENT, 'lines': [{'text': '', 'cap': None, 'frames': SILENT, 'audio': None}]} for ch in range(1, 8)]
json.dump({'asks': {str(k): v for k, v in A.items()}, 'preview': {'cards': prev}}, open(os.path.join(H, 'sn1_asks.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'ok 7장 · 2단 짝 {two}장 · 모두 말 없는 카드 {SILENT}프레임 · 글자 전부 script.md v1.8 안')
