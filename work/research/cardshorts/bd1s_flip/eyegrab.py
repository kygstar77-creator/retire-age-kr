# 눈 검사용 프레임 뽑기 + 7장씩 한 장에 모으기 + 표지
import os, subprocess, sys
import imageio_ffmpeg
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(H, '..', '..', '..', '..'))
MP4 = os.path.join(REPO, 'work', 'video', 'out', 'bd1s_flip_c1_ds.mp4')
FF = imageio_ffmpeg.get_ffmpeg_exe()
TS = [0.5, 3.0, 5.0, 8.0, 11.0, 14.0, 18.0, 22.0, 26.0, 30.0, 34.0, 38.0, 42.0, 46.0, 50.0, 53.6]
def grab(t, out):
    subprocess.run([FF, '-y', '-loglevel', 'error', '-ss', str(t), '-i', MP4, '-frames:v', '1', out], check=True)
if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'cover':
        grab(float(sys.argv[2]), os.path.join(H, 'cover_1218.png')); print('cover', sys.argv[2]); sys.exit()
    ims = []
    for t in TS:
        p = os.path.join(H, 'eye', f't{t:04.1f}.png'); grab(t, p); ims.append(Image.open(p))
    for g in range(0, len(ims), 8):
        part = ims[g:g+8]; w, h = 360, 640
        sheet = Image.new('RGB', (w*4, h*2), 'white')
        for i, im in enumerate(part):
            sheet.paste(im.resize((w, h)), ((i % 4)*w, (i//4)*h))
        sheet.save(os.path.join(H, 'eye', f'grid{g//8}.png'))
    print('ok', len(ims))
