# NDX-1 점 그림 세 쓰임 미리보기(H6Deals 합성 재사용, 줄 세움 · 0.5배·무음) + 줄마다 스틸 + 보드 + U5 (2026-12-02 motion)
import subprocess, imageio_ffmpeg, json, os, sys, shutil, tempfile
sys.stdout.reconfigure(encoding='utf-8')
H = os.path.dirname(os.path.abspath(__file__)); V = os.path.abspath(os.path.join(H, '..', '..', '..', '..', '..', 'video'))
W = os.path.abspath(os.path.join(V, '..')); ff = imageio_ffmpeg.get_ffmpeg_exe()
subprocess.run([sys.executable, '-X', 'utf8', os.path.join(H, 'ndx1dots.py')], check=True)
pub = os.path.join(tempfile.gettempdir(), 'ndx1_dots_pub')
for rel in ('fonts/pd500.ttf', 'fonts/pd700.ttf', 'human/paper_crumple.jpg'):
    os.makedirs(os.path.dirname(os.path.join(pub, rel)), exist_ok=True); shutil.copy(os.path.join(V, 'public', rel), os.path.join(pub, rel))
sys.path.insert(0, W); import lfrender as LF
os.makedirs(os.path.join(H, 'st'), exist_ok=True)
for u in (sys.argv[1:] or ['intro', 'three', 'now']):
    PR = os.path.join(H, f'_dots_{u}.json'); MP4 = os.path.join(H, f'ndx1_dots_{u}.mp4')
    os.chdir(V)
    rc = subprocess.run(['py', '-3.12', os.path.join(W, 'renderlock.py'), '--label', f'NDX-1 점 그림 {u} 미리보기', '--wait', '60', '--min-free', '2.5', '--',
                         'npx', 'remotion', 'render', 'src/motion/preview/entry.ts', 'H6Deals', MP4, f'--props={PR}', f'--public-dir={pub}',
                         '--pixel-format=yuv420p', '--muted', '--scale=0.5', '--log=error', '--concurrency=2'], shell=True).returncode
    if rc: sys.exit(rc)
    os.chdir(H); a = 0; ls = json.load(open(PR, encoding='utf-8'))['deals']['lines']; shots = []
    for i, l in enumerate(ls):
        t = (a + l['frames'] * 0.85) / 30; o = f'st/dots_{u}_{i}.png'; shots.append(o)
        subprocess.run([ff, '-loglevel', 'error', '-y', '-ss', f'{t:.2f}', '-i', MP4, '-frames:v', '1', o], check=True); a += l['frames']
    subprocess.run([ff, '-loglevel', 'error', '-y', '-framerate', '1', '-i', f'st/dots_{u}_%d.png', '-filter_complex', f'tile={len(ls)}x1:padding=6', '-frames:v', '1', f'board_dots_{u}.png'], check=True)
    runs, _ = LF.still_runs(MP4); print(u, 'U5 최장', runs[0][0], '초')
