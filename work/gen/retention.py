# 롱폼 생성기 1단계 ④ 지속률 → 문장 — 공개 48시간 지난 롱폼마다 시청 지속 곡선을 대본 문장 시각에 붙인다(2026-12-02). LLM 안 씀.
#   py -3.12 work/gen/retention.py                  # uploads.jsonl의 공개 48시간 지난 편 중 learn/<편>.json 없는 것
#   py -3.12 work/gen/retention.py SQ-1 H-6 ...     # 지정한 편(이미 있으면 다시 잰다)
# 출력: work/gen/learn/<편>.json — 가장 많이 빠진 구간 3개와 그 구간 문장, 첫 30초 남은 비율, 조회 수(표본 크기)
#       같은 꼬리표(패턴)가 2편 이상 상위 구간에 나오면 work/gen/rules.json "candidates"에 규칙 후보로(근거 편·숫자 포함).
# 근거: ai-pipeline-research-1202.md ⑤ — "곡선을 대본 문장에 붙이는 일이 매 편 돌지 않는다", 11/4 곡선은 첫 30초 35% 이탈.
# 시각: work/video/<편>.json(렌더 입력 props)의 장면·줄 frames를 차례로 더한다(컴포지션 H6.tsx voiceLines와 같은 셈).
#   props가 없으면 ep/<편>/voice.json. 영상 실제 길이(Data API contentDetails)와 2초 넘게 다르면 learn에 적는다.
# 곡선: ytanalytics.q(audienceWatchRatio, elapsedVideoTimeRatio) — 1%~100% 100점. 0초는 1.0으로 둔다(들어온 사람 전부).
import datetime, json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE)
sys.path.insert(0, WORK)
EPS = os.path.join(WORK, 'research', 'longform', 'ep')
UPL = os.path.join(WORK, 'research', 'longform', 'loop', 'uploads.jsonl')
VID = os.path.join(WORK, 'video')
LEARN = os.path.join(HERE, 'learn'); os.makedirs(LEARN, exist_ok=True)
RULES = os.path.join(HERE, 'rules.json')
KST = datetime.timezone(datetime.timedelta(hours=9))
WAIT_H = 48
TOP = 3
NUM = re.compile(r'\d[\d,.]*')
GREET = re.compile(r'안녕하세요|파이어맵입니다')
TAG_KO = {'first30': '첫 30초 안', 'chapter_start': '장이 바뀌는 첫 문장', 'greeting': '인사·채널 소개 문장',
          'numbers2plus': '숫자 2개 이상 든 문장', 'last10pct': '마지막 10% 구간'}


def uploads():
    recs = []
    for l in open(UPL, encoding='utf-8'):
        try: r = json.loads(l)
        except ValueError: continue
        if r.get('ep') and r.get('videoId'): recs.append(r)
    return recs


def candidates(ep, recs):
    return [r for r in recs if r['ep'] == ep]


def timeline(ep):
    """[(시작초, 끝초, 문장, 장번호, 장 첫 문장?)]"""
    comp = ep.replace('-', '').lower()
    pp = os.path.join(VID, comp + '.json')
    vj = os.path.join(EPS, ep, 'voice.json')
    sec_of = {}
    if os.path.exists(vj):
        v = json.load(open(vj, encoding='utf-8'))
        for si, s in enumerate(v.get('sections', [])):
            for li, l in enumerate(s.get('lines', [])): sec_of.setdefault(l.get('text', ''), (si, li == 0))
    out = []
    if os.path.exists(pp):
        p = json.load(open(pp, encoding='utf-8')); fps = p.get('fps', 30); a = 0
        for s in p['scenes']:
            b = a
            for l in s.get('lines', []):
                if l.get('text'):
                    si, first = sec_of.get(l['text'], (None, False))
                    out.append((b / fps, (b + l['frames']) / fps, l['text'], si, first))
                b += l.get('frames', 0)
            a += s['frames']
        return out, a / fps, 'props'
    if os.path.exists(vj):
        v = json.load(open(vj, encoding='utf-8')); fps = v.get('fps', 30); a = 0
        for si, s in enumerate(v['sections']):
            b = a
            for li, l in enumerate(s['lines']):
                out.append((b / fps, (b + l['frames']) / fps, l['text'], si, li == 0)); b += l['frames']
            a += s['frames']
        return out, a / fps, 'voice.json'
    return [], 0, None


def curve(vid):
    import ytanalytics
    r = ytanalytics.q('audienceWatchRatio,relativeRetentionPerformance', dims='elapsedVideoTimeRatio', filters='video==' + vid)
    rows = r.get('rows') or []
    s = ytanalytics.q('views,averageViewPercentage', filters='video==' + vid).get('rows') or [[0, 0]]
    return [(row[0], row[1], row[2]) for row in rows], int(s[0][0] or 0), float(s[0][1] or 0)


def at(points, x):   # 선형 보간: points [(비율, 남은 비율)], x 비율
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        if x0 <= x <= x1: return y0 + (y1 - y0) * (x - x0) / (x1 - x0) if x1 > x0 else y0
    return points[-1][1]


def measure(ep, recs, yt):
    cands = candidates(ep, recs)
    if not cands: return None, f'{ep}: uploads.jsonl에 기록 없음'
    ids = [r['videoId'] for r in cands]
    info = {v['id']: v for v in yt.videos().list(part='status,contentDetails,statistics', id=','.join(ids)).execute().get('items', [])}
    live = [r for r in cands if info.get(r['videoId'], {}).get('status', {}).get('privacyStatus') == 'public']
    if not live: return None, f'{ep}: 공개 상태인 영상이 없음({", ".join(ids)})'
    rec = max(live, key=lambda r: int(info[r['videoId']].get('statistics', {}).get('viewCount', 0) or 0))
    vid = rec['videoId']
    pub = datetime.datetime.fromisoformat(rec['publishAt']) if rec.get('publishAt') else None
    if pub and datetime.datetime.now(KST) - pub < datetime.timedelta(hours=WAIT_H):
        return None, f'{ep}: 공개 {WAIT_H}시간 안 지남({rec["publishAt"]})'
    from topics import iso_sec
    real = iso_sec(info[vid]['contentDetails'].get('duration'))
    lines, dur, src = timeline(ep)
    if not lines: return None, f'{ep}: 대본 시각을 못 만듦(props·voice.json 둘 다 없음)'
    pts, views, avgpct = curve(vid)
    if not pts: return None, f'{ep}: 지속 곡선이 비어 있음(조회 {views}회 — 유튜브 분석이 아직 안 줌)'
    L = real or dur
    P = [(0.0, 1.0)] + [(x, y) for x, y, _ in pts]
    drops = []
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        drops.append({'from_s': round(x0 * L, 1), 'to_s': round(x1 * L, 1), 'from_ratio': round(y0, 3), 'to_ratio': round(y1, 3), 'drop': round(y0 - y1, 3)})
    picked = []
    for d in sorted(drops, key=lambda d: -d['drop']):
        if d['drop'] <= 0 or len(picked) >= TOP: break
        if any(abs(d['from_s'] - p['from_s']) < 2 * L / 100 + 0.1 for p in picked): continue   # 붙은 구간은 하나로
        picked.append(d)
    scale = (real / dur) if real and dur else 1.0
    for d in picked:
        lo, hi = d['from_s'], d['to_s']
        hit = [(a * scale, b * scale, t, si, first) for a, b, t, si, first in lines if a * scale < hi and b * scale > lo]
        if not hit:   # 구간이 문장 사이(쉼·장 카드)면 바로 앞 문장
            prev = [(a * scale, b * scale, t, si, first) for a, b, t, si, first in lines if a * scale <= lo]
            hit = prev[-1:]
        d['lines'] = [{'at': round(a, 1), 'text': t, 'chapter': si} for a, b, t, si, first in hit[:3]]
        tl = {}   # 꼬리표 → 그 꼬리표를 건 문장(근거에 엉뚱한 문장이 붙지 않게)
        T = [t for a, b, t, si, first in hit]
        if lo < 30 and T: tl['first30'] = T[0]
        for a, b, t, si, first in hit:
            if first and si: tl.setdefault('chapter_start', t)
            if GREET.search(t): tl.setdefault('greeting', t)
            if len(NUM.findall(t)) >= 2: tl.setdefault('numbers2plus', t)
        if lo >= 0.9 * L and T: tl['last10pct'] = T[0]
        d['tags'] = list(tl); d['tag_lines'] = tl
        d['at'] = f'{int(lo) // 60}:{int(lo) % 60:02d}~{int(hi) // 60}:{int(hi) % 60:02d}'
    out = {'ep': ep, 'videoId': vid, 'title': rec.get('title'), 'publishAt': rec.get('publishAt'),
           'measured': datetime.datetime.now(KST).isoformat(timespec='minutes'),
           'views': views, 'avg_view_pct': round(avgpct, 1), 'real_sec': real, 'timeline_sec': round(dur, 1), 'timeline_src': src,
           'timeline_note': (f'영상 길이 {real}초와 대본 시각 {dur:.0f}초가 2초 넘게 다름 — 비율로 늘여 맞춤' if real and abs(real - dur) > 2 else ''),
           'left_at_30s': round(at(P, 30 / L), 3) if L else None, 'left_at_60s': round(at(P, 60 / L), 3) if L else None,
           'top_drops': picked,
           'sample_note': '조회 수가 작으면 곡선이 몇 사람 행동이다 — 규칙은 여러 편에 같은 꼬리표가 겹칠 때만 후보로 올린다'}
    json.dump(out, open(os.path.join(LEARN, ep + '.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return out, None


def update_rules():
    """learn/*.json 전부에서 같은 꼬리표가 2편 이상 상위 구간에 나오면 rules.json candidates에 넣는다(있으면 근거만 갱신)."""
    learns = [json.load(open(os.path.join(LEARN, f), encoding='utf-8')) for f in sorted(os.listdir(LEARN)) if f.endswith('.json')]
    by = {}
    for L in learns:
        for d in L['top_drops']:
            for t in d.get('tags', []):
                by.setdefault(t, {})
                cur = by[t].get(L['ep'])
                if not cur or d['drop'] > cur['drop']:
                    by[t][L['ep']] = {'ep': L['ep'], 'at': d['at'], 'drop': d['drop'], 'views': L['views'], 'line': d.get('tag_lines', {}).get(t) or (d['lines'][0]['text'] if d['lines'] else '')}
    R = json.load(open(RULES, encoding='utf-8'))
    R.setdefault('candidates', [])
    have = {c['tag']: c for c in R['candidates'] if c.get('tag')}
    added = []
    for t, eps in by.items():
        if len(eps) < 2: continue
        ev = sorted(eps.values(), key=lambda e: -e['drop'])
        rule = {'id': 'RET-' + t, 'tag': t, 'kind': 'candidate', 'source': 'gen/retention.py',
                'text': f"{TAG_KO.get(t, t)}에서 시청자가 가장 많이 빠지는 일이 {len(ev)}편에서 반복됐다 — 이 자리 문장을 먼저 고친다",
                'evidence': ev, 'n_eps': len(ev), 'date': datetime.date.today().isoformat()}
        if t in have: have[t].update(rule)
        else: R['candidates'].append(rule); added.append(t)
    R['updated'] = datetime.datetime.now(KST).isoformat(timespec='minutes')
    json.dump(R, open(RULES, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return added, {t: len(e) for t, e in by.items()}


def due(recs):
    now = datetime.datetime.now(KST); eps = []
    for r in recs:
        if not r.get('publishAt'): continue
        if now - datetime.datetime.fromisoformat(r['publishAt']) >= datetime.timedelta(hours=WAIT_H) and r['ep'] not in eps:
            if not os.path.exists(os.path.join(LEARN, r['ep'] + '.json')): eps.append(r['ep'])
    return eps


def main(a):
    recs = uploads()
    eps = a or due(recs)[-4:]
    if not eps: print('잴 편 없음(공개 48시간 지난 편은 모두 learn에 있음)'); return 0
    import ytupload
    yt = ytupload.service(); bad = 0
    for ep in eps:
        try: out, why = measure(ep, recs, yt)
        except Exception as e: out, why = None, f'{ep}: 재기 실패 — {str(e)[:200]}'
        if not out: print('못 잼', why); bad += 1; continue
        print(f"{ep} ({out['videoId']}) 조회 {out['views']} · 평균 시청 {out['avg_view_pct']}% · 30초 남음 {out['left_at_30s']} · 60초 남음 {out['left_at_60s']}")
        for d in out['top_drops']:
            print(f"   {d['at']}  −{d['drop']:.3f}  {','.join(d['tags']) or '-'}  « {d['lines'][0]['text'] if d['lines'] else '(문장 없음)'} »")
    added, counts = update_rules()
    print('꼬리표별 편 수', counts, '· 새 규칙 후보', added or '없음')
    return 1 if bad == len(eps) else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
