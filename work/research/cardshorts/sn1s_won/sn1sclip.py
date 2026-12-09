# sn1s_won c1clip look live (PD 2026-12-09 16시) — sn1s_hold/sn1sclip.py 꼴, 줄·장면·배경만 바꿈 · 12/16 19:20 쇼츠(지수 축, SN-1 클립 #3)
#   py -3.12 work/research/cardshorts/sn1s_won/sn1sclip.py   → work/video/sn1s_won.json
# 재료: SN-1 voice.json 5장 + 새 줄 2개(SN-1 tts.json 그대로) — spec sn1s_specs.md #3을 바꿈:
#   · 5:0 '여기까지는 전부 달러로…'는 쇼츠에 '여기까지'가 없어 → new1 첫 줄(꼴 ⓐ 32자)
#   · 5:9 '371번'이 무엇의 수인지 안 들림 → 앞에 new2 '1986년부터 아무 달에나 한 번 넣고, 10년…'
#   · 5:15(환율 높던 때 사서…)를 넣어 29·48이 왜 늘었는지 들리게(원인 단정 아님, 계산에서 나온 시작 달 성격)
# 숫자: SN-1 calc_out_1203.txt [10년] 원화(DEXKOUS) 21행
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


NEWS = {'new1': json.load(open(os.path.join(HERE, 'newline1.json'), encoding='utf-8')),   # 첫 줄 35자(꼴 ⓐ) · 12/9 받아쓰기서 '원화로'가 안 들려 원화를 앞으로
        'new2': json.load(open(os.path.join(HERE, 'newline2.json'), encoding='utf-8')),   # 371번이 무엇의 수인지
        'new3': json.load(open(os.path.join(HERE, 'newline3.json'), encoding='utf-8'))}   # r3: 왜 S&P500만 28→48(이해 시험 5/5) — why48_out_1209.txt: 달러 1~1.3배로 끝난 시작 달 S&P500 23·나스닥100 4, 원화로 새로 손해 20·1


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
    # spec sn1s_specs.md #3 · 말 5:0→new1, 5:9 앞 new2, 나머지 SN-1 voice.json 그대로 · 5:11(같은 환율이 곱해짐) 빼지 않음(spec 조심 칸)
    sc('vs', '질문', ['new1', '5:1'],
       {'tiles': [['원화로 세면', '승자가 바뀔까?', '', (0, 0.0), 'ink'], ['우리는', '원화로 사고 원화로 팖', '', (1, 0.3), 'accent']]}),
    sc('vs', '다시 셈', ['new2', '5:9', '5:10'],
       {'tiles': [['아무 달에 한 번', '10년 들고 있으면', '', (0, 0.1), 'ink'], ['시작한 달 371개', '하나하나 원화로 셈', '', (1, 0.2), 'ink'], ['승자(더 남은 쪽)', '나스닥100 344번 · S&P500 27번', '', (1, 0.75), 'ink'], ['원화로도 승자 바뀐 달', '0번', '', (2, 0.2), 'accent']]}),   # r4: 3차 2/2 '승자가 누구인지 안 나옴'
    sc('vs', '왜', ['5:11', '5:8'],   # r2: 5:8(같은 비율로 늘어 순서 그대로) 넣음 — 1차 3/3 '왜 안 바뀌는지 모름'
       {'tiles': [['같은 날 사고 팔면', '두 지수에 같은 환율 곱함', '', (0, 0.25), 'ink'], ['둘 다 같은 비율로', '순서는 그대로', '', (1, 0.2), 'accent']]}),
    sc('vs', '원금 아래', ['5:12', '5:13', '5:14', 'new3'],
       {'tiles': [['바뀐 건', '원금 손해로 끝난 횟수', '', (0, 0.1), 'ink'], ['10년 · 달러로는', '둘 다 28번', '', (1, 0.05), 'ink'], ['원화로 · 나스닥100', '29번', '', (1, 0.6), 'ink'], ['원화로 · S&P500', '48번(371번 중)', '', (2, 0.2), 'accent'], ['S&P500은', '원금 겨우 넘긴 때 많음', '', (3, 0.1), 'ink'], ['환율이 내리자', '원금 아래로', '', (3, 0.6), 'accent']]}),
    sc('vs', '언제', ['5:15', '5:16', '5:17'],   # 5:16(1998년 무렵) 넣음 — 42.6→45.3초, 어느 시작 달인지 한 번 짚음
       {'tiles': [['환율 높을 때 사서', '내려간 때 판 10년', '', (0, 0.2), 'ink'], ['그런 시작 달', '1998년 무렵 여럿', '', (1, 0.15), 'ink'], ['환율이 바꾼 건', '승자 아닌 원금', '', (2, 0.3), 'accent'], ['지난 값일 뿐', '앞으로 같다는 뜻 아님', '', (2, 0.75), 'ink']]}),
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
# 원문 대조: calc_out_1203 [10년] 371번 · 달러 손해 28·28 · 원화(DEXKOUS) 손해 29·48 · 승패 뒤집힘 0
for x in ('[10년] 시작 371번', '손해(배수<1) 나스닥100 28번 · S&P500 28번', '원화(DEXKOUS) 371번: 손해 나스닥100 29 · S&P500 48 · 승패 뒤집힘 0'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
# 배경: SN-1·NDX-1 실사(얼굴·상표 없음, shot_plan 확정분) · bgocr.py(sn1s_27) 1초마다 안전 영역 밖 글자 상자 0~1인 구간 · 동전 병 34263260(sn1 credits)
BG = [('8431825', 0), ('34263260', 0),                          # 질문 — 저울 · 동전 병
      ('ndx1:6326847', 4), ('8431825', 5.5), ('8890683', 0),        # 다시 셈 — 손 · 저울 · 창가 (12/9 눈 검사: 6975456 스도쿠 신문 글자 → 뺌)
      ('ndx1:36657225', 3), ('ndx1:36657225', 6.5),                  # 왜 — 언덕 · 언덕
      ('8890683', 9), ('ndx1:15671645', 18), ('8431825', 3), ('34263260', 0),   # 원금 아래 — 창가 · 저울 · 동전 병
      ('ndx1:36657225', 0), ('8890683', 3.5), ('ndx1:15671645', 20)]  # 언제 — 언덕 · 창가 · 창가 (6975456 신문 글자 → 뺌)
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
p = {'fps': 30, 'name': 'sn1s_won', 'v': 1, 'look': 'live', 'question': ['원화로 다시 세면?', '승자 그대로 · 원금 손해는 늘어'], 'hot': '원금 손해는 늘어',
     'answer': {'label': 'S&P500 vs 나스닥100 · 10년 들고 있던 시작 달 371번', 'items': ['원화로 다시 세도 승자가 바뀐 달 0번', '원금 손해로 끝난 횟수: 달러 둘 다 28번 → 원화 나스닥100 29번 · S&P500 48번'], 'arrow': False},
     'base': 'FRED 원/달러 환율(DEXKOUS) · FRED NASDAQ100(1986-01~) · Yahoo ^GSPC · 월말 값, 배당 뺀 가격지수 · 파이어맵 계산', 'long': 'D28H1ooOl6w',   # SN-1 12/10 11:30 예약
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'sn1s_won.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'sn1s_won: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷')
print('credits:', credits)
