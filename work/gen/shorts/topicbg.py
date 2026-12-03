# 쇼츠 배경 실사 — 주제에서 고른다(12/3 coordinator: 문·벽 배경이 은마아파트 주제와 무관).
# 옛 쇼츠 방식(research/cardshorts/<편>/bg_plan.json, 10/16 배경 담당·총괄): 주제 사물(예: h1s_gap "같은 동네 아파트")에 맞는
# Pexels 세로 영상을 눈 검사로 골라 두고, 같은 주제면 "눈 검사 통과 클립 재사용". 여기서는 그 순서를 코드로:
#   1) 모든 bg_plan.json 클립의 'what'(눈으로 적은 장면 설명) 낱말 중 주제 글(제목·고리·줄)에 든 낱말 = 주제어
#   2) 주제어가 든 눈 검사 클립을 주제어 많은 순으로 — 파일이 지워졌으면(vidclean) 같은 Pexels id를 다시 받는다(원래 경로)
#   3) 그런 클립이 없으면 주제어로 Pexels 세로 검색(work/pexelsvid.py와 같은 API·같은 파일 고르기) — 눈 검사 안 됨(gen에 적음)
# 실사 속 글자는 make.py bg_hits(safezone OCR)가 그대로 거른다. 키 파일 내용은 출력하지 않는다.
import glob, json, os, re, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(os.path.dirname(HERE))
VID = os.path.join(WORK, 'video'); CS = os.path.join(WORK, 'research', 'cardshorts')
KEYFILE = r'C:\Users\강영준\Documents\pexels_key.txt'
STOP = {'아래', '아래에서', '위로', '사이로', '건너편', '보이는', '올려다봄', '올려다본', '사이', '하나', '장면', '화면', '가운데'}


def _key():
    return open(KEYFILE, encoding='utf-8-sig').read().strip().split('=')[-1].strip()


def _get(url, timeout=30):
    return urllib.request.urlopen(urllib.request.Request(url, headers={'Authorization': _key(), 'User-Agent': 'Mozilla/5.0'}), timeout=timeout)


def _pick_file(v):
    """pexelsvid.py --portrait와 같은 고르기(세로, 높이 1920 이하 중 가장 큰 것). 세로가 없으면 가로 1920 이하 중 가장 큰 것."""
    fs = [f for f in v['video_files'] if f.get('file_type') == 'video/mp4' and f.get('height') and f['height'] <= 1920 and f['height'] > f['width']]
    if fs: return max(fs, key=lambda f: f['height'])
    fs = [f for f in v['video_files'] if f.get('file_type') == 'video/mp4' and f.get('width') and f['width'] <= 1920]
    return max(fs, key=lambda f: f['width']) if fs else None


def _fetch(vid, dest):
    if os.path.exists(dest): return True
    v = json.load(_get(f'https://api.pexels.com/videos/videos/{vid}'))
    f = _pick_file(v)
    if not f: return False
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    data = urllib.request.urlopen(urllib.request.Request(f['link'], headers={'User-Agent': 'Mozilla/5.0'}), timeout=120).read()
    open(dest, 'wb').write(data); return True


def _words(t): return {w for w in re.findall(r'[가-힣]{2,}', t) if w not in STOP}


def plans():
    out = []
    for p in sorted(glob.glob(os.path.join(CS, '*', 'bg_plan.json'))):
        d = json.load(open(p, encoding='utf-8'))
        for c in d.get('clips', []): out.append(dict(c, plan=os.path.basename(os.path.dirname(p))))
    return out


def terms(topic):
    """bg_plan 'what' 낱말 중 주제 글에 그대로 든 것(은마아파트 → '아파트')."""
    vocab = set()
    for c in plans(): vocab |= _words(c.get('what', ''))
    return sorted(w for w in vocab if w in topic)


def candidates(topic, log=None):
    """[{src, license, why}] — 우선순위 순. src는 work/video/public 기준 경로."""
    T = terms(topic); seen, ranked = set(), []
    for c in plans():
        hit = [w for w in T if w in c.get('what', '')]
        if not hit or c['id'] in seen: continue
        seen.add(c['id']); ranked.append((len(hit), c, hit))
    ranked.sort(key=lambda x: -x[0])
    out = []
    for _, c, hit in ranked:
        try:
            if not _fetch(c['id'], os.path.join(VID, 'public', c['file'])): continue
        except Exception as e:
            if log is not None: log.append(f'{c["id"]} 받기 실패 {type(e).__name__}')
            continue
        out.append({'src': c['file'], 'start': float(c.get('start', 0)), 'usable': float(c.get('usable_sec') or 0) or None,   # 눈 검사 때 적은 '쓸 수 있는 길이'(예: 6221103 20초에 주차 표지판)
                    'license': f'Pexels {c["id"]} ({c.get("author", "")})', 'why': f'눈 검사 클립 재사용({c["plan"]}: {c.get("what", "")}) · 주제어 {hit}'})
    if not out and T:
        q = ' '.join(T[:2])
        d = json.load(_get('https://api.pexels.com/videos/search?' + urllib.parse.urlencode({'query': q, 'per_page': 6, 'orientation': 'portrait', 'size': 'medium', 'locale': 'ko-KR'})))
        for v in d.get('videos', []):
            rel = f'bg/gen/topic/{v["id"]}.mp4'
            try:
                if not _fetch(v['id'], os.path.join(VID, 'public', rel)): continue
            except Exception: continue
            out.append({'src': rel, 'license': f'Pexels {v["id"]} ({v["user"]["name"]})', 'why': f'Pexels 검색 "{q}"(눈 검사 안 됨) {v["url"]}'})
    if log is not None: log.append(f'주제어 {T} → 후보 {len(out)}')
    return out


if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    t = ' '.join(sys.argv[1:]); L = []
    for c in candidates(t, L): print(c)
    print(L)
