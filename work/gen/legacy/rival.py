# 경쟁 1위 대비 시청자 시험 — CUTOVER B24 (2026-12-03 이식)
# 옛 youtube-loop·video-producer: 경쟁 상위 3편 대비 점수표. 도구는 이미 있다: work/viewer.py --rival <videoId>(하루 RIVAL_CAP 2편).
# gen/run.py s_viewer가 이 인자를 붙이지 않는다 → 이 편 경쟁 목록(gen/yt/pair.competitors 캐시 comp.json)의 1위 id를 돌려준다.
# 쓰는 곳(longform 담당 파일 gen/run.py s_viewer, 한 줄): viewer.py를 부르는 인자 목록 끝에
#     + __import__('legacy.rival', fromlist=['x']).args(ep)
import json, os, sys
GEN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(GEN, 'yt', 'cache')


def top_id(ep):
    cj = os.path.join(CACHE, ep, 'comp.json')
    try: top = json.load(open(cj, encoding='utf-8'))['top']
    except Exception: return None
    return top[0]['id'] if top else None


def args(ep):
    """['--rival', <경쟁 1위 videoId>] 또는 [](경쟁 목록이 아직 없으면 — viewer.py는 우리 편만 본다)."""
    v = top_id(ep)
    return ['--rival', v] if v else []


if __name__ == '__main__':
    print(args(sys.argv[1]) if len(sys.argv) > 1 else [(d, top_id(d)) for d in sorted(os.listdir(CACHE)) if os.path.isdir(os.path.join(CACHE, d))])
