# 주제·키워드 기계(gen/topicfind) — topics.py가 QUERIES 대신 부르는 곳(2026-12-03).
#   QUERIES = __import__('topicfind').yt_queries()   ← topics.py 24행 한 줄 연결
# 오늘 결과(out/yt_queries.json)가 있으면 그대로 읽는다(네트워크 없음 — craft/outlier.py처럼 topics를 import만 하는 곳도 안전).
# 없고 topics.py를 검색하려고 돌린 때(--show·--prune 아님)만 tfbuild.build()를 한 번 돌린다. 실패하면 어제 결과, 그것도 없으면 씨앗(범위 이름)만.
import datetime, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out', 'yt_queries.json')
SEEDS = [('배당', '배당'), ('지수', '지수투자'), ('부동산', '부동산')]
_BUSY = []


def _read():
    try: return json.load(open(OUT, encoding='utf-8'))
    except (OSError, ValueError): return None


def yt_queries():
    d = _read()
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date().isoformat()
    argv = sys.argv or ['']
    want = os.path.basename(argv[0]) == 'topics.py' and not ({'--show', '--prune'} & set(argv[1:]))
    if (not d or d.get('date') != today) and want and not _BUSY:
        _BUSY.append(1)
        try:
            if HERE not in sys.path: sys.path.insert(0, HERE)
            import tfbuild; d = tfbuild.build()
        except Exception as e:
            print(f'topicfind 실패({type(e).__name__}: {str(e)[:120]}) — 마지막 결과로'); d = _read()
        finally: _BUSY.clear()
    if d and d.get('queries'): return [(q['scope'], q['term']) for q in d['queries']]
    return list(SEEDS)
