# 하루 한 번 전부 — 생성기 지휘 코드(2026-12-03 사장님 "다른 유튜브·블로그 AI 사이트들처럼 100% 기계화, 자동 발전").
#   py -3.12 work/gen/daily.py            # 시험(dry): 만들기·관문까지, 업로드·발행 안 함
#   py -3.12 work/gen/daily.py --live     # 관문 통과분을 올리고 발행(기존 ytupload·naverpost 관문 그대로)
#   py -3.12 work/gen/daily.py --list     # 단계와 연결 상태만
# 원칙: 단계는 각 부품의 명령을 그대로 부른다(부품 안을 고치지 않는다). 한 단계가 막혀도 다음 단계는 돈다.
#   오늘 이미 끝난 단계는 state/daily_<날짜>.json을 보고 건너뛴다(같은 날 다시 돌리면 막힌 데부터).
#   부품 파일이 아직 없으면 '연결 전'으로 찍고 넘어간다 — 빠진 칸이 매일 보고에 그대로 보인다.
# 순서(배우기 → 고르기 → 만들기 → 포장 → 내기 → 재기): 다른 생성기들(MoneyPrinterTurbo·OpusClip·vidIQ식)과 같은 흐름.
import datetime, json, os, subprocess, sys, time
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(HERE))
KST = datetime.timezone(datetime.timedelta(hours=9))
PY = [sys.executable, '-u']
LIVE = '--live' in sys.argv


def g(*p): return os.path.join(HERE, *p)


# (이름, 부품 파일, 명령 인자, 시간 제한 초, live일 때 인자 바꾸기)
# 롱폼 run.py는 안에서 learn(지속률)·optimize(대본 지시문)·topics를 하루 한 번 돌린다 — 여기서 따로 부르지 않는다.
#   dry: --to viewer(업로드 직전까지) / live: 끝까지(upload = ytlong gate → up).
STAGES = [
    # 12/3 사장님 "필요없는 저장파일 주기적으로 삭제": 렌더 전에 다시 만들 수 있는 임시·옛 렌더만 지운다(규칙은 cleanup.py 머리말).
    ('정리·디스크',        g('cleanup.py'),              [],                         1800, ['--live']),
    ('재기·제목 썸네일 CTR', g('yt', 'feedback.py'),      ['sync'],                   1800, None),
    ('배우기·조회수 아웃라이어', g('craft', 'craftloop.py'), ['cycle'],                3600, None),
    ('고르기·주제 키워드',  g('topicfind', 'run.py'),     [],                         1800, None),
    ('만들기·롱폼',        g('run.py'),                  ['--to', 'viewer'],         7200, []),
    ('만들기·쇼츠',        g('shorts', 'make.py'),       ['auto'],                   5400, ['auto', '--upload']),
    ('만들기·카페 블로그',  g('cafe', 'daily.py'),        [],                         5400, ['--live']),
    # 옛 firemap-watchdog·firemap-report 몫(12/3): 오늘 실제 발행(유튜브·카페·블로그 API 실측)·로그인/401·perf·visitors·
    #   얼어붙은 지표·어뷰징 브레이크·verify today → research/reports/<날짜>_gen.txt. live면 텔레그램·STOP_blog·카페 rewrite까지.
    #   맨 끝에 둔다 — 앞 단계가 막혀도 이 단계는 돌고, 막힌 단계 이름을 보고에 그대로 적는다. 대조표 work/gen/CUTOVER.md.
    ('재기·감시 보고',     g('watch.py'),                [],                         3600, ['--live']),
]


def today(): return datetime.datetime.now(KST).strftime('%Y-%m-%d')


def load(f, d):
    try: return json.load(open(f, encoding='utf-8'))
    except Exception: return d


def main():
    os.makedirs(g('state'), exist_ok=True)
    sf = g('state', f'daily_{today()}.json'); S = load(sf, {})
    if '--list' in sys.argv:
        for n, f, a, *_ in STAGES: print(f"{'연결' if os.path.exists(f) else '연결 전':5} {n:14} {os.path.relpath(f, REPO)} {' '.join(a)}")
        return 0
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    for n, f, a, tmo, live_a in STAGES:
        if S.get(n, {}).get('ok'): print(f'[건너뜀] {n} — 오늘 이미 끝남'); continue
        if not os.path.exists(f): S[n] = {'ok': False, 'why': '연결 전(부품 없음)'}; print(f'[연결 전] {n}'); continue
        cmd = PY + [f] + (live_a if (LIVE and live_a is not None) else a)
        t0 = time.time(); print(f'[시작] {n}: {" ".join(os.path.relpath(x, REPO) if os.path.isabs(x) and x.startswith(REPO) else x for x in cmd[2:])}', flush=True)
        try:
            r = subprocess.run(cmd, cwd=REPO, env=env, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=tmo)
            tail = [l for l in (r.stdout or '').splitlines() if l.strip()][-3:] + [l for l in (r.stderr or '').splitlines() if l.strip()][-2:]
            S[n] = {'ok': r.returncode == 0, 'code': r.returncode, 'sec': round(time.time() - t0), 'tail': tail}
        except subprocess.TimeoutExpired:
            S[n] = {'ok': False, 'why': f'{tmo}초 넘김', 'sec': tmo}
        S[n]['at'] = datetime.datetime.now(KST).strftime('%H:%M'); S[n]['live'] = LIVE
        json.dump(S, open(sf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f"[{'끝' if S[n]['ok'] else '막힘'}] {n} {S[n].get('sec', '')}초 · {' | '.join(S[n].get('tail', []))[-300:] or S[n].get('why', '')}", flush=True)
    ok = sum(1 for n, *_ in STAGES if S.get(n, {}).get('ok'))
    print(f'\n오늘 {ok}/{len(STAGES)} 단계 끝 · 기록 {os.path.relpath(sf, REPO)}')
    return 0 if ok == len(STAGES) else 1


if __name__ == '__main__':
    sys.exit(main())
