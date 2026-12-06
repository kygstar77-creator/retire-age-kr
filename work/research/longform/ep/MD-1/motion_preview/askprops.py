# MD-1 장 카드 7장(ChapterAsk) 데이터 — 2026-12-06 motion. NDX-1 askprops.py 틀 그대로. 글자는 전부 script.md(v1.7) 말·자막·화면 지시에서 온다(assert).
# 출력 md1_asks.json: {"asks": {"1": {...}, ... "7"}, "preview": {"cards": [...]}} — PD md1props ask()가 'asks'[ch]를 data에 더해 쓴다(n·head·end는 md1props가 채움).
# 8장은 카드 없음(정리 표 summary가 그 자리).
# 말: 1·2·7장은 말 없는 카드 2.5초(첫 줄이 다른 그림 몫 — 1장 tiles_lit·2장 실사 street·7장 trap1), 3·4·5·6장은 첫 줄(script.md 89·118·148·173행)과 함께.
# 소리: 장 카드 '띠링'(parts/human chime) 하나 — MD1.tsx가 data.n('N장')으로 잡는다(md1props가 n을 넣음). 여기서 따로 소리를 두지 않는다.
# 틀 나눔(CC-1 심사 교훈): 2단 짝 3장(1·2·5, 4장 이하) · 한 칸+식 1장(3) · 세로 목록 3장(4 짝 둘, 6 처지 셋, 7 번호 셋)
# 큰 글자는 장 질문, 값은 전부 '?'(답 숫자는 말이 닿을 때 판·움직임이 연다). 날짜·출처는 기준 줄(top)에만.
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(H)
SC = open(os.path.join(EP, 'script.md'), encoding='utf-8').read()
assert SC.startswith('# MD-1 대본 v1.7'), 'script.md 판이 v1.7이 아님 — 글자 다시 대조'
HEADS = [re.sub(r'^\[?\d+\.\s*|\]$', '', h).strip() for h in re.findall(r'^## (.+)$', SC, re.M)]
assert len(HEADS) == 9, HEADS
NOSP = re.sub(r'\s', '', SC)
# 근거 줄(script.md v1.7):
# 1장 27행 자막 '서울시 정비몽땅 사업장 목록 진행단계 칸 · 2026-12-01 확인' · 24행 "'조합설립인가' 단계" · 25행 '추진위원회 단계'
# 2장 62행 자막 '국토교통부 아파트 매매 실거래 · 계약 해제된 거래 뺌' · 69행 '그 전 1년 … 최근 1년'
# 3장 91행 화면 '거래값 ÷ 전용면적' · 92행 '한가운데 값' · 98행 '단지 14곳의 가운데 +17.8%'(값은 '?')
# 4장 117행 화면 '정비구역 지정 순서(빠른 → 늦은)' · 119행 '가장 먼저 지정된 6단지' · 120행 '맨 끝에 지정된 2단지'
# 5장 157행 자막 '전용 84㎡대 최근 1년(2025-12~2026-11)' · 151행 '거래가 잡힌 단지' · 162행 '한가운데 값'
# 6장 172행 화면 '이미 가진 사람' · '사려는 사람' · '전세로 사는 사람'
# 7장 194·199·204행 화면 '함정 1 · 조합원 지위' · '함정 2 · 거래가 적은 단지의 값' · '함정 3 · 호가와 실거래'
A = {
    1: dict(q=HEADS[1], top='서울시 정비몽땅 사업장 목록 · 2026-12-01 확인', cells=['조합설립인가 ?곳', '추진위원회 ?곳'], mark=0),
    2: dict(q=HEADS[2], top='국토교통부 아파트 매매 실거래 · 계약 해제된 거래 뺌', cells=['그 전 1년 ?건', '최근 1년 ?건'], mark=1),
    3: dict(q=HEADS[3], top='㎡당 가운데 값 · 그 전 1년 → 최근 1년', cells=['한가운데 값 ?%'], mark=0, foot='거래값 ÷ 전용면적'),
    4: dict(q=HEADS[4], top='정비구역 지정 순서(빠른 → 늦은)', cells=['가장 먼저 지정된 6단지 ?%', '맨 끝에 지정된 2단지 ?%'], mark=-1, layout='col'),
    5: dict(q=HEADS[5], top='전용 84㎡대 최근 1년(2025-12~2026-11)', cells=['거래가 잡힌 단지 ?곳', '가장 높은 7단지 ?억'], mark=1),   # 12/6 editor: '한가운데 값 ?억'은 어느 단지 값인지 없음(답이 넷) → 말 '가장 높은 7단지가 29억 원 정도'
    6: dict(q=HEADS[6], cells=['이미 가진 사람', '사려는 사람', '전세로 사는 사람'], mark=-1, layout='col'),
    7: dict(q=HEADS[7], cells=['조합원 지위', '거래가 적은 단지의 값', '호가와 실거래'], mark=-1, layout='col', num=True),
}
# 말과 함께 뜨는 장(첫 줄) — 요청 12/4 13:22 PD: script.md 89·118·148·173행
WITH = {3: '거래가 반으로 줄었으니 값은 어땠을까요.', 4: '그럼 재건축이 빨리 진행된 단지가 더 올랐을까요.',
        5: '숫자를 내 집 크기로 바꿔 볼게요.', 6: '같은 숫자도 처지에 따라 볼 곳이 다릅니다.'}
SILENT = 75   # 2.5초 = md1props ASK_SILENT


def chk(s):
    for part in re.split(r'\s*[·?=→]\s*|\s*\+\s*|\s*×\s*', s):
        part = part.strip()
        if part: assert re.sub(r'\s', '', part) in NOSP, f'script.md에 없는 말: {part!r} (in {s!r})'


for ch, d in A.items():
    assert d['q'] == HEADS[ch], (ch, d['q'])
    for k in ('q', 'top', 'foot'):
        if d.get(k): chk(d[k])
    for c in d.get('cells', []): chk(c)
    assert d.get('cells'), (ch, 'cells 없으면 MD1.tsx Ask가 옛 카드로 감')
    d['seed'] = f'md1ask{ch}'; d['n'] = f'{ch}장'
two = sum(1 for d in A.values() if len(d.get('cells', [])) == 2 and d.get('layout') != 'col')
assert two <= 4, f'2단 짝 {two}장 > 4'
blocks = re.split(r'^## .+$', SC, flags=re.M)[1:]
first = [next(l[2:].strip() for l in b.splitlines() if l.startswith('- ')) for b in blocks]
for ch, t in WITH.items(): assert first[ch] == t, (ch, first[ch])
LN = SC.split('\n')
for ch, n in zip(WITH, (89, 118, 148, 173)): assert LN[n - 1] == '- ' + WITH[ch], (ch, n, LN[n - 1])
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
VF = {l['text'].strip(): l['frames'] for s in V['sections'] for l in s['lines']}
prev = []
for ch in range(1, 8):
    if ch in WITH:
        t = WITH[ch]; fr = VF.get(t) or round((len(re.sub(r'\s', '', t)) / 7.3 + 0.35) * 30)
        prev.append({'data': {**A[ch], 'end': fr}, 'frames': fr, 'lines': [{'text': t, 'cap': None, 'frames': fr, 'audio': None}]})
    else:
        prev.append({'data': {**A[ch], 'end': SILENT}, 'frames': SILENT, 'lines': [{'text': '', 'cap': None, 'frames': SILENT, 'audio': None}]})
json.dump({'asks': {str(k): v for k, v in A.items()}, 'preview': {'cards': prev}}, open(os.path.join(H, 'md1_asks.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'ok 7장 · 2단 짝 {two}장 · 말 없는 카드 1·2·7장 {SILENT}프레임 · 첫 줄과 함께 3·4·5·6장 · 글자 전부 script.md v1.7 안')
