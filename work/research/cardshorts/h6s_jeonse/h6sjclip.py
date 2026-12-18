# h6s_jeonse c1clip (PD 2026-12-19 04시) — h6s_rush/h6sclip.py 틀 · 12/25 19:20 쇼츠(부동산 축) · H-6 클립 #4
#   py -3.12 work/research/cardshorts/h6s_jeonse/h6sjclip.py   → work/video/h6s_jeonse.json
# 재료: lines_v3(v3.1, 이해 시험 3차 뒤) 12줄 → rec.py → lines.json (H-6 tts.json Chirp 3 HD Charon 1.1)
# 숫자: ep/H-6/calc_jeonse_out_1219.txt(국토교통부 전월세 실거래 12/19 받음, 은마 대치동) · research.md(7월 2일 사업시행계획인가 S14) · law_6-2.txt(30일)
# 배경: bg/h6j/stock(Pexels 12/19) — 눈으로 본 15편 중 9편. 뺀 것: 6343759·7550636·9057678(달력 글자·숫자), 8482325(SOLD 간판), 31400388(지폐), 31802192(낙서 폐가), 16777488(3초)
import os, re, json, sys, subprocess, imageio_ffmpeg
FF = imageio_ffmpeg.get_ffmpeg_exe()
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
VID = os.path.join(WORK, 'video')
EP = os.path.join(WORK, 'research', 'longform', 'ep', 'H-6')
LN = json.load(open(os.path.join(HERE, 'lines.json'), encoding='utf-8'))
SRC = ''.join(open(f, encoding='utf-8').read() for f in (os.path.join(EP, 'research.md'), os.path.join(EP, 'calc_jeonse_out_1219.txt'), os.path.join(HERE, 'law_6-2.txt')))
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
    sc('vs', '질문', ['Q', 'CTX'],
       {'tiles': [['은마아파트', '전월세 신고 건수', '', 0, 'ink'], ['재건축 허가', '2026년 7월', '', 0, 'ink']], 'fixAt': True}),
    sc('vs', '세는 법', ['RULE', 'ASOF'],
       {'tiles': [['신고 기한', '계약 뒤 30일', '', 0, 'ink'], ['계약한 달 기준', '12월 19일 받은 값', '', 0, 'accent']], 'fixAt': True}),
    sc('vs', '허가 전', ['N162', 'N2_6', 'BEFORE'],
       {'tiles': [['2025년 12월', '162건', '', 0, 'ink'], ['2026년 2~6월', '한 달 52~71건', '', 0, 'ink'], ['7월 허가 전부터', '이미 줄어 있었음', '', 0, 'accent']], 'fixAt': True}),
    sc('vs', '가을', ['N20', 'N3', 'N0'],
       {'tiles': [['8월 → 9월', '31건 → 20건', '', 0, 'ink'], ['10월 계약', '3건 (기한 지남)', '', 0, 'accent'], ['11월 계약', '0건 (기한 남음)', '', 0, 'ink']], 'fixAt': True}),
    sc('vs', '찾아보기', ['WHY', 'END'],
       {'tiles': [['왜 · 앞으로 값', '이 숫자로는 모름', '', 0, 'ink'], ['직접 보기', '국토부 실거래가 공개시스템', '', 0, 'accent']], 'fixAt': True}),
]


def num_at(s_, li, needle):
    """칸 시각 = beatsOf 말 맞춤과 같은 셈(줄 안 글자 자리 비율 · 4프레임 먼저)."""
    t = s_['lines'][li]['text']; off = sum(l['frames'] for l in s_['lines'][:li])
    return max(0, round(off + (s_['lines'][li]['frames'] - 8) * (t.index(needle) / len(t))) - 4)


AT = {0: [(0, '은마'), (1, '7월')], 1: [(0, '30일'), (1, '12월')], 2: [(0, '162건'), (1, '52건'), (2, '허가')],
      3: [(0, '20건'), (1, '3건'), (2, '0건')], 4: [(0, '왜'), (1, '국토부')]}
for i, at_ in AT.items():
    s_ = scenes[i]; tiles = s_['data']['tiles']; assert len(tiles) == len(at_)
    for t, (li, nd) in zip(tiles, at_): t[3] = num_at(s_, li, nd)
    assert len({t[3] for t in tiles}) == len(tiles) and all(0 <= t[3] < s_['frames'] for t in tiles), s_['label']
    assert all(len(t[0]) <= 12 for t in tiles), [t[0] for t in tiles]
for x in ('2025.12 162', '2026.02 53', '2026.03 71', '2026.04 52', '2026.06 52', '2026.07 46', '2026.08 31', '2026.09 20', '2026.10 3', '2026.11 0', '7월 2일 은마아파트 사업시행계획인가', '30일'):
    assert x in SRC, f'원문에 없음 {x}'
scenes[-1]['frames'] += TAIL
BG = [('4877217', 0), ('38875259', 0),                  # 질문: 올려다본 아파트 탑·위에서 본 아파트 단지
      ('7578842', 0), ('5401861', 0),                    # 세는 법: 손 위 열쇠·어두운 창
      ('4877217', 6), ('7347885', 0), ('5401861', 3.5),  # 허가 전: 아파트 탑·빈 방(비닐 덮은 가구)·창
      ('4553301', 0), ('7205601', 0), ('4553296', 0),    # 가을: 이삿짐 상자 세 컷
      ('7347885', 7), ('41271642', 0)]                   # 끝: 빈 방·낮 아파트 벽(끝 숨)
# r1 12/19 05:0x: 9431584(밤 불 켜진 창)는 safezone OCR이 창을 글자 상자로 읽어 아래 672px 걸림(3·17·18초), 7317305(어두운 하늘 건물)는 bgcheck '배경 없음' 4~7·44~46초 → 낮 아파트 실사 3편(12/19 04:5x 받음)으로 바꿈
# r2 12/19 05:3x: 끝 컷 31812412(위에서 본 고층)에 광고판 글자 → safezone 41~45초 걸림 → 41271642(낮 아파트 벽, 글자 없음)
STK = os.path.join(VID, 'public', 'bg', 'h6j', 'stock')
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
    cut = f'bg/h6j/cut/j_{cid}_{st}_r{fr}.mp4'; cp = os.path.join(VID, 'public', cut)
    if not os.path.exists(cp):
        os.makedirs(os.path.dirname(cp), exist_ok=True)
        subprocess.run([FF, '-y', '-v', 'error', '-ss', str(st), '-i', src, '-t', f'{fr / 30 + 0.5:.2f}', '-an', '-r', '30', '-c:v', 'libx264', '-g', '10', '-bf', '0', '-crf', '18', '-pix_fmt', 'yuv420p', cp], check=True)
    bg.append({'src': cut, 'from': at, 'frames': fr, 'start': 0}); at += fr
credits = ' · '.join(sorted({CR[c]['author'] for c, _ in BG})) + ' (Pexels License)'
p = {'fps': 30, 'name': 'h6s_jeonse', 'v': 1, 'look': 'live', 'question': ['은마 전월세 신고, 얼마나 줄었나?', '2025년 12월 162건 → 2026년 10월 3건'], 'hot': '3건',
     'answer': {'label': '은마아파트(대치동) 전월세 신고 · 계약한 달 기준 · 12월 19일 받은 값', 'items': ['2025년 12월 162건 → 2026년 2~6월 한 달 52~71건 → 8월 31건 · 9월 20건 · 10월 3건', '11월 계약은 신고 기한(30일)이 남아 0건이 바뀔 수 있음'], 'arrow': False},
     'base': '국토교통부 아파트 전월세 실거래(12/19 받음) · 부동산 거래신고법 제6조의2(30일) · 파이어맵 계산', 'long': 'YE6FXSezHXc',
     'scenes': scenes, 'bg': bg, 'credits': credits}
json.dump(p, open(os.path.join(VID, 'h6s_jeonse.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
fr = sum(s['frames'] for s in scenes)
print(f'h6s_jeonse: {fr} 프레임 = {fr / 30:.1f}초 · 장면 {len(scenes)} · 최장 장면 {max(s["frames"] for s in scenes) / 30:.1f}초 · 배경 {len(bg)}컷')
print('credits:', credits)
