# 디자인 관문 — 쇼츠는 v3(10/16) 그대로, 롱폼은 10/17 화면 기준(research/longform/visual-gap-1017.md 7절 · research/visual/design-spec-1016.md 9절)으로 바꿨다.
# 렌더본을 1초마다 뜯어 본다.
# 기준 리뉴얼 B갈래(10/19, criteria/B-screen-1019.md) 근거 고침 — 값은 그대로:
#   쇼츠 실사 90%·3초(B-11)는 경쟁이 아니라 사장님 10/16 '영상 넣으면 되겠다'(경쟁 정지 카드형 5편도 조회 23만~119만).
#   롱폼 실사 10%(B-17)·판 큰 글자 9%(B-20)·판 8줄(B-21)은 사장님 10/16·10/19 지시가 근거(판 위주 경쟁 9곳은 실사 0~5% 4곳·큰 글자 중앙 6.9%·줄 중앙 14).
#   컷 분당 3회(B-18)는 수페TV 1채널(3.1)에 맞춘 값 — 경쟁 14편 중앙 2.4. 같은 판 20·40초(B-19)는 수페·TQQQI 2채널+자체.
# [쇼츠·세로] 10/16 v3 그대로(사장님 "모든 쇼츠 롱폼에 저렇게 영상 넣으면 되겠다")
#   ① 배경: 글자·판이 없는 가장자리(왼쪽 0~40·오른쪽 900~1080 × y 300~1240, 아래 y 1320~1900)가 단색·단순 그라데이션이면 '배경 없음'.
#      세 곳 중 두 곳 이상이 사진처럼 섞인 색이어야 그 프레임 통과. 프레임 90% 이상 통과 + 3초 넘게 연달아 걸리면 거부.
#   ② 자막: 자막 띠 y 1100~1240·가로 가운데에 높이 기준(글자 상자 56px = 약 2.9%, 72px 글자 기준 v3) 이상 줄이 프레임 70% 이상.
# [롱폼·가로] 10/17 — '모든 장면 뒤 실사 배경'(v3) 요구는 뺐다. 경쟁 롱폼 배경 5/5 실사는 대담 영상이라서였다(실사 B-roll 0~2.4%).
#   얼굴 없는 채널 기준은 수페TV 3편 전체 길이 실측이다(visual-gap-1017 5절).
#   ① 실사 장면(화면을 꽉 채운 실사 — 판 뒤에 깐 배경은 아님) 전체의 10% 이상     (수페 7.7~22.4%, R-1·H-1 0%, P-1 5.1%)
#   ② 화면 바뀜 분당 4.2회 이상(12/19 — 3초 칸마다 ffmpeg 컷 또는 글자 배치 바뀜, screen_change. 옛 ffmpeg 컷만 분당 3회는 흰 판→판을 못 잡아 참고로만)  (수페 4.2, 경쟁 14편 중앙 4.1)
#   ③ [12/3 사장님 결정 — 참고만, 거부 안 함] 같은 판(컷과 컷 사이, 실사 아닌 구간) 20초 이하 — 10/19 둘로 나눔(design-spec-1016 §10, quality-gap-1019 ②):
#      판 안에서 8초 안에 새 요소(점·선·꼬리표·칸)가 계속 붙으면 '움직이는 판' → 40초까지(수페 2:17→2:47 핀 1→4개). 아니면 20초 그대로(TQQQI 60초 정지 판).
#      요소 추가 = 1초 간격 두 프레임 사이 새로 생긴 잉크(바탕과 다른 점, 320×180, 보드 안만 — 자막 띠 바뀜은 빼고)가 보드의 0.15% 이상. 앞 프레임 잉크를 2점 넓혀 빼므로 천천히 다가가기(1.00→1.03)는 세지 않는다.
#      컷 분당(②)에는 넣지 않는다 — ②는 화면 통째 바뀜을 재는 값이다.
#   ④ 판 화면의 가장 큰 글자 줄 높이 중앙값 9% 이상                                 (수페 9.1~9.6%, 우리 5.4~6.7%)
#   ⑤ 판 화면의 글자 줄 수 중앙값 8줄 이하                                          (수페 7~9, 우리 10~13)
#   ④⑤는 visual-gap과 같은 법으로 잰다: 426×240으로 줄였다 852×480으로 키운 프레임에 RapidOCR 글자 찾기(읽지 않음), 가운데 높이 80% 위 상자만.
#   실사 판정: 426×240 위 80%에서 밝기 기울기 3 미만인 '평평한 점'이 45% 미만. 10/17 렌더본 실측: 판(R-1·P-1·T-1 배경 깐 판 포함) 0.52~0.85,
#   P-1 실사 장 머리(StockShot, 글자 쪽 어둡게) 0.12~0.39. 남의 영상(유튜브 압축·종이 질감 판)에는 맞지 않는다 — 우리 렌더본 전용.
#   이 기준은 '얼굴 없는 그래픽 채널의 표준'에 맞추는 바닥이다. 같은 채널 안에서 화면은 조회를 가르지 않았다(visual-gap 3절).
#   py -3.12 work/bgcheck.py <mp4 …>          # 걸리면 종료코드 1 · 결과 <mp4>.bgcheck.json(크기·수정시각·기준 같으면 다시 안 잼)
# 올리기 관문: ytupload.upload()·ytlong(롱폼 렌더본)·research/cardshorts/*clips_up.py가 gate(mp4)를 부른다.
# [클로드 티 — 10/19 사장님 '내용 영상도 클로드 티를 벗어야 해'] research/visual/no-claude-look-1019.md
#   ⑥ UI 상자: 닫힌 네모 윤곽 + 안이 거의 한 색(최빈 밝기 ±8 안 점 65%↑)인 카드·알약·칸. 실사 속 네모(지폐·모니터)는 안이 섞여 빠진다.
#      쇼츠: 흰 판(너비 85% 미만·안 밝기 200↑) 1개↑ 프레임이 30% 넘으면 — 근거는 사장님 10/19 지시(B-14: 경쟁 25편 중 11편이 옛 검사에 걸려 '경쟁 0'은 틀린 근거였다) · 롱폼: 판 프레임 중 자막 띠 밖 상자 2개↑가 30% 넘으면.
#      실측 10/19: 옛 C-2 같은 구간 판 프레임 60%가 3개↑(보드·꼬리표·자막), d1s_dep 52%가 3개↑, 새 견본 0.
#   ⑦ 작은 글자 줄(글자 상자 높이 2.4% 미만, 쇼츠만 — 롱폼 19px 출처는 줄여 잰 화면에서 안 잡혀 못 잰다): 3줄↑ 프레임 30% 넘으면 경고만.
#   ⑥은 2026-10-21부터 거부(그 전엔 경고만 — H-2 10/20 공개분이 새 기준을 만들 시간이 없다). ⑦은 경고만.
import os, sys, json, datetime
import numpy as np

VERSION = 'long gfx-lines14 1219 | long screen-change 1219 | shorts design-v3-1016 bg+cap540 v2 | long visual-gap-1017 v1 + add-1019 | noclaude-1019 box v1 + white-only shorts B-14 | board-len ref 1203 | shorts⑥ ref-only 1203 | long dark-frame card 1207'
NC_ENFORCE = '2026-10-21'; NC_FRAC = 0.30
CAP_BAND = (1100, 1240); CAP_MIN_H = 56; CAP_FRAC = 0.70
# B-13(기준 리뉴얼 10/19, criteria/B-screen-1019.md): 자막 가운데 x 범위 — 옛 250~690은 글자 가운데 468 기준(근거 없음).
#   10/19 글자를 화면 가운데 540으로 옮김(경쟁 쇼츠 25편 자막 가운데 x 중앙 540) → 540±210 = 330~750(폭은 그대로). y 띠·56px·70%는 유지.
CAP_CX = (330, 750)
# B-14(10/19): ⑥ 쇼츠 UI 상자는 '흰 판'만 센다 — 같은 검사기를 경쟁 쇼츠 25편에 대면 11편이 걸려(제목 띠·차트 카드) 경쟁 기준이 아니다.
#   근거는 사장님 10/19 "쇼츠도 칸 뺀다 하지 않았어?"(④). 화면 너비 85% 미만 + 안 밝기 200 이상만 세면 경쟁 4/25. 30%는 그대로.
# B-49(11/9): 롱폼 ⑥도 같은 흰 판만 센다 — 경쟁 롱폼 27편(format-1022 10초 storyboard)에 지금 검사기: 상자 2개↑ 프레임 중앙 12%, 흰 판만 3% → 잡힌 상자 3/4이 어두운·색 칸(차트·막대). N-3 계단 막대 오탐(motion 11/9).
WHITE_MIN, WIDE_MAX = 200, 0.85
BG_FRAC = 0.90; BG_RUN = 3
# 롱폼(10/17)
LIVE_MIN = 0.10; CUT_PM = 3.0; CHANGE_PM = 4.2; BOARD_MAX = 20.0; BIG_MIN = 9.0; LINES_MAX = 8
# B-21 고침(12/19, registry B-21): 8줄은 10/19 '작은 글씨 여러 줄 = 클로드 티'에서 나왔다 — 원인은 줄 수가 아니라 작은 글씨.
#   gfx 판은 gfxgate 최소 글자 54px(B-61)가 그 원인을 직접 막으므로 줄 기준을 판 위주 경쟁 9곳 중앙 14줄(B-samples 실측)로 둔다.
#   gfx 부품으로만 판을 그린 편(props에 kind gfx가 있고 옛 그래프 칸이 없음)에만 쓴다. 다른 편은 8줄 그대로.
LINES_MAX_GFX = 14
FLAT_LIVE = 0.45; SCENE = 0.3
# B-18 고침(12/19, criteria/registry.md B-18): ffmpeg 컷(scene 0.3)은 흰 바탕 판→판 전환을 못 잡는다 — LEV-1 장면 경계 41개 중 16개(1.9/분, 실제 5.0/분).
#   → '화면 바뀜' = 3초 칸마다 ffmpeg 컷 또는 글자 배치 바뀜(screen_change). 경쟁 14편을 같은 함수로 다시 잼(B-samples/screenchange.py):
#   수페TV 3.1→4.2, 경쟁 14편 중앙 4.1(0.7~14.9), 판 위주 9곳 중앙 2.5. 기준 4.2 = 옛 기준의 근거였던 수페 값 그대로(경쟁 중앙보다 높음). CUT_PM은 참고로만 찍는다.
SC_STEP, SC_IOU, SC_CHG = 3.0, 0.5, 0.5
BOARD_MOVE_MAX = 40.0; ADD_GAP = 8.0; ADD_MIN = 0.0015   # 10/19 움직이는 판


def _regions(img):
    h, w = img.shape[:2]
    if h > w:   # 1080×1920 기준 좌표를 실제 크기로
        sx, sy = w / 1080, h / 1920
        R = [(0, 300, 40, 1240), (900, 300, 1080, 1240), (0, 1320, 1080, 1900)]
    else:
        sx, sy = w / 1920, h / 1080
        R = [(0, 240, 90, 850), (1830, 240, 1920, 850), (1000, 866, 1800, 924)]   # 보드(100~1820 × 236~852) 밖: 왼쪽·오른쪽 띠, 보드 아래·자막 위 오른쪽(출처 줄은 왼쪽)
    return [img[int(y0 * sy):int(y1 * sy), int(x0 * sx):int(x1 * sx)] for x0, y0, x1, y1 in R]


def photo_like(reg):
    """사진처럼 색이 섞였나: 16단계로 줄인 색(4096칸) 중 0.3% 넘게 쓰인 칸이 8개 이상. 단색·두 색 띠·검은 그라데이션은 1~5칸, 실사는 8~47칸(10/16 실측)."""
    a = (reg.reshape(-1, 3) // 16).astype(np.int32)
    if len(a) < 50: return False
    c = np.bincount(a[:, 0] * 256 + a[:, 1] * 16 + a[:, 2], minlength=4096) / len(a)
    return bool((c >= 0.003).sum() >= 8)


def frame_bg(img):
    ok = [photo_like(r) for r in _regions(img)]
    return sum(ok) >= 2, ok


def frame_cap(img):
    import safezone
    h, w = img.shape[:2]
    for x0, y0, x1, y1 in safezone.boxes(img):
        cy = (y0 + y1) / 2; cx = (x0 + x1) / 2
        if CAP_BAND[0] <= cy <= CAP_BAND[1] and CAP_CX[0] <= cx <= CAP_CX[1] and (y1 - y0) >= CAP_MIN_H: return True
    return False


def ui_boxes(img, skip_bottom=True, white_only=False):
    """UI 상자(카드·알약·칸) 수 — 852px 폭으로 줄여 윤곽을 찾고, 닫힌 네모 + 안이 한 색인 것만. skip_bottom이면 아래 20%(롱폼 자막 띠)는 뺀다."""
    import cv2
    h0, w0 = img.shape[:2]; W = 852; H = int(round(h0 * W / w0))
    s = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA); g = cv2.cvtColor(s, cv2.COLOR_RGB2GRAY)
    e = cv2.dilate(cv2.Canny(g, 20, 60), np.ones((3, 3), np.uint8))
    cs, _ = cv2.findContours(e, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    out = []
    for c in cs:
        x, y, w, h = cv2.boundingRect(c); fa = w * h / (W * H)
        if fa < 0.004 or fa > 0.7 or w < 40 or h < 16: continue
        if skip_bottom and (y + h / 2) / H > 0.8: continue
        if cv2.contourArea(c) / (w * h) < 0.82: continue
        inner = g[y + 3:y + h - 3, x + 3:x + w - 3]
        if inner.size < 50: continue
        hist = np.bincount(inner.ravel(), minlength=256); m = int(hist.argmax())
        if hist[max(0, m - 8):m + 9].sum() / inner.size < 0.65: continue
        if white_only and (w / W >= WIDE_MAX or m < WHITE_MIN): continue   # B-14: 쇼츠는 흰 판만(넓은 띠·어두운 칸 빼고)
        if any(abs(x - a) < 6 and abs(y - b) < 6 and abs(w - c2) < 10 and abs(h - d) < 10 for a, b, c2, d in out): continue
        out.append((x, y, w, h))
    return len(out)


def small_lines(img):
    """작은 글자 줄 수(글자 상자 높이가 화면 높이 2.4% 미만) — 자막 띠(아래 20%)·맨 위 7%(브랜드 줄) 빼고."""
    import cv2, safezone
    h0, w0 = img.shape[:2]
    s = cv2.resize(img, (w0 // 2, h0 // 2), interpolation=cv2.INTER_AREA) if max(w0, h0) > 1200 else img
    r, _ = safezone._engine()(s[:, :, ::-1].copy(), use_det=True, use_cls=False, use_rec=False)
    H = s.shape[0]; n = 0
    for b in (r or []):
        b = np.array(b, dtype=float); y0, y1 = b[:, 1].min() / H, b[:, 1].max() / H
        if 0.07 <= (y0 + y1) / 2 <= 0.8 and (y1 - y0) < 0.024: n += 1
    return n


def nc_enforced():
    return datetime.date.today().isoformat() >= NC_ENFORCE


def scan(mp4):
    import safezone
    vertical = safezone.is_vertical(mp4)
    if not vertical: return vertical, scan_long(mp4)
    fr = []
    for t, img in safezone.frames(mp4, 1.0):
        b, parts = frame_bg(img)
        c = frame_cap(img) if vertical else None
        fr.append({'t': round(t, 1), 'bg': b, 'parts': parts, 'cap': c, 'box': ui_boxes(img, skip_bottom=False, white_only=True), 'small': small_lines(img)})
    return vertical, fr


# ───────── 롱폼(10/17) ─────────
def flatness(img):
    """426×240으로 줄인 화면 위 80%에서 밝기 기울기 3 미만인 점의 비율. 판(흰 보드·단색)은 높고 실사는 낮다."""
    import cv2
    s = cv2.resize(img, (426, 240), interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(s, cv2.COLOR_RGB2GRAY)[:192].astype(np.float32)
    g = cv2.GaussianBlur(g, (3, 3), 0)
    m = np.hypot(cv2.Sobel(g, cv2.CV_32F, 1, 0), cv2.Sobel(g, cv2.CV_32F, 0, 1))
    return float((m < 3).mean())


def paper_like(img):
    """10/19 종이 결 판(구겨진 종이 바탕)은 기울기가 있어 '평평한 점'이 45% 밑으로 갈 수 있다 → 밝고(위 80% 평균 205↑) 색이 거의 없으면(채도 90분위 45↓) 실사가 아니라 판."""
    import cv2
    s = cv2.resize(img, (426, 240), interpolation=cv2.INTER_AREA)[:192]
    hsv = cv2.cvtColor(s, cv2.COLOR_RGB2HSV)
    if cv2.cvtColor(s, cv2.COLOR_RGB2GRAY).mean() > 205 and np.percentile(hsv[:, :, 1], 90) < 45: return True
    # 12/7 PD: 어두운 테두리 위 종이 판(Pic — 판 PNG를 어두운 바탕 가운데 카드로)은 위 80% 평균이 183 안팎·채도 57(테두리·장 이름표)이라 '실사'로 셌다
    #   → MD-1 실사 82%로 찍힘(실제 24.7%), 판 PNG가 글자 줄 수에서 빠짐. 가운데 카드 칸(x 12~88%·y 8~78%)만 같은 법으로 한 번 더 본다.
    #   실측 md1.mp4: 판 6장 카드 평균 214~232·채도90 3~4 / 실사 9장 63~161·채도90 34~228 — 겹침 없음
    c = s[19:187, 51:375]; hc = cv2.cvtColor(c, cv2.COLOR_RGB2HSV)
    return bool(cv2.cvtColor(c, cv2.COLOR_RGB2GRAY).mean() > 205 and np.percentile(hc[:, :, 1], 90) < 45)


def text_lines(img, boxes=False):
    """(가장 큰 글자 줄 높이 %, 글자 줄 수[, 상자 1920×1080 좌표]) — visual-gap-1017 ocrsize와 같은 법(자막 띠 = 상자 가운데가 아래 20%면 뺀다).
    상자는 B-samples/measure.py 롱폼과 같은 좌표(screen_change에 쓴다)."""
    import cv2, safezone
    s = cv2.resize(cv2.resize(img, (426, 240), interpolation=cv2.INTER_AREA), (852, 480), interpolation=cv2.INTER_CUBIC)
    r, _ = safezone._engine()(s[:, :, ::-1].copy(), use_det=True, use_cls=False, use_rec=False)
    hs, bx = [], []
    for b in (r or []):
        b = np.array(b, dtype=float); y0, y1 = b[:, 1].min() / 480, b[:, 1].max() / 480
        if (y0 + y1) / 2 < 0.80: hs.append(y1 - y0)
        bx.append([round(b[:, 0].min() * 1920 / 852), round(b[:, 1].min() * 1080 / 480), round(b[:, 0].max() * 1920 / 852), round(b[:, 1].max() * 1080 / 480)])
    out = (round(max(hs, default=0) * 100, 2), len(hs))
    return out + (bx,) if boxes else out


def _lines(boxes):
    """낱말 상자를 줄로 합친다(B-samples/analyze.py lines와 같음): 세로 겹침이 작은 쪽 높이 50%↑·가로 틈 글자 높이 1.5배 안이면 한 줄."""
    bs = sorted([list(b) for b in boxes if b[3] - b[1] >= 12], key=lambda b: b[0]); out = []
    for b in bs:
        for L in out:
            ov = min(L[3], b[3]) - max(L[1], b[1]); h = min(L[3] - L[1], b[3] - b[1])
            if ov > 0.5 * h and b[0] - L[2] < 1.5 * max(L[3] - L[1], b[3] - b[1]):
                L[0], L[1], L[2], L[3] = min(L[0], b[0]), min(L[1], b[1]), max(L[2], b[2]), max(L[3], b[3]); break
        else: out.append(b)
    return out


def _iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1])); x = ix * iy
    u = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - x
    return x / u if u > 0 else 0.0


def screen_change(frames, cuts, measured):
    """화면 바뀜(12/19 B-18). frames = [{'t', 'boxes'(1920×1080)}] 3초 간격, cuts = ffmpeg scene 0.3 시각.
    3초 칸마다 ① 컷(1초 안 몰린 것 하나로) 또는 ② 글자 배치 바뀜(줄 상자 — 위 80%·고정 글자 뺌 — 을 앞 칸과 IoU 0.5로 맞춰 안 맞은 게 절반↑,
    한쪽만 2줄↑ 글자면 판↔실사)이 있으면 1. 경쟁 표본(B-samples/screenchange.py)도 이 함수로 잰다. → (분당 바뀜, 분당 ②만, 바뀐 칸 시각)"""
    import collections
    L = [[b for b in _lines(f['boxes']) if (b[1] + b[3]) / 2 < 0.8 * 1080] for f in frames]
    key = lambda b: (round(b[0] / 24), round(b[2] / 24), round(b[1] / 24))
    cnt = collections.Counter(k for ls in L for k in {key(b) for b in ls}); n = len(L) or 1
    fixed = {k for k, c in cnt.items() if c / n >= 0.4}   # 같은 자리 40%↑ = 고정 글자(채널명·로고·띠)
    L = [[b for b in ls if key(b) not in fixed] for ls in L]
    cs = []
    for c in cuts:
        if c < measured and (not cs or c - cs[-1] >= 1.0): cs.append(c)
    ff, lay = set(), set()
    for k in range(1, len(frames)):
        a, b = frames[k - 1]['t'], frames[k]['t']
        if any(a < c <= b for c in cs): ff.add(k)
        P, C = L[k - 1], L[k]
        if not P and not C: continue
        if not P or not C:
            if max(len(P), len(C)) >= 2: lay.add(k)
            continue
        um = sum(1 for x in C if not any(_iou(x, y) >= SC_IOU for y in P)) + sum(1 for y in P if not any(_iou(x, y) >= SC_IOU for x in C))
        if um / (len(C) + len(P)) >= SC_CHG: lay.add(k)
    mins = (measured / 60) or 1
    return round(len(ff | lay) / mins, 2), round(len(lay) / mins, 2), [frames[k]['t'] for k in sorted(ff | lay)]


def cuts(mp4):
    """화면 전체 컷 시각(초) — ffmpeg scene 점수 > SCENE, 320px로 줄여서(visual-gap-1017 proc.scene_ff와 같은 법)."""
    import subprocess, re, imageio_ffmpeg
    r = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-hide_banner', '-i', mp4, '-vf', f"scale=320:-2,select='gt(scene,{SCENE})',metadata=print", '-an', '-f', 'null', '-'],
                       capture_output=True, text=True, encoding='utf-8', errors='replace')
    out = []
    for line in r.stderr.splitlines():
        m = re.search(r'pts_time:([\d.]+)', line)
        if m: out.append(round(float(m.group(1)), 2))
    return sorted(set(out))


def ink(img):
    """바탕과 다른 점(잉크) — 320×180, 가장 흔한 밝기(바탕)에서 40 넘게 벗어나거나 채도 60 넘는 점."""
    import cv2
    s = cv2.resize(img, (320, 180), interpolation=cv2.INTER_AREA)
    g = cv2.cvtColor(s, cv2.COLOR_RGB2GRAY); hsv = cv2.cvtColor(s, cv2.COLOR_RGB2HSV)
    bgv = int(np.bincount(g.ravel(), minlength=256).argmax())
    m = (np.abs(g.astype(np.int16) - bgv) > 40) | (hsv[:, :, 1] > 60)
    return m[39:142, 17:303]   # 보드(100~1820 × 236~852)만 — 자막 띠·제목·출처 줄이 바뀌는 건 요소 추가가 아니다


def added(prev, cur):
    """앞 프레임 잉크를 2점 넓힌 밖에 새로 생긴 잉크 비율(요소 추가). 다가가기·작은 흔들림은 넓힌 칸 안이라 0에 가깝다."""
    import cv2
    if prev is None: return 0.0
    grown = cv2.dilate(prev.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    return float((cur & ~grown).mean())


def scan_long(mp4):
    import safezone
    fr = []; prev = None
    for t, img in safezone.frames(mp4, 1.0):
        fl = flatness(img); pp = paper_like(img); live = fl < FLAT_LIVE and not pp
        sc = abs(t / SC_STEP - round(t / SC_STEP)) < 1e-3   # 3초 칸(0·3·6…): 실사여도 글자 상자를 잰다(screen_change — 경쟁 표본과 같은 법)
        mh, n, bx = (None, None, None) if live and not sc else text_lines(img, boxes=True)
        if live: mh, n = None, None
        cur = ink(img); ad = added(prev, cur); prev = cur
        f = {'t': round(t, 1), 'flat': round(fl, 3), 'paper': pp, 'live': live, 'maxh': mh, 'n': n, 'add': round(ad, 4), 'box': None if live else ui_boxes(img, white_only=True)}   # B-49(11/9): 롱폼도 흰 판만
        if sc: f['bx'] = bx
        fr.append(f)
    return {'frames': fr, 'cuts': cuts(mp4)}


def gfx_props(mp4):
    """영상에 맞는 편 props(json) — out/lev1_ds.mp4 → video/lev1.json, 편 폴더 안 영상 → 그 편 props. 없으면 None."""
    import re
    here = os.path.dirname(os.path.abspath(__file__)); vid = os.path.join(here, 'video'); d = os.path.dirname(os.path.abspath(mp4))
    cands = []
    m = re.match(r'[a-z]+\d+', os.path.basename(mp4).lower())
    if m: cands.append(os.path.join(vid, m.group(0) + '.json'))
    if os.path.exists(os.path.join(d, 'meta.json')): cands.append(os.path.join(vid, os.path.basename(d).replace('-', '').lower() + '.json'))
    for c in cands:
        if os.path.exists(c): return c
    return None


def lines_max_for(mp4):
    """gfx 부품으로만 판을 그린 편이면 LINES_MAX_GFX, 아니면 LINES_MAX."""
    p = gfx_props(mp4)
    if not p: return LINES_MAX
    try:
        sc = json.load(open(p, encoding='utf-8')).get('scenes') or []
        here = os.path.dirname(os.path.abspath(__file__))
        if here not in sys.path: sys.path.insert(0, here)
        import gfxgate
        kinds = {s.get('kind') for s in sc if isinstance(s, dict)}
        return LINES_MAX_GFX if 'gfx' in kinds and not (kinds & gfxgate.OLD_CHART_KINDS) else LINES_MAX
    except Exception: return LINES_MAX


def judge_long(d, lines_max=LINES_MAX):
    fr, cs = d['frames'], d['cuts']
    n = len(fr) or 1; dur = (fr[-1]['t'] + 1) if fr else 0
    for f in fr: f['live'] = f['flat'] < FLAT_LIVE and not f.get('paper')
    live = round(sum(f['live'] for f in fr) / n, 3)
    cpm = round(len(cs) / (dur / 60), 2) if dur else 0
    # 같은 판: 컷과 컷 사이 구간 중 실사 프레임이 절반 미만인 구간의 길이
    # 10/19: 판 안 요소 추가 시각을 컷처럼 세서, 추가 사이(판 시작·끝 포함) 최장 간격이 ADD_GAP 이하면 '움직이는 판' → BOARD_MOVE_MAX까지
    edges = [0.0] + [c for c in cs if 0 < c < dur] + [dur]; runs = []
    for a, b in zip(edges, edges[1:]):
        inside = [f for f in fr if a <= f['t'] < b]
        if inside and sum(f['live'] for f in inside) < len(inside) / 2:
            adds = [f['t'] for f in inside[1:] if f.get('add', 0) >= ADD_MIN]
            marks = [a] + adds + [b]; gap = max(y - x for x, y in zip(marks, marks[1:]))
            lim = BOARD_MOVE_MAX if gap <= ADD_GAP else BOARD_MAX
            runs.append((round(b - a, 1), round(a, 1), lim, len(adds), round(gap, 1)))
    runs.sort(reverse=True)
    over = [r for r in runs if r[0] > r[2]]
    board = [f for f in fr if not f['live'] and f['maxh'] is not None]
    mh = float(np.median([f['maxh'] for f in board])) if board else 0.0
    ln = float(np.median([f['n'] for f in board])) if board else 0.0
    small = [f['t'] for f in board if f['maxh'] < BIG_MIN]; many = [f['t'] for f in board if f['n'] > lines_max]
    why, warn = [], []
    if live < LIVE_MIN: why.append(f'실사 장면 {live:.0%} < {LIVE_MIN:.0%}(관점·사례·비유·장 머리를 TallyBroll·StockShot 꽉 찬 실사로)')
    f3 = [{'t': f['t'], 'boxes': f['bx']} for f in fr if f.get('bx') is not None]
    chg, lay, chg_t = screen_change(f3, cs, dur) if f3 else (cpm, 0.0, [])
    if chg < CHANGE_PM: why.append(f'화면 바뀜 분당 {chg:.1f}회 < {CHANGE_PM:g}회(컷 {cpm:.1f} + 판 바뀜 — 판 위 요소만 바꾸지 말고 판을 넘기거나 판↔실사로)')
    # 12/3 사장님 결정: 같은 화면이 내용상 필요해서 오래 떠 있으면 괜찮다 — 같은 판 길이(20·40초)는 참고로만 찍고 거부 사유에서 뺀다(lfrender U5와 같은 결정)
    if over: warn.append(f'참고 · 같은 판 기준 넘음(움직임 없는 판 {BOARD_MAX:g}초·8초 안 요소 추가 판 {BOARD_MOVE_MAX:g}초) ' + ', '.join(f'{int(r[1] // 60)}:{r[1] % 60:02.0f}~ {r[0]:.0f}초(한도 {r[2]:g}·추가 {r[3]}번·최장 간격 {r[4]:.0f}초)' for r in over[:5]))
    if board and mh < BIG_MIN: why.append(f'판 가장 큰 글자 중앙 {mh:.1f}% < {BIG_MIN:g}%(제목 100px 위 가운데·핵심 숫자 크게)')
    if board and ln > lines_max: why.append(f'판 글자 줄 중앙 {ln:.0f}줄 > {lines_max}줄(판 하나에 말 하나·숫자 둘까지)')
    bx = [f['box'] for f in fr if not f['live'] and f.get('box') is not None]
    box_frac = round(sum(b >= 2 for b in bx) / len(bx), 3) if bx else 0.0
    if box_frac > NC_FRAC:
        m = f'클로드 티 ⑥ 판 프레임 {box_frac:.0%}가 UI 상자 2개↑(흰 둥근 보드·알약 꼬리표·칸 — 종이 위에 바로, no-claude-look-1019)'
        (why if nc_enforced() else warn).append(m + ('' if nc_enforced() else f' [경고 — {NC_ENFORCE}부터 거부]'))
    s = {'live_frac': round(live, 3), 'cuts_pm': round(cpm, 2), 'change_pm': chg, 'layout_pm': lay, 'board_max_s': runs[0][0] if runs else 0, 'big_med': round(mh, 2), 'lines_med': ln,
         'small_t': small[:12], 'many_t': many[:12], 'board_over': over[:12], 'board_runs': runs[:12], 'dur': dur, 'box_frac': box_frac, 'warn': warn, 'lines_max': lines_max}
    return not why, why, s


def judge(vertical, fr, lines_max=LINES_MAX):
    if not vertical: return judge_long(fr, lines_max)
    n = len(fr) or 1
    bg_ok = sum(f['bg'] for f in fr) / n
    run = best = 0
    for f in fr:
        run = run + 1 if not f['bg'] else 0; best = max(best, run)
    why = []
    if bg_ok < BG_FRAC: why.append(f'배경 실사 프레임 {bg_ok:.0%} < {BG_FRAC:.0%}')
    if best > BG_RUN: why.append(f'배경 없는 화면 {best}초 연속(기준 {BG_RUN}초 이하)')
    cap = None
    if vertical:
        cap = sum(bool(f['cap']) for f in fr) / n
        if cap < CAP_FRAC: why.append(f'자막 기준(띠 y {CAP_BAND[0]}~{CAP_BAND[1]}·상자 높이 {CAP_MIN_H}px 이상) 프레임 {cap:.0%} < {CAP_FRAC:.0%}')
    bad = [f['t'] for f in fr if not f['bg']][:12]
    box_frac = round(sum((f.get('box') or 0) >= 1 for f in fr) / n, 3); small_frac = round(sum((f.get('small') or 0) >= 3 for f in fr) / n, 3)
    warn = []
    if box_frac > NC_FRAC:
        m = f'클로드 티 ⑥ 프레임 {box_frac:.0%}에 흰 판(사장님 10/19 "쇼츠도 칸 뺀다" — 실사 위 큰 글자로, B-14)'
        # 12/3 사장님 결정: 근거 없는 숫자로 거부 안 함. 30%는 10/19 3db4949에서 '경쟁 쇼츠 10편 흰 판 0'으로 정했는데
        # 그 근거는 틀렸고(B-14: 경쟁 25편 중 흰 판 4편) 30% 자체를 잰 자료가 없다 → 쇼츠 ⑥은 참고(경고)로만 남긴다.
        warn.append(m + ' [참고 — 근거 없는 30%라 거부 안 함, 12/3]')
    if small_frac > NC_FRAC: warn.append(f'클로드 티 ⑦ 프레임 {small_frac:.0%}에 작은 글자 3줄↑(칸 이름·설명은 말로) [경고]')
    return not why, why, {'bg_frac': round(bg_ok, 3), 'bg_run': best, 'cap_frac': None if cap is None else round(cap, 3), 'bg_fail_t': bad, 'box_frac': box_frac, 'small_frac': small_frac, 'warn': warn}


def gate(mp4, quiet=False):
    st = os.stat(mp4); lm = lines_max_for(mp4); key = {'size': st.st_size, 'mtime': int(st.st_mtime), 'std': VERSION, 'lines_max': lm}
    cp = mp4 + '.bgcheck.json'
    o = None
    if os.path.exists(cp):
        try:
            o = json.load(open(cp, encoding='utf-8'))
            if o.get('key') != key: o = None
        except Exception: o = None
    if o is None:
        vertical, fr = scan(mp4)
        ok, why, s = judge(vertical, fr, lm)
        o = {'key': key, 'ok': ok, 'why': why, 'sum': s, 'frames': fr}
        json.dump(o, open(cp, 'w', encoding='utf-8'), ensure_ascii=False)
    s = o['sum']
    if 'live_frac' in s:   # 롱폼(10/17 기준)
        msg = (f"롱폼 화면 관문 {'통과' if o['ok'] else '걸림'}: 실사 {s['live_frac']:.0%}(≥{LIVE_MIN:.0%}) · 화면 바뀜 분당 {s.get('change_pm', s['cuts_pm']):.1f}(≥{CHANGE_PM:g}, 컷만 {s['cuts_pm']:.1f}) · "
               f"같은 판 최장 {s['board_max_s']:.0f}초(정지 ≤{BOARD_MAX:g}·추가 판 ≤{BOARD_MOVE_MAX:g}, 넘음 {len(s.get('board_over', []))} — 12/3 사장님 결정으로 참고만) · 판 큰 글자 {s['big_med']:.1f}%(≥{BIG_MIN:g}) · 판 글자 줄 {s['lines_med']:.0f}(≤{s.get('lines_max', LINES_MAX)})" +
               ('' if o['ok'] else ' — ' + ' · '.join(o['why'])) + (' · ' + ' · '.join(s['warn']) if s.get('warn') else ''))
        return o['ok'], msg
    msg = (f"디자인 관문 {'통과' if o['ok'] else '걸림'}: 배경 실사 {s['bg_frac']:.0%}(연속 없음 최장 {s['bg_run']}초)" +
           (f" · 자막 기준 {s['cap_frac']:.0%}" if s.get('cap_frac') is not None else '') + ('' if o['ok'] else ' — ' + ' · '.join(o['why']) + (f" · 배경 없는 초 {s['bg_fail_t']}" if s['bg_fail_t'] else '')) +
           (' · ' + ' · '.join(s['warn']) if s.get('warn') else ''))
    return o['ok'], msg


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    bad = 0
    for p in sys.argv[1:]:
        ok, msg = gate(p); print(os.path.basename(p), msg); bad += not ok
    sys.exit(1 if bad else 0)
