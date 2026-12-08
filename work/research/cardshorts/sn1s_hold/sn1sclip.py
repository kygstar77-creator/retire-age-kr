# sn1s_hold c1clip look live (PD 2026-12-09 04시) — sn1s_27/sn1sclip.py 꼴, 줄·장면·배경만 바꿈 · 12/14 19:20 쇼츠(지수 축, SN-1 클립 #2)
#   py -3.12 work/research/cardshorts/sn1s_hold/sn1sclip.py   → work/video/sn1s_hold.json
# 재료: SN-1 voice.json 그대로(새 녹음 0) — spec sn1s_specs.md #1을 바꿈:
#   · 2:20 '그럼 …'은 첫 줄로 어색 → 2:4 'S&P500이 더 남긴 건 27번입니다.'로 연다
#   · 3:0 '격자를 다시 보면…'은 쇼츠에 격자가 없어(look live는 박자·막대만) 뺌
#   · 3:8·3:10·3:11(2000년 골짜기 깊이)을 넣어 3:13 '덜 빠진 쪽'이 무엇보다 덜 빠졌는지 들리게
# 숫자: SN-1 calc_out_1203.txt [10년] 15·20행
import os, re, json, sys, subprocess, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
VID = os.path.join(WORK, 'video')
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'SN-1')
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
SRC = ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in ('research.md', 'script.md', 'calc_out_1203.txt'))
TAIL = 36
n = 0


NEWS = {'new1': json.load(open(os.path.join(HERE, 'newline1.json'), encoding='utf-8')),   # 첫 줄 34자(꼴 ⓐ) — 4:0 '10년이 아니라…'은 쇼츠에서 무엇의 10년인지 안 들림
        'new2': json.load(open(os.path.join(HERE, 'newline2.json'), encoding='utf-8'))}   # 4:4 '앞에서 본 대로'는 쇼츠에 앞이 없음 → '10년 들고 있으면, …'(f0 +2.5%)   # v5(12/9 PD): 꼴 ⓐ 첫 줄 35자 — 0:0(55자) 대신 새 첫 줄 34자(SN-1 tts.json 그대로, 받아쓰기 3/3 stt_1209.txt)


def L(key):
    global n
    n += 1
    if key in NEWS: NEW = NEWS[key]; return {'n': n, 'text': NEW['text'], 'audio': NEW['audio'], 'frames': NEW['frames']}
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
        assert d in spoken or d in SRC or d.replace(',', '') in SRC, f'숫자 {d} — 말 줄·SN-1 원문에 없음'
    return {'kind': kind, 'label': label, 'source': None, 'data': data, 'lines': ls, 'frames': sum(l['frames'] for l in ls)}


scenes = [
    # spec sn1s_specs.md #2 · 말 4:0→new1, 4:4→new2, 나머지 SN-1 voice.json 그대로 · 4:12·4:13(깊이) 말은 빼고 화면 한 칸으로(spec 조심 칸)
    sc('vs', '질문', ['new1', '4:3'],
       {'tiles': [['아무 달에 한 번 넣고', '누가 더 남았나?', '', (0, 0.0), 'ink'], ['5년 들고 있으면', '10.2% S&P500 승', '', (1, 0.3), 'accent']]}),
    sc('vs', '길게', ['new2', '4:5', '4:6'],
       {'tiles': [['10년 들고 있으면', '7.3% S&P500 승', '', (0, 0.3), 'ink'], ['15년', '3.9% S&P500 승', '', (1, 0.2), 'ink'], ['20년', '251번 중 딱 1번(0.4%)', '', (2, 0.15), 'accent']]}),
    sc('vs', '줄었다', ['4:7'],
       {'tiles': [['오래 둘수록', 'S&P500 승 줄어듦', '', (0, 0.05), 'accent'], ['이 자료에선', '1986년~ 배당 뺀 지수', '', (0, 0.55), 'ink']]}),
    sc('vs', '원금 아래', ['4:9', '4:10', '4:11', '4:12', '4:13'],   # r3: 4:13(가장 나빴던 달 3분의 1) 넣음 — 이해 2차 5/5 깊이가 한 줄로 지나가 가볍다·34%를 이익으로 읽을 뻔   # 4:12 깊이 말 넣음(44.7→48초, 5년 원금 아래 횟수만 두면 S&P500이 더 위험해 보이는 쏠림 막음)
       {'tiles': [['승패 말고', '원금 아래로 끝난 때', '', (0, 0.05), 'ink'], ['5년 · 431번 중', '53번 나스닥100', '', (2, 0.1), 'ink'], ['5년 · 431번 중', '83번 S&P500', '', (2, 0.55), 'accent'], ['가장 나쁜 달 5년 뒤', '34%만 남은 나스닥100', '', (4, 0.15), 'accent'], ['같은 달 S&P500', '79% 남음', '', (4, 0.65), 'ink']]}),
    sc('vs', '10·15년', ['4:14', '4:16', '4:17'],   # r3: 4:15 뺌(이해 2차 2/2 '무슨 뜻인지') → 화면 '(달은 서로 다름)'
       {'tiles': [['10년 원금 아래', '둘 다 28번', '', (0, 0.1), 'ink'], ['15년 원금 아래', '나스닥100만 1번', '', (1, 0.3), 'ink'], ['그 한 번도', '원금보다 1% 모자람', '', (2, 0.2), 'accent'], ['지난 값일 뿐', '앞으로 같다는 뜻 아님', '', (2, 0.7), 'ink']]}),
]
for s_ in scenes:
    tiles = s_['data']['tiles']
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    at_ = [t[3] for t in tiles]
    for t, (li, f) in zip(tiles, at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles)
    assert all(len(t[0]) <= 12 for t in tiles), [t[0] for t in tiles]
    for t, (li, f) in zip(tiles, at_):
        m = re.search(r'\d[\d,]*', t[1])
        if m and len(m[0]) >= 2:
            hit = [k for k, l in enumerate(s_['lines']) if m[0] in re.findall(r'\d+', l['text'])]
            assert not hit or hit[0] == li, (t[1], hit, li)
# 원문 대조: calc_out_1203 [5년] 44/431(10.2%)·손해 53·83 · [10년] 27/371(7.3%)·손해 28·28 · [15년] 12/311(3.9%)·손해 1·0, 2000-03 x0.99 · [20년] 1/251 · 5년 최악 x0.34 vs x0.79(깊이)
for x in ('[5년] 시작 431번', 'S&P500 더 남음 44 (10.2%)', '손해(배수<1) 나스닥100 53번 · S&P500 83번', 'S&P500 더 남음 27 (7.3%)', '손해(배수<1) 나스닥100 28번 · S&P500 28번',
          'S&P500 더 남음 12 (3.9%)', '손해(배수<1) 나스닥100 1번 · S&P500 0번', '나스닥100 최악 시작 (2000, 3) x0.99', '[20년] 시작 251번', 'S&P500 더 남음 1 (0.4%)', '[15년] 시작 311번', '[10년] 시작 371번', '나스닥100 최악 시작 (2000, 3) x0.34 (그때 S&P500 x0.79)'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
# 배경: SN-1·NDX-1 실사(얼굴·상표 없음, shot_plan 확정분) · bgocr.py(sn1s_27) 1초마다 안전 영역 밖 글자 상자 0~1인 구간 · 동전 병 34263260(sn1 credits)
BG = [('8431825', 0), ('ndx1:36657225', 3),                        # 질문 — 저울 · 언덕
      ('8890683', 0), ('8890683', 3.5), ('ndx1:15671645', 18),     # 10·15·20년 — 창가
      ('ndx1:6326847', 4),                                          # 줄었다 — 공책에 쓰는 손
      ('34263260', 0), ('8431825', 3), ('8890683', 9), ('ndx1:6975456', 14), ('ndx1:15671645', 20),   # 원금 아래 — 동전 병 · 저울 · 창가 · 공책
      ('ndx1:6326847', 9), ('ndx1:36657225', 6.5), ('ndx1:6975456', 5)]   # 10·15년 — 손 · 언덕 · 공책
CR = {(('' if d == 'sn1' else d + ':') + str(c['id'])): c for d in ('sn1', 'ndx1') for c in json.load(open(os.path.join(VID, 'public', 'bg', d, 'stock', 'credits.json'), encoding='utf-8'))}
DIR = lambda cid: ('ndx1', cid.split(':')[1]) if ':' in cid else ('sn1', cid)
allines = [l for s in scenes for l in s['lines']]
assert len(allines) == len(BG), (len(allines), len(BG))
bg = []; at = 0
for k, ((cid, st), l) in enumerate(zip(BG, allines), 1):
    fr = l['frames'] + (TAIL if k == len(BG) else 0)
    dd, ci = DIR(cid); src = os.path.join(VID, 'public', 'bg', dd, 'stock', ci + '.mp4'); assert os.path.exists(src), cid
    assert CR[cid]['sec'] - st >= fr / 30 + 0.3, (cid, CR[cid]['sec'], st, fr / 30)
    cut = f'bg/sn1/cut/{dd}_{ci}_{st}_r{fr}.mp4'; cp = os.path.join(VID, 'public', cut)
    if not os.path.exists(cp):
        os.makedirs(os.path.dirname(cp), exist_ok=True)
        subprocess.run([FF, '-y', '-v', 'error', '-ss', str(st), '-i', src, '-t', f'{fr / 30 + 0.5:.2f}', '-an', '-r', '30', '-c:v', 'libx264', '-g', '10', '-bf', '0', '-crf', '18', '-pix_fmt', 'yuv420p', cp], check=True)
    bg.append({'src': cut, 'from': at, 'frames': fr, 'start': 0}); at += fr
credits = ' · '.join(sorted({CR[c]['author'] for c, _ in BG})) + ' (Pexels License)'
p = {'fps': 30, 'name': 'sn1s_hold', 'v': 1, 'look': 'live', 'question': ['S&P500이 더 남긴 때', '5년 열에 하나→20년 1번'], 'hot': '20년 1번',
     'answer': {'label': 'S&P500 vs 나스닥100 · 1986년부터 시작 달 전부', 'items': ['S&P500이 더 남긴 때 5년 10.2% · 10년 7.3% · 15년 3.9% · 20년 251번 중 1번', '가장 나쁜 달 5년 뒤 나스닥100 34%만 · S&P500 79% 남음'], 'arrow': False},
     'base': 'FRED NASDAQ100(1986-01~) · Yahoo ^GSPC · 월말 종가, 가격지수 · 파이어맵 계산', 'long': 'D28H1ooOl6w',   # SN-1 12/10 11:30 예약(12/9 PD)
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'sn1s_hold.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'sn1s_hold: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷')
print('credits:', credits)
