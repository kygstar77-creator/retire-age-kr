# topicfind 진입 파일 — gen/daily.py가 인자 없이 부른다(2026-12-03).
#   py -3.12 work/gen/topicfind/run.py           # 오늘 결과가 없으면 만든다 → 종료 코드 0. 이미 있으면 그대로 0(같은 날 LLM·API 다시 안 부름)
#   py -3.12 work/gen/topicfind/run.py --force   # 오늘 것이 있어도 다시 만든다
# 출력: out/yt_queries.json(topics.py QUERIES) · out/cafe_topics.json(카페, items[].argv = cafe/run.py 인자) · out/blog_topics.json(블로그, rank 순)
# 실패(예외·유튜브 검색어 0개)면 종료 코드 1.
import datetime, json, os, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path: sys.path.insert(0, HERE)


def main():
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date().isoformat()
    names = ('yt_queries', 'cafe_topics', 'blog_topics')
    have = []
    for n in names:
        try: have.append(json.load(open(os.path.join(HERE, 'out', n + '.json'), encoding='utf-8')).get('date') == today)
        except (OSError, ValueError): have.append(False)
    import tfbuild
    if all(have) and '--force' not in sys.argv[1:]:
        print('오늘 주제 이미 있음 —', ', '.join(os.path.join('work', 'gen', 'topicfind', 'out', n + '.json') for n in names))
        tfbuild.show(); return 0
    try: d = tfbuild.build()
    except Exception as e:
        print(f'topicfind 실패: {type(e).__name__}: {str(e)[:200]}'); return 1
    tfbuild.show()
    return 0 if d.get('queries') else 1


if __name__ == '__main__':
    sys.exit(main())
