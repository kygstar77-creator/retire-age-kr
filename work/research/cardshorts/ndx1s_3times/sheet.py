# 렌더 눈 검사 한 장 (PD 12/3) — py sheet.py mp4 out.jpg t1 t2 …
import os, sys, subprocess, imageio_ffmpeg
F = imageio_ffmpeg.get_ffmpeg_exe(); mp4, out, ts = sys.argv[1], sys.argv[2], sys.argv[3:]
d = os.path.dirname(out); fs = []
for i, t in enumerate(ts):
    f = os.path.join(d, f'_s{i}.jpg'); subprocess.run([F, '-v', 'error', '-y', '-ss', t, '-i', mp4, '-frames:v', '1', '-vf', 'scale=250:-1', f], check=True); fs.append(f)
n = len(fs); h = n // 2
args = sum((['-i', f] for f in fs), [])
fc = ''.join(f'[{i}]' for i in range(h)) + f'hstack={h}[a];' + ''.join(f'[{i}]' for i in range(h, n)) + f'hstack={n - h}[b];[a][b]vstack'
subprocess.run([F, '-v', 'error', '-y', *args, '-filter_complex', fc, out], check=True)
for f in fs: os.remove(f)
