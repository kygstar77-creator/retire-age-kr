# v2 12/18 진행 담당: 사장님 금지 말('4%쯤'·'센 값·센 거래'·'나눠 보세요') 뺌 — 새 줄 NEW3(첫 줄 3.8%)·NEW4(1년 비교)·NEW5(끝 줄 거래 건수), 숫자는 research.md 대조 64·81행 그대로 · v1은 md1sclip_v1.py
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


scenes = [   # v2 12/18 이해 1차: 4%쯤↔+3.8% 따로 3/3 → 칸 '4%쯤'·'실거래 신고 7건'(호가 아님), 7건 단지 전체, 1년씩 두 번 → 앞뒤 1년 비교 | v1 12/18: 함정 '몇 건으로 센 값인가'(7장 2·3) + 2장 5단지 건수 + 3장 흔들림
    sc('vs', '5단지', ['NEW3', 'NEW2'],
       {'tiles': [['5단지 1㎡당 값', '1년 사이 3.8% 올라', '', 0, 'ink'], ['최근 1년 거래', '실거래 신고 7건', '', 0, 'accent']]}),
    sc('vs', '건수', ['2:10', '3:14'],
       {'tiles': [['그 전 1년 단지 전체', '54건', '', 0, 'ink'], ['최근 1년 단지 전체', '7건', '', 0, 'accent'], ['한두 건만 달라도', '값이 흔들림', '', 0, 'ink']]}),
    sc('vs', '호가', ['7:5', '7:6'],
       {'tiles': [['호가', '부르는 값', '', 0, 'ink'], ['실거래', '신고된 값', '', 0, 'accent']]}),
    sc('vs', '확인', ['7:7', 'NEW4', '7:9'],
       {'tiles': [['어디서', '국토부 실거래가 공개시스템', '', 0, 'accent'], ['고를 것', '단지 · 면적 · 앞뒤 1년 비교', '', 0, 'ink'], ['뺄 것', '해제 거래', '', 0, 'ink']]}),
    sc('vs', '정리', ['NEW5'],
       {'tiles': [['먼저 볼 것', '거래 건수', '', 0, 'accent']]}),
]
AT = {0: [(0, 0.5), (1, 0.3)], 1: [(0, 0.1), (0, 0.6), (1, 0.4)], 2: [(0, 0.4), (1, 0.5)], 3: [(0, 0.5), (1, 0.4), (2, 0.3)], 4: [(0, 0.3)]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    for t, (li, f) in zip(tiles, at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles)
    assert all(len(t[0]) <= 12 for t in tiles), [t[0] for t in tiles]
for x in ('54 → 7건', '+3.8%(7건)', '해제'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
BG = [('38259259', 34), ('37873585', 26),   # 5단지 질문·답 7건
      ('37873585', 8), ('7710596', 4),       # 54→7건·흔들림(서류)
      ('34836711', 0), ('6787193', 3),       # 호가·신고된 값(봉투)
      ('39969575', 0), ('38259259', 2), ('6787193', 10),   # 공개시스템·단지 면적·해제
      ('34465237', 6)]                       # 정리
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
p = {'fps': 30, 'name': 'md1s_count', 'v': 2, 'look': 'live', 'question': ['목동 5단지 1년 3.8% 상승', '최근 1년 거래는 7건'], 'hot': '7건',
     'answer': {'label': '국토교통부 실거래 신고 · 해제 뺌 · ㎡당 가운데 값', 'items': ['그 전 1년 54건 → 최근 1년 7건 · 한두 건에 값이 흔들림'], 'arrow': False},
     'base': '국토교통부 실거래가(양천구 매매 2024-12~2026-11, 12/18 다시 받음) · 파이어맵 계산(㎡당 가운데 값)', 'long': '0cvGtrfgQbw',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'md1s_count.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'md1s_count: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷')
print('credits:', credits)
