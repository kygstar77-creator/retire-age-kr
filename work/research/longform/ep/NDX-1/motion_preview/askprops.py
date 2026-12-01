# NDX-1 장 카드 7장(ChapterAsk) 데이터 — 2026-12-01 motion. 글자는 전부 script.md(v1.6) 말·자막·화면 지시에서 온다(assert).
# 출력 ndx1_asks.json: {"asks": {"1": {...}, ... "7"}, "preview": {"cards": [...]}} — PD ndx1props가 'asks'[ch]를 data에 더해 쓴다(CC-1 cc1props ask()와 같은 꼴).
# 8장은 카드 없음(정리 표가 그 자리) — motion.md A116 표.
# 틀 나눔(CC-1 심사 교훈): 2단 짝 3장(2·4·5, 4장 이하) · 한 칸 1장(1) · 큰 식 1장(6) · 세로 목록 2장(3 번호 없음, 7 번호) — 짝은 값이 실제로 다른 것만(달러↔원화, 한 번에↔매달)
# 큰 글자에 날짜만 두지 않음: 날짜는 기준 줄(top)에만, 큰 글자는 장 질문.
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(H)
SC = open(os.path.join(EP, 'script.md'), encoding='utf-8').read()
HEADS = [re.sub(r'^\[?\d+\.\s*|\]$', '', h).strip() for h in re.findall(r'^## (.+)$', SC, re.M)]
assert len(HEADS) == 9, HEADS
NOSP = re.sub(r'\s', '', SC)
# 근거 줄(script.md): 1장 28행 자막 '최고 2026-10-06 … 가장 낮은 종가 2026-11-20' · 32행 '고점 대비 %'
# 2장 11행 화면 '얼마나 빠졌나'·'되찾기까지 며칠' · 16행 '1986-01-02 ~ 2026-11-25 · 고점 대비 −10% 넘은 하락'
# 3장 73행 '2000-03-27 고점 4,704.73' · 86~97행 '깊이'·179행 '필요한 상승'·96행 '끼어든 하락'
# 4장 112행 '바닥 −15~−25%에서 멈춘 10번 · 회복' · 162행 141행 '달러 −19.8%' · 53행 '−19.8%'
# 5장 150행 화면 '고점 날 한 번에'·'그날부터 매달 19일 같은 돈'·'본전 날 ?' · 152행 '2021-11-19 고점'
# 6장 171행 '내가 산 날 종가 ÷ 그때까지 가장 높았던 종가 − 1' · 179행 '−20% → +25.0%'(값은 '?')
# 7장 194행 '고점을 되찾았다고 끝이 아니었어요' · 200행 '이 지수와 내 계좌가 다르다' · 205행 '이 표는 종가로만 셌습니다'
A = {
    1: dict(q=HEADS[1], top='최고 2026-10-06 → 가장 낮은 종가 2026-11-20', cells=['고점 대비 ?%'], mark=0),
    2: dict(q=HEADS[2], top='1986-01-02 ~ 2026-11-25 · 고점 대비 −10% 넘은 하락', cells=['얼마나 빠졌나?', '되찾기까지 며칠?'], mark=1),
    3: dict(q=HEADS[3], top='2000-03-27 고점 4,704.73', cells=['깊이 ?%', '필요한 상승 ?%', '끼어든 하락 ?%'], mark=1, layout='col'),
    4: dict(q=HEADS[4], top='바닥 −15~−25%에서 멈춘 10번 · 되찾기까지', cells=['짧으면 ?', '길면 ?'], mark=-1),  # 12/1 r2: 심사 A·C 5점 — 윗줄 '회복 ?일'과 칸 '원화'가 서로 다른 것을 가리킴·달러/원화는 기준 고점이 달라 짝이 흐림 → 110행 '짧으면 석 달, 길면 열 달'
    5: dict(q=HEADS[5], top='2021-11-19 고점', cells=['한 번에 → 본전 ?', '매달 19일 → 본전 ?'], mark=-1, layout='col'),  # 12/1 r2: 심사 A 5점·B 6점 — '본전 날 ?'이 짝과 떨어져 어느 쪽 답인지 모호 → 칸마다 본전(756일↔490일)
    6: dict(q=HEADS[6], top='내가 산 날 종가 ÷ 그때까지 가장 높았던 종가 − 1', foot='−20% → +?%'),
    7: dict(q=HEADS[7], cells=['고점을 되찾았다고 끝이 아니었어요', '이 지수와 내 계좌가 다르다', '이 표는 종가로만 셌습니다'], mark=-1, layout='col', num=True),
}
def chk(s):
    for part in re.split(r'\s*[·?=→]\s*|\s*\+\s*|\s*×\s*', s):
        part = part.strip()
        if part: assert re.sub(r'\s', '', part) in NOSP, f'script.md에 없는 말: {part!r} (in {s!r})'
for ch, d in A.items():
    assert d['q'] == HEADS[ch], (ch, d['q'])
    for k in ('q', 'top', 'foot'):
        if d.get(k): chk(d[k])
    for c in d.get('cells', []): chk(c)
    d['seed'] = f'ndx1ask{ch}'; d['n'] = f'{ch}장'
two = sum(1 for d in A.values() if len(d.get('cells', [])) == 2 and d.get('layout') != 'col')
assert two <= 4, f'2단 짝 {two}장 > 4'
blocks = re.split(r'^## .+$', SC, flags=re.M)[1:]
first = [next(l[2:].strip() for l in b.splitlines() if l.startswith('- ')) for b in blocks]
prev = [{'data': {**A[ch], 'end': 120}, 'frames': 120, 'lines': [{'text': first[ch], 'cap': None, 'frames': 120, 'audio': None}]} for ch in range(1, 8)]
json.dump({'asks': {str(k): v for k, v in A.items()}, 'preview': {'cards': prev}}, open(os.path.join(H, 'ndx1_asks.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'ok 7장 · 2단 짝 {two}장 · 글자 전부 script.md 안')
