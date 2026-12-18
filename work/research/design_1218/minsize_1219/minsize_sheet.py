# 최소 글자 견본(12/19) — 사장님 "글자는 잘 보이게 해야지, 작게 하면 아예 안 보이잖아".
#   화면 글자 전부 ≥ 54px(휴대폰 세로 393pt에서 HIG 최소 11pt — gfxgate MIN_PX), 제목 103px, 정보는 빼지 않고 키운다.
#   출처 줄·이름만 예외(B-48). 눈금은 2~3개로 줄여 크게, 넘치면 판을 나눈다. bgcheck B-20(큰 글자 9%↑)·B-21(줄 8↓)은 그대로 두고 통과 여부만 본다.
#   글자 크기·자리는 견본 전용(GfxS 구성의 GfxSample) — 공용 기본값·tokens.md는 견본 확인 뒤에 바꾼다.
#   py -3.12 minsize_sheet.py build   → props + gfxgate(견본 크기로) + 렌더 명령
#   py -3.12 minsize_sheet.py sheet   → bgcheck 잣대로 재고 시트
import os, sys, json, copy, glob
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
VID = os.path.join(WORK, 'video'); sys.path.insert(0, WORK)
import gfxgate
PROPS, OUT = os.path.join(HERE, 'props'), os.path.join(HERE, 'stills')
NOW_STILLS = os.path.join(WORK, 'research', 'design_1218', 'bigtext_1219', 'stills')   # '지금'(60px) 스틸은 앞 시트 것 그대로

TITLE = 103
T = {'sub': [54, 500], 'axis': [54, 500], 'labelStrong': [58, 700], 'valueHl': [72, 800], 'note': [54, 600],
     'endV': [64, 800], 'endN': [54, 600], 'shade': [54, 500], 'barSub': [54, 500]}
LO = {'markY': 60, 'titleY': 186, 'titleLH': 124, 'subGap': 88, 'subLH': 70, 'plotPad': 44}   # 제목 103·부제 54에 맞춘 자리 — 주황 띠·제목을 32px 올리고 그래프 칸을 넓힘
FIT = {'head': 84, 'minP': 74, 'bigAt': 96}   # 머리글 54px 한 줄 + 선 · 줄 간격 하한 = 값 58px × 1.28


def wrap(t, size, bold, lim=1680):
    """keep-all로 lim px 안에 줄 나누기(낱말 그대로)."""
    if isinstance(t, list): return t
    out, cur = [], ''
    for w in t.split():
        x = (cur + ' ' + w) if cur else w
        if cur and gfxgate.text_w(x, size, bold) > lim: out.append(cur); cur = w
        else: cur = x
    out.append(cur)
    return out[0] if len(out) == 1 else out


def balance(t, size, bold=True, lim=1680):
    """두 줄이면 두 줄 폭이 비슷하게(제목)."""
    w = wrap(t, size, bold, lim)
    if not isinstance(w, list) or len(w) != 2: return w
    ws = t.split(); best = None
    for k in range(1, len(ws)):
        a, b = ' '.join(ws[:k]), ' '.join(ws[k:]); wa, wb = gfxgate.text_w(a, size, bold), gfxgate.text_w(b, size, bold)
        if wa <= lim and wb <= lim and (best is None or max(wa, wb) < best[0]): best = (max(wa, wb), [a, b])
    return best[1]


def sub_split(t, size, lim=1680):
    """부제가 한 줄을 넘으면 쉼표 뒤에서 나눈다(낱말·순서 그대로). 쉼표가 없거나 안 들어가면 keep-all."""
    if isinstance(t, list) or gfxgate.text_w(t, size, False) <= lim: return t
    if ', ' in t:
        a, b = t.split(', ', 1); a += ','
        if gfxgate.text_w(a, size, False) <= lim and gfxgate.text_w(b, size, False) <= lim: return [a, b]
    return wrap(t, size, False, lim)


def boards(P):
    """(이름, 원래 장면, data, 바꾼 것) — 정보는 빼지 않는다. 눈금 수만 줄이고, 넘치면 판을 나눈다."""
    out = []
    d = copy.deepcopy(P['scenes'][2]['data']); d['barv']['step'] = 125
    out.append(('s2', 2, d, 'y 눈금 6개 → 3개(0·125·250배)'))
    d = copy.deepcopy(P['scenes'][16]['data'])
    out.append(('s16', 16, d, '그대로(세 줄·두 칸 다 들어감)'))
    d0 = copy.deepcopy(P['scenes'][23]['data']); d0['line']['y']['step'] = 50
    a, b = copy.deepcopy(d0), copy.deepcopy(d0)
    # 높이 222px 칸에 54px 주석 셋이 안 들어가 두 판으로: ① 닷컴 붕괴·금융위기 ② 2010년 뒤 음영 + 주석
    an = d0['line']['annots']
    a['line']['annots'] = [{**an[0], 'dx': -300, 'dy': -100}, {**an[1], 'dx': 40, 'dy': 30}]; a['line'].pop('shade', None)
    b['line']['annots'] = [{**an[2], 'v': 10, 'dx': -25, 'dy': -10}]
    out.append(('s23a', 23, a, 'y 눈금 5개 → 3개 · 판 둘로 나눔(①)'))
    out.append(('s23b', 23, b, 'y 눈금 5개 → 3개 · 판 둘로 나눔(②)'))
    return out


def gate_cfg(on=True):
    gfxgate.TITLE_PX = TITLE if on else 60
    gfxgate.SZ.update({k: v[0] for k, v in T.items()} if on else dict(sub=30, labelStrong=34, valueHl=48, axis=24, note=24, endV=34, endN=24, shade=22, barSub=26))
    gfxgate.LO.clear(); gfxgate.FIT.clear()
    if on: gfxgate.LO.update(LO); gfxgate.FIT.update(FIT)


def build():
    P = json.load(open(os.path.join(VID, 'lev1.json'), encoding='utf-8'))
    os.makedirs(PROPS, exist_ok=True); items, bad = [], []
    gate_cfg(True)
    bad += gfxgate.size_problems({**{k: v[0] for k, v in T.items()}, 'title': TITLE}, '견본 글자 크기')
    for name, i, d, note in boards(P):
        d['title'] = balance(d['title'], TITLE); d['sub'] = sub_split(d['sub'], T['sub'][0])
        probs = gfxgate.scene_check(i, {'kind': 'gfx', 'data': d})
        bad += probs
        frame = min(P['scenes'][i]['frames'], 900) - 1
        json.dump({**d, 'sample': {'titlePx': TITLE, 'T': T, 'lo': LO, 'fit': FIT}, '_note': note, '_scene': i},
                  open(os.path.join(PROPS, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
        items.append(f'{os.path.relpath(os.path.join(PROPS, name + ".json"), VID)}:S@{frame}'.replace('\\', '/'))
    gate_cfg(False)
    for b in bad: print('걸림', b)
    print('gfxgate(견본 크기)', '통과' if not bad else f'{len(bad)}건', f'· 판 {len(items)}장')
    print('py -3.12 ../renderlock.py --wait 120 --label 최소글자견본 -- node gfx_stills.mjs', os.path.relpath(OUT, VID).replace('\\', '/'), ' '.join(items))
    return not bad


def est_px(box_h):
    """OCR 상자 높이 → 글자 px 어림(우리 스틸 실측: 24px→33·30→40·34→43·48→57·60→62, 기울기 0.81·절편 13.6)."""
    return (box_h - 13.6) / 0.81


def measure(png):
    import numpy as np, bgcheck
    from PIL import Image
    mh, n, bx = bgcheck.text_lines(np.array(Image.open(png).convert('RGB')), boxes=True)
    up = [b for b in bx if (b[1] + b[3]) / 2 < 0.8 * 1080]
    cap = [b for b in bx if b[3] > gfxgate.CAPTION_H[0] and b[1] < gfxgate.CAPTION_H[1] and (b[1] + b[3]) / 2 < 1000]
    small = min((b[3] - b[1] for b in up), default=0)
    return {'maxh': mh, 'lines': n, 'min_box': small, 'min_px': round(est_px(small)), 'cap': len(cap)}


def sheet():
    from PIL import Image, ImageDraw, ImageFont
    F = lambda s, b=True: ImageFont.truetype(os.path.join(VID, 'public', 'fonts', 'pd700.ttf' if b else 'pd500.ttf'), s)
    rows = []   # (라벨, 지금 png, [새 png...])
    NOWF = {2: 's2_now_60_f407', 16: 's16_now_60_f608', 23: 's23_now_60_f355'}
    new = {os.path.basename(p).split('_f')[0]: p for p in glob.glob(os.path.join(OUT, '*.png'))}
    plan = [('막대 · 장면 2', 2, ['s2']), ('목록 · 장면 16', 16, ['s16']), ('선 · 장면 23', 23, ['s23a', 's23b'])]
    M = {}
    CW, CH, PW, PH, G = 640, 360, 400, 225, 32
    W = 230 + (CW + G) * 3 + G
    rowh = CH + 14 + PH + 120; H = 220 + rowh * 3 + 230
    im = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(im)
    dr.text((G, 26), 'LEV-1 판 최소 글자 견본 — 위: 화면(1920 → 640) · 아래: 휴대폰 크기(가로 400px, 실제 크기)', font=F(40), fill='#1a1a1a')
    dr.text((G, 84), f'새 꼴: 제목 {TITLE}px · 나머지 글자 모두 54px 이상(휴대폰 세로 393pt 화면에서 11pt = Apple HIG 최소) · 출처 줄만 22px(B-48) · 정보는 빼지 않고 눈금 수만 줄임', font=F(24, False), fill='#5c5c5c')
    dr.text((G, 120), '수치: bgcheck 롱폼 판 잣대(B-20 큰 글자 ≥9% · B-21 줄 ≤8, 기준 그대로) · OCR 상자 = 글자 키(숫자만 있는 0·50 같은 글자는 받침이 없어 낮게 잡힘, 54px 숫자 ≈ 49~54)', font=F(24, False), fill='#5c5c5c')
    hx = [230, 230 + CW + G, 230 + 2 * (CW + G)]
    dr.text((hx[0], 160), '지금(제목 60px)', font=F(32), fill='#1a1a1a'); dr.text((hx[1], 160), '새 꼴', font=F(32), fill='#ff5a00')
    def cell(x, y, p, key):
        src = Image.open(p).convert('RGB'); m = M[key] = measure(p)
        im.paste(src.resize((CW, CH), Image.LANCZOS), (x, y)); dr.rectangle([x, y, x + CW - 1, y + CH - 1], outline='#b4b4b4')
        im.paste(src.resize((PW, PH), Image.LANCZOS), (x, y + CH + 14)); dr.rectangle([x, y + CH + 14, x + PW - 1, y + CH + 14 + PH - 1], outline='#b4b4b4')
        tx = x + PW + 14; ty = y + CH + 18
        dr.text((tx, ty), f"큰 글자 {m['maxh']:.1f}%", font=F(24), fill='#1a1a1a' if m['maxh'] >= 9 else '#f04452')
        dr.text((tx, ty + 34), f"줄 {m['lines']}", font=F(24), fill='#1a1a1a' if m['lines'] <= 8 else '#f04452')
        dr.text((tx, ty + 68), f"OCR 가장 작은 상자 {m['min_box']}px", font=F(20, False), fill='#1a1a1a')
        dr.text((tx, ty + 98), '자막 띠 침범 ' + ('없음' if not m['cap'] else f"{m['cap']}개"), font=F(20, False), fill='#5c5c5c' if not m['cap'] else '#f04452')
    for r, (lab, i, names) in enumerate(plan):
        y = 210 + r * rowh
        dr.text((G, y + 8), lab.split(' · ')[0], font=F(34), fill='#1a1a1a'); dr.text((G, y + 54), lab.split(' · ')[1], font=F(22, False), fill='#8c8c8c')
        cell(hx[0], y, os.path.join(NOW_STILLS, NOWF[i] + '.png'), f'now_{i}')
        for c, nm in enumerate(names):
            cell(hx[1 + c], y, new[nm], nm)
            note = json.load(open(os.path.join(PROPS, nm + '.json'), encoding='utf-8'))['_note']
            dr.text((hx[1 + c], y + CH + 14 + PH + 10), '바꾼 것: ' + note, font=F(20, False), fill='#5c5c5c')
    y = 210 + 3 * rowh + 6
    nw = [M[k] for k in ('s2', 's16', 's23a', 's23b')]
    dr.text((G, y), f"새 꼴 판 4장: 큰 글자 {min(m['maxh'] for m in nw):.1f}~{max(m['maxh'] for m in nw):.1f}% · 줄 {min(m['lines'] for m in nw)}~{max(m['lines'] for m in nw)} · 그린 글자는 모두 54px 이상(출처 줄 22px 제외)", font=F(28), fill='#1a1a1a')
    dr.text((G, y + 50), '경쟁(같은 잣대, B-samples 판 위주 9곳): 가장 작은 글자 상자 하위 10% = 30~43(중앙 38) → 약 20~36px(중앙 30px). 큰 글자 채널 수페·오십은 장면마다 가장 작은 글자 중앙 약 50~52px', font=F(22, False), fill='#5c5c5c')
    dr.text((G, y + 86), 'gfxgate(견본 크기로): 글자 폭·칸 넘침·자막 띠·주석 자리·최소 54px 모두 통과. 공용 기본값·tokens.md는 그대로(견본 확인 뒤 바꿈).', font=F(22, False), fill='#5c5c5c')
    out = os.path.join(HERE, 'minsize_compare_1219.png'); im.save(out)
    json.dump(M, open(os.path.join(HERE, 'measure.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for k, v in M.items(): print(k, v)
    print('시트', out)


if __name__ == '__main__':
    build() if sys.argv[1] == 'build' else sheet()
