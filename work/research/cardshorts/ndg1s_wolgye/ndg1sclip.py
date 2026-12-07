# ndg1s_wolgye c1clip (PD 2026-12-07 22시) — md1s_member/md1sclip.py 사본, 줄·장면·배경만 바꿈 · 12/10 19:20 쇼츠(부동산 축, NDG-1 롱폼 CYkdTnSjvFA)
#   py -3.12 work/research/cardshorts/ndg1s_wolgye/ndg1sclip.py   → work/video/ndg1s_wolgye.json
# 재료: NDG-1 voice.json 4:9~4:17(4:8 '그런데…' 빼고) 그대로 + 새 첫 줄(newline.json, NDG-1 tts.json 그대로) — spec ndg1s_specs.md #1
# 숫자: NDG-1 calc_out_1201.txt 99·103~110행 · calc3_out_1201.txt 5행
import os, re, json, sys, subprocess, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
VID = os.path.join(WORK, 'video')
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'NDG-1')
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
SRC = ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in ('research.md', 'script.md', 'calc_out_1201.txt', 'calc3_out_1201.txt'))
NEW = json.load(open(os.path.join(HERE, 'newline.json'), encoding='utf-8'))
TAIL = 36
n = 0


def L(key):
    global n
    n += 1
    if key == 'NEW':
        return {'n': n, 'text': NEW['text'], 'audio': NEW['audio'], 'frames': NEW['frames']}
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
        assert d in spoken or d in SRC, f'숫자 {d} — 말 줄·NDG-1 원문에 없음'
    return {'kind': kind, 'label': label, 'source': None, 'data': data, 'lines': ls, 'frames': sum(l['frames'] for l in ls)}


scenes = [
    sc('vs', '어느 동네', ['NEW', '4:9', '4:10'],
       {'tiles': [['월계동 단지·면적 97개', '43개 신고가', '', 0, 'accent'], ['노도강 전체', '셋 중 하나', '', 0, 'ink']]}),
    sc('bars', '상위 8', ['4:11'],
       {'head': '그전 최고 넘은 거래 수 · 단지·면적별 · 8개 모두 월계동', 'bars': [
           ['미성 50㎡', 51, '51건', 0, 'accent'], ['미륭 51㎡', 39, '39건', 0, 'accent'], ['그랑빌 85㎡', 36, '36건', 0, 'accent'], ['삼호3 59㎡', 36, '36건', 0, 'accent'],
           ['동신 72㎡', 30, '30건', 0, 'accent'], ['동신 71㎡', 27, '27건', 0, 'accent'], ['그랑빌 60㎡', 20, '20건', 0, 'accent'], ['동신 92㎡', 20, '20건', 0, 'accent']]}),
    sc('vs', '그랑빌', ['4:12', '4:13', '4:14'],
       {'tiles': [['그랑빌 85㎡ 그전 최고', '10억 5천만원', '', 0, 'ink'], ['2026년 최고', '12억 5천만원', '', 0, 'accent'], ['10억 5천 넘은 거래', '36건', '', 0, 'ink']]}),
    sc('vs', '볼 것', ['4:15', '4:16', '4:17'],
       {'tiles': [['한 건만 넘어도', '신고가 묶음', '', 0, 'ink'], ['신고가 뉴스엔', '몇 건인지 같이', '', 0, 'accent']]}),
]
AT = {0: [(1, 0.2), (2, 0.2)], 2: [(0, 0.5), (1, 0.2), (2, 0.2)], 3: [(1, 0.2), (2, 0.2)]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    off = [sum(l['frames'] for l in s_['lines'][:k]) for k in range(len(s_['lines']))]
    for t, (li, f) in zip(tiles, at_): t[3] = off[li] + int(s_['lines'][li]['frames'] * f)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles)
    assert all(len(t[0]) <= 14 for t in tiles), [t[0] for t in tiles]
b = scenes[1]['data']['bars']
for k, bb in enumerate(b): bb[3] = 6 + k * 8
for x in ('월계동 2026 거래 묶음 97 · 그중 신고가 43', '신고가 묶음 355개 (2026년 거래가 있는 묶음 1105개 중)', '한진한화그랑빌 85㎡ · 이전 최고 10.50 → 2026 12.50 (36건',
          '미성 50㎡ · 이전 최고 8.75 → 2026 10.50 (51건', '미륭 51㎡', '삼호3 59㎡', '동신 72㎡', '동신 71㎡', '한진한화그랑빌 60㎡', '동신 92㎡ · 이전 최고 9.50 → 2026 11.70 (20건'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
# 배경: NDG-1 stock 실사(eye/bgsheet.jpg로 PD 눈 검사 — 얼굴·번호판·글자 간판 없는 컷만, 버스 컷 31801685·간판 컷 17860854 뺌)
OK = {'30975009', '38259256', '35286690', '14134326', '5611884'}   # v2: 28803181(학교 현수막 글자)·40294066(아파트 상표) 정지 화면에서 걸려 뺌
BG = [('30975009', 0), ('38259256', 0), ('35286690', 0),      # 첫 줄·월계동 절반·노도강 셋 중 하나
      ('30975009', 6),                                         # 여덟 곳
      ('14134326', 4), ('38259256', 6), ('14134326', 13),     # 그랑빌 10.5→12.5억·36건
      ('5611884', 0), ('35286690', 6), ('30975009', 14)]      # 다만·한 번만·몇 건인지
CR = {str(c['id']): c for c in json.load(open(os.path.join(VID, 'public', 'bg', 'ndg1', 'stock', 'credits.json'), encoding='utf-8'))}
allines = [l for s in scenes for l in s['lines']]
assert len(allines) == len(BG), (len(allines), len(BG))
bg = []; at = 0
for k, ((cid, st), l) in enumerate(zip(BG, allines), 1):
    fr = l['frames'] + (TAIL if k == len(BG) else 0)
    src = os.path.join(VID, 'public', 'bg', 'ndg1', 'stock', cid + '.mp4'); assert os.path.exists(src), cid
    assert cid in OK, cid
    assert CR[cid]['sec'] - st >= fr / 30 + 0.3, (cid, CR[cid]['sec'], fr / 30)
    cut = f'bg/ndg1/cut/{cid}_{st}_r{fr}.mp4'; cp = os.path.join(VID, 'public', cut)
    if not os.path.exists(cp):
        os.makedirs(os.path.dirname(cp), exist_ok=True)
        subprocess.run([FF, '-y', '-v', 'error', '-ss', str(st), '-i', src, '-t', f'{fr / 30 + 0.5:.2f}', '-an', '-r', '30', '-c:v', 'libx264', '-g', '10', '-bf', '0', '-crf', '18', '-pix_fmt', 'yuv420p', cp], check=True)
    bg.append({'src': cut, 'from': at, 'frames': fr, 'start': 0}); at += fr
credits = ' · '.join(sorted({CR[c]['author'] for c, _ in BG})) + ' (Pexels License)'
p = {'fps': 30, 'name': 'ndg1s_wolgye', 'v': 4, 'look': 'live', 'question': ['노도강 신고가, 어느 동네?', '상위 8개 모두 월계동'], 'hot': '월계동',
     'answer': {'label': '같은 단지·같은 면적 묶음 · 2021~25년 최고 넘은 2026년 거래', 'items': ['상위 8개 모두 월계동 · 월계동 97개 중 43개'], 'arrow': False},
     'base': '국토교통부 실거래가(아파트 매매, 2021-01~2026-11 신고분, 12/1 받음) · 파이어맵 계산', 'long': 'CYkdTnSjvFA',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'ndg1s_wolgye.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'ndg1s_wolgye: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷')
print('credits:', credits)
