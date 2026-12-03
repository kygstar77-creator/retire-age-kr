# 배경 후보 프레임 한 장 (PD 12/3 bgcheck 걸림 뒤)
import os, subprocess, imageio_ffmpeg, sys
F = imageio_ffmpeg.get_ffmpeg_exe(); H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, '..', '..', '..', 'video', 'public', 'bg', 'ndx1', 'stock'); E = os.path.join(H, 'eye')
items = [(c, float(t)) for c, t in (a.split(':') for a in sys.argv[1:])]
outs = []
for i, (c, t) in enumerate(items):
    o = os.path.join(E, f'cand_{i}.jpg'); subprocess.run([F, '-v', 'error', '-y', '-ss', str(t), '-i', os.path.join(S, c + '.mp4'), '-frames:v', '1', '-vf', 'scale=-1:360,crop=200:360', o], check=True); outs.append(o)
args = sum((['-i', o] for o in outs), [])
subprocess.run([F, '-v', 'error', '-y', *args, '-filter_complex', ''.join(f'[{i}]' for i in range(len(outs))) + f'hstack={len(outs)}', os.path.join(E, 'cand.jpg')], check=True)
