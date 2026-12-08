# sn1s_27 c1clip look live (PD 2026-12-08 22시) — ndg1s_2022/ndg1sclip.py 꼴, 줄·장면·배경만 바꿈 · 12/13 19:20 쇼츠 후보(지수 축, SN-1 롱폼 12/10 11:30 예약 뒤)
#   py -3.12 work/research/cardshorts/sn1s_27/sn1sclip.py   → work/video/sn1s_27.json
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


NEW = json.load(open(os.path.join(HERE, 'newline_c.json'), encoding='utf-8'))   # v5(12/9 PD): 꼴 ⓐ 첫 줄 35자 — 0:0(55자) 대신 새 첫 줄 34자(SN-1 tts.json 그대로, 받아쓰기 3/3 stt_1209.txt)


def L(key):
    global n
    n += 1
    if key == 'new': return {'n': n, 'text': NEW['text'], 'audio': NEW['audio'], 'frames': NEW['frames']}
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
    # v4(눈 검사 0.5·17·22초): 값 첫 숫자를 27·0·190으로, 머리말 12자 이하, 첫 칸을 장면 머리에
    # v3(이해 2차 45·58세 '190번 어디서'·'적립인지' 2/2·1/2 → 화면 글자 '2001년 2월~ 190번'·'한 번 넣고', 말 그대로)
    # v2(이해 1차 40·50·60세 3/3 '371번이 무엇을 센 건지' 끝 화면 전까지 모름) → 롱폼 0:0 질문 줄로 설정부터 연다(첫 고정 인사 아님, 그 편 질문 줄·녹음 그대로)
    sc('vs', '27번', ['new', '2:4'],
       {'tiles': [['한 번에 넣고 10년', '어느 쪽이 더 남았나?', '', 0, 'ink'], ['시작 달 371번 중', '27번 S&P500 승', '', 0, 'accent']]}),
    sc('vs', '덩어리', ['3:1', '3:2'],
       {'tiles': [['흩어지지 않고', '한 덩어리', '', 0, 'ink'], ['시작 달', '1998년 11월부터', '', 0, 'ink'], ['', '2001년 1월까지', '', 0, 'accent']]}),
    sc('vs', '앞뒤', ['3:3', '3:4'],
       {'tiles': [['1998년 10월까지', '0번 S&P500 승', '', 0, 'ink'], ['2001년 2월부터', '190번 전부 나스닥100', '', 0, 'ink']]}),
    sc('vs', '한 달 차이', ['3:5', '3:6', '3:7'],
       {'tiles': [['승자가 갈린 곳', '한 달 차이', '', 0, 'ink'], ['2001년 1월 시작', 'S&P500 조금 더', '', 0, 'accent'], ['2001년 2월 시작', '나스닥100 앞섬', '', 0, 'ink']]}),
    sc('vs', '골짜기', ['3:8', '3:10', '3:11'],
       {'tiles': [['모두 지난 길', '2000년 골짜기', '', 0, 'ink'], ['나스닥100 고점→바닥', '80% 넘게', '', 0, 'ink'], ['S&P500 같은 때', '절반 가까이', '', 0, 'ink']]}),
    sc('vs', '끝', ['3:13', '3:15'],
       {'tiles': [['이 27번에선', '덜 빠진 쪽이 더 남음', '', 0, 'accent'], ['왜 갈렸는지는', '지수 숫자로 모름', '', 0, 'ink']]}),
]
AT = {0: [(0, 0.0), (1, 0.2)], 1: [(0, 0.05), (1, 0.25), (1, 0.6)], 2: [(0, 0.05), (1, 0.3)], 3: [(0, 0.05), (1, 0.2), (2, 0.2)], 4: [(0, 0.05), (1, 0.25), (2, 0.2)], 5: [(0, 0.05), (1, 0.3)]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    for t, (li, f) in zip(tiles, at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles)
    assert all(len(t[0]) <= 12 for t in tiles), [t[0] for t in tiles]   # v4: safeframe shortKick이 12자 넘으면 머리말을 지움(눈 검사 22초)
    for t, (li, f) in zip(tiles, at_):   # v4: beatsOf는 값의 첫 숫자로 말 위치를 찾는다 — 'S&P500 27번'이 0:0의 S&P500에 붙어 0.5초에 떴음 → 붙는 줄이 제 줄인지 본다
        m = re.search(r'\d[\d,]*', t[1])
        if m and len(m[0]) >= 2:
            hit = [k for k, l in enumerate(s_['lines']) if m[0] in re.findall(r'\d+', l['text'])]
            assert not hit or hit[0] == li, (t[1], hit, li)
# 원문 대조: 371번·27번·344번·덩어리 1998-11~2001-01·그 뒤 190번(2001-02~2016-11 = 190달)
for x in ('[10년] 시작 371번 ((1986, 1)~(2016, 11)) · 나스닥100 더 남음 344 · S&P500 더 남음 27', 'S&P500이 이긴 시작 달 덩어리: 1998-11~2001-01(27)'):
    assert x in SRC, f'원문에 없음 {x}'
months = lambda a, b: (b[0] - a[0]) * 12 + b[1] - a[1] + 1
assert months((1998, 11), (2001, 1)) == 27 and months((2001, 2), (2016, 11)) == 190 and months((1986, 1), (1998, 10)) + 27 + 190 == 371
scenes[-1]['frames'] += TAIL
# 배경: SN-1 롱폼 실사(shot_plan '# 실사 확정' — 얼굴·상표 없는 컷으로 PD 12/4 고름) · 렌더 뒤 eye/로 다시 눈 검사
# v6(12/9 PD): 안전 영역 관문이 배경 속 글자(달력 요일·계산기 버튼·지폐·빗방울 2곳)를 잡아 22초 걸림 → bgocr.py로 세로 자르기 OCR 0인 구간만
#   · 달력 7744341·계산기 5466763·지폐 5466779·비 5197762_20/_10 뺌 → NDX-1 실사(창가 뒷모습 15671645·공책 손 6326847·언덕 36657225, 얼굴 없음, NDX-1 shot_plan 12/1 확정)
BG = [('ndx1:6975456', 14), ('8431825', 0),      # 질문 — 공책 (12/9 v7: 15671645 앞부분은 검은 커튼이라 bgcheck 실패) · 27번 — 저울 위 말
      ('ndx1:36657225', 3), ('ndx1:15671645', 18),       # 덩어리·시작 달 — 언덕·창가(18초~ 밝은 구간)
      ('5197762', 0), ('5197762', 5),       # 앞·뒤 — 비 오는 창
      ('ndx1:6326847', 4), ('ndx1:6326847', 7), ('ndx1:36657225', 7),   # 한 달 차이 — 공책에 쓰는 손 · 언덕
      ('ndx1:15671645', 12), ('8890683', 5), ('8890683', 10),  # 골짜기 — 창가
      ('8431825', 3), ('8890683', 0)]       # 덜 빠진 쪽 — 저울 · 끝 — 창가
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
p = {'fps': 30, 'name': 'sn1s_27', 'v': 1, 'look': 'live', 'question': ['S&P500이 이긴 27번', '언제 산 돈이었나?'], 'hot': '27번',
     'answer': {'label': 'S&P500 vs 나스닥100 · 10년 묻은 시작 달 371번', 'items': ['S&P500이 이긴 27번 · 1998년 11월~2001년 1월 시작'], 'arrow': False},
     'base': 'FRED NASDAQ100(1986-01~) · Yahoo ^GSPC · 월말 종가, 가격지수 · 파이어맵 계산', 'long': 'D28H1ooOl6w',   # SN-1 12/10 11:30 예약(12/9 PD)
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'sn1s_27.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'sn1s_27: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷')
print('credits:', credits)
