# md1s_order c1clip (PD 2026-12-18 16시) — md1s_count/md1sclip.py 사본 · 12/23 19:20 쇼츠 · 숫자 MD-1 calc_out_1218(국토부 12/18 다시 받음: 6단지 +26.9%·2단지 +11.9%·3단지 +25.0%·14/14) · research.md 대조 71·72·77행(지정 2024-08-16·2025-12-04)
# md1s_count c1clip (PD 2026-12-18 07시) — md1s_levy/md1sclip.py 사본 · 12/20 19:20 쇼츠(BD-1 클립 예약 풂 자리) · 숫자 MD-1 research.md 대조 64·81행(5단지 +3.8%·7건, 54→7건), 12/18 국토부 다시 받음(calc_out_1218 같은 값)
# md1s_levy c1clip (PD 2026-12-17 22시) — md1s_34py/md1sclip.py 사본 · 12/19 19:20 쇼츠 · 숫자 MD-1 research.md S11(72조 90일)·대조 68·69·98행
# md1s_34py c1clip (PD 2026-12-08 01시) — md1s_member/md1sclip.py 사본 · 12/11 19:20 쇼츠 · 숫자 MD-1 research.md 대조 66·74·84·90행, 54행(1~3건)
# (옛 머리) — md1s_halfprice/md1sclip.py 사본 · 12/9 19:20 쇼츠 · 숫자 MD-1 research.md 대조 65·67·82·85·89·91·92행 — ndx1s_dca/ndx1sclip.py 사본, 줄·장면·배경만 바꿈 (12/8 19:20 쇼츠, 부동산 축)
#   py -3.12 work/research/cardshorts/md1s_halfprice/md1sclip.py   → work/video/md1s_halfprice.json
# 재료: MD-1 롱폼(0cvGtrfgQbw) voice.json 2:1~2:3·3:1~3:5·3:15 그대로 + 새 첫 줄(newline.json, 같은 tts.json) — spec md1s_specs.md #1
# 숫자: MD-1 research.md '# 대조' 60~63행(805·415·14/14·+17.8%)
import os, re, json, sys, subprocess, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
VID = os.path.join(WORK, 'video')
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'MD-1')
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
SRC = ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in ('research.md', 'script.md'))
NEW = json.load(open(os.path.join(HERE, 'newline.json'), encoding='utf-8'))
TAIL = 36
n = 0


def L(key):
    global n
    n += 1
    if key.startswith('NEW'):
        X = NEW if key == 'NEW' else json.load(open(os.path.join(HERE, 'newline_' + key[3:] + '.json'), encoding='utf-8'))   # 12/8 이해 시험: '올해·그 전 해' → '최근 1년·그 전 1년' 새로 받은 줄
        return {'n': n, 'text': X['text'], 'audio': X['audio'], 'frames': X['frames']}
    si, li = map(int, key.split(':'))
    l = V['sections'][si]['lines'][li]
    assert l.get('audio') and os.path.exists(os.path.join(VID, 'public', l['audio'])), key
    return {'n': n, 'text': l['text'], 'audio': l['audio'], 'frames': l['frames']}


def sc(kind, label, lines, data):
    ls = [L(t) for t in lines]
    spoken = ' '.join(l['text'] for l in ls)
    strs = []
    walk = lambda x: [walk(y) for y in x] if isinstance(x, list) else ([walk(y) for y in x.values()] if isinstance(x, dict) else (strs.append(x) if isinstance(x, str) else None))
    walk(data)
    for d in re.findall(r'\d[\d,.]*', ' '.join(strs)):
        d = d.rstrip('.,')
        assert d in spoken or d in SRC, f'숫자 {d} — 말 줄·MD-1 원문에 없음'
    return {'kind': kind, 'label': label, 'source': None, 'data': data, 'lines': ls, 'frames': sum(l['frames'] for l in ls)}


scenes = [   # v3 12/18 이해 2차: 기간 날짜 화면에 없음 2/2 → 칸 '최근 1년 / 2025년 12월~2026년 11월', 나머지 11곳 2/2 → 설명란에 14곳 전부 | v2 12/18 이해 1차: '정비구역 지정' 뜻 3/3·'앞뒤 1년' 기준 3/3 → 1:4 지정 뜻 줄 더함, 칸 '같은 기간 / 최근 1년 vs 그 전 1년' | v1 12/18 16시: 4장 앞(4:1~4:5) 지정 순서 vs 오른 폭 + 1장 지정 시기(1:16·1:17) + 3장 ㎡당 가운데 값(3:1·3:2·3:3) · 3단지는 12/18 다시 받은 값 +25.0%라 새 줄(NEW2)로 '25% 정도' → 12/18 18시 사장님 금지 말(숫자+정도) 4:1·4:2·NEW2 모두 정확한 값으로 새로 받음(NEW3·NEW4·NEW2)
    sc('vs', '지정 순서', ['NEW', '1:4', '1:16', '1:17'],
       {'tiles': [['정비구역 지정', '다시 지어도 된다는 선', '', 0, 'ink'], ['첫 지정', '6단지 · 2024년 8월', '', 0, 'ink'], ['마지막 지정', '1·2·3단지 · 2025년 12월', '', 0, 'accent']]}),
    sc('vs', '맞춰 본 값', ['3:1', '3:2', '3:3'],
       {'tiles': [['비교한 값', '㎡당 가운데 값', '', 0, 'ink'], ['최근 1년', '2025년 12월~2026년 11월', '', 0, 'ink'], ['결과', '14곳 모두 올랐음', '', 0, 'accent']]}),
    sc('bars', '지정 순서와 오른 폭', ['NEW3', 'NEW4', 'NEW2'],
       {'head': '㎡당 가운데 값 · 최근 1년 vs 그 전 1년', 'bars': [['6단지 · 첫 지정', 26.9, '+26.9%', 0, 'ink'], ['2단지 · 마지막 지정', 11.9, '+11.9%', 0, 'ink'], ['3단지 · 2단지와 같은 날', 25.0, '+25.0%', 0, 'accent']]}),
    sc('vs', '정리', ['4:4', '4:5'],
       {'tiles': [['지정 순서대로?', '줄 서지 않음', '', 0, 'accent'], ['이유는', '자료에 적혀 있지 않음', '', 0, 'ink']]}),
]
AT = {0: [(1, 0.3), (2, 0.7), (3, 0.3)], 1: [(0, 0.4), (1, 0.5), (2, 0.2)], 3: [(0, 0.3), (1, 0.6)]}
BAT = {2: [(0, 0.2), (1, 0.2), (2, 0.4)]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    for t, (li, f) in zip(tiles, at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles)
    assert all(len(t[0]) <= 12 for t in tiles), [t[0] for t in tiles]
for i, at_ in BAT.items():
    s_ = scenes[i]; bars = s_['data']['bars']; assert len(bars) == len(at_)
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    for b, (li, f) in zip(bars, at_): b[3] = off[li] + int(s_['lines'][li]['frames'] * f)
CO = open(os.path.join(EP, 'calc_out_1218.txt'), encoding='utf-8').read()
for x in ('6|조합설립인가|49|10|3,160|4,009|+26.9%', '2|조합설립인가|34|18|2,591|2,899|+11.9%', '3|추진위원회승인|23|58|2,755|3,443|+25.0%', '오른 곳 14 / 14'):
    assert x in CO, f'calc_out_1218에 없음 {x}'
for x in ('2024-08-16', '2025-12-04'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
BG = [('38259259', 0), ('6787193', 0), ('37873585', 0), ('38259259', 10),   # 질문·지정 뜻(봉투 여는 손)·6단지 첫 지정·1·2·3단지
      ('39969575', 0), ('7710596', 0), ('34836711', 0),      # ㎡당·가운데 값·모두 올랐다
      ('37873585', 14), ('38259259', 20), ('37873585', 22),  # 6단지·2단지·3단지(막대)
      ('34465237', 0), ('34465237', 8)]                      # 줄 서지 않음·정리
CR = {str(c['id']): c for c in json.load(open(os.path.join(VID, 'public', 'bg', 'md1', 'stock', 'credits.json'), encoding='utf-8'))}
allines = [l for s in scenes for l in s['lines']]
assert len(allines) == len(BG), (len(allines), len(BG))
bg = []; at = 0
for k, ((cid, st), l) in enumerate(zip(BG, allines), 1):
    fr = l['frames'] + (TAIL if k == len(BG) else 0)
    src = os.path.join(VID, 'public', 'bg', 'md1', 'stock', cid + '.mp4'); assert os.path.exists(src), cid
    assert CR[cid].get('used'), cid
    assert CR[cid]['sec'] - st >= fr / 30 + 0.3, (cid, CR[cid]['sec'], fr / 30)
    cut = f'bg/md1/cut/{cid}_{st}_r{fr}.mp4'; cp = os.path.join(VID, 'public', cut)
    if not os.path.exists(cp):
        os.makedirs(os.path.dirname(cp), exist_ok=True)
        subprocess.run([FF, '-y', '-v', 'error', '-ss', str(st), '-i', src, '-t', f'{fr / 30 + 0.5:.2f}', '-an', '-r', '30', '-c:v', 'libx264', '-g', '10', '-bf', '0', '-crf', '18', '-pix_fmt', 'yuv420p', cp], check=True)
    bg.append({'src': cut, 'from': at, 'frames': fr, 'start': 0}); at += fr
credits = ' · '.join(sorted({CR[c]['author'] for c, _ in BG})) + ' (Pexels License)'
p = {'fps': 30, 'name': 'md1s_order', 'v': 1, 'look': 'live', 'question': ['먼저 지정된 단지가 더 올랐나?', '지정 순서대로 줄 서지 않음'], 'hot': '줄 서지 않음',
     'answer': {'label': '국토교통부 실거래 · ㎡당 가운데 값 · 최근 1년 vs 그 전 1년', 'items': ['순서대로 줄 서지 않음 · 같은 날 지정 2단지 +11.9% · 3단지 +25.0%'], 'arrow': False},
     'base': '국토교통부 실거래가(양천구 매매 2024-12~2026-11, 12/18 다시 받음) · 서울시 정비구역 지정 고시(토지이음) · 파이어맵 계산(㎡당 가운데 값)', 'long': '0cvGtrfgQbw',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'md1s_order.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'md1s_order: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷')
print('credits:', credits)
