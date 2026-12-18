# h6s_jeonse 숫자 대조(PD 12/19, h6s_rush/numcheck.py 사본) — props 화면·말 글자(+upload.json 제목·설명)의 숫자를 NDG-1 원문에서 찾음
import sys, os, re, json
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
EP = os.path.join(W, 'research', 'longform', 'ep', 'H-6')
SRC = ''.join(open(os.path.join(EP, f), encoding='utf-8').read() for f in ('research.md', 'calc_jeonse_out_1219.txt')) + ''.join(open(os.path.join(HERE, f), encoding='utf-8').read() for f in ('law_6-2.txt', 'law_dec4-3.txt'))
def strs(x, out):
    if isinstance(x, str): out.append(x)
    elif isinstance(x, list): [strs(y, out) for y in x]
    elif isinstance(x, dict): [strs(v, out) for k, v in x.items() if k not in ('audio', 'src', 'long', 'name')]
    return out
def run(label, texts):
    rows = []
    for t in texts:
        for m in re.finditer(r'\d[\d,.]*', t):
            d = m[0].rstrip('.,'); ok = d in SRC or d.replace(',', '') in SRC
            rows.append((ok, d, t[max(0, m.start() - 12):m.end() + 12]))
    bad = [r for r in rows if not r[0]]
    print(f'## {label}: 숫자 {len(rows)}개 · 못 찾음 {len(bad)}  (원문 = H-6 research.md·calc_jeonse_out_1219·law_6-2·law_dec4-3)')
    for ok, d, c in rows: print(f"  {'OK' if ok else '없음':4s} {d:>10s}  | …{c}…")
    return len(bad)
p = json.load(open(os.path.join(W, 'video', 'h6s_jeonse.json'), encoding='utf-8'))
n = run('h6s_jeonse 화면·말', strs({k: v for k, v in p.items() if k not in ('bg', 'credits')}, []))
if os.path.exists(os.path.join(HERE, 'upload.json')):
    u = json.load(open(os.path.join(HERE, 'upload.json'), encoding='utf-8'))
    n += run('upload.json 제목·설명', [u['title'], u['description'].split('배경 영상:')[0]])
sys.exit(1 if n else 0)
