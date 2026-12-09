# ndg1s_peak90 (sn1s_27/bgocr.py 사본) 배경 후보 미리 재기(PD 12/9) — 세로 가운데 자르기(cover)로 1초마다 안전 영역 밖 OCR 상자 수(gate와 같은 judge). 0인 초만 쓸 수 있음
import sys, os, cv2, numpy as np
#   숫자 = 안전 영역 밖 글자 상자 수, x = bgcheck 배경 실사 아님(어둡게 0.55 곱해 잼 — look live 덮개 짐작)
sys.stdout.reconfigure(encoding='utf-8')
W = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work'; sys.path.insert(0, W)
import safezone, bgcheck
for f in sys.argv[1:]:
    cap = cv2.VideoCapture(f); fps = cap.get(cv2.CAP_PROP_FPS) or 30; n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); res = []
    for s in range(int(n / fps)):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(s * fps)); ok, bgr = cap.read()
        if not ok: break
        h, w = bgr.shape[:2]; cw = int(h * 9 / 16)
        if cw < w: bgr = bgr[:, (w - cw) // 2:(w - cw) // 2 + cw]
        img = cv2.resize(bgr, (1080, 1920))[:, :, ::-1].copy()
        res.append(str(sum(1 for b in safezone.boxes(img) if safezone.judge(b))) + ("" if bgcheck.frame_bg((img * 0.55).astype(np.uint8))[0] else "x"))
    print(os.path.basename(f), res)
