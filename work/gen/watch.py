# 재기·감시·보고 — 옛 LLM 직원 firemap-watchdog(발행 누락·로그인 만료)와 firemap-report(측정·어뷰징 브레이크·verify·텔레그램 보고)를 코드로.
#   py -3.12 work/gen/watch.py                # 시험: 재고 판정·보고문 파일까지. 텔레그램·STOP 파일·rewrite 없음, 로그인 알림도 끔
#   py -3.12 work/gen/watch.py --live         # 보고 텔레그램 전송 · 브레이크면 research/STOP_blog · 카페 verify BAD면 rewrite
#   py -3.12 work/gen/watch.py --no-browser   # naverpost check·verify(브라우저·프로필 잠금)를 건너뜀
# 종료코드 0 = 막힘 없음, 1 = 막힘 있음(daily.py가 '막힘'으로 찍고 다음 날 보고에 남는다).
# 판단 기준은 새로 짓지 않는다 — 전부 옛 코드·장부 값:
#   목표 편수 research/slots.json cadence·long_every_days·long_anchor / 카페 지각 watchdog.SLOT_LATE_MIN(E-21) /
#   쇼츠 판정 180초 이하·예약은 공개일로 셈(shortsdaily.channel_today) / 브레이크 reportcount(mature 50%·방문 3일 연속 감소) /
#   로그인 naverpost check(글쓰기 401 표식 포함) / 얼어붙은 지표 = 같은 값 이틀(메모리 frozen-metrics) / 보고 tgreport.py sendfile(옛 report 4단계).
# 순서는 measure-before-diagnosing: ① 로그인·발행이 살아 있나 → ② 측정이 오늘 됐나·얼었나 → ③ 그다음 브레이크 판단.
import datetime, json, os, re, subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE); REPO = os.path.dirname(WORK)
R = os.path.join(WORK, 'research')
sys.path.insert(0, WORK)
KST = datetime.timezone(datetime.timedelta(hours=9))
LIVE = '--live' in sys.argv
BROWSER = '--no-browser' not in sys.argv
PY = [sys.executable, '-u']
SHORTS_MAX_SEC = 180          # shortsdaily.channel_today와 같은 값
BRAKE_RATE, BRAKE_DAYS, BRAKE_MIN_N = 0.5, 3, 3   # reportcount.py·perf.py 값 그대로


def load(p, d=None):
    try: return json.load(open(p, encoding='utf-8'))
    except Exception: return d


def run(args, tmo, env_extra=None):
    env = dict(os.environ, PYTHONIOENCODING='utf-8', **(env_extra or {}))
    try:
        r = subprocess.run(PY + args, cwd=REPO, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=tmo)
        return r.returncode, (r.stdout or '') + (r.stderr or '')
    except subprocess.TimeoutExpired:
        return None, f'{tmo}초 넘김'


def stop_file(*names):
    for n in names:
        f = os.path.join(R, n)
        if os.path.exists(f):
            return n + ': ' + (open(f, encoding='utf-8', errors='ignore').readline().strip()[:80] or '(빈 파일)')
    return ''


class Watch:
    def __init__(self):
        self.now = datetime.datetime.now(KST); self.today = self.now.strftime('%Y-%m-%d')
        self.block, self.lines, self.data = [], [], {'at': self.now.strftime('%Y-%m-%d %H:%M'), 'live': LIVE}

    def bad(self, why): self.block.append(why)

    # ① 기계가 오늘 돌았나(daily.py 단계 기록)
    def stages(self):
        S = load(os.path.join(HERE, 'state', f'daily_{self.today}.json'), None)
        y = (self.now - datetime.timedelta(days=1)).strftime('%Y-%m-%d')
        if not os.path.exists(os.path.join(HERE, 'state', f'daily_{y}.json')):
            self.lines.append(f'어제({y[5:]}) daily.py 기록 없음 — 어제는 기계가 안 돌았다')
        if S is None:
            self.lines.append('오늘 daily.py 기록 없음(이 감시만 따로 돈 것)'); return
        rows = {k: v for k, v in S.items() if isinstance(v, dict) and not k.startswith('재기·감시')}   # 이 단계 자신은 뺀다(daily.py STAGES 이름)
        fail = [f"{k}({(v.get('why') or ' | '.join(v.get('tail') or []))[-80:]})" for k, v in rows.items() if not v.get('ok')]
        self.data['stages'] = {k: bool(v.get('ok')) for k, v in rows.items()}
        self.lines.append(f"단계 {sum(1 for v in rows.values() if v.get('ok'))}/{len(rows)} 끝" + (' · 막힘 ' + ' / '.join(fail) if fail else ''))
        for f in fail: self.bad('단계 막힘 ' + f[:120])

    # ② 로그인 — 쿠키가 아니라 글쓰기 화면을 실제로 연다(naverpost check). 401 표식이 있으면 check가 '로그인됨'을 취소한다.
    def login(self):
        import naverpost as N
        af6 = N.auth_fail_seen(hours=6)
        self.data['login'] = None
        if not BROWSER:
            self.lines.append('로그인: 확인 안 함(--no-browser)' + (f' · 6시간 안 글쓰기 401 표식 있음: {af6[:60]}' if af6 else ''))
            if af6: self.bad('네이버 글쓰기 401(IP check) 6시간 안 — PC에서 py -3.12 work/naverpost.py login')
            return
        code, out = run([os.path.join(WORK, 'naverpost.py'), 'check'], 1500, None if LIVE else {'FIREMAP_NO_ALERT': '1'})
        last = [l for l in out.splitlines() if '로그인' in l and '알림 안 보냄' not in l][:1] or [out.strip()[-120:]]
        self.data['login'] = code == 0
        if code == 0:
            self.lines.append('로그인됨(naverpost check)' + (f' · 단 6시간 안 401 표식: {af6[:60]} — 발행 실패 여부로 다시 판단' if af6 else ''))
        else:
            why = '글쓰기 401(IP check)' if '401' in out or 'IP' in out else ('시간 넘김' if code is None else '쿠키 만료')
            self.lines.append(f'로그인 안 됨({why}) — naverpost check: {last[0][:120]}')
            self.bad(f'네이버 로그인 막힘({why}) — PC에서 py -3.12 work/naverpost.py login 한 번' + ('' if LIVE else ' (시험이라 텔레그램 알림 끔)'))

    # ③ 오늘 실제로 올라갔나 — 우리 기록이 아니라 유튜브 API·카페 API·블로그 RSS로 잰다
    def youtube(self):
        sl = load(os.path.join(R, 'slots.json'), {}) or {}
        cad = sl.get('cadence') or {}
        every, anchor = int(sl.get('long_every_days') or 1), sl.get('long_anchor') or self.today
        long_due = (datetime.date.fromisoformat(self.today) - datetime.date.fromisoformat(anchor)).days % every == 0
        want = {'long': 1 if long_due else 0, 'shorts': len(cad.get('shorts') or [])}
        st_y, st_s, st_l = stop_file('STOP_youtube'), stop_file('STOP_shorts'), stop_file('STOP_long')
        if st_y or st_s: want['shorts'] = 0
        if st_y or st_l: want['long'] = 0
        try:
            import ytupload
            yt = ytupload.service()
            ch = yt.channels().list(part='statistics,contentDetails', mine=True).execute()['items'][0]
            pl = ch['contentDetails']['relatedPlaylists']['uploads']
            ids, tok = [], None
            while True:
                r = yt.playlistItems().list(part='contentDetails', playlistId=pl, maxResults=50, pageToken=tok).execute()
                ids += [i['contentDetails']['videoId'] for i in r.get('items', [])]
                tok = r.get('nextPageToken')
                if not tok: break
            got = {'long': [], 'shorts': []}; priv = []; vsum = 0
            for k in range(0, len(ids), 50):
                for v in yt.videos().list(part='snippet,status,contentDetails,statistics', id=','.join(ids[k:k + 50])).execute()['items']:
                    vsum += int(v['statistics'].get('viewCount', 0))
                    st = v['status']
                    at = st.get('publishAt') or v['snippet']['publishedAt']
                    d = datetime.datetime.fromisoformat(at.replace('Z', '+00:00')).astimezone(KST).strftime('%Y-%m-%d')
                    m = re.match(r'P(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?)?$', v['contentDetails']['duration'])
                    secs = (int(m[1] or 0) * 3600 + int(m[2] or 0) * 60 + int(m[3] or 0)) if m else 9999
                    kind = 'shorts' if secs <= SHORTS_MAX_SEC else 'long'
                    up_day = datetime.datetime.fromisoformat(v['snippet']['publishedAt'].replace('Z', '+00:00')).astimezone(KST).strftime('%Y-%m-%d')
                    if d == self.today and (st['privacyStatus'] == 'public' or st.get('publishAt')):
                        got[kind].append(v['id'] + (' 예약' if st.get('publishAt') and st['privacyStatus'] != 'public' else ''))
                    elif up_day == self.today and st['privacyStatus'] != 'public' and not st.get('publishAt'):
                        priv.append(v['id'])       # 옛 결함: privacy 기본값 private로 비공개가 쌓였다
            self.data['youtube'] = {'want': want, 'got': got, 'private_no_schedule': priv, 'videos': len(ids)}
            self.metric('yt_views_sum', vsum)
            self.metric('yt_subscribers', int(ch['statistics'].get('subscriberCount', 0)), frozen_ok=True)
            for k, nm in (('long', '롱폼'), ('shorts', '쇼츠')):
                note = (' · 정지 ' + (st_y or st_s or st_l)) if (k == 'shorts' and (st_y or st_s)) or (k == 'long' and (st_y or st_l)) else ''
                if k == 'long' and not long_due: note += f' · 오늘은 롱폼 날 아님({every}일 주기, 기준 {anchor})'
                self.lines.append(f"유튜브 {nm} {len(got[k])}/{want[k]}" + (f" ({', '.join(got[k])})" if got[k] else '') + note)
                if len(got[k]) < want[k]: self.bad(f'유튜브 {nm} 오늘 {len(got[k])}/{want[k]}편(채널 API 실측)')
            if priv:
                self.lines.append(f'오늘 올렸는데 예약 없는 비공개 {len(priv)}편: {", ".join(priv)}')
                self.bad(f'유튜브 비공개로만 올라간 영상 {len(priv)}편(예약 없음)')
        except (Exception, SystemExit) as e:
            self.lines.append(f'유튜브: 못 잼({type(e).__name__}: {str(e)[:80]})'); self.bad('유튜브 발행 실측 실패')

    def naver(self):
        import naverpost as N, watchdog as W
        sl = load(os.path.join(R, 'slots.json'), {}) or {}
        cad = sorted((sl.get('cadence') or {}).get('cafe') or [])
        naive = self.now.replace(tzinfo=None)
        due = [t for t in cad if datetime.datetime.combine(naive.date(), datetime.time(int(t[:2]), int(t[3:5]))) + datetime.timedelta(minutes=W.SLOT_LATE_MIN) <= naive]
        n_cafe, n_blog = N.published_today('cafe'), N.published_today('blog')
        self.data['naver'] = {'cafe': n_cafe, 'cafe_due': len(due), 'cafe_cap': N.DAY_CAP.get('cafe'), 'blog': n_blog}
        st_c, st_b = stop_file('STOP_naver', 'STOP_cafe'), stop_file('STOP_naver', 'STOP_blog')
        if n_cafe is None: self.lines.append('카페: 못 잼(카페 API)'); self.bad('카페 발행 실측 실패')
        else:
            self.lines.append(f'카페 오늘 {n_cafe}편 · 지난 칸(칸+{W.SLOT_LATE_MIN}분) {len(due)}/{len(cad)} · 하루 상한 {N.DAY_CAP.get("cafe")}' + (f' · 정지 {st_c}' if st_c else ''))
            if not st_c and n_cafe < len(due):
                self.bad(f'카페 빵꾸 — 지난 칸 {len(due)}개인데 올라간 글 {n_cafe}편(카페 API)'
                         + (' · 원인 후보: 로그인 막힘' if self.data.get('login') is False else ''))
        if st_b: self.lines.append(f'블로그 정지 중({st_b}) — 블로그 편수·색인은 판단 안 함')
        elif n_blog is None: self.lines.append('블로그: 못 잼(RSS)'); self.bad('블로그 발행 실측 실패')
        else:
            self.lines.append(f'블로그 오늘 {n_blog}/{N.DAY_CAP.get("blog")}')
            if n_blog < N.DAY_CAP.get('blog', 1) and self.now.hour >= 22: self.bad(f'블로그 오늘 {n_blog}편(22시 넘음)')
        try:   # 카페 조회 합(우리 글 최근 50편) — 얼어붙음 감시용
            import urllib.request
            u = (f'https://apis.naver.com/cafe-web/cafe2/ArticleListV2dot1.json?search.clubid={N.CAFE_ID}'
                 '&search.queryType=lastArticle&search.page=1&search.perPage=50')
            arts = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=N.UA), timeout=20))['message']['result']['articleList']
            self.metric('cafe_read_sum50', sum(int(a.get('readCount') or 0) for a in arts if a.get('writerNickname') == N.CAFE_NICK))
        except Exception as e: self.lines.append(f'카페 조회 합: 못 잼 {str(e)[:60]}')

    # ③-2 대기 묶음(옛 watchcount '재고'·report '1b'): 칸 시각이 와서 올릴 수 있는데 안 나간 묶음이 있으면 막힘.
    #   새 기계(gen/cafe/daily.py)는 slot.txt를 다음 날 칸으로 적고 곧바로 naverpost cafe를 불러 'early'로 거부된다 — 그 묶음을 칸 시각에
    #   내보내는 것은 옛 firemap-write·watchdog 몫이었고 기계에는 없다. 여기서 쌓인 것을 센다.
    def pending(self):
        import naverpost as N
        code, out = run([os.path.join(WORK, 'naverpost.py'), 'pending'], 600)
        rows = []
        for l in out.splitlines():
            if l.startswith('{'):
                try: rows.append(json.loads(l))
                except Exception: pass
        if code != 0 and not rows: self.lines.append(f'대기 묶음: 못 셈({code})'); return
        ready = [os.path.basename(os.path.dirname(x['pkg'])) for x in rows if not x.get('block')]
        wait = [x for x in rows if x.get('block') and N.is_stock_block(x['block'])]
        held = [x for x in rows if x.get('block') and not N.is_stock_block(x['block'])]
        self.data['pending'] = {'ready': ready, 'wait': len(wait), 'held': len(held)}
        self.lines.append(f'대기 묶음 지금 올릴 수 있음 {len(ready)}' + (f" ({', '.join(ready[:6])})" if ready else '') + f' · 시각 대기 {len(wait)} · 보류 {len(held)}')
        if ready and not stop_file('STOP_naver'):
            self.bad(f'올릴 수 있는 대기 묶음 {len(ready)}개가 안 나감 — 칸 시각 발행(py -3.12 work/watchdog.py)이 예약돼 있지 않다')

    # ③-3 카페 멤버공개로 나간 우리 글(옛 report 2-원래). 회원 자료는 naverpost public이 research/cafe_members.txt로 건너뛴다.
    def members(self):
        import naverpost as N, urllib.request
        u = (f'https://apis.naver.com/cafe-web/cafe2/ArticleListV2dot1.json?search.clubid={N.CAFE_ID}'
             '&search.queryType=lastArticle&search.page=1&search.perPage=50')
        arts = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=N.UA), timeout=20))['message']['result']['articleList']
        try: mem = set(open(os.path.join(R, 'cafe_members.txt'), encoding='utf-8').read().split())
        except Exception: mem = set()
        closed = [str(a['articleId']) for a in arts if not a.get('openArticle') and a.get('writerNickname') == N.CAFE_NICK and str(a['articleId']) not in mem]
        if not closed: self.lines.append('카페 멤버공개로 나간 우리 글 0(최근 50편)'); return
        if LIVE and BROWSER and self.data.get('login') is not False:
            code, out = run([os.path.join(WORK, 'naverpost.py'), 'public'] + closed, 1800)
            self.lines.append(f"카페 멤버공개 {len(closed)}편 → 전체공개 전환 시도: {out.strip()[-120:]}")
            if code != 0: self.bad(f'카페 멤버공개 글 전체공개 전환 실패 {closed}')
        else:
            self.lines.append(f"카페 멤버공개로 나간 우리 글 {len(closed)}편: {', '.join('#' + i for i in closed)}"); self.bad(f'카페 멤버공개 글 {len(closed)}편(전체공개 전환 필요)')

    # ④ 측정을 오늘 돌린다(옛 report 2-원래: perf.py 12 · visitors.py). 이미 오늘 잰 기록이 있으면 다시 안 잰다.
    def measure(self):
        stop_b = stop_file('STOP_blog')
        for name, args, log, tmo in (('perf.py 12', ['perf.py', '12'], 'perf_log.json', 1800), ('visitors.py', ['visitors.py'], 'visitors_log.json', 600)):
            L = load(os.path.join(WORK, log), {}) or {}
            if self.today in L: continue
            if name.startswith('perf') and stop_b:
                self.lines.append('perf.py(블로그 색인) 안 돌림 — 블로그 정지 중이라 새 글 표본이 없다(돌려도 같은 옛 5편만 잰다)'); continue
            code, out = run([os.path.join(WORK, args[0])] + args[1:], tmo)
            if code != 0: self.lines.append(f'{name} 실패({code}): {out.strip()[-100:]}')
        if BROWSER and self.data.get('login') is not False:   # 옛 report 2-카페유입: 어제 카페 유입 한 줄을 growth/revenue.md에(live만 기록)
            code, out = run([os.path.join(WORK, 'cafeinflow.py')] + (['--append'] if LIVE else []), 1200)
            ln = [l for l in out.splitlines() if l.strip()][-1:] or ['']
            self.lines.append(f'카페 유입(cafeinflow{" --append" if LIVE else ""}): ' + ln[0][:140])
        vis = load(os.path.join(WORK, 'visitors_log.json'), {}) or {}
        if self.today not in vis: self.bad('블로그 방문 측정(visitors.py) 오늘 기록 없음')
        elif vis[self.today].get('total') is not None: self.metric('blog_visitors_total', vis[self.today]['total'])
        perf = load(os.path.join(WORK, 'perf_log.json'), {}) or {}
        if perf and not stop_b:
            pd = sorted(perf); mt = perf[pd[-1]].get('mature') or {}
            if pd[-1] != self.today: self.bad('블로그 색인 측정(perf.py) 오늘 기록 없음')
            else: self.metric('blog_mature', [mt.get('n'), mt.get('indexed'), mt.get('basis')])

    # ⑤ 얼어붙은 지표 — 오늘 값이 바로 앞 측정일 값과 같으면 측정이 멈춘 것으로 본다(메모리 frozen-metrics: 9/24~26 mature 사흘 같음)
    def metric(self, name, val, frozen_ok=False):
        self.data.setdefault('metrics', {})[name] = val
        H = self._hist if hasattr(self, '_hist') else load(os.path.join(HERE, 'state', 'metrics.json'), {}) or {}
        self._hist = H
        prev = [d for d in sorted(H) if d < self.today and name in H[d]]
        if prev and H[prev[-1]][name] == val:
            msg = f'얼어붙은 지표 {name} = {val} — {prev[-1]}와 같다'
            if frozen_ok: self.lines.append(msg + '(참고: 이 값은 그대로일 수 있어 막힘으로 안 셈)')
            else: self.lines.append(msg + ' — 측정 코드부터 본다'); self.bad(msg)
        H.setdefault(self.today, {})[name] = val

    # ⑥ 어뷰징 브레이크(옛 report 2단계 기준). 로그인 막힘·대조군 실패·얼어붙음이면 숫자로 판단하지 않는다.
    def brake(self):
        perf = load(os.path.join(WORK, 'perf_log.json'), {}) or {}
        vis = load(os.path.join(WORK, 'visitors_log.json'), {}) or {}
        why, skip = [], []
        if self.data.get('login') is False: skip.append('로그인 막힘 중이라 판단 안 함')
        import naverpost as N
        if N.auth_fail_seen(hours=24): skip.append('24시간 안 글쓰기 401 — 색인 숫자 안 씀')
        if perf:
            last = perf[sorted(perf)[-1]]; mt = last.get('mature') or {}
            if last.get('control') is not True: skip.append(f"색인 대조군 안 잡힘({last.get('control')})")
            elif mt and not str(mt.get('basis', '')).startswith('어제('): self.lines.append(f"색인 표본이 어제 글이 아님({mt.get('basis')}) — 색인율로 브레이크 판단 안 함")
            elif str(mt.get('basis', '')).startswith('어제(') and (mt.get('n') or 0) >= BRAKE_MIN_N and (mt.get('rate') if mt.get('rate') is not None else 1) < BRAKE_RATE:
                why.append(f"어제 글 색인 {mt.get('indexed')}/{mt.get('n')}({round(mt['rate'] * 100)}%) < {int(BRAKE_RATE * 100)}%")
        if any('blog_' in b and '얼어붙은' in b for b in self.block): skip.append('블로그 지표 얼어붙음')
        vd = sorted(vis)[-(BRAKE_DAYS + 1):]; vt = [vis[d].get('today') for d in vd]
        if len(vt) > BRAKE_DAYS and all(x is not None for x in vt) and all(vt[-i] < vt[-i - 1] for i in range(1, BRAKE_DAYS + 1)):
            why.append(f"블로그 방문 {BRAKE_DAYS}일 연속 감소 {vt}")
        stop_b = stop_file('STOP_blog')
        self.data['brake'] = {'hit': bool(why), 'why': why, 'skip': skip, 'stop_blog': bool(stop_b)}
        if skip and why: self.lines.append('브레이크: 기준 해당이지만 판단 보류 — ' + ' · '.join(skip + why)); return
        if not why: self.lines.append('브레이크: 해당 없음' + (f" ({' · '.join(skip)})" if skip else '')); return
        if stop_b: self.lines.append('브레이크: 기준 해당(' + ' · '.join(why) + ') — 블로그는 이미 정지 중'); return
        if LIVE:
            open(os.path.join(R, 'STOP_blog'), 'w', encoding='utf-8').write(
                f"{self.now:%Y-%m-%d %H:%M} gen/watch.py 어뷰징 브레이크 — {' · '.join(why)}\n"
                '기준: 옛 firemap-report 2단계(mature 색인율 50% 아래 또는 방문 3일 연속 감소). 되돌리는 법: 이 파일을 지운다.\n')
            self.lines.append('브레이크 걸음: research/STOP_blog 만듦 — ' + ' · '.join(why))
        else:
            self.lines.append('브레이크: 기준 해당(' + ' · '.join(why) + ') — 시험이라 STOP_blog는 안 만듦')
        self.bad('어뷰징 브레이크 기준 해당 — ' + ' · '.join(why))

    # ⑦ 올라간 글 실물 대조(옛 report 5단계) — 카페 BAD는 같은 번호에 rewrite, 블로그 BAD는 막힘
    def verify(self):
        if not BROWSER or self.data.get('login') is False: return
        code, out = run([os.path.join(WORK, 'naverpost.py'), 'verify', 'today'], 1800)
        rows = [l for l in out.splitlines() if l.startswith(('OK  ', 'BAD '))]
        bad = [l for l in rows if l.startswith('BAD ')]
        self.lines.append(f'실물 대조(verify today) {len(rows)}편 · BAD {len(bad)}')
        for l in bad:
            name, js = l[4:].split(' ', 1) if ' ' in l[4:] else (l[4:], '{}')
            try: r = json.loads(js)
            except Exception: r = {}
            m = re.search(r'articles/(\d+)|firemap/(\d+)', r.get('url', ''))
            pkg = os.path.join(R, name, 'pkg')
            if m and LIVE and os.path.isdir(pkg):
                c2, o2 = run([os.path.join(WORK, 'naverpost.py'), 'rewrite', m.group(1) or m.group(2), pkg], 1800)
                ok = c2 == 0 and '저장 확인' in o2
                self.lines.append(f'  카페 #{m.group(1) or m.group(2)} {name} rewrite ' + ('저장 확인' if ok else f'실패: {o2.strip()[-100:]}'))
                if not ok: self.bad(f'카페 글 본문 모자람 #{m.group(1) or m.group(2)} rewrite 실패')
            else:
                self.bad(f"올라간 글 본문·사진 모자람 {name} 글자 {r.get('text')}/{r.get('want')} 사진 {r.get('img')}/{r.get('want_img')}"
                         + ('' if LIVE else ' (시험이라 rewrite 안 함)'))

    def report(self):
        head = f"[파이어맵 {self.now.month}/{self.now.day} 기계 보고 {self.now:%H:%M}]"
        body = [head] + ['· ' + l for l in self.lines]
        body.append(f'막힘 {len(self.block)}건' + (':' if self.block else ' — 없음'))
        body += ['  - ' + b for b in dict.fromkeys(self.block)]
        txt = '\n'.join(body) + '\n'
        os.makedirs(os.path.join(R, 'reports'), exist_ok=True)
        fp = os.path.join(R, 'reports', f'{self.today}_gen.txt')
        open(fp, 'w', encoding='utf-8').write(txt)
        print(txt)
        if LIVE:   # 옛 report 4단계와 같은 길: tgreport.py sendfile, '전송 완료'를 확인한다. 보냈다고 지어내지 않는다.
            code, out = run([os.path.join(WORK, 'tgreport.py'), 'sendfile', fp], 120)
            sent = code == 0 and '전송 완료' in out
            self.data['telegram'] = 'sent' if sent else 'fail: ' + out.strip()[-120:]
            print('텔레그램 ' + ('전송 완료' if sent else '전송 실패 — ' + out.strip()[-120:]))
            if not sent: self.block.append('텔레그램 보고 전송 실패')
        else:
            self.data['telegram'] = 'dry(안 보냄)'; print('텔레그램: 시험이라 안 보냄(--live에서 tgreport.py sendfile)')
        self.data['report'] = os.path.relpath(fp, REPO).replace(os.sep, '/')

    def main(self):
        for step in (self.stages, self.login, self.youtube, self.naver, self.pending, self.members, self.measure, self.brake, self.verify):
            try: step()
            except Exception as e:
                self.lines.append(f'{step.__name__}: 오류 {type(e).__name__}: {str(e)[:100]}'); self.bad(f'감시 {step.__name__} 오류')
        if hasattr(self, '_hist'):
            keep = dict(sorted(self._hist.items())[-60:])
            json.dump(keep, open(os.path.join(HERE, 'state', 'metrics.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        self.report()
        self.data['block'] = list(dict.fromkeys(self.block))
        json.dump(self.data, open(os.path.join(HERE, 'state', f'watch_{self.today}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        return 1 if self.block else 0


if __name__ == '__main__':
    os.makedirs(os.path.join(HERE, 'state'), exist_ok=True)
    sys.exit(Watch().main())
