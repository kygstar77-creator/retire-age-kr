# 12/19 LEV-1 판 글자 새 기준(제목 103·나머지 54px) 고친 뒤 스틸 시트 — 위: 화면(1920 → 560) · 아래: 휴대폰 크기(가로 400px)
#   스틸: check/minsize1219/stills (renderlock → video/gfx_stills.mjs, GfxS 기본 크기) · 수치: bgcheck 판 잣대(B-20 큰 글자 ≥9%, B-21 gfx 판 줄 ≤14, 관문은 중앙값)
import os, sys, glob, json
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..', '..'))
sys.path.insert(0, WORK); sys.path.insert(0, os.path.join(WORK, 'research', 'design_1218', 'minsize_1219'))
from PIL import Image, ImageDraw, ImageFont
from minsize_sheet import measure
VID = os.path.join(WORK, 'video')
F = lambda s, b=True: ImageFont.truetype(os.path.join(VID, 'public', 'fonts', 'pd700.ttf' if b else 'pd500.ttf'), s)
NOTE = {2: '눈금 3개 · 두 줄 제목', 3: "눈금 3개 · 끝 이름표 '지수'", 5: "칸 3개 · 제목 '9% 손실이 난다'", 6: "칸 4개 · '+10%'는 부제로",
        8: '비용 판 ① 막대(16줄)', 9: '비용 판 ② 1년 비용(17~20줄)', 11: "눈금 3개 · 제목 '13.8배가 됐다'", 15: '2000년 고점 ① 지수(32·33줄)',
        16: '2000년 고점 ② QLD(34줄)', 17: '2000년 고점 ③ TQQQ(35~37줄)', 19: '두 줄 제목', 20: '눈금 3개', 21: '이름 말 꼴(2000년 3월 고점)',
        24: "한 문장 판 '지나간 날짜의 비율일 뿐'", 25: '눈금 3개 · 부제 한 줄', 26: '판 23 ① 닷컴·금융위기', 27: '판 23 ② 2010년 뒤',
        28: '눈금 3개 · 부제 한 줄', 30: "3줄 · '1억 원'은 부제 둘째 줄", 31: '눈금 3개', 33: '눈금 3개', 34: "값 'TQQQ가 QLD의 2.72배'",
        37: '규정 판 ①(76~79줄)', 38: '규정 판 ②(80~82줄)', 39: '3천만 원 판 ①(83~85줄)', 40: '3천만 원 판 ②(86~88줄)',
        42: "제목 '언제 샀느냐에 따라 결과가 크게 달랐다'", 45: '두 줄 제목 · 값 줄임'}
P = sorted(glob.glob(os.path.join(HERE, 'stills', 's*_f*.png')))
CW, CH, PW, PH, G, COLS = 560, 315, 400, 225, 30, 4
rowh = 44 + CH + 12 + PH + 20; rows = (len(P) + COLS - 1) // COLS
W = G + (CW + G) * COLS; H = 190 + rowh * rows + 40
im = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(im)
dr.text((G, 24), f'LEV-1 판 {len(P)}장 — 글자 새 기준(제목 103px · 나머지 54px 이상) 고친 뒤', font=F(40), fill='#1a1a1a')
dr.text((G, 80), '위: 화면(1920 → 560) · 아래: 휴대폰 크기(가로 400px) · 옆 숫자: bgcheck 판 잣대(큰 글자 ≥9% · 줄 ≤14, gfx 판 B-21 12/19 — 관문은 판 전체 중앙값) · 손품 화면·장 띠는 디자인 담당(이 시트에 없음)', font=F(22, False), fill='#5c5c5c')
dr.text((G, 114), 'gfxgate LEV-1 판 부분 0건 · 숫자 대조 불일치 0 · 사장님 금지 말 0 · 사람말 대조 남은 3건은 오탐(편집 승인 대기) · 판 번호 = 새 장면 번호(48장면) · 대사 줄은 녹음 전 어림', font=F(22, False), fill='#5c5c5c')
bad = []
for k, p in enumerate(P):
    r, c = divmod(k, COLS); x = G + c * (CW + G); y = 190 + r * rowh
    n = int(os.path.basename(p)[1:3]); m = measure(p)
    dr.text((x, y), f'판 {n} · {NOTE.get(n, "")}', font=F(24), fill='#1a1a1a')
    src = Image.open(p).convert('RGB')
    im.paste(src.resize((CW, CH), Image.LANCZOS), (x, y + 44)); dr.rectangle([x, y + 44, x + CW - 1, y + 44 + CH - 1], outline='#b4b4b4')
    py = y + 44 + CH + 12
    im.paste(src.resize((PW, PH), Image.LANCZOS), (x, py)); dr.rectangle([x, py, x + PW - 1, py + PH - 1], outline='#b4b4b4')
    okb, okl = m['maxh'] >= 9, m['lines'] <= 14
    dr.text((x + PW + 12, py + 4), f"큰 글자\n{m['maxh']:.1f}%", font=F(22), fill='#1a1a1a' if okb else '#f04452')
    dr.text((x + PW + 12, py + 70), f"줄 {m['lines']}", font=F(22), fill='#1a1a1a' if okl else '#f04452')
    dr.text((x + PW + 12, py + 104), '자막 띠\n' + ('침범 없음' if not m['cap'] else f"{m['cap']}개"), font=F(18, False), fill='#5c5c5c' if not m['cap'] else '#f04452')
    if not (okb and okl) or m['cap']: bad.append((n, m))
import statistics as _st
MS = [measure(p) for p in P]; med = (round(_st.median(m['maxh'] for m in MS), 2), _st.median(m['lines'] for m in MS))
dr.text((G, 148), f'이 {len(P)}장 중앙값: 큰 글자 {med[0]}%(≥9) · 줄 {med[1]}(≤14)', font=F(22), fill='#1a1a1a')
out = os.path.join(HERE, 'lev1_boards_54px_sheet.png'); im.save(out, optimize=True)
print('중앙값', med)
json.dump({os.path.basename(p): measure(p) for p in P}, open(os.path.join(HERE, 'measure.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('시트', out, im.size, '· 걸린 판', bad)
