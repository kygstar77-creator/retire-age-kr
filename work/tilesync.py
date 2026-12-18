# 칸·말 맞춤 관문 (12/18 진행 담당 지시 (b)) — 쇼츠 칸(박자)이 그 숫자를 말하기 전에 뜨거나, 한 번도 제대로 안 보이거나, 순서가 뒤바뀌면 막는다.
#   py -3.12 work/tilesync.py <편>            → work/video/<편>.json 을 렌더와 같은 함수로 잰다(exit 0 통과 · 7 걸림)
# 12/18 sn1s_peak v2 반려: 고점 장면 칸 '78번'·'78번 중 12번'이 둘 다 말 '78번'에 맞춰져 첫 칸은 안 보이고 답 칸은 '12번'보다 먼저,
#   '나머지는 나스닥100이 더 남김'은 지수 이름 '나스닥100'의 100이 첫 줄에 맞춰져 맨 먼저 떴다 — 영상 관문은 다 통과했었다.
# 렌더가 쓰는 parts/safeframe.tsx beatsOf(칸 여는 시각)와 parts/capchunks.ts capChunksCore(자막 조각)를 esbuild로 묶어 node로 그대로 돌린다(손으로 옮기지 않는다).
# 판정(장면마다):
#   ① 순서: 칸이 화면에 뜨는 차례 = data.tiles(또는 rows) 적힌 차례
#   ② 보임: 칸마다 MIN_VIS 프레임 넘게 보인다(다음 칸이 답이면 그 24프레임 전부터 '?'라 그만큼 뺌)
#   ③ 말 맞춤: 칸 값의 숫자(지수 이름 나스닥100·S&P500 등 속 숫자는 뺌) 가운데 말에 나오는 것이 있으면, 그 숫자가 든 자막 조각이
#      뜨는 시각보다 TOL 프레임 넘게 먼저 뜨지 않는다(숫자가 둘 이상이면 가장 늦게 말하는 숫자 기준 — '78번 중 12번'은 12번)
import os, sys, json, re, subprocess, tempfile, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
V = os.path.join(HERE, 'video')
MIN_VIS = 20   # 0.67초 — 칸 글(작은 글+큰 숫자)을 읽을 수 있는 최소
TOL = 10       # beatsOf가 일부러 4프레임 먼저 연다 + 칸은 줄 글자 자리(빈칸 포함)·자막은 빈칸 뺀 비율이라 생기는 차이(실측 md1s_count 8프레임)
NAME_NUM = re.compile(r'(나스닥|S&P|코스피|코스닥|니케이|다우|러셀|NASDAQ|KOSPI|KOSDAQ)\s?\d+', re.I)
NUM = re.compile(r'\d[\d,]*(?:\.\d+)?')
RANGE = re.compile(r'(\d[\d,.]*)\s*[~∼-]\s*\d[\d,.]*')   # '1986~2016'은 한 덩이 — 앞 숫자를 말할 때 뜨면 된다


def _nums(t):
    return [_key(m) for m in NUM.findall(RANGE.sub(r'\1', NAME_NUM.sub(' ', t)))]


def _key(s):
    s = s.replace(',', '')
    if '.' in s: s = s.rstrip('0').rstrip('.')
    return re.sub(r'\D', '', s)


def js_eval(props_path):
    """→ 장면마다 {beats:[{at,kicker,value,hot}], chunks:[[조각...] 줄마다]} — 렌더 코드 그대로."""
    tg_lim = re.search(r'capTarget:\s*(\d+),\s*capLimit:\s*(\d+)', open(os.path.join(V, 'src', 'parts', 'safeframe.tsx'), encoding='utf-8').read())
    d = tempfile.mkdtemp(prefix='tilesync_')
    try:
        sf = os.path.join(V, 'src', 'parts', 'safeframe').replace('\\', '/')
        cc = os.path.join(V, 'src', 'parts', 'capchunks').replace('\\', '/')
        e = os.path.join(d, 'e.ts'); o = os.path.join(d, 'e.js')
        open(e, 'w', encoding='utf-8').write(
            f"import {{beatsOf}} from '{sf}';\nimport {{capChunksCore}} from '{cc}';\nimport * as fs from 'fs';\n"
            "const p = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));\n"
            f"process.stdout.write(JSON.stringify(p.scenes.map((s: any) => ({{beats: (s.data && (s.data.tiles || s.data.rows || s.data.a)) ? beatsOf(s) : [], chunks: (s.lines || []).map((l: any) => capChunksCore(String(l.text || ''), {tg_lim[1]}, {tg_lim[2]}))}}))));\n")
        eb = os.path.join(V, 'node_modules', '.bin', 'esbuild.cmd' if os.name == 'nt' else 'esbuild')
        subprocess.run([eb, e, '--bundle', '--platform=node', f'--outfile={o}', '--log-level=error'], check=True, cwd=V)
        r = subprocess.run(['node', o, props_path], capture_output=True, check=True, cwd=V)
        return json.loads(r.stdout.decode('utf-8'))
    finally:
        shutil.rmtree(d, ignore_errors=True)


def chunk_times(lines, chunks):
    """OutlineCaption과 같은 셈: [(시작 프레임(장면 안), 조각)]."""
    out = []; st = 0
    for l, cs in zip(lines, chunks):
        tot = sum(len(re.sub(r'\s', '', c)) for c in cs) or 1; speak = l['frames'] - 8; acc = 0
        for c in cs:
            out.append((st + acc / tot * speak, c)); acc += len(re.sub(r'\s', '', c))
        st += l['frames']
    return out


def check(props):
    """→ [걸림 메시지]."""
    d = tempfile.mkdtemp(prefix='tilesyncp_')
    try:
        pj = os.path.join(d, 'p.json'); json.dump(props, open(pj, 'w', encoding='utf-8'), ensure_ascii=False)
        ev = js_eval(pj)
    finally:
        shutil.rmtree(d, ignore_errors=True)
    bad = []; t0 = 0
    for si, (s, e) in enumerate(zip(props['scenes'], ev), 1):
        beats = e['beats']; F = s['frames']
        if not beats: t0 += F; continue
        tiles = (s.get('data') or {}).get('tiles') or []
        want = [str(t[1]) for t in tiles] if tiles else None
        got = [b['value'] for b in beats]
        if want and [w for w in want if w in got] != [g for g in got if g in want]:
            bad.append(f'장면 {si}: 칸 순서가 적힌 순서와 다름 — 뜨는 차례 {got} · 적힌 차례 {want}')
        ct = chunk_times(s['lines'], e['chunks'])
        for k, b in enumerate(beats):
            nb = beats[k + 1] if k + 1 < len(beats) else None
            end = (nb['at'] - 24 if nb['hot'] else nb['at']) if nb else F
            vis = end - b['at']
            ts = round((t0 + b['at']) / 30, 2)
            if vis < MIN_VIS: bad.append(f"장면 {si} 칸 '{b['value']}'({ts}초): 보이는 시간 {max(0, vis)}프레임 < {MIN_VIS} — 거의 안 보임")
            keys = _nums(b['value'])
            keys = [x for x in keys if len(x) >= 1]
            said = []
            for kk in keys:
                for f, c in ct:
                    if kk in _nums(c): said.append((f, kk, c)); break
            if said:
                f, kk, c = max(said)
                if b['at'] < f - TOL:
                    bad.append(f"장면 {si} 칸 '{b['value']}': {ts}초에 뜨는데 숫자 {kk}는 자막 '{c}'({round((t0 + f) / 30, 2)}초)에서 말함 — {round((f - b['at']) / 30, 2)}초 먼저")
        t0 += F
    return bad


def main(name):
    p = json.load(open(os.path.join(V, name + '.json'), encoding='utf-8'))
    bad = check(p)
    if bad:
        print(f'칸·말 맞춤 걸림({name}) {len(bad)}건 — 렌더·업로드하지 않는다')
        for b in bad: print('  ', b)
        return 7
    print(f'칸·말 맞춤 통과({name}) — 순서·보임 {MIN_VIS}프레임↑·숫자 말보다 {TOL}프레임 넘게 먼저 뜬 칸 0')
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) != 2: print('py -3.12 work/tilesync.py <편>'); sys.exit(2)
    sys.exit(main(sys.argv[1]))
