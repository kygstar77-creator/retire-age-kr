# BD-1 장 카드(ChapterAsk) 데이터 — 2026-12-08 motion. SN-1 askprops.py 틀(12/8 bare: 밑줄 빈칸 없음·칸 글자 ≥ 질문 0.68배·칸 2줄 이하).
# 글자는 전부 script.md(v1.6) 말·자막·화면 지시에서 온다(assert). 값은 전부 '?'(답은 말이 닿을 때 판이 연다). 8장은 카드 없음(정리 표).
# 출력 bd1_asks.json: {"asks": {"1": {...}, "2", "3", "3-1", "4", "4-1", "5", "6", "7"}, "preview": {"cards": [...]}} — PD bd1props가 asks[장]을 ChapterAsk data에 더해 씀.
# 틀 나눔: 2단 짝 2장(3·3-1) · 가로 셋 1장(4-1) · 세로 짝 6장 — MD-1·SN-1과 같은 자리 같은 틀 3장 이하 assert.
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); EP = os.path.dirname(H)
SC = open(os.path.join(EP, 'script.md'), encoding='utf-8').read()
assert SC.startswith('# BD-1 대본 v1.6'), 'script.md 판이 v1.6이 아님 — 글자 다시 대조'
HD = {}
for h in re.findall(r'^## \[(.+)\]$', SC, re.M):
    k, t = h.split('. ', 1); HD[k] = t
assert list(HD) == ['0', '1', '2', '3', '3-1', '4', '4-1', '5', '6', '7', '8'], list(HD)
NOSP = re.sub(r'\s', '', SC)
A = {
    '1': dict(q=HD['1'], top='2023-12~2024-11 → 2025-12~2026-11', cells=['한가운데 단지 ?%', '내린 단지 ?곳'], layout='col'),
    '2': dict(q=HD['2'], top='노후계획도시 정비 및 지원에 관한 특별법', cells=['분당 선도지구 ?구역', '2026년 분당 특별정비구역 ?개 구역'], layout='col'),
    '3': dict(q=HD['3'], top='발표 뒤 첫해', cells=['먼저 뽑힌 단지 ?%', '안 뽑힌 단지 ?%']),
    '3-1': dict(q=HD['3-1'], top='발표 전 1년→최근 1년', cells=['시범현대 ?%', '가장 덜 오른 곳 ?%']),
    '4': dict(q=HD['4'], top='발표 전 1년→최근 1년', cells=['1996년 이전 준공 ?%', '1997년 이후 ?%'], layout='col'),
    '4-1': dict(q=HD['4-1'], cells=['60㎡ 이하 ?%', '60~85㎡ ?%', '85㎡ 넘음 ?%']),
    '5': dict(q=HD['5'], top='해제 뺀 매매 건수 · 발표 뒤 첫해', cells=['먼저 뽑힌 단지 · 373 → ?건', '안 뽑힌 단지 · 3,167 → ?건'], layout='col'),
    '6': dict(q=HD['6'], cells=['먼저 뽑힌 단지를 가지고 있다면 ?', '안 뽑힌 단지를 가지고 있다면 ?'], layout='col'),
    '7': dict(q=HD['7'], top='같은 자료, 다른 창', cells=['최근 1년 ?', '발표 전 1년→최근 1년 ?'], layout='col'),
}
SILENT = 75


def chk(s):
    for part in re.split(r'\s*[·?=→]\s*|\s*\+\s*|\s*×\s*', s):
        part = part.strip()
        if part: assert re.sub(r'\s', '', part) in NOSP, f'script.md에 없는 말: {part!r} (in {s!r})'


for ch, d in A.items():
    for k in ('q', 'top'):
        if d.get(k): chk(d[k])
    for c in d['cells']: chk(c); assert '?' in c, (ch, c)
    assert len(d['cells']) <= 3
    d.update(mark=-1, bare=True, seed=f'bd1ask{ch}', n=f'{ch}장')
for other in ('MD-1/motion_preview/md1_asks.json', 'SN-1/motion_preview/sn1_asks.json'):
    fp = os.path.join(EP, '..', other)
    if os.path.exists(fp):
        M = json.load(open(fp, encoding='utf-8'))['asks']; sig = lambda d: (d.get('layout', 'row'), len(d.get('cells', [])), bool(d.get('top')))
        same = sum(1 for k in A if k in M and sig(A[k]) == sig(M[k])); assert same <= 3, (other, same); print(other, '같은 자리 같은 틀', same)
prev = [{'data': {**A[ch], 'end': SILENT}, 'frames': SILENT, 'lines': [{'text': '', 'cap': None, 'frames': SILENT, 'audio': None}]} for ch in A]
json.dump({'asks': A, 'preview': {'cards': prev}}, open(os.path.join(H, 'bd1_asks.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(f'ok {len(A)}장 · 글자 전부 script.md v1.6 안')
