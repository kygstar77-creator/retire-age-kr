# MD-1 판 부품 셋(TileMap·StageLadder·RiseOver) 재료 — 2026-12-04 motion
# 숫자: calc_out_1202.txt 표 · 글자: script.md 화면 지시·자막에서 assert · 줄 길이: voice.json(녹음 12/4) 같은 글이면 그 frames, 없으면 어림
# 출력: md1_motion.json {uses:{…}} (PD MD1.tsx Mo에 part 'tiles'·'ladder'·'rise'로) + _md1_<쓰임>.json(미리보기 MD1Part)
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); E = os.path.dirname(H)
S = open(os.path.join(E, 'script.md'), encoding='utf-8').read()
C = open(os.path.join(E, 'calc_out_1202.txt'), encoding='utf-8').read().splitlines()
V = json.load(open(os.path.join(E, 'voice.json'), encoding='utf-8'))
VL = {l['text']: l['frames'] for s in V['sections'] for l in s['lines']}
SAY = [l[2:].strip() for l in S.splitlines() if l.startswith('- ')]

# 표: 단지|단계|전1년 건|최근1년 건|전 ㎡당|최근 ㎡당|변화
rows = {}
for l in C:
    m = re.match(r'^(\d+)\|([^|]+)\|(\d+)\|(\d+)\|([\d,]+)\|([\d,]+)\|([+\-][\d.]+)%$', l)
    if m: rows[int(m[1])] = dict(stage=m[2], n0=int(m[3]), n1=int(m[4]), a=int(m[5].replace(',', '')), b=int(m[6].replace(',', '')), chg=float(m[7]))
assert sorted(rows) == list(range(1, 15)), rows.keys()
lit = [k for k in rows if rows[k]['stage'] == '조합설립인가']; pre = [k for k in rows if rows[k]['stage'] != '조합설립인가']
assert len(lit) == 13 and pre == [3] and "이 중 13곳이 '조합설립인가' 단계로" in S
assert all(rows[k]['b'] > rows[k]['a'] for k in rows) and '오른 단지 14/14' in S
top = max(rows, key=lambda k: rows[k]['a']); over = [k for k in rows if rows[k]['b'] >= 4000 > rows[k]['a']]
assert top == 7 and over == [4, 6] and all(rows[k]['a'] < 4000 for k in rows)
for k in (top,): assert f"그 전 1년 최고 {k}단지 {rows[k]['a']:,}" in S
for k in over: assert f"{k}단지 {rows[k]['b']:,}" in S
assert "가로선 '㎡당 4천만 원'" in S and '㎡당 가운데 값(만원)' in S and "큰 글 '13곳'" in S and "큰 글 '14곳 모두'" in S
assert "'조합설립인가 뒤', 3단지만 '인가 전'" in S and "'관리처분인가 → 이주' 칸에 주황 테두리" in S
# 거래 화살표(4장 끝 지도): 대본 '3단지 두 배 넘게'·'7단지처럼 … 그대로'
arrow = {k: ('up' if rows[k]['n1'] >= rows[k]['n0'] * 2 else 'flat' if abs(rows[k]['n1'] / rows[k]['n0'] - 1) < 0.05 else 'down') for k in rows}
assert arrow[3] == 'up' and arrow[7] == 'flat' and sum(v == 'down' for v in arrow.values()) == 12, arrow
assert '그 3단지 거래가 두 배 넘게 늘었습니다' in S and rows[3]['n0'] == 23 and rows[3]['n1'] == 57 and '23건에서 57건' in S and '7단지처럼 조합설립인가가 났는데도 거래가 그대로인 단지도' in S
# 단계 사다리 — 화면 지시 그대로
m = re.search(r"아래부터 '([^']+)'", S); steps = [x.strip() for x in m[1].split('→')]
assert steps == ['정비구역 지정', '추진위', '조합설립인가', '사업시행인가', '관리처분인가', '이주·철거', '착공', '입주'], steps

def ln(start, n):
    i = next(j for j, t in enumerate(SAY) if t.startswith(start)); out = []
    for t in SAY[i:i + n]:
        fr = VL.get(t) or round((len(t) / 7.3 + 0.35) * 30)
        out.append({'text': t, 'audio': None, 'frames': fr, 'cap': None})
    return out
ids = list(range(1, 15))
src_stage = '서울시 정비몽땅 사업장 목록 · 2026-12-01 확인'; src_tx = '국토교통부 아파트 매매 실거래 2024-12~2026-11 · 자체 계산'
uses = {
  # 0장: 칸마다 '?'
  'tiles_q': ('tiles', '목동 1~14단지', src_tx, ln('그럼 이 단지들 가격은', 2),
              dict(seed='md1q', ids=ids, unit='단지', drawAt=0, steps=[dict(at=0.3, ids=ids, seq=3, q=True)], big=[])),
  # 1장: 13칸 하나씩 주황, 3단지 회색, 큰 글 13곳
  'tiles_lit': ('tiles', '목동 1~14단지 재건축 단계', src_stage, ln('서울시 정비사업 정보 사이트에서', 3),
              dict(seed='md1l', ids=ids, unit='단지', drawAt=-1, steps=[dict(at=1, ids=lit, seq=5, fill='accent'), dict(at=2, ids=pre, fill='gray')],
                   big=[dict(at=1.4, text='13곳', pre='조합설립인가', accent=True), dict(at=2, text='3단지', pre='추진위원회')])),   # 12/4 심사 C: 13곳이 무슨 단계인지 없음
  # 3장: 14칸 모두 주황 + 위 화살표, 큰 글 14곳 모두
  'tiles_up': ('tiles', '㎡당 가운데 값 · 그 전 1년 → 최근 1년', src_tx, ln('결과는 모든 단지가 올랐습니다', 2),
              dict(seed='md1u', ids=ids, unit='단지', drawAt=-1, steps=[dict(at=0, ids=ids, seq=4, fill='accent', arrow='up')],
                   big=[dict(at=0.6, text='14곳 모두', accent=True)])),
  # 4장 끝: 13칸 회색(인가 뒤)·3단지 주황(인가 전) → 거래 화살표
  'tiles_stage': ('tiles', '재건축 단계와 1년 거래', src_stage + ' · ' + src_tx, ln('정리하면, 13개 단지는', 3),   # 12/4 심사 A·B: 제목이 큰 글과 같은 말·김
              dict(seed='md1s', ids=ids, unit='단지', drawAt=-1, steps=[dict(at=0, ids=lit, seq=2, fill='gray'), dict(at=1, ids=pre, fill='accent')] + [dict(at=2 + 0.012 * (k - 1), ids=[k], arrow=arrow[k]) for k in ids],
                   big=[dict(at=0.3, text='13곳', pre='조합설립인가 뒤'), dict(at=1, text='3단지 하나', pre='인가 전', accent=True), dict(at=2, text='23→57건', pre='3단지 1년 거래', accent=True)])),   # 12/4 심사 C: 화살표가 값으로 읽힘 → 거래라고 씀
  # 1장: 계단 그어짐 → 단계 이름 밑줄 → 3단지·13곳 표시
  'ladder_intro': ('ladder', '재건축 단계', src_stage, ln('재건축은 대략 이런 계단을', 4),
              dict(seed='md1a', steps=steps, drawAt=0, under=[dict(step=0, at=1), dict(step=1, at=2), dict(step=2, at=3)],
                   marks=[dict(step=1, text='3단지', at=2.3), dict(step=2, text='13곳', at=3.3, accent=True)])),
  # 6장: 이주까지 남은 두 계단
  'ladder_move': ('ladder', '재건축 단계', src_stage, ln('이주는 관리처분인가 뒤의 일이라', 2),
              dict(seed='md1b', steps=steps, drawAt=-1, under=[dict(step=3, at=1.2), dict(step=4, at=1.5)],
                   marks=[dict(step=2, text='13곳', at=-1)], hi=dict(at=0.3, **{'from': 4, 'to': 5}))),   # 12/6 motion: youtube-loop 12/4 12:46 — 화면 지시 '관리처분인가 → 이주' 칸(옛 3→4는 한 칸 아래)
  # 3장: ㎡당 4천만 원 선
  'rise_over': ('rise', '㎡당 가운데 값 · 그 전 1년 → 최근 1년', src_tx, ln('금액으로 보면 이렇습니다', 4),
              dict(seed='md1r', ids=ids, unit='단지', a=[rows[k]['a'] for k in ids], b=[rows[k]['b'] for k in ids], ymin=2000, ymax=4400, yticks=[2000, 3000, 4000],
                   yname='㎡당 가운데 값(만원)', dropAt=0, line=dict(v=4000, text='㎡당 4천만 원', at=1), top=dict(i=top - 1, text=f"{top}단지 {rows[top]['a']:,}", at=2),
                   riseAt=3, over=[dict(i=k - 1, text=f"{k}단지 {rows[k]['b']:,}") for k in over], overAt=3.3)),
}
_h = uses['ladder_move'][4]['hi']
assert (steps[_h['from']], steps[_h['to']]) == ('관리처분인가', '이주·철거'), _h
out = {}
for u, (part, title, src, lines, data) in uses.items():
    fr = sum(l['frames'] for l in lines) + 20
    sc = {'key': u, 'kind': 'mo', 'title': title, 'sub': None, 'chapter': '', 'source': src, 'data': data, 'lines': lines, 'frames': fr}
    out[u] = {'part': part, 'data': data, 'title': title, 'source': src, 'lines_from': lines[0]['text']}
    json.dump({'part': part, 's': sc}, open(os.path.join(H, f'_md1_{u}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    print(u, part, len(lines), '줄', round(fr / 30, 1), '초', '· 녹음 frames' if all(l['text'] in VL for l in lines) else '· 어림 섞임')
json.dump({'uses': out, 'note': 'PD: MD1.tsx Mo에 part tiles→TileMap · ladder→StageLadder · rise→RiseOver ({...d.p} beats={B})'}, open(os.path.join(H, 'md1_motion.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
