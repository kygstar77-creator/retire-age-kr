# 쇼츠 표지 고르기 (12/18 진행 담당) — 이번 mp4에서 프레임을 골라 표지(cover_v2.png)와 그 근거(cover_v2.png.json)를 만든다.
#   py -3.12 work/covergrab.py <편> [--must 53곳] [--mp4 work/video/out/x.mp4] [--step 0.25] [--out cover_v2.png]
# 12/18 사장님 공개 영상 ndg1s_oct 표지에 반쯤 잘린 자막 '달은 42곳이었어요'가 걸렸다. 쇼츠는 자막이 쉬지 않고 떠 있어(실측: 0.5초마다 전부 y 1130~1205 상자)
# '자막 없는 프레임'은 없다 → 프레임마다 화면에 뜬 자막 조각을 C1S.tsx Caption과 같은 셈으로 계산해, 문장 첫 조각이 다 떠오른 프레임만 고른다.
#   ① 문장 중간 조각(반쯤 들어간 자막)이 뜬 프레임 — 절대 안 고른다 (OCR은 배경이 복잡하면 자막 줄을 놓친다: 실측 25.25초 '53곳이었습니다' 못 읽음)
#   ② 조각이 떠오르는 중(처음 3프레임)·장면 전환 6프레임 안 — 안 고른다
#   ③ 표지 글자 OCR에 사장님 금지 말 — 안 고른다
# 순위: 문장 통째 조각 > 큰 글자 상자(높이 100px 넘는 답 숫자 칸) 있음 > --must 글이 OCR에 보임 > 앞쪽.
import os, sys, json, re, shutil, subprocess, tempfile, argparse
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import coverocr, aitell

WAIT_MIN = int(os.environ.get('COVERGRAB_WAIT', '240'))   # 렌더 잠금 기다릴 분(12/18 실측: 남의 렌더가 60분 넘게 잡고 있어 still이 그냥 끝남)
LAYOUTS = ('c1clip',)   # C1S 틀(자막 조각 셈이 C1S.tsx chunks와 같음). 다른 틀은 아직 셈을 안 옮김 → 막는다


_CAP_CACHE = {}


def _cap_params():
    t = open(os.path.join(HERE, 'video', 'src', 'parts', 'safeframe.tsx'), encoding='utf-8').read()
    m = re.search(r'capTarget:\s*(\d+),\s*capLimit:\s*(\d+)', t)
    return int(m[1]), int(m[2])


def cap_chunks_many(texts):
    """화면 자막 조각 — 렌더가 쓰는 parts/capchunks.ts capChunksCore(target, limit)를 esbuild로 묶어 node로 그대로 돌린다
    (12/18 실측: C1S.tsx 안 chunks()를 옮긴 첫 판은 실제 화면 '나온 달은 10월이'와 달랐다 — 렌더는 OutlineCaption→capChunks)."""
    need = [t for t in texts if t not in _CAP_CACHE]
    if need:
        tg, lim = _cap_params()
        d = tempfile.mkdtemp(prefix='capch_')
        try:
            src = os.path.join(HERE, 'video', 'src', 'parts', 'capchunks.ts').replace('\\', '/')
            entry = os.path.join(d, 'e.ts'); out = os.path.join(d, 'e.js'); inp = os.path.join(d, 'in.json')
            open(entry, 'w', encoding='utf-8').write(
                "import {capChunksCore} from '%s';\nimport * as fs from 'fs';\n"
                "const a: string[] = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));\n"
                "process.stdout.write(JSON.stringify(a.map((t) => capChunksCore(t, %d, %d))));\n" % (src, tg, lim))
            json.dump(need, open(inp, 'w', encoding='utf-8'), ensure_ascii=False)
            eb = os.path.join(HERE, 'video', 'node_modules', '.bin', 'esbuild.cmd' if os.name == 'nt' else 'esbuild')
            subprocess.run([eb, entry, '--bundle', '--platform=node', f'--outfile={out}', '--log-level=warning'], check=True)
            r = subprocess.run(['node', out, inp], capture_output=True, check=True)
            for t, cs in zip(need, json.loads(r.stdout.decode('utf-8'))): _CAP_CACHE[t] = cs
        finally:
            shutil.rmtree(d, ignore_errors=True)
    return [_CAP_CACHE[t] for t in texts]


def chunks(t):
    """→ [(조각, 문장 첫 조각인가, 문장 통째인가)]. 문장 = 말 줄 처음 또는 앞 조각이 . ? ! 로 끝난 뒤."""
    cs = cap_chunks_many([t])[0]; out = []
    for i, c in enumerate(cs):
        start = i == 0 or bool(re.search(r'[.?!]$', cs[i - 1]))
        end = bool(re.search(r'[.?!]$', c)) or i == len(cs) - 1
        out.append((c, start, start and end))
    return out


def round_js(x):   # Math.round: .5는 위로
    import math
    return math.floor(x + 0.5)


def caption_at(props, f):
    """영상 f프레임에 뜬 자막 → dict(text, sentence_start, whole, settled, scene_edge) 또는 None."""
    a = 0
    for s in props['scenes']:
        if a <= f < a + s['frames']:
            lf = f - a; lines = s.get('lines') or []
            if not lines: return None
            st = []; acc0 = 0
            for l in lines: st.append(acc0); acc0 += l['frames']
            k = 0
            for i, x in enumerate(st):
                if lf >= x: k = i
            l = lines[k]; cs = chunks(l['text']); tot = sum(len(re.sub(r'\s', '', c)) for c, _, _ in cs)
            speak = l['frames'] - 8; acc = 0; j = 0; frm = st[k]
            for i, (c, _, _) in enumerate(cs):
                b = st[k] + (acc / tot) * speak
                if lf >= b: j = i; frm = b
                acc += len(re.sub(r'\s', '', c))
            c, ss, wh = cs[j]
            return dict(text=c, line=l['text'], sentence_start=ss, whole=wh, settled=lf >= frm + 3,
                        scene_edge=lf < 6 or lf > s['frames'] - 6)
        a += s['frames']
    return None


def render_still(name, props, t, out_png, fps=30):
    """자막 없는 표지 — 같은 props로 t초 한 장을 Remotion still로 다시 그린다. t가 든 장면의 말 줄 글을 비우면
    OutlineCaption이 빈 글(capChunks('')=[])을 그려 자막만 사라지고, 판·숫자 칸·배경·제목은 영상과 같다
    (칸 여는 시각은 글이 비면 칸 자체 시각으로 돌아가므로 t는 장면 끝 쪽 — 칸이 다 열린 뒤 — 를 고른다).
    public 통째(약 11GB)를 묶지 않게 props가 쓰는 파일(배경·글꼴)만 작은 public으로 복사해 --public-dir로 준다. 렌더는 renderlock 안에서."""
    f = round_js(t * fps); a = 0; si = None
    for i, sc in enumerate(props['scenes']):
        if a <= f < a + sc['frames']: si = i; break
        a += sc['frames']
    if si is None: raise SystemExit(f'{t}초는 영상 밖')
    P = json.loads(json.dumps(props))
    for l in P['scenes'][si]['lines']: l['text'] = ''
    V = os.path.join(HERE, 'video'); PUB = os.path.join(V, 'public')
    tmp = tempfile.mkdtemp(prefix='covstill_', dir=os.path.join(HERE, 'research', 'cardshorts', name))
    try:
        pub = os.path.join(tmp, 'public')
        need = {'fonts/pd700.ttf', 'fonts/pd500.ttf'} | {g['src'] for g in P.get('bg') or []}
        need |= {l['audio'] for sc in P['scenes'] for l in sc.get('lines') or [] if l.get('audio')}
        # 12/18 첫 still 실패: 코드에 박힌 staticFile('sample1017/pad.wav')이 빠져 404 → src 안 staticFile 문자열을 전부 담는다
        for dp, _, fs in os.walk(os.path.join(V, 'src')):
            for fn in fs:
                if fn.endswith(('.ts', '.tsx')):
                    need |= set(re.findall(r"staticFile\(['\"]([^'\"]+)['\"]\)", open(os.path.join(dp, fn), encoding='utf-8', errors='ignore').read()))
        for r in need:
            src = os.path.join(PUB, r)
            if not os.path.exists(src): continue
            os.makedirs(os.path.dirname(os.path.join(pub, r)), exist_ok=True); shutil.copyfile(src, os.path.join(pub, r))
        pj = os.path.join(tmp, 'props.json'); json.dump(P, open(pj, 'w', encoding='utf-8'), ensure_ascii=False)
        png = os.path.join(tmp, 'still.png')
        npx = 'npx.cmd' if os.name == 'nt' else 'npx'
        cmd = [sys.executable, os.path.join(HERE, 'renderlock.py'), '--label', f'{name}-cover', '--wait', str(WAIT_MIN), '--min-free', '2.5', '--',
               npx, 'remotion', 'still', 'src/c1s_index.ts', 'C1S', png, f'--props={pj}', f'--frame={f}', f'--public-dir={pub}', '--timeout=120000']
        r = subprocess.run(cmd, cwd=V, capture_output=True)
        if r.returncode or not os.path.exists(png):
            print(r.stdout.decode('utf-8', 'replace')[-1500:], r.stderr.decode('utf-8', 'replace')[-1500:]); raise SystemExit('still 렌더 실패')
        shutil.copyfile(png, out_png)
        return f, si
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('name'); ap.add_argument('--must', default='')
    ap.add_argument('--mp4'); ap.add_argument('--step', type=float, default=0.25)
    ap.add_argument('--out', default='cover_v2.png')
    ap.add_argument('--still', action='store_true', help='자막 없는 표지: --at 초 한 장을 Remotion still로 다시 그림(자막 줄 비움)')
    ap.add_argument('--at', type=float)
    a = ap.parse_args()
    d = os.path.join(HERE, 'research', 'cardshorts', a.name)
    up = json.load(open(os.path.join(d, 'upload.json'), encoding='utf-8'))
    if up.get('layout', 'c1clip') not in LAYOUTS: print('막음: 이 틀은 자막 조각 셈이 없다', up.get('layout')); return 3
    mp4 = a.mp4 or os.path.join(REPO, up['mp4'])
    props = json.load(open(os.path.join(HERE, 'video', a.name + '.json'), encoding='utf-8'))
    fps = props.get('fps', 30)
    if a.still:
        if a.at is None: print('--still은 --at 초가 필요'); return 3
        dst = os.path.join(d, a.out); f, si = render_still(a.name, props, a.at, dst, fps)
        L = coverocr.read_lines(dst); txt = ' '.join(L or [])
        ban = [w for w, (rx, _) in aitell.OWNER_BAN.items() if re.search(rx, txt) or re.search(rx, txt.replace(' ', ''))]
        spoken = aitell.props_spoken(props); fixed = [x for _, x in aitell.props_texts(props) if x not in spoken]
        part = coverocr.partial_lines(L or [], spoken, fixed)   # 자막 줄을 비웠으니 비어야 정상 — 남으면 비우기가 안 먹은 것
        ok = L is not None and not ban and not part and (not a.must or coverocr.norm(a.must) in coverocr.norm(txt))
        meta = dict(mp4=os.path.relpath(mp4, REPO).replace('\\', '/'), mp4_mtime=os.path.getmtime(mp4), t=a.at, frame=f, scene=si + 1,
                    caption=None, mode='still(자막 줄 비움)', ocr=L, by='covergrab.py --still')
        json.dump(meta, open(dst + '.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('표지', dst, f'← still {a.at}초(프레임 {f}, 장면 {si + 1}) 자막 없음', 'OCR:', L)
        if not ok:
            print('거부:', 'OCR 실패' if L is None else '', f'금지 말 {ban}' if ban else '', f'잘린 자막 {part}' if part else '', f"'{a.must}' 안 보임" if a.must and coverocr.norm(a.must) not in coverocr.norm(txt) else '')
            os.remove(dst); return 2
        return 0
    import safezone, cv2
    cand = []
    for t, img in safezone.frames(mp4, a.step):
        f = round_js(t * fps); cap = caption_at(props, f)
        if not cap: continue
        if not cap['sentence_start']: continue          # ① 문장 중간 조각
        if not cap['settled'] or cap['scene_edge']: continue   # ②
        bx = safezone.boxes(img)
        big = any(b[3] - b[1] >= 100 and 360 < b[1] < 1100 for b in bx)
        cand.append((t, f, cap, big, img))
    if not cand: print('표지로 쓸 프레임 없음(문장 첫 조각이 다 뜬 프레임이 없다)'); return 2
    tmp = tempfile.mkdtemp(prefix='covergrab_')
    try:
        files = []
        for t, f, cap, big, img in cand:
            p = os.path.join(tmp, f'f{f:05d}.png'); open(p, 'wb').write(cv2.imencode('.png', img[:, :, ::-1])[1].tobytes()); files.append(p)   # imwrite는 한글 경로에서 조용히 실패
        ocr = coverocr.read_many(files)
        rows = []
        for (t, f, cap, big, img), p in zip(cand, files):
            L = ocr.get(os.path.abspath(p)); txt = ' '.join(L or [])
            ban = [w for w, (rx, _) in aitell.OWNER_BAN.items() if re.search(rx, txt) or re.search(rx, txt.replace(' ', ''))]
            if L is None or ban: print(f'{t:6.2f}s 거부', 'OCR 실패' if L is None else f'금지 말 {ban[:2]}'); continue
            must = bool(a.must) and coverocr.norm(a.must) in coverocr.norm(txt)
            rows.append(((cap['whole'], big, must, -t), t, f, cap, p))
            print(f"{t:6.2f}s 후보 자막 '{cap['text']}'", '통째' if cap['whole'] else '첫 조각', '큰 글자' if big else '', f"'{a.must}' 보임" if must else '')
        if not rows: print('표지로 쓸 프레임 없음(금지 말·OCR 실패)'); return 2
        rows.sort(key=lambda r: r[0], reverse=True)
        _, t, f, cap, p = rows[0]
        dst = os.path.join(d, a.out); shutil.copyfile(p, dst)
        meta = dict(mp4=os.path.relpath(mp4, REPO).replace('\\', '/'), mp4_mtime=os.path.getmtime(mp4), t=round(t, 3), frame=f,
                    caption=cap['text'], caption_line=cap['line'], sentence_start=cap['sentence_start'], whole=cap['whole'], by='covergrab.py')
        json.dump(meta, open(dst + '.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f"표지 {dst} ← {os.path.basename(mp4)} {t:.2f}초 · 자막 '{cap['text']}'")
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    sys.exit(main())
