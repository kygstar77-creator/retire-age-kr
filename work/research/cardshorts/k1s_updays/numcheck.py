# k1s_updays 숫자 대조(PD 12/19, h6s_jeonse/numcheck.py 사본) — props 화면·말 글자(+upload.json 제목·설명)의 숫자를 계산 출력 3개에서 찾음
import sys, os, re, json
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
SRC = ''.join(open(os.path.join(HERE, f), encoding='utf-8').read() for f in ('calc_out_1219.txt', 'calc_detail_1219.txt', 'calc_base_out_1219.txt'))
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
    print(f'## {label}: 숫자 {len(rows)}개 · 못 찾음 {len(bad)}  (원문 = calc_out·calc_detail·calc_base_out 1219)')
    for ok, d, c in rows: print(f"  {'OK' if ok else '없음':4s} {d:>10s}  | …{c}…")
    return len(bad)
p = json.load(open(os.path.join(W, 'video', 'k1s_updays.json'), encoding='utf-8'))
n = run('k1s_updays 화면·말', strs({k: v for k, v in p.items() if k not in ('bg', 'credits')}, []))
if os.path.exists(os.path.join(HERE, 'upload.json')):
    u = json.load(open(os.path.join(HERE, 'upload.json'), encoding='utf-8'))
    n += run('upload.json 제목·설명', [u['title'], u['description'].split('배경 영상:')[0]])
sys.exit(1 if n else 0)
