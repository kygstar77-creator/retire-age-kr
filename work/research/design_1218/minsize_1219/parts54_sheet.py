# 판 밖 부품 54px 시트(12/19, 코디 4번 지시) — 바뀐 부품마다 스틸 한 장 + 휴대폰 크기(세로 재생 창 가로 393pt) 같이.
#   py -3.12 parts54_sheet.py <스틸 폴더>   → parts54_sheet.png
#   왼쪽: 1920 프레임을 960으로 줄인 것 · 오른쪽: 휴대폰 세로에서 영상이 실제로 보이는 크기(393×221, 54px → 11pt)
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'stills54')
FONT = 'C:/Windows/Fonts/malgunbd.ttf'
ROWS = [   # (파일, 부품, 무엇이 바뀌었나)
    ('BD1_26_30.png', 'bd1s/Sonpum 1쪽', '정보 칸 716→840px, 세 쪽으로 나눔(단지 정보) · 지도 라벨 54 · 타일 글자 끔'),
    ('BD1_31_95.png', 'bd1s/Sonpum 그래프 쪽', '눈금·연도·가격 이름표 54'),
    ('BD1_35_90.png', 'bd1s/Sonpum 거래 쪽', '면적별 거래·최근 거래 54'),
    ('BD1_9_97.png', 'bd1s/Tour', '구역 이름 54 · 색 설명 54(두 줄) · 끝 화면 꼬리표 뺌 · 타일 글자 끔'),
    ('BD1_6_90.png', 'motion/DongMap', '칸 가로로 넓힘 · 동 이름 54 · 칸 안 숫자 54↑'),
    ('H2_80_60.png', 'motion/TallyFrame 부제', '부제 30→54(옛 편 H-2 장면 80)'),
    ('BD1_9_50.png', 'parts/map 칩 · 장 띠', '지도 칩 52→54 · 장 띠 20→54, 장 이름만'),
    ('BD1_3_70.png', '장 카드(ask)', '질문 84→120 — 판 제목 103보다 크게'),
    ('LEV1_11_20.png', 'lev1kit LSonpum 1쪽', '종목 머리 + 상장 이후 그래프'),
    ('LEV1_11_45.png', 'lev1kit LSonpum 2쪽', '고점 대비 그래프 + 사실 넷'),
    ('LEV1_11_90.png', 'lev1kit LSonpum 3쪽', '기간별 수익률 표'),
]
BIG, PH = (960, 540), (393, 221)
f1, f2 = ImageFont.truetype(FONT, 30), ImageFont.truetype(FONT, 22)
rows = [r for r in ROWS if os.path.exists(os.path.join(SRC, r[0]))]
H = 70 + len(rows) * (66 + BIG[1] + 34)
sheet = Image.new('RGB', (BIG[0] + PH[0] + 90, H), '#ffffff'); dr = ImageDraw.Draw(sheet)
dr.text((30, 20), '판 밖 부품 54px — 왼쪽 프레임 축소 · 오른쪽 휴대폰 세로 화면 실제 크기(가로 393pt)', font=f1, fill='#18191d')
y = 70
for fn, name, what in rows:
    im = Image.open(os.path.join(SRC, fn)).convert('RGB')
    dr.text((30, y), f'{name} — {what}', font=f1, fill='#18191d'); dr.text((30, y + 36), fn, font=f2, fill='#8a909b')
    sheet.paste(im.resize(BIG, Image.LANCZOS), (30, y + 66))
    ph = im.resize(PH, Image.LANCZOS); x = BIG[0] + 60
    dr.rectangle([x - 6, y + 60, x + PH[0] + 6, y + 66 + PH[1] + 6], outline='#18191d', width=3)
    sheet.paste(ph, (x, y + 66)); dr.text((x, y + 66 + PH[1] + 14), '휴대폰 세로 393pt', font=f2, fill='#8a909b')
    y += 66 + BIG[1] + 34
sheet = sheet.crop((0, 0, sheet.width, y + 20))
out = os.path.join(HERE, 'parts54_sheet.png'); sheet.save(out, optimize=True); print('저장', out, sheet.size)
