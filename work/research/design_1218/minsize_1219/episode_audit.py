# 12/19 공용 글자 크기(제목 103·나머지 54px↑) 반영 뒤 편별 gfx 판 점검 — 각 편 담당이 props를 고칠 목록.
#   제목·부제는 줄 나누기(배열)를 먼저 넣어 본 뒤(제목은 두 줄 폭을 맞춤, 부제는 쉼표 뒤 → 띄어쓰기) gfxgate로 다시 잰다.
#   그래도 남는 것(칸 넘침·칸 폭·주석 자리)과 눈금 수(3개 넘음)·B-20 위험(제목 한 줄)을 판 번호별로 적는다. props는 바꾸지 않는다.
#   py -3.12 episode_audit.py  → 화면 출력 + episode_audit.json
import os, sys, json, copy
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, WORK); sys.path.insert(0, HERE)
import gfxgate
from minsize_sheet import balance, sub_split, wrap

EPS = {'BD-1': 'bd1.json', 'LEV-1': 'lev1.json'}
T, S = gfxgate.SZ['title'], gfxgate.SZ['sub']


def nlines(x): return len(x) if isinstance(x, list) else 1


def ticks(mx, mn, step):
    try: return int(round((mx - mn) / step)) + 1
    except (TypeError, ZeroDivisionError): return 0


def advise(p):
    if '칸(y' in p and '넘침' in p: return '판 나누기(줄을 두 판으로) — 줄은 빼지 않음'
    if 'x축 글자 바닥' in p: return '부제를 한 줄로 줄이거나 판 나누기'
    if '주석' in p: return '주석 dx·dy 옮기기, 안 되면 주석별로 판 나누기'
    if 'list 머리' in p or 'list 값' in p: return '값 글자 줄이기 또는 칸 수 줄이기(칸이 3개 넘으면 판 나누기)'
    if 'list 이름' in p: return '이름 줄이기 또는 nameW 넓히기'
    if '막대 sub' in p: return 'sub 줄이기(한 줄 500px 안)'
    if '막대 이름' in p: return '이름 줄이기'
    if '막대 값' in p: return '값 글자 줄이기(단위·소수 자리) 또는 막대 수 줄이기'
    if '카드 제목' in p or '질문' in p: return '질문 줄이기'
    if 'hint' in p: return 'hint 한 줄로 줄이기'
    return '확인'


def audit(ep):
    P = json.load(open(os.path.join(gfxgate.VID, EPS[ep]), encoding='utf-8')); out = []
    for i, s in enumerate(P['scenes']):
        if not isinstance(s, dict) or s.get('kind') != 'gfx': continue
        d = copy.deepcopy(s['data']); ch = d.get('chart'); fix, prob, one = [], [], False
        if ch not in ('ask', 'none'):
            t0, s0 = d.get('title'), d.get('sub')
            if isinstance(t0, str) and gfxgate.text_w(t0, T, True) > 1680:
                d['title'] = balance(t0, T)
                if nlines(d['title']) > 2: prob.append((f'제목이 103px로 {nlines(d["title"])}줄', '제목을 두 줄 안으로 줄이기'))
                else: fix.append('제목 두 줄로 나눔: ' + ' / '.join(d['title']))
            if isinstance(s0, str) and gfxgate.text_w(s0, S, False) > 1680:
                d['sub'] = sub_split(s0, S)
                if nlines(d['sub']) > 2: prob.append((f'부제가 54px로 {nlines(d["sub"])}줄', '부제를 두 줄 안으로 줄이기'))
                else: fix.append('부제 두 줄로 나눔: ' + ' / '.join(d['sub']))
            one = nlines(d.get('title')) == 1
        b = d.get(ch) if isinstance(d.get(ch), dict) else {}
        if ch == 'barv':
            n = ticks(b.get('max'), 0, b.get('step'))
            if n > 3: prob.append((f'y 눈금 {n}개', f'눈금 3개로(step {b.get("max")}/2)'))
        if ch == 'barh':   # 위 가로 눈금은 칸이 넓어(880px) 4개까지 둔다
            n = ticks(b.get('max'), 0, b.get('step'))
            if n > 4: prob.append((f'위 눈금 {n}개', f'눈금 3개로(step {b.get("max")}/2)'))
        if ch == 'line':
            y = b.get('y') or {}; n = ticks(y.get('max'), y.get('min', 0) or 0, y.get('step'))
            if n > 3: prob.append((f'y 눈금 {n}개', '눈금 3개로(step을 (max−min)/2)'))
        for p in gfxgate.scene_check(i, {'kind': 'gfx', 'data': d}):
            if '제목 "' in p or '부제 "' in p: continue   # 위에서 나눔/줄 수로 따로 적음
            a = advise(p)
            if '넘침' in p:   # 부제·제목을 한 줄로 줄이면 들어가는지 먼저 본다(정보를 빼지 않는 쪽부터)
                for what, key in (('부제', 'sub'), ('제목', 'title')):
                    if nlines(d.get(key)) < 2: continue
                    d2 = copy.deepcopy(d); d2[key] = '가' * 4
                    if not any('넘침' in q for q in gfxgate.scene_check(i, {'kind': 'gfx', 'data': d2})):
                        a = f'{what}{"를" if what == "부제" else "을"} 한 줄(1680px 안)로 줄이면 들어감 — 안 되면 판 나누기'; break
            prob.append((p.split('): ', 1)[-1], a))
        if prob or fix: out.append({'scene': i, 'chart': ch, 'fix': fix, 'prob': prob, 'one_line_title': ch not in ('ask', 'none') and one})
    return out


if __name__ == '__main__':
    R = {}
    for ep in EPS:
        R[ep] = audit(ep); n_gfx = sum(1 for s in json.load(open(os.path.join(gfxgate.VID, EPS[ep]), encoding='utf-8'))['scenes'] if isinstance(s, dict) and s.get('kind') == 'gfx')
        print(f'## {ep} — gfx 판 {n_gfx}장 중 손볼 판 {len(R[ep])}장')
        for r in R[ep]:
            print(f"장면 {r['scene']} ({r['chart']})")
            for f in r['fix']: print('   줄 나눔(배열로 넣으면 됨):', f)
            for p, a in r['prob']: print('   문제:', p, '→', a)
        one = [r['scene'] for r in R[ep] if r.get('one_line_title')]
        print(f'   B-20 참고: 줄 나눈 뒤에도 제목이 한 줄인 판 {len(one)}장 {one} — 견본에서 한 줄 제목 막대 판 8.5%, 두 줄 제목 판 9.8~10.0%(편 중앙값으로 판정)')
    # 12/19 판 밖 화면 글자(54px 하한을 화면 전체로 넓힘 — gfxgate.screen_sizes, 예외 출처·브랜드·자막)
    for ep in EPS:
        sc = gfxgate.screen_sizes(ep); R[ep + ' 화면 글자'] = [{'where': w, 'px': px, 'part': c, 'code': code} for w, px, c, code in sc]
        print(f'## {ep} — 판 밖 화면 글자 54px 미만 {len(sc)}곳')
        for w, px, c, code in sc: print(f'   {w}  {px:g}px  {c}')
    json.dump(R, open(os.path.join(HERE, 'episode_audit.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
