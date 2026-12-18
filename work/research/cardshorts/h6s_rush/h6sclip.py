# v3 12/19 이해 2차(47·58): 계약 기준 명시·늦은 신고 칸·매물 말 출처·'값 모름'·'해제'→'취소' — v2는 h6sclip_v2.py
# v2 12/19 이해 1차(43·52·63) 고침: 사업시행인가 줄 뺌·'본 값'→'조회'·매물 장면 앞과 이음·어디서 보는지·'해제 뺌' — v1은 h6sclip_v1.py
# h6s_rush c1clip (PD 2026-12-19 01시) — sn1s_peak/sn1sclip.py 틀 · 12/24 19:20 쇼츠(부동산 축) · H-6 클립 #3
#   py -3.12 work/research/cardshorts/h6s_rush/h6sclip.py   → work/video/h6s_rush.json
# 재료: H-6 롱폼(YE6FXSezHXc) 3장 줄을 12/19 새 실거래로 다시 쓴 11줄(rec.py → lines.json, H-6 tts.json Chirp 3 HD Charon 1.1)
# 숫자: ep/H-6/calc_rush_out_1219.txt(국토교통부 실거래 12/19 받음, 은마 대치동, 해제·공공 매수 뺌) · calc_out_1130.txt(11월 5건, 11/30 받음) · research.md(7월 2일 사업시행계획인가 S14)
# 배경: H-6 실사는 vidclean으로 지워짐 → MD-1 실사(bg/md1/stock, Pexels, md1s 눈 검사 지난 것) 재사용
import os, re, json, sys, subprocess, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
VID = os.path.join(WORK, 'video')
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'H-6')
LN = json.load(open(os.path.join(HERE, 'lines.json'), encoding='utf-8'))
SRC = ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in ('research.md', 'calc_rush_out_1219.txt', 'calc_out_1130.txt'))
TAIL = 36
n = 0


def L(key):
    global n
    n += 1
    l = LN[key]
    assert os.path.exists(os.path.join(VID, 'public', l['audio'])), key
    return {'n': n, 'text': l['text'], 'audio': l['audio'], 'frames': l['frames']}


def sc(kind, label, lines, data):
    ls = [L(t) for t in lines]
    spoken = ' '.join(l['text'] for l in ls)
    strs = []
    walk = lambda x: [walk(y) for y in x] if isinstance(x, list) else ([walk(y) for y in x.values()] if isinstance(x, dict) else (strs.append(x) if isinstance(x, str) else None))
    walk(data)
    for d in re.findall(r'\d[\d,.]*', ' '.join(strs)):
        d = d.rstrip('.,')
        assert d in spoken or d in SRC, f'숫자 {d} — 말 줄·H-6 원문에 없음'
    return {'kind': kind, 'label': label, 'source': None, 'data': data, 'lines': ls, 'frames': sum(l['frames'] for l in ls)}


scenes = [
    sc('vs', '질문', ['Q', 'N82'],
       {'tiles': [['은마아파트 매매', '계약 2025.12~2026.11', '', 0, 'ink'], ['1년 동안', '82건', '', 0, 'accent']], 'fixAt': True}),
    sc('vs', '몰림', ['N6', 'N25', 'N53'],
       {'tiles': [['8월까지', '한 달 많아야 6건', '', 0, 'ink'], ['9월 12건', '10월 25건', '', 0, 'ink'], ['9~11월 석 달에', '82건 중 53건', '', 0, 'accent']], 'fixAt': True}),
    sc('vs', '하루', ['N31', 'WHY'],
       {'tiles': [['10월 31일 하루', '7건 계약', '', 0, 'accent'], ['왜 · 앞으로 값', '이 숫자로는 모름', '', 0, 'ink']], 'fixAt': True}),
    sc('vs', '늦은 신고', ['LATE', 'LAW'],
       {'tiles': [['11월 30일 기준', '11월 계약 5건', '', 0, 'ink'], ['12월 19일 기준', '11월 계약 16건', '', 0, 'accent'], ['신고 기한 30일', '11월분 더 늘 수 있음', '', 0, 'ink']], 'fixAt': True}),
    sc('vs', '매물 수', ['ADS', 'END'],
       {'tiles': [['매물 = 내놓은 집', '팔린 건수와 다름', '', 0, 'accent'], ['팔린 건수는', '국토부 실거래가 공개시스템', '', 0, 'ink']], 'fixAt': True}),
]


def num_at(s_, li, needle):
    """칸 시각 = beatsOf 말 맞춤과 같은 셈(줄 안 글자 자리 비율 · 4프레임 먼저)."""
    t = s_['lines'][li]['text']; off = sum(l['frames'] for l in s_['lines'][:li])
    return max(0, round(off + (s_['lines'][li]['frames'] - 8) * (t.index(needle) / len(t))) - 4)


AT = {0: [(0, '은마'), (1, '82건')], 1: [(0, '6건'), (1, '25건'), (2, '53건')], 2: [(0, '7건'), (1, '왜')],
      3: [(0, '5건'), (0, '16건'), (1, '30일')], 4: [(0, '매물'), (1, '국토부')]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    for t, (li, nd) in zip(tiles, at_): t[3] = num_at(s_, li, nd)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles), s_['label']
    assert all(len(t[0]) <= 12 for t in tiles), [t[0] for t in tiles]
for x in ('12달 2025-12~2026-11: 82건', '2026.09 12', '2026.10 25', '2026.11 16', '2026.08 6', "('2026.10.31', 7)", '2026.11 5', '신고 기한'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
BG = [('38259259', 0), ('38259259', 5),                 # 질문: 서울 아파트
      ('34836711', 0), ('37873585', 0), ('37873585', 6),  # 몰림: 공원 길(12/19 계산기 6185254_0은 CITIZEN 글씨가 안전 영역 밖 걸림)·아파트 밤
      ('6787193', 0), ('39969575', 0),                   # 하루: 계약 봉투·빈 의자 창가
      ('7710596', 0), ('6787193', 6),                    # 늦은 신고: 서류 넘기는 손·봉투(12/19 계산기 6185254_6 CITIZEN 글씨 오른쪽 끝 → 바꿈)
      ('38259259', 12), ('34465237', 0)]                 # 매물 수: 아파트·은행나무 하늘(끝 숨)
CR = {str(c['id']): c for c in json.load(open(os.path.join(VID, 'public', 'bg', 'md1', 'stock', 'credits.json'), encoding='utf-8'))}
allines = [l for s in scenes for l in s['lines']]
assert len(allines) == len(BG), (len(allines), len(BG))
bg = []; at = 0
for k, ((cid, st), l) in enumerate(zip(BG, allines), 1):
    fr = l['frames'] + (TAIL if k == len(BG) else 0)
    src = os.path.join(VID, 'public', 'bg', 'md1', 'stock', cid + '.mp4'); assert os.path.exists(src), cid
    assert CR[cid].get('used'), cid
    assert CR[cid]['sec'] - st >= fr / 30 + 0.3, (cid, CR[cid]['sec'], fr / 30)
    cut = f'bg/md1/cut/rush_{cid}_{st}_r{fr}.mp4'; cp = os.path.join(VID, 'public', cut)
    if not os.path.exists(cp):
        os.makedirs(os.path.dirname(cp), exist_ok=True)
        subprocess.run([FF, '-y', '-v', 'error', '-ss', str(st), '-i', src, '-t', f'{fr / 30 + 0.5:.2f}', '-an', '-r', '30', '-c:v', 'libx264', '-g', '10', '-bf', '0', '-crf', '18', '-pix_fmt', 'yuv420p', cp], check=True)
    bg.append({'src': cut, 'from': at, 'frames': fr, 'start': 0}); at += fr
credits = ' · '.join(sorted({CR[c]['author'] for c, _ in BG})) + ' (Pexels License)'
p = {'fps': 30, 'name': 'h6s_rush', 'v': 2, 'look': 'live', 'question': ['은마 거래, 언제 몰렸나?', '1년 82건 중 53건이 9~11월'], 'hot': '53건',
     'answer': {'label': '은마아파트(대치동) 매매 신고 · 계약 2025-12~2026-11 · 12월 19일 받은 값', 'items': ['8월까지 한 달 많아야 6건 → 9월 12건 · 10월 25건 · 11월 16건', '11월 계약: 11월 30일 기준 5건 → 12월 19일 기준 16건(계약 뒤 30일 안 신고)'], 'arrow': False},
     'base': '국토교통부 아파트 매매 실거래(12/19 받음, 취소된 계약 뺌) · 부동산 거래신고법 제3조(30일) · 파이어맵 계산', 'long': 'YE6FXSezHXc',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'h6s_rush.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'h6s_rush: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷')
print('credits:', credits)
