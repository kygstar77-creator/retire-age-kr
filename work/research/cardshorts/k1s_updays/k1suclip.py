# k1s_updays c1clip (PD 2026-12-19 07시) — h6s_jeonse/h6sjclip.py 틀 · 12/26 19:20 쇼츠(지수 축) · KOSPI-1 클립 #4
#   py -3.12 work/research/cardshorts/k1s_updays/k1suclip.py   → work/video/k1s_updays.json
# 재료: lines_v2 13줄(이해 1차 뒤, v1은 lines_v1) → rec.py → lines.json (KOSPI-1 tts.json Chirp 3 HD Charon 1.1)
# 숫자: calc_out_1219.txt·calc_detail_1219.txt (한국은행 ECOS 802Y001 코스피 일별 종가 1995-01-03~2026-12-18, 12/19 받음)
# 배경: bg/k1su/stock(Pexels 12/19 18편 받아 눈으로 봄, 9편 씀). 뺀 것: 2846311(깃발) · 31474609·30975010·6108100·3972744(건물·간판 글자 가능) · 36886876(배 옆 글자) · 5968006(85% 흰 화면) · 19132906(밝은 하늘, 흰 글자 대비) · 36050428(7초·난간)
import os, re, json, sys, subprocess, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
VID = os.path.join(WORK, 'video')
LN = json.load(open(os.path.join(HERE, 'lines.json'), encoding='utf-8'))
SRC = ''.join(open(os.path.join(HERE, f), encoding='utf-8').read() for f in ('calc_out_1219.txt', 'calc_detail_1219.txt', 'calc_base_out_1219.txt'))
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
        assert d in spoken or d in SRC, f'숫자 {d} — 말 줄·원문에 없음'
    return {'kind': kind, 'label': label, 'source': None, 'data': data, 'lines': ls, 'frames': sum(l['frames'] for l in ls)}


scenes = [
    sc('vs', '질문', ['Q', 'A8', 'GAP7'],
       {'tiles': [['코스피 마감 값', '1995년~올해 12월 18일', '', 0, 'ink'], ['하루 상승 상위 8일', '8번 모두 앞에 −5% 날', '', 0, 'accent'], ['−5% 날 → 오른 날', '길어야 7거래일', '', 0, 'ink']], 'fixAt': True}),
    sc('vs', '7월', ['J31', 'J31V', 'J28'],
       {'tiles': [['2026년 7월 31일', '+17.91%', '', 0, 'accent'], ['7월 28일 · 29일', '−10.84% · −5.98%', '', 0, 'ink']], 'fixAt': True}),
    sc('vs', '3월', ['M5', 'OLD'],
       {'tiles': [['3월 4일→5일', '−12.06% → +9.63%', '', 0, 'accent'], ['2008년·2020년', '빠진 며칠 뒤 크게 오름', '', 0, 'ink']], 'fixAt': True}),
    sc('vs', '거꾸로', ['REV', 'BASE', 'NOT'],
       {'tiles': [['하락 상위 8일', '일곱 번은 앞뒤에 큰 상승', '', 0, 'ink'], ['−5% 이상 빠진 날', '84번', '', 0, 'ink'], ['84번 중 7거래일 안', '+5% 날 안 온 게 30번', '', 0, 'accent']], 'fixAt': True}),
    sc('vs', '찾아보기', ['WHY', 'END'],
       {'tiles': [['빠진 뒤 언제 오를지', '이 숫자로는 모름', '', 0, 'ink'], ['직접 보기', '한국은행 경제통계시스템', '', 0, 'accent']], 'fixAt': True}),
]


def num_at(s_, li, needle):
    """칸 시각 = beatsOf 말 맞춤과 같은 셈(줄 안 글자 자리 비율 · 4프레임 먼저)."""
    t = s_['lines'][li]['text']; off = sum(l['frames'] for l in s_['lines'][:li])
    return max(0, round(off + (s_['lines'][li]['frames'] - 8) * (t.index(needle) / len(t))) - 4)


AT = {0: [(0, '1995'), (1, '5%'), (2, '7거래일')], 1: [(1, '17.91'), (2, '28일')], 2: [(0, '9.63'), (1, '2008')],
      3: [(0, '일곱'), (1, '84번'), (2, '30번')], 4: [(0, '언제'), (1, '한국은행')]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    for t, (li, nd) in zip(tiles, at_): t[3] = num_at(s_, li, nd)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles), s_['label']
    assert all(len(t[0]) <= 12 for t in tiles), [t[0] for t in tiles]
for x in ('20260731 +17.91%', '20260728 6023.66 -10.84%', '20260729 5663.24 -5.98%', '20260304 5093.54 -12.06%', '20260305 5583.9 +9.63%', '1995~ 전체 +5% 84 -5% 84', '-5% 날 84번 중 7거래일 안에 +5% 날 옴 54', '하락 상위8 중 앞뒤 7거래일 안 +5% 날 7', '거래일 7', '20260609 +8.18% 앞 -5%날 20260608 거래일 1', '마지막 날 20261218'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
BG = [('18680290', 0), ('19722743', 2), ('32194802', 3),           # 질문: 큰 파도·바위 덮치는 파도·바위 사이 물살
      ('37259189', 4), ('37259189', 12), ('18986541', 1),   # 7월: 일렁이는 파도 두 컷·바위 파도
      ('18680290', 20), ('11736935', 4),                     # 3월: 파도 → 산 능선(오르내림)
      ('41574181', 0), ('32194802', 30), ('19722743', 20),   # 거꾸로: 산맥·물살·바다
      ('12079562', 2), ('11736935', 14)]                    # 끝: 한강 낮 → 산 능선(끝 숨) · r1 한강 18초 컷은 왼쪽 끝 건물 창을 safezone이 글자로 읽어(50초) 뺌
STK = os.path.join(VID, 'public', 'bg', 'k1su', 'stock')
CRP = os.path.join(STK, 'credits.json')
CRL = json.load(open(CRP, encoding='utf-8')); CR = {str(c['id']): c for c in CRL}
for c in CRL:
    c['used'] = str(c['id']) in {b for b, _ in BG}
json.dump(CRL, open(CRP, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


def dur(f):
    o = subprocess.run([FF, '-i', f], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr
    h, m, s = re.search(r'Duration: (\d+):(\d+):([\d.]+)', o).groups(); return int(h) * 3600 + int(m) * 60 + float(s)


allines = [l for s in scenes for l in s['lines']]
assert len(allines) == len(BG), (len(allines), len(BG))
bg = []; at = 0
for k, ((cid, st), l) in enumerate(zip(BG, allines), 1):
    fr = l['frames'] + (TAIL if k == len(BG) else 0)
    src = os.path.join(STK, cid + '.mp4'); assert os.path.exists(src), cid
    assert CR[cid].get('used'), cid
    assert dur(src) - st >= fr / 30 + 0.3, (cid, dur(src), st, fr / 30)
    cut = f'bg/k1su/cut/u_{cid}_{st}_r{fr}.mp4'; cp = os.path.join(VID, 'public', cut)
    if not os.path.exists(cp):
        os.makedirs(os.path.dirname(cp), exist_ok=True)
        subprocess.run([FF, '-y', '-v', 'error', '-ss', str(st), '-i', src, '-t', f'{fr / 30 + 0.5:.2f}', '-an', '-r', '30', '-c:v', 'libx264', '-g', '10', '-bf', '0', '-crf', '18', '-pix_fmt', 'yuv420p', cp], check=True)
    bg.append({'src': cut, 'from': at, 'frames': fr, 'start': 0}); at += fr
credits = ' · '.join(sorted({CR[c]['author'] for c, _ in BG})) + ' (Pexels License)'
p = {'fps': 30, 'name': 'k1s_updays', 'v': 1, 'look': 'live', 'question': ['코스피 가장 많이 오른 8일, 그 앞엔?', '8번 모두 −5% 빠진 날 뒤였다'], 'hot': '8번 모두',
     'answer': {'label': '코스피 하루 상승 상위 8일 · 1995년 1월~2026년 12월 18일 마감 값', 'items': ['8번 모두 앞 7거래일 안에 하루 −5% 이상 빠진 날 · 7번은 4거래일 안', '거꾸로 −5% 이상 빠진 84번 중 7거래일 안에 +5% 날이 안 온 것 30번 · 하락 상위 8일 중 7번은 앞뒤 7거래일 안에 +5% 날'], 'arrow': False},
     'base': '한국은행 ECOS 코스피 일별 종가(12/19 받음) · 파이어맵 계산', 'long': 'bBoh8J1Ru_4',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'k1s_updays.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'k1s_updays: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷')
print('credits:', credits)
