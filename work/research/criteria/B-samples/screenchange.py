# 화면 바뀜(12/19) — ffmpeg 컷(scene 0.3)이 흰 바탕 판→판 전환을 못 잡는 문제(B-18 주석, LEV-1 장면 경계 41개 중 16개만 잡힘)를
#   경쟁·우리 롱폼에 같은 잣대로 다시 잰다. 남의 영상은 지웠으므로 measure.py가 남긴 3초 간격 글자 상자(res/long_*.json)만 쓴다.
#   화면 바뀜 = 3초 칸마다 ① ffmpeg 컷(1초 안 몰린 것 하나로)이 있거나 ② 글자 배치가 바뀜.
#   ② 글자 배치: analyze.lines로 합친 줄 상자(높이 12px↑, 가운데가 위 80% — 자막 띠 뺌, 고정 글자(같은 자리 40%↑ 프레임) 뺌)를
#      앞 칸과 IoU 0.5로 맞춰 보고, 안 맞은 상자가 두 칸 합의 절반 이상이면 바뀜. 한쪽만 글자가 2줄↑이면(판↔실사) 바뀜.
#   한 칸(3초)에 하나만 센다 → 최대 분당 20.
#   py -3.12 screenchange.py                       # res/long_*.json 전부 → screenchange.json
#   py -3.12 screenchange.py --frames <mp4> <id>   # 우리 렌더본: measure.py와 같은 법으로 3초 상자·컷만 재서 res/long_<id>.json (원본은 읽기만)
import os, sys, json, glob, re, subprocess, statistics as st
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
STEP, IOU, CHG = 3.0, 0.5, 0.5


def frames_only(mp4, vid, limit=600):
    import numpy as np, cv2, imageio_ffmpeg
    from rapidocr_onnxruntime import RapidOCR
    eng = RapidOCR(intra_op_num_threads=3, inter_op_num_threads=1)
    cap = cv2.VideoCapture(mp4); fps = cap.get(cv2.CAP_PROP_FPS) or 30; n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    dur = min(n / fps, limit); fr = []; i, t_next = 0, 0.0
    while True:
        if not cap.grab(): break
        t = i / fps
        if t > limit: break
        if t + 1e-6 >= t_next:
            t_next += STEP; ok, bgr = cap.retrieve()
            if ok:   # measure.py 롱폼과 같은 법(426×240 → 852×480), 상자는 1920×1080 좌표
                s2 = cv2.resize(cv2.resize(bgr, (426, 240), interpolation=cv2.INTER_AREA), (852, 480), interpolation=cv2.INTER_CUBIC)
                r, _ = eng(s2, use_det=True, use_cls=False, use_rec=False)
                bs = [np.array(b, dtype=float) for b in (r or [])]; hs = []
                for b in bs:
                    y0, y1 = b[:, 1].min() / 480, b[:, 1].max() / 480
                    if (y0 + y1) / 2 < 0.80: hs.append(y1 - y0)
                fr.append({'t': round(t, 1), 'boxes': [[round(b[:, 0].min() * 1920 / 852), round(b[:, 1].min() * 1080 / 480), round(b[:, 0].max() * 1920 / 852), round(b[:, 1].max() * 1080 / 480)] for b in bs],
                           'maxh': round(max(hs, default=0) * 100, 2), 'nlines': len(hs)})
        i += 1
    cap.release()
    r = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-i', mp4, '-t', str(limit), '-vf', "scale=320:-2,select='gt(scene,0.3)',metadata=print", '-an', '-f', 'null', '-'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    cuts = sorted({round(float(m.group(1)), 2) for m in re.finditer(r'pts_time:([\d.]+)', r.stderr)})
    res = {'id': vid, 'kind': 'long', 'dur': round(n / fps, 1), 'measured': round(dur, 1), 'frames': fr, 'cuts': cuts,
           'cuts_pm': round(len([c for c in cuts if c < dur]) / (dur / 60), 2)}
    json.dump(res, open(os.path.join(HERE, 'res', f'long_{vid}.json'), 'w', encoding='utf-8'), ensure_ascii=False)
    return res


sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', '..')))
import bgcheck   # 관문과 같은 함수(bgcheck.screen_change)로 잰다


def measure(d):
    fr = d['frames']
    chg, lay, _ = bgcheck.screen_change(fr, d['cuts'], d['measured'])
    cs = []
    for c in d['cuts']:
        if c < d['measured'] and (not cs or c - cs[-1] >= 1.0): cs.append(c)
    tx = [f for f in fr if f.get('nlines')]
    return {'id': d['id'], 'min': round(d['measured'] / 60, 1), 'ff_pm': round(len(cs) / (d['measured'] / 60), 2), 'layout_pm': lay, 'change_pm': chg,
            'maxh_med': round(st.median([f['maxh'] for f in tx]), 2) if tx else None, 'lines_med': st.median([f['nlines'] for f in tx]) if tx else None}


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--frames':
        frames_only(sys.argv[2], sys.argv[3]); print('저장', f'res/long_{sys.argv[3]}.json'); sys.exit()
    S = json.load(open(os.path.join(HERE, 'sample.json'), encoding='utf-8')); NAME = {v: c for c, v in S['long']}
    rows = []
    for p in sorted(glob.glob(os.path.join(HERE, 'res', 'long_*.json'))):
        r = measure(json.load(open(p, encoding='utf-8'))); r['ch'] = NAME.get(r['id'], r['id']); rows.append(r)
    json.dump(rows, open(os.path.join(HERE, 'screenchange.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for r in rows: print(r)
