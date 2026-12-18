# 큰 글자 비교 시트(12/19) — 사장님이 고르실 견본. B-20(판 큰 글자 9%↑)·B-21(줄 8↓)이 12/18 보도 꼴(제목 60px)과 부딪힘.
#   LEV-1 판 3장(막대 2·목록 16·선 23) × 세 안:
#     지금  = 제목 60px, 데이터 그대로
#     중간안 = 판 위주 경쟁 중앙 6.9%(B-samples, 같은 잣대)를 맞추는 제목 크기, 줄 수 그대로
#     큰 안  = 9%를 맞추는 제목 크기, 판마다 8줄↓(눈금 글자·표 칸·주석을 덜어 냄)
#   제목 크기만 견본 전용 GfxS 구성(preview Root, GfxSample 문맥)으로 바꾼다 — 편 props·공용 기본값은 그대로.
#   py -3.12 bigtext_sheet.py build [중간 후보,...] [큰 후보,...]   # props 만들고 gfxgate(TITLE_PX 바꿔) 검사
#   (renderlock) node gfx_stills.mjs <out> <props>:S@<frame> ...       # build가 명령을 찍는다
#   py -3.12 bigtext_sheet.py sheet                                  # bgcheck 잣대로 재고 크기 고르고 시트
import os, sys, json, copy, glob
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
VID = os.path.join(WORK, 'video'); sys.path.insert(0, WORK)
import gfxgate
PROPS, OUT = os.path.join(HERE, 'props'), os.path.join(HERE, 'stills')
SCENES = {2: '막대', 16: '목록', 23: '선'}
MID_T, BIG_T = 6.9, 9.0   # registry B-20: 판 위주 경쟁 9곳 중앙 6.9% · 현재 기준 9%


def big_data(i, d):
    """큰 안: 판마다 8줄 이하(bgcheck 줄 = 글자 상자, 화면 위 80%). 뺀 것은 DROP에 적어 시트에 쓴다."""
    d = copy.deepcopy(d)
    if i == 2:   # 제목1·부제1·이름3·값3 = 8 — y 눈금 글자 6개를 뺀다(값이 막대 위에 바로 있음)
        return d, True, 'y 눈금 글자 6개 뺌'
    if i == 16:  # 제목2·부제1·머리1·(이름+값)2 = 8 — QLD 줄과 '가장 낮을 때' 칸을 뺀다(제목이 TQQQ·QQQ 대조)
        L = d['list']; L['head'] = [L['head'][1]]
        L['rows'] = [{**r, 'value': r['value'][1], 'hl': True if r.get('hl') is not None else None} for r in L['rows'] if r['name'] != 'QLD']
        for r in L['rows']:
            if r['hl'] is None: del r['hl']
        return d, False, "QLD 줄·'가장 낮을 때' 칸 뺌"
    if i == 23:  # 제목2·부제1·x 눈금3·주석2 = 8 — y 눈금 글자·x 눈금 1개·셋째 주석을 뺀다
        ln = d['line']; ln['x']['ticks'] = [k for k in ln['x']['ticks'] if k['label'] != '1990']
        ln['annots'] = ln['annots'][:2]
        return d, True, 'y 눈금 글자 5개·x 눈금 1개·주석 1개 뺌'
    raise KeyError(i)


def split_title(t, px):
    """제목이 1680px 한 줄을 넘으면 띄어쓰기에서 두 줄로(낱말은 그대로). gfxgate.wrap_n과 같은 keep-all."""
    if isinstance(t, list) or gfxgate.wrap_n(t, px, 1680) == 1: return t
    ws = t.split(); best = None
    for k in range(1, len(ws)):
        a, b = ' '.join(ws[:k]), ' '.join(ws[k:])
        wa, wb = gfxgate.text_w(a, px), gfxgate.text_w(b, px)
        if wa <= 1680 and wb <= 1680 and (best is None or max(wa, wb) < best[0]): best = (max(wa, wb), [a, b])
    return best[1] if best else t


def build(mids, bigs):
    P = json.load(open(os.path.join(VID, 'lev1.json'), encoding='utf-8'))
    os.makedirs(PROPS, exist_ok=True); items, bad = [], []
    for i in SCENES:
        s = P['scenes'][i]; frame = min(s['frames'], 900) - 1
        for plan, sizes in (('now', [60]), ('mid', mids), ('big', bigs)):
            for px in sizes:
                d, noaxis, drop = (big_data(i, s['data']) if plan == 'big' else (copy.deepcopy(s['data']), False, ''))
                d['title'] = split_title(d['title'], px)
                gfxgate.TITLE_PX = px
                probs = gfxgate.scene_check(i, {'kind': 'gfx', 'data': d}); gfxgate.TITLE_PX = 60
                if probs: bad.append((plan, px, i, probs))
                name = f's{i}_{plan}_{px}'
                json.dump({**d, 'sample': {'titlePx': px, 'noAxis': noaxis}, '_drop': drop}, open(os.path.join(PROPS, name + '.json'), 'w', encoding='utf-8'), ensure_ascii=False)
                items.append(f'{os.path.relpath(os.path.join(PROPS, name + ".json"), VID)}:S@{frame}'.replace('\\', '/'))
    for b in bad: print('관문 걸림', b)
    print('gfxgate', '통과' if not bad else f'{len(bad)}건 걸림', f'· 견본 {len(items)}장')
    print('cd video && py -3.12 ../renderlock.py --wait 40 --label bigtext견본 -- node gfx_stills.mjs',
          os.path.relpath(OUT, VID).replace('\\', '/'), ' '.join(items))


def measure(png):
    """bgcheck 롱폼 판 잣대 그대로(text_lines): 가장 큰 글자 줄 높이 %, 글자 줄 수 + 자막 띠(y 862~962) 걸친 상자."""
    import numpy as np, bgcheck
    from PIL import Image
    img = np.array(Image.open(png).convert('RGB'))   # cv2.imread는 한글 경로를 못 읽음
    mh, n, bx = bgcheck.text_lines(img, boxes=True)
    cap = [b for b in bx if b[3] > gfxgate.CAPTION_H[0] and b[1] < gfxgate.CAPTION_H[1] and (b[1] + b[3]) / 2 < 1000]
    return mh, n, cap


def sheet():
    from PIL import Image, ImageDraw, ImageFont
    import statistics as st
    F = lambda s, b=True: ImageFont.truetype(os.path.join(VID, 'public', 'fonts', 'pd700.ttf' if b else 'pd500.ttf'), s)
    M = {}
    P0 = {i: json.load(open(os.path.join(VID, 'lev1.json'), encoding='utf-8'))['scenes'][i]['data']['title'] for i in SCENES}
    for p in sorted(glob.glob(os.path.join(OUT, 's*_f*.png'))):
        b = os.path.basename(p).split('_'); i, plan, px = int(b[0][1:]), b[1], int(b[2])
        M[(i, plan, px)] = measure(p) + (p,)
    # 크기 고르기: 세 판 큰 글자 중앙이 목표 이상인 가장 작은 크기(목표보다 느슨하게 두지 않음)
    pick = {'now': 60}
    for plan, tgt in (('mid', MID_T), ('big', BIG_T)):
        cand = sorted({px for (_, pl, px) in M if pl == plan})
        meds = {px: st.median(M[(i, plan, px)][0] for i in SCENES) for px in cand}
        print(plan, {px: round(v, 2) for px, v in meds.items()})
        ok = [px for px in cand if meds[px] >= tgt]
        pick[plan] = ok[0] if ok else cand[-1]
    print('고른 크기', pick)
    CW, CH, PW, PH, G = 640, 360, 400, 225, 36
    colw = CW + G; W = 260 + 3 * colw + G
    rowh = CH + 16 + PH + 120; H = 230 + 3 * rowh + 260
    im = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(im)
    NAME = {'now': '지금', 'mid': '중간안', 'big': '큰 안'}
    DESC = {'now': '제목 60px · 데이터 그대로', 'mid': f'제목 {pick["mid"]}px(경쟁 판 위주 중앙 6.9% 맞춤) · 줄 그대로',
            'big': f'제목 {pick["big"]}px(9% 맞춤) · 판마다 8줄 이하'}
    dr.text((G, 30), 'LEV-1 판 큰 글자 비교 — 위: 화면(1920 → 640) · 아래: 휴대폰 크기(가로 400px, 실제 크기)', font=F(40), fill='#1a1a1a')
    dr.text((G, 90), '수치는 bgcheck 롱폼 판 잣대(text_lines: 426×240 → 852×480 OCR, 자막 띠 아래 20% 뺌). 기준: 큰 글자 ≥9% · 줄 ≤8 (B-20·B-21)', font=F(24, False), fill='#5c5c5c')
    for c, plan in enumerate(('now', 'mid', 'big')):
        x = 260 + c * colw
        dr.text((x, 150), NAME[plan], font=F(36), fill='#ff5a00' if plan != 'now' else '#1a1a1a')
        dr.text((x, 196), DESC[plan], font=F(22, False), fill='#5c5c5c')
    summ = {}
    for r, i in enumerate(SCENES):
        y = 240 + r * rowh
        dr.text((G, y + 10), f'{SCENES[i]}', font=F(34), fill='#1a1a1a'); dr.text((G, y + 56), f'장면 {i}', font=F(22, False), fill='#8c8c8c')
        for c, plan in enumerate(('now', 'mid', 'big')):
            x = 260 + c * colw; mh, n, cap, p = M[(i, plan, pick[plan])]
            src = Image.open(p).convert('RGB')
            im.paste(src.resize((CW, CH), Image.LANCZOS), (x, y)); dr.rectangle([x, y, x + CW - 1, y + CH - 1], outline='#b4b4b4')
            im.paste(src.resize((PW, PH), Image.LANCZOS), (x, y + CH + 16)); dr.rectangle([x, y + CH + 16, x + PW - 1, y + CH + 16 + PH - 1], outline='#b4b4b4')
            okb, okn = mh >= 9.0, n <= 8
            dr.text((x + PW + 16, y + CH + 20), f'큰 글자 {mh:.1f}%', font=F(26), fill='#1a1a1a' if okb else '#f04452')
            dr.text((x + PW + 16, y + CH + 58), f'줄 {n}', font=F(26), fill='#1a1a1a' if okn else '#f04452')
            dr.text((x + PW + 16, y + CH + 96), '자막 띠 침범 ' + ('없음' if not cap else f'{len(cap)}개'), font=F(20, False), fill='#5c5c5c' if not cap else '#f04452')
            pj = json.load(open(os.path.join(PROPS, f's{i}_{plan}_{pick[plan]}.json'), encoding='utf-8')); drop = pj.get('_drop')
            if isinstance(pj['title'], list) and not isinstance(P0[i], list): drop = (drop + ' · ' if drop else '') + '제목 두 줄(낱말 그대로)'
            if drop: dr.text((x, y + CH + 16 + PH + 10), '바뀐 것: ' + drop, font=F(20, False), fill='#5c5c5c')
            summ.setdefault(plan, []).append((mh, n, len(cap)))
    y = 240 + 3 * rowh + 10
    dr.text((G, y), '세 판 중앙값', font=F(30), fill='#1a1a1a')
    for c, plan in enumerate(('now', 'mid', 'big')):
        x = 260 + c * colw; s = summ[plan]
        dr.text((x, y), f'큰 글자 {st.median(a for a, _, _ in s):.1f}% · 줄 {st.median(b for _, b, _ in s):g}', font=F(28), fill='#1a1a1a')
    dr.text((G, y + 60), '참고(같은 잣대 B-samples): 판 위주 경쟁 9곳 큰 글자 중앙 6.9%(4.2~18.1) · 줄 중앙 14(2~25) · 수페TV 9.4% · 7줄 / LEV-1 렌더 전체 5.6% · 12줄', font=F(22, False), fill='#5c5c5c')
    dr.text((G, y + 100), 'gfxgate(글자 폭·자막 띠·칸 넘침)는 각 안의 제목 크기로 다시 검사해 세 안 모두 통과. 제목 크기만 견본 전용으로 바꿨고 편·공용 기본값은 그대로(결정 전).', font=F(22, False), fill='#5c5c5c')
    out = os.path.join(HERE, 'bigtext_compare_1219.png'); im.save(out)
    json.dump({'pick': pick, 'cells': {f'{i}_{pl}_{px}': {'maxh': v[0], 'lines': v[1], 'cap': len(v[2])} for (i, pl, px), v in M.items()}},
              open(os.path.join(HERE, 'measure.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('시트', out)


if __name__ == '__main__':
    if sys.argv[1] == 'build':
        mids = [int(x) for x in (sys.argv[2] if len(sys.argv) > 2 else '72,74,76,78').split(',')]
        bigs = [int(x) for x in (sys.argv[3] if len(sys.argv) > 3 else '94,97,100,103').split(',')]
        build(mids, bigs)
    else: sheet()
