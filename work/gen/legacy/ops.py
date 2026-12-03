# 옛 report·youtube-loop·write의 '재고 보고' 몫 4가지 — gen/watch.py가 부른다 (2026-12-03 이식)
#   postcheck  A21  옛 firemap-report 5단계 "품질 검증 3편: (a) 숫자·날짜가 facts.txt와 일치, (b) 표 이미지 숫자가 본문에도,
#                   (c) 표 글자 겹침 없음, (d) '정리하면·핵심은·결론적으로·시사한다' 없음" — (c)는 눈 판정이라 안 함.
#   revenue    A25  옛 report·meeting: 로드맵 목표(research/roadmap.md) 대비 이번 달 실적, 일할 = 목표 × 지난 날 ÷ 그달 날수.
#   ypp        B39  옛 youtube-loop SKILL 71행 [수익 진행표]: 구독 1,000 + 12개월 시청 4,000시간(유튜브 공식) 진행률(ytanalytics).
#   audit      A22  옛 firemap-audit·report: 근거 없는 규칙 실측 — 지금 장부는 research/criteria/registry.md(rules.json 58개는 9/21 뒤 안 고쳐짐).
#   cafeops    B38·D20  옛 write: cafecomments.py로 회원 댓글·글 중 운영자가 안 답한 것 + 멤버 수(cafebench CafeGateInfo).
import datetime, glob, json, os, re, sys, urllib.request
GEN = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); WORK = os.path.dirname(GEN); R = os.path.join(WORK, 'research')
for p in (GEN, WORK):
    if p not in sys.path: sys.path.insert(0, p)
KST = datetime.timezone(datetime.timedelta(hours=9))
NUM = re.compile(r'(?<![\w.])-?\d[\d,]*(?:\.\d+)?')   # = gen/cafe/verify.py NUM
AI_WORDS = ('정리하면', '핵심은', '결론적으로', '시사한다')   # 옛 report 5단계 (d)
SAMPLE = 3                                                # 옛 report '품질 검증 3편'
YPP_SUBS, YPP_HOURS = 1000, 4000                          # youtube-loop SKILL 71행(유튜브 공식)


def _nums(s): return {(m.group(0).replace(',', '').lstrip('-').lstrip('0') or '0') for m in NUM.finditer(s)}   # = verify.py _nums


def _big(ns): return {n for n in ns if len(n.replace('.', '')) >= 3}   # storm.verify와 같은 거름: 세 자리 미만(나이·순번)은 안 셈


# ───────── A21 ─────────
def published_today(day=None):
    day = day or datetime.datetime.now(KST).strftime('%Y-%m-%d'); out = []
    for f in glob.glob(os.path.join(R, '*', 'pkg', 'published.txt')) + glob.glob(os.path.join(GEN, 'cafe', 'out', '*', 'pkg', 'published.txt')):
        if datetime.datetime.fromtimestamp(os.path.getmtime(f), KST).strftime('%Y-%m-%d') == day: out.append(os.path.dirname(f))
    return sorted(out, key=lambda p: os.path.getmtime(os.path.join(p, 'published.txt')))


def postcheck_pkg(pkg):
    import aitell
    text, _ = aitell.pkg_text(pkg); rd = os.path.dirname(pkg); bad = []
    # 사실 원천: 새 기계 facts.txt, 옛 묶음(firemap-write)은 research.md + calc*_out*.txt(계산 출력)
    src = [os.path.join(rd, 'facts.txt')] if os.path.exists(os.path.join(rd, 'facts.txt')) else \
          [f for f in [os.path.join(rd, 'research.md')] + glob.glob(os.path.join(rd, 'calc*out*.txt')) if os.path.exists(f)]
    if src:
        known = set().union(*[_nums(open(f, encoding='utf-8', errors='ignore').read()) for f in src])
        miss = sorted(_big(_nums(text)) - known)
        if miss: bad.append(f"(a) 본문 숫자 {len(miss)}개가 {'·'.join(os.path.basename(f) for f in src[:2])}에 없음: {', '.join(miss[:6])}")
    else: bad.append('(a) facts.txt·research.md 없음 — 숫자 대조 못 함')
    it = os.path.join(pkg, 'img_text.json')
    if os.path.exists(it):
        img = set().union(*[_nums(' '.join(v)) for v in json.load(open(it, encoding='utf-8')).values()] or [set()])
        miss = sorted(_big(img) - _nums(text))
        if miss: bad.append(f"(b) 표 이미지 숫자 {len(miss)}개가 본문에 없음: {', '.join(miss[:6])}")
    w = [x for x in AI_WORDS if x in text]
    if w: bad.append(f"(d) AI 말 {', '.join(w)}")
    return bad


def postcheck(day=None):
    """[(묶음 이름, [문제])] — 오늘 올라간 묶음 중 마지막 SAMPLE편."""
    return [(os.path.basename(os.path.dirname(p)), postcheck_pkg(p)) for p in published_today(day)[-SAMPLE:]]


# ───────── A25 ─────────
def revenue(today=None):
    """dict(month, target, prorata, actual, actual_src) — 실적은 로드맵 회의 줄 '실적 **N원**'의 이번 달 마지막 값(없으면 None = 확인 안 함)."""
    t = today or datetime.datetime.now(KST).date()
    txt = open(os.path.join(R, 'roadmap.md'), encoding='utf-8').read()
    ym = f'{t.year}-{t.month:02d}'
    m = re.search(rf'^\| {ym} \| ([\d,]+)만', txt, re.M)
    target = int(m.group(1).replace(',', '')) * 10000 if m else None
    # 속도 규칙(옛 meeting): 부족분을 다음 달에 얹은 목표가 회의 줄에 '(160만×2/31)'로 적힌다 → 이번 달 줄이 있으면 그 값
    for ln in txt.splitlines():
        if ln.startswith(f'- {ym}'):
            mm = re.search(r'\((\d[\d,]*)만×\d+/\d+\)', ln)
            if mm: target = int(mm.group(1).replace(',', '')) * 10000; break
    import calendar
    days = calendar.monthrange(t.year, t.month)[1]
    pr = target * t.day // days if target else None
    actual, src = None, None
    for ln in txt.splitlines():
        if ln.startswith(f'- {ym}'):
            mm = re.search(r'실적 \*\*([\d,]+)원\*\*', ln)
            if mm: actual, src = int(mm.group(1).replace(',', '')), ln[2:18]; break
    return dict(month=ym, target=target, prorata=pr, day=t.day, days=days, actual=actual, actual_src=src)


# ───────── B39 ─────────
def ypp():
    """dict(subs, hours, hours_kind) — 시청 시간은 지난 365일 estimatedMinutesWatched. 쇼츠를 뺄 수 있으면 뺀다(유튜브 공식은 공개 롱폼 시청 시간)."""
    import ytanalytics as A
    end = datetime.date.today(); start = end - datetime.timedelta(days=365)
    kind = '롱폼(creatorContentType=videoOnDemand)'
    try:
        r = A.q('estimatedMinutesWatched', dims='creatorContentType', start=start.isoformat(), end=end.isoformat())
        mins = sum(row[1] for row in r.get('rows', []) if str(row[0]).upper() in ('VIDEOONDEMAND', 'VIDEO_ON_DEMAND'))
    except Exception:
        r = A.q('estimatedMinutesWatched', start=start.isoformat(), end=end.isoformat())
        mins = sum(row[0] for row in r.get('rows', [])); kind = '쇼츠 포함(나눌 수 없음 — 실제 YPP 시간보다 큼)'
    from googleapiclient.discovery import build
    yt = build('youtube', 'v3', credentials=A.creds())
    subs = int(yt.channels().list(part='statistics', mine=True).execute()['items'][0]['statistics'].get('subscriberCount', 0))
    return dict(subs=subs, hours=round(mins / 60, 1), hours_kind=kind)


# ───────── A22 ─────────
WEAK = ('근거 없음', '자체', '')


def audit():
    """registry.md에서 근거 종류가 '근거 없음'·'자체'·빈칸이고 판정이 '뺌'이 아닌(아직 쓰는) 줄 [(ID, 기준, 근거 종류, 판정)]."""
    out = []
    for l in open(os.path.join(R, 'criteria', 'registry.md'), encoding='utf-8'):
        if not re.match(r'^\| [A-Z]-\d', l): continue
        c = [x.strip() for x in l.split('|')]
        if len(c) > 7 and c[5] in WEAK and not c[7].startswith('뺌'): out.append((c[1], c[2], c[5] or '빈칸', c[7][:30]))
    return out


# ───────── B38·D20 ─────────
def cafeops():
    import cafecomments as CC
    items, unseen = CC.todo()
    mc = None
    try:
        H = {'User-Agent': CC.H['User-Agent'], 'Referer': 'https://cafe.naver.com/'}
        u = f'https://apis.naver.com/cafe-web/cafe2/CafeGateInfo.json?cafeId={CC.CAFE}'
        mc = ((json.load(urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=20)).get('message') or {}).get('result') or {}).get('memberCount')
    except Exception: pass
    return dict(todo=items, unseen=len(unseen), members=mc)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    what = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if what in ('postcheck', 'all'): print('postcheck', postcheck(sys.argv[2] if len(sys.argv) > 2 and what == 'postcheck' else None))
    if what in ('revenue', 'all'): print('revenue', revenue())
    if what in ('audit', 'all'): a = audit(); print('audit', len(a), a[:5])
    if what in ('cafeops', 'all'): c = cafeops(); print('cafeops', len(c['todo']), c['unseen'], c['members'])
    if what in ('ypp', 'all'): print('ypp', ypp())
