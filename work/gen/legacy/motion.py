# 롱폼 화면 틀(Remotion 컴포지션) 고르기 — CUTOVER B43 (2026-12-03 이식)
# 옛 규칙: firemap-motion-designer SKILL 51행 "같은 틀이 매 편 반복되면 유튜브 '반복 템플릿' 신호가 된다. 편마다 색, 배치, 움직임을 바꾼다."
# 지금(screen.py pick_comp): kind를 가장 많이 덮는 것 중 늘 '가장 최근 tsx' → 매 편 같은 틀.
# 바꾼 것: ① 덮는 kind 수가 가장 많은 것들(동점) 안에서 ② 바로 앞 편이 쓴 틀은 빼고(남는 게 있으면) ③ Thompson(optimize yt_motion,
#   점수 = 롱폼 30초 남은 비율, longform_script와 같은 꼴)이 고른다. 덮는 수를 줄이지는 않는다(assemble이 멈추지 않게).
# 쓰는 곳(longform 담당 파일 gen/screen.py, 한 줄): make_screen 안
#   comp = pick_comp(allk)  →  comp = __import__('legacy.motion', fromlist=['x']).pick_comp(os.path.basename(os.path.normpath(d)), allk)
import os, sys
GEN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if GEN not in sys.path: sys.path.insert(0, GEN)
import optimize as O


def pick_comp(ep, used, C=None):
    """screen.pick_comp와 같은 꼴을 돌려준다: (cid, c, 못 그리는 kind 목록)."""
    if C is None:
        import screen; C = screen.comps()
    cover = {cid: (len(set(used) & set(c['kinds'])), c['props'] is not None) for cid, c in C.items()}   # screen.pick_comp 정렬 열쇠 앞 두 칸
    top = max(cover.values())
    ties = [cid for cid in C if cover[cid] == top]
    S = O.load('yt_motion')
    prev = next((x['arm'] for x in reversed(S['assign']) if x['unit'] != ep), None)
    pool = [cid for cid in ties if cid != prev] or ties
    cid = O.arm_for('yt_motion', ep, {k: os.path.basename(v['tsx']) for k, v in C.items()}, pool=pool)
    if cid not in C: cid = pool[0]
    c = C[cid]
    return cid, c, sorted(set(used) - set(c['kinds']))
