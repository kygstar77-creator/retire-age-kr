# 공개 뒤 제목 교체 — CUTOVER B29 (2026-12-03 이식). 옛 copywriter '공개 뒤 CTR 낮으면 2위 제목으로 교체'에서 지금 살아 있는 규칙만:
#   E-19(registry): 공개 72시간 안에는 제목·썸네일 교체 금지.
#   C-24(registry): '48시간 클릭률이 채널 중앙값 아래면 교체'는 뺐다 → 클릭률로 교체를 정하지 않는다.
#   교체 판정 = thumbpair.py title "<지금>" "<새>" --comp(C-08·C-20~C-23·C-31: 같은 판·순서 바꿔 2번 다 새판이 이겨야, 종료코드 0)
#   새 제목 후보 = gen/yt/meta.py가 만든 title_variants 중 지금 제목이 아닌 첫째(관문·사실 대조를 이미 통과한 것). 한 편에 한 번만.
#   E-20(registry): 교체 효과는 7일 뒤 잰다, 전·후 노출 각 2,200회 미만이면 '판단 못 함'(규칙으로 안 올림).
#   C-25(Studio 테스트 및 비교)는 공개 API가 없어 사람 몫 — 이 파일은 그것을 대신하지 않는다(사장님 고급 기능 확인 전).
#   py -3.12 work/gen/yt/swap.py            # 시험: 교체 후보·7일 판정만 보임(심사·수정 호출 없음)
#   py -3.12 work/gen/yt/swap.py --live     # thumbpair 심사 → 이기면 videos.update(snippet.title) → yt/state/swap.json
import csv, datetime, glob, json, os, subprocess, sys
YT = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.dirname(YT); WORK = os.path.dirname(GEN)
for p in (GEN, WORK):
    if p not in sys.path: sys.path.insert(0, p)
from yt import feedback as FB
KST = datetime.timezone(datetime.timedelta(hours=9))
LOG = os.path.join(YT, 'state', 'swap.json')
HOLD_H = 72          # E-19
JUDGE_DAYS = 7       # E-20
MIN_IMPR = 2200      # E-20 '전·후 각 노출 약 2,207회' → 적용값 2,200
N_COMP_TITLES = 5    # thumbpair 비교판 = 경쟁 상위 5(C-39와 같은 판)


def _load():
    try: return json.load(open(LOG, encoding='utf-8'))
    except Exception: return {}


def _window(vid, d0, d1):
    """reach csv에서 [d0, d1) 날짜의 (노출, 클릭률)."""
    i = c = 0
    for f in glob.glob(os.path.join(FB.REACH, '*.csv')):
        for r in csv.DictReader(open(f, encoding='utf-8')):
            if r['video_id'] != vid or not (d0 <= r['date'] < d1): continue
            n = int(r.get('video_thumbnail_impressions') or 0); i += n; c += n * float(r.get('video_thumbnail_impressions_ctr') or 0)
    return i, (c / i if i else None)


def candidates(yt):
    now = datetime.datetime.now(datetime.timezone.utc); done = _load(); out = []
    by_ep = {}
    for r in FB.uploads(): by_ep[r['ep']] = r['videoId']
    for mg in glob.glob(os.path.join(FB.OUT, '*', 'meta_gen.json')):
        ep = os.path.basename(os.path.dirname(mg)); vid = by_ep.get(ep)
        if not vid or vid in done: continue
        g = json.load(open(mg, encoding='utf-8'))
        v = (yt.videos().list(part='snippet,status', id=vid).execute().get('items') or [None])[0]
        if not v or v['status'].get('privacyStatus') != 'public': continue
        age = (now - datetime.datetime.fromisoformat(v['snippet']['publishedAt'].replace('Z', '+00:00'))).total_seconds() / 3600
        cur = v['snippet']['title']
        new = next((x['text'] for x in g.get('title_variants', []) if FB._norm(x['text']) != FB._norm(cur)), None)
        out.append({'ep': ep, 'vid': vid, 'age_h': round(age, 1), 'now': cur, 'new': new, 'snippet': v['snippet'],
                    'wait': age < HOLD_H, 'why': (f'공개 {age:.0f}시간 — {HOLD_H}시간 안 교체 금지(E-19)' if age < HOLD_H else ('새 후보 없음' if not new else ''))})
    return out


def judge(c):
    """thumbpair title — 종료코드 0이면 새 제목이 2번 다 이김."""
    d = os.path.join(YT, 'cache', c['ep']); os.makedirs(d, exist_ok=True)
    cj = os.path.join(d, 'comp.json')
    titles = [x['title'] for x in (json.load(open(cj, encoding='utf-8')).get('all') or [])[:N_COMP_TITLES]] if os.path.exists(cj) else []
    if len(titles) < N_COMP_TITLES: return None, f'경쟁 제목 {len(titles)}개 — 비교판(상위 {N_COMP_TITLES}) 못 만듦'
    tf = os.path.join(d, 'swap_comp_titles.txt'); open(tf, 'w', encoding='utf-8').write('\n'.join(titles) + '\n')   # yt/cache는 .gitignore *
    r = subprocess.run([sys.executable, os.path.join(WORK, 'thumbpair.py'), 'title', c['now'], c['new'], '--comp', tf, '--out', os.path.join(d, 'swap')],
                       capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=900, env=dict(os.environ, PYTHONIOENCODING='utf-8'))
    return r.returncode == 0, (r.stdout or r.stderr or '').strip()[-200:]


def settle():
    """교체 7일 지난 것 E-20 판정 [(ep, 문장)]."""
    L = _load(); out = []; today = datetime.datetime.now(KST).date()
    for vid, s in L.items():
        if s.get('verdict') or not s.get('swapped'): continue
        d = datetime.date.fromisoformat(s['at'][:10])
        if (today - d).days < JUDGE_DAYS: continue
        f = lambda x: x.strftime('%Y%m%d')
        b = _window(vid, f(d - datetime.timedelta(days=JUDGE_DAYS)), f(d)); a = _window(vid, f(d), f(d + datetime.timedelta(days=JUDGE_DAYS)))
        if b[0] < MIN_IMPR or a[0] < MIN_IMPR: v = f'판단 못 함(노출 전 {b[0]}·후 {a[0]} — 각 {MIN_IMPR} 미만, E-20)'
        else: v = f'클릭률 전 {b[1]:.2%} → 후 {a[1]:.2%}(노출 전 {b[0]}·후 {a[0]})'
        s['verdict'] = v; out.append((s['ep'], v))
    if out: json.dump(L, open(LOG, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return out


def main(live=False):
    import ytupload
    yt = ytupload.service(); lines = []
    for c in candidates(yt):
        if c['wait'] or not c['new']: lines.append(f"{c['ep']} 교체 안 함 — {c['why']}"); continue
        if not live: lines.append(f"{c['ep']} 교체 후보(시험이라 심사 안 함): '{c['now']}' → '{c['new']}'"); continue
        ok, why = judge(c)
        L = _load()
        L[c['vid']] = {'ep': c['ep'], 'at': datetime.datetime.now(KST).isoformat(timespec='minutes'), 'old': c['now'], 'new': c['new'], 'judge': why, 'swapped': bool(ok)}
        if ok:
            import f2_coupang   # youtube.force-ssl 토큰(meta.apply_after_upload와 같은 길)
            sn = {k: c['snippet'][k] for k in ('title', 'description', 'categoryId', 'tags', 'defaultLanguage') if k in c['snippet']}
            sn['title'] = c['new']
            f2_coupang.service().videos().update(part='snippet', body={'id': c['vid'], 'snippet': sn}).execute()
            back = yt.videos().list(part='snippet', id=c['vid']).execute()['items'][0]['snippet']['title']
            L[c['vid']]['swapped'] = FB._norm(back) == FB._norm(c['new'])
            lines.append(f"{c['ep']} 제목 교체 {'확인' if L[c['vid']]['swapped'] else '실패(다시 읽은 제목이 다름)'}: '{c['now']}' → '{c['new']}'")
        else: lines.append(f"{c['ep']} 제목 유지 — 심사: {why}")
        os.makedirs(os.path.dirname(LOG), exist_ok=True); json.dump(L, open(LOG, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    lines += [f'{ep} 교체 7일 판정: {v}' for ep, v in settle()]
    return lines


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    print('\n'.join(main('--live' in sys.argv)) or '교체 후보 없음')
