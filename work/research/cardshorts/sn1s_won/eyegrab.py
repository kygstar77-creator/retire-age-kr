# sn1s_won 눈 검사 프레임 18장+표지 → eye/final0.png·final1.png (PD 12/9)
import os, sys, subprocess, imageio_ffmpeg
F = imageio_ffmpeg.get_ffmpeg_exe(); H = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(H, '..', '..', '..', '..'))
mp4 = os.path.join(R, 'work', 'video', 'out', 'sn1s_won_c1_ds.mp4'); E = os.path.join(H, 'eye'); os.makedirs(E, exist_ok=True)
T = [0.1, 1.5, 3.0, 5.5, 8.5, 11.5, 14.5, 17.5, 20.5, 23.5, 26.5, 29.5, 32.5, 35.5, 38.5, 42, 47, 54.5]
fs = []
for t in T:
    o = os.path.join(E, f'f_{t}.png'); subprocess.run([F, '-v', 'error', '-y', '-ss', str(t), '-i', mp4, '-frames:v', '1', '-vf', 'scale=300:-1', o], check=True); fs.append(o)
for k, part in enumerate([fs[:9], fs[9:]]):
    args = [F, '-v', 'error', '-y']
    for p in part: args += ['-i', p]
    args += ['-filter_complex', ''.join(f'[{i}]' for i in range(len(part))) + f'hstack={len(part)}', os.path.join(E, f'final{k}.png')]
    subprocess.run(args, check=True)
print('ok')
subprocess.run([F, '-v', 'error', '-y', '-ss', '3.0', '-i', mp4, '-frames:v', '1', os.path.join(H, 'cover_1209.png')], check=True); print('cover')
