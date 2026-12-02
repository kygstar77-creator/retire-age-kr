# 롱폼 완성본 → 쇼츠(구간 고르기·첫 3초 고리·자막) — SamurAIGPT/AI-Youtube-Shorts-Generator(MIT) 방식. 출처·바꾼 곳: SOURCE.txt
#   py -3.12 work/gen/shorts/make.py pick H-6          # 구간 후보(원본 get_highlights) → out/<이름>/ props·SRT·review.md
#   py -3.12 work/gen/shorts/make.py render <이름>     # renderlock 안에서 C1S 렌더 → deess(기존 쇼츠와 같음) → out/<이름>/<이름>.mp4
#   py -3.12 work/gen/shorts/make.py gates <이름>      # ytupload.upload의 관문을 같은 순서로 — 업로드는 하지 않는다
# 순서(원본 pipeline.py _run_local): transcript → get_highlights → top = sorted(score)[:num_clips] → 자르기.
import json, os, re, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.dirname(HERE); WORK = os.path.dirname(GEN); REPO = os.path.dirname(WORK)
VID = os.path.join(WORK, 'video'); EPS = os.path.join(WORK, 'research', 'longform', 'ep'); OUT = os.path.join(HERE, 'out')
sys.path.insert(0, HERE); sys.path.insert(0, GEN); sys.path.insert(0, WORK)
import highlights as H

NUM_CLIPS = 3   # 원본 generate_shorts(num_clips=3) 기본값
TAIL = 36       # 기존 c1clip(research/cardshorts/*/…clip.py) 끝 여백 프레임 그대로


def transcript_of(ep):
    """원본 transcript 꼴 {duration, segments[start,end,text]} — 받아쓰기 대신 롱폼 props(work/video/<편>.json)의 줄 시각(공개본과 같은 순서·프레임)."""
    comp = ep.replace('-', '').lower()
    P = json.load(open(os.path.join(VID, comp + '.json'), encoding='utf-8')); fps = P['fps']
    segs, t, last_broll = [], 0, None
    for si, s in enumerate(P['scenes']):
        if s['kind'] == 'broll' and (s.get('data') or {}).get('src') and os.path.exists(os.path.join(VID, 'public', s['data']['src'])):
            last_broll = s['data']   # 지워진 실사(vidclean)는 건너뛰고 바로 앞 남아 있는 실사를 이어 쓴다
        a = t
        for l in s.get('lines') or []:
            segs.append({'start': a / fps, 'end': (a + l['frames']) / fps, 'text': l['text'], 'audio': l['audio'], 'frames': l['frames'],
                         'scene': si, 'kind': s['kind'], 'broll': last_broll})
            a += l['frames']
        t += s['frames']
    nxt = None   # 롱폼 앞머리처럼 앞에 남은 실사가 없으면 뒤쪽 첫 실사
    for sg in reversed(segs):
        if sg['broll']: nxt = sg['broll']
    for sg in segs:
        if not sg['broll']: sg['broll'] = nxt
    return {'duration': t / fps, 'segments': segs, 'fps': fps, 'comp': comp}


def two_lines(t):
    """질문 두 줄(C1S Hero question: string[]) — 가운데에 가장 가까운 띄어쓰기에서 나눈다."""
    t = t.strip().rstrip('.')
    sp = [m.start() for m in re.finditer(' ', t)]
    if not sp: return [t]
    k = min(sp, key=lambda i: abs(i - len(t) / 2))
    return [t[:k], t[k + 1:]]


def base_line(ep):
    """화면 끝 출처 한 줄 = 롱폼 meta.json 설명란 '출처' 아래 첫 줄(이미 공개된 출처 글 그대로, 주소만 뗌)."""
    m = json.load(open(os.path.join(EPS, ep, 'meta.json'), encoding='utf-8'))
    ls = (m.get('desc') or '').splitlines()
    i = next((i for i, l in enumerate(ls) if l.strip() == '출처'), None)
    if i is None or i + 1 >= len(ls): return ''
    return re.sub(r'https?://\S+', '', ls[i + 1]).lstrip('· ').split(': ', 1)[-1].strip()


def hl_index(T, h):
    """SamurAIGPT 'Never cut mid-sentence'(원본 L55) — 구간 안에 통째로 든 줄 번호 = HIVE의 하이라이트 장면."""
    return [i for i, s in enumerate(T['segments']) if s['start'] >= h['start_time'] - 0.5 and s['end'] <= h['end_time'] + 0.5]


def clip_lines(T, h, all_hl, log):
    """12/3 coordinator 지시로 HIVE 방식(hive.py): 시작·끝 고르기(부록 A.4) → 짝(Algorithm 1) → 군더더기 빼기(부록 A.5).
    첫 3초 고리 = HIVE가 고른 시작 줄. Algorithm 1 열거 순서로 짝마다 빼기 → 빼고 난 순서에 끝 판정(hive.end_check)을 다시 걸어 처음 통과한 짝을 쓴다.
    log에 boundary가 이미 있으면(이전 실행) 다시 부르지 않는다. 짝마다 결과는 log['tries']."""
    import hive
    idx = hl_index(T, h)
    if not idx: return [], None
    b = log.get('boundary') or hive.boundary(T['segments'], idx, all_hl, H.gemini_llm); log['boundary'] = b
    tries = log.setdefault('tries', {})
    for s, e in b['pairs']:
        k = f'{s}-{e}'; tr = tries.get(k) or {}
        if 'prune' not in tr:
            pr0 = log.get('prune') if log.get('pair') == [s, e] else None   # 12/3 이전 실행의 빼기 결과
            if pr0: tr['prune'] = pr0
            else: _, tr['prune'] = hive.prune(T['segments'], s, e, idx, H.gemini_llm)
        keep = [i for i in range(s, e + 1) if i not in tr['prune']['deleted']]
        if 'end_ok' not in tr: tr['end_ok'], tr['end'] = hive.end_check(T['segments'], keep, idx, H.gemini_llm)
        tries[k] = tr
        if tr['end_ok']:
            log['prune'] = tr['prune']; log['pair'] = [s, e]
            return [T['segments'][i] for i in keep], {'line': T['segments'][s]['text'], 'start': s, 'end': e, 'pairs': len(b['pairs']), 'deleted': len(tr['prune']['deleted'])}
    log['pair'] = None
    return [], None


def stock_dur(path):
    import imageio_ffmpeg
    p = subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(), '-i', path], capture_output=True, text=True, encoding='utf-8', errors='replace')
    m = re.search(r'Duration: (\d+):(\d+):([\d.]+)', p.stderr)
    return int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else 0


def bg_hits(cut):
    """실사 컷이 ytupload 안전 영역 관문(work/safezone.py)에 걸릴 글자를 품었는지 — 렌더 전에 같은 OCR·같은 판정(safezone.boxes·judge)으로 본다.
    C1S 배경은 가로 실사를 세로 화면에 꽉 채우므로(가운데 9:16) 가운데를 잘라 1080×1920 좌표로 잰다. 12/3 gen_h6_1이 실사 속 동 번호 '614'(왼쪽 위)로 막힌 뒤 넣음."""
    import safezone
    hits = []
    for t, img in safezone.frames(cut, 1.0):
        h, w = img.shape[:2]; cw = int(h * 9 / 16)
        if w > cw: img = img[:, (w - cw) // 2:(w - cw) // 2 + cw]
        for bx in safezone.boxes(img):
            why = safezone.judge(bx)
            if why: hits.append({'t': round(t, 1), 'box': [int(v) for v in bx], 'why': why})
    return hits


def broll_order(T, b):
    """b 다음으로 쓸 실사 — 같은 편의 남은 실사를 장면 거리 순으로(롱폼과 같은 실사 안에서만 바꾼다)."""
    seen, out = set(), []
    for sg in T['segments']:
        x = sg['broll']
        if x and x['src'] not in seen and os.path.exists(os.path.join(VID, 'public', x['src'])): seen.add(x['src']); out.append(x)
    return [b] + [x for x in out if x['src'] != b['src']]


def build_props(name, ep, T, h, lines):
    """기존 c1clip props 꼴(research/cardshorts/h6s_before/h6bclip.py) — 줄 녹음은 롱폼 것 그대로, 배경은 그 줄 장면의 Pexels 실사(롱폼 broll, 앞 장면이 판이면 바로 앞 broll)."""
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()
    scenes, n = [], 0
    for s in lines:
        n += 1
        L = {'n': n, 'text': s['text'], 'audio': s['audio'], 'frames': s['frames']}
        if scenes and scenes[-1]['_src'] == s['scene']: scenes[-1]['lines'].append(L); scenes[-1]['frames'] += s['frames']
        else: scenes.append({'_src': s['scene'], 'kind': s['kind'], 'label': '', 'source': None, 'data': {}, 'lines': [L], 'frames': s['frames']})
    scenes[-1]['frames'] += TAIL
    # 배경: 같은 실사가 이어지는 줄끼리 한 컷
    cuts = []
    for s in lines:
        b = s['broll']
        if not b: raise RuntimeError(f'{s["text"][:20]} 앞에 실사(broll) 장면이 없다')
        if cuts and cuts[-1]['b']['src'] == b['src']: cuts[-1]['frames'] += s['frames']
        else: cuts.append({'b': b, 'frames': s['frames']})
    cuts[-1]['frames'] += TAIL
    bg, at, used = [], 0, {}
    rejected = []
    for c in cuts:
        fr = c['frames']; cut = None
        for b in broll_order(T, c['b']):   # 안전 영역에 걸리는 글자가 든 실사면 같은 편의 다음 실사
            src = os.path.join(VID, 'public', b['src'])
            st = used.get(b['src'], 0.0); d = stock_dur(src)
            cid = os.path.splitext(os.path.basename(src))[0]
            k = f'bg/gen/cut/{cid}_{st:.1f}_r{fr}.mp4'; cp = os.path.join(VID, 'public', k)
            if not os.path.exists(cp):   # h6bclip.py와 같은 ffmpeg 자르기(B프레임 없이 -g 10). 실사가 짧으면 되감아 이어 붙임(-stream_loop)
                os.makedirs(os.path.dirname(cp), exist_ok=True)
                loop = ['-stream_loop', '-1'] if d - st < fr / 30 + 0.5 else []
                subprocess.run([FF, '-y', '-v', 'error', *loop, '-ss', f'{st if not loop else 0}', '-i', src, '-t', f'{fr / 30 + 0.5:.2f}', '-an', '-r', '30',
                                '-c:v', 'libx264', '-g', '10', '-bf', '0', '-crf', '18', '-pix_fmt', 'yuv420p', cp], check=True)
            hz = bg_hits(cp)
            if hz: rejected.append({'src': b['src'], 'hits': hz[:3]}); continue
            cut = k; c['b'] = b; used[b['src']] = st + fr / 30; break
        if not cut: raise RuntimeError(f'{name}: 안전 영역에 안 걸리는 실사가 이 편에 없다 — {[r["src"] for r in rejected]}')
        bg.append({'src': cut, 'from': at, 'frames': fr, 'start': 0}); at += fr
    for s in scenes: s.pop('_src')
    lic = sorted({re.search(r'[(](.*)[)]', c['b']['license']).group(1).strip() for c in cuts if re.search(r'[(](.*)[)]', c['b'].get('license', ''))})
    q = two_lines(h['hook_sentence'] or lines[0]['text'])
    return {'fps': 30, 'name': name, 'v': 1, 'look': 'live', 'question': q, 'hot': '', 'answer': None, 'base': base_line(ep),
            'scenes': scenes, 'bg': bg, 'credits': ' · '.join(lic) + ' (Pexels License)', 'gen': {'from_ep': ep, 'highlight': h, 'bg_rejected': rejected}}


def review_md(p, hook):
    """ytupload A-49 관문이 읽는 줄(shortsdaily.A49_RE·A49_END_RE·A49_BIG_RE)을 대본 줄 시각으로 잰다.
    답 = 숫자가 처음 나오는 말 줄의 시작 시각 · 곁가지 = aitell.A97_SHAPE(기존 곁가지 꼴)에 걸린 줄 수."""
    import aitell
    ls = [l for s in p['scenes'] for l in s['lines']]
    t, ans = 0, None
    for l in ls:
        if ans is None and re.search(r'\d', l['text']): ans = t / 30
        t += l['frames']
    side = sum(1 for l in ls if aitell.A97_SHAPE.search(l['text']))
    q = ' / '.join(p['question'])
    return '\n'.join([f'# {p["name"]} 관문 — gen/shorts/make.py(SamurAIGPT 구간 점수 + HIVE 시작·끝·빼기, 시험 산출, 업로드 안 함)', '',
                      f'고리 줄(HIVE 시작 고르기): "{hook["line"]}" · 줄 {hook["start"]}~{hook["end"]} · 짝 {hook["pairs"]}개 중 첫 짝 · 뺀 줄 {hook["deleted"]}개',
                      f'A-49: 답 첫 등장 {ans if ans is not None else 99:.1f}초 · 곁가지 {side}줄',
                      f'끝 줄: {ls[-1]["text"]}',
                      f'0~3초 큰 글자: {q} · 답 숫자 {"예" if re.search(r"[0-9]", q) else "아니오"}', ''])


def pick(ep, name=None, only=None, mode='cut'):
    """mode='cut'(12/3 기본): 롱폼 완성본에서 그 구간을 잘라 9:16에 얹는다(HIVE §3 — 원본 영상의 장면을 잘라 이어 붙임). mode='c1s': 옛 C1S 다시 렌더."""
    import optimize
    T = transcript_of(ep)
    unit = name or f'gen_{T["comp"]}'
    arm, extra = optimize.instruction_for('shorts_pick', unit)
    cache = os.path.join(OUT, unit + '.raw.json'); os.makedirs(OUT, exist_ok=True)
    if os.path.exists(cache): R = json.load(open(cache, encoding='utf-8'))   # LLM 결과를 다시 부르지 않는다
    else:
        R = H.get_highlights(T, num_clips=NUM_CLIPS, extra=extra); R['llm'] = list(H.CALLS)
        json.dump(R, open(cache, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    top = sorted(R['highlights'], key=lambda h: int(h.get('score', 0)), reverse=True)[:NUM_CLIPS]   # 원본 pipeline.py
    out, logs = [], {}
    all_hl = sorted({i for h in R['highlights'] for i in hl_index(T, h)})
    for i, h in enumerate(top):
        if only and i + 1 not in only: continue
        nm = f'{unit}_{i + 1}'; d = os.path.join(OUT, nm); os.makedirs(d, exist_ok=True)
        lg = logs.setdefault(nm, {})
        hc = os.path.join(d, 'hive.json')
        if os.path.exists(hc): lg.update(json.load(open(hc, encoding='utf-8')))
        if lg.get('pair') and ((lg.get('tries') or {}).get(f"{lg['pair'][0]}-{lg['pair'][1]}") or {}).get('end_ok'):   # 끝 판정까지 통과한 캐시만
            keep = [i for i in range(lg['pair'][0], lg['pair'][1] + 1) if i not in lg['prune']['deleted']]
            lines = [T['segments'][i] for i in keep]; s0, e0 = lg['pair']
            hook = {'line': T['segments'][s0]['text'], 'start': s0, 'end': e0, 'pairs': len(lg['boundary']['pairs']), 'deleted': len(lg['prune']['deleted'])}
        else:
            lines, hook = clip_lines(T, h, all_hl, lg)
            json.dump(lg, open(hc, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        if not lines: print(f'  {nm}: 끝 판정을 통과한 시작·끝 짝 없음(20~180초) — 건너뜀'); continue
        p = cut_props(nm, ep, T, h, lines) if mode == 'cut' else build_props(nm, ep, T, h, lines)
        json.dump(p, open(os.path.join(d, 'props.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        t0, segs = 0, []
        for l in (l for s in p['scenes'] for l in s['lines']): segs.append({'start': t0 / 30, 'end': (t0 + l['frames']) / 30, 'text': l['text']}); t0 += l['frames']
        H.write_srt(os.path.join(d, nm + '.srt'), {'segments': segs})
        open(os.path.join(d, 'review.md'), 'w', encoding='utf-8').write(review_md(p, hook))
        fr = sum(s['frames'] for s in p['scenes'])
        out.append((nm, h['score'], round(fr / 30, 1), len(lines), hook['line'][:40]))
    json.dump({'ep': ep, 'unit': unit, 'opro_arm': arm, 'opro_instruction': extra, 'content_info': R['content_info'], 'llm': R.get('llm'),
               'highlights': R['highlights'], 'top': [o[0] for o in out], 'hive': logs, 'prompt': R['prompt']},
              open(os.path.join(OUT, unit + '.highlights.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return out


# ── 롱폼 완성본 잘라 쓰기(12/3 기본 경로) ──────────────────────────────────────────────
# HIVE §3: 원본 영상을 장면으로 나눠 고른 장면을 잘라 이어 붙인다(새로 그리지 않는다) — 여기서 장면 = 롱폼 대본 한 줄, 시각은 롱폼 props 줄 프레임(공개본과 같은 순서·프레임).
# 9:16 배치는 ytupload 관문 기준에서 나온 값만 쓴다(새 기준 없음):
#   롱폼 화면 984×554를 x 48~1032·y 380~934에 — safezone: 왼쪽 48·y 940 위 오른쪽 끝 x 1032(=1080-48)·위 288(가운데는 230) / bgcheck ①: 왼쪽 0~40·아래 1320~ 은 실사 배경
#   제목(고리 질문) y 240~ 가운데 x 180~900 안 — safezone TOP_C 230·TOP_CX / 자막 72px 글자 가운데 540, 띠 y 1100~1240 — bgcheck CAP_BAND·CAP_CX·CAP_MIN_H 56
#   배경 실사 = 그 편 롱폼 broll(bg_hits로 글자 검사) — bgcheck ① '배경 실사 90%'
FG_X, FG_Y, FG_W = 48, 380, 984
CAP_PX, CAP_W, CAP_ROWS_Y = 72, 760, {1: [1170], 2: [1128, 1212]}
TITLE_PX, TITLE_W, TITLE_Y = 46, 700, 240
FONT = os.path.join(VID, 'public', 'fonts', 'pd700.ttf')


def source_video(ep):
    m = json.load(open(os.path.join(EPS, ep, 'meta.json'), encoding='utf-8'))
    v = m.get('video'); assert v and os.path.exists(v), f'{ep} meta.json video 없음: {v}'
    return v


def cut_props(name, ep, T, h, lines):
    """잘라 쓰기 props — 줄마다 롱폼 시각(src) · 배경 실사 한 컷(build_props와 같은 실사 고르기·글자 검사)."""
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()
    L = [{'n': i + 1, 'text': s['text'], 'frames': s['frames'], 'src': [round(s['start'], 3), round(s['end'], 3)], 'kind': s['kind']} for i, s in enumerate(lines)]
    fr = sum(l['frames'] for l in L) + TAIL
    b0 = next((s['broll'] for s in lines if s['broll']), None)
    if not b0: raise RuntimeError(f'{name}: 이 편에 남은 실사 없음')
    rejected, cut = [], None
    for b in broll_order(T, b0):
        src = os.path.join(VID, 'public', b['src']); d = stock_dur(src)
        cid = os.path.splitext(os.path.basename(src))[0]
        k = f'bg/gen/cut/{cid}_0.0_r{fr}.mp4'; cp = os.path.join(VID, 'public', k)
        if not os.path.exists(cp):
            os.makedirs(os.path.dirname(cp), exist_ok=True)
            loop = ['-stream_loop', '-1'] if d < fr / 30 + 0.5 else []
            subprocess.run([FF, '-y', '-v', 'error', *loop, '-i', src, '-t', f'{fr / 30 + 0.5:.2f}', '-an', '-r', '30',
                            '-c:v', 'libx264', '-g', '10', '-bf', '0', '-crf', '18', '-pix_fmt', 'yuv420p', cp], check=True)
        hz = bg_hits(cp)
        if hz: rejected.append({'src': b['src'], 'hits': hz[:3]}); continue
        cut = {'src': k, 'stock': b['src'], 'license': b.get('license', '')}; break
    if not cut: raise RuntimeError(f'{name}: 안전 영역에 안 걸리는 실사가 이 편에 없다 — {[r["src"] for r in rejected]}')
    m = re.search(r'[(](.*)[)]', cut['license'])
    return {'mode': 'cut', 'fps': 30, 'name': name, 'question': two_lines(h['hook_sentence'] or lines[0]['text']), 'base': base_line(ep),
            'video': source_video(ep), 'scenes': [{'lines': L, 'frames': fr}], 'bg': cut,
            'credits': (m.group(1).strip() if m else cut['stock']) + ' (Pexels License)', 'gen': {'from_ep': ep, 'highlight': h, 'bg_rejected': rejected}}


def _font(px):
    from PIL import ImageFont
    return ImageFont.truetype(FONT, px)


def _rows(text, px, width):
    """띄어쓰기 단위로 폭 width 안에 줄바꿈."""
    f = _font(px); rows, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if cur and f.getlength(t) > width: rows.append(cur); cur = w
        else: cur = t
    if cur: rows.append(cur)
    return rows


def _png(path, rows, px, ys, color=(255, 255, 255)):
    """1080×1920 투명 판에 가운데 정렬 글자(검은 테두리) — 각 행 가운데 y = ys[i]."""
    from PIL import Image, ImageDraw
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = _font(px)
    for r, y in zip(rows, ys):
        d.text((540, y), r, font=f, fill=color + (255,), anchor='mm', stroke_width=max(3, px // 12), stroke_fill=(0, 0, 0, 255))
    im.save(path)


def captions(p):
    """줄마다 2행 이하 덩어리로 나누고, 그 줄 길이를 글자 수 비율로 나눠 [(시작초, 끝초, 행들)]."""
    out, t = [], 0.0
    for l in p['scenes'][0]['lines']:
        rows = _rows(l['text'], CAP_PX, CAP_W); dur = l['frames'] / 30
        chunks = [rows[i:i + 2] for i in range(0, len(rows), 2)]
        n = sum(len(''.join(c)) for c in chunks) or 1; a = t
        for c in chunks:
            b = a + dur * len(''.join(c)) / n; out.append((a, b, c)); a = b
        t += dur
    return out


def render_cut(nm):
    """롱폼 완성본에서 줄 구간을 잘라 이어 붙이고(trim·concat) 9:16에 얹어 인코딩 → loudnorm.fix(B-42). work/renderlock.py로 감쌈."""
    import imageio_ffmpeg
    sys.path.insert(0, VID); import loudnorm
    from renderlock import render_lock
    FF = imageio_ffmpeg.get_ffmpeg_exe()
    d = os.path.join(OUT, nm); p = json.load(open(os.path.join(d, 'props.json'), encoding='utf-8'))
    assert p.get('mode') == 'cut', 'cut 모드 props 아님'
    ov = os.path.join(d, 'ov'); os.makedirs(ov, exist_ok=True)
    trows = _rows(' '.join(p['question']), TITLE_PX, TITLE_W)
    _png(os.path.join(ov, 'title.png'), trows, TITLE_PX, [TITLE_Y + 28 + i * 58 for i in range(len(trows))])
    caps = captions(p)
    for i, (a, b, rows) in enumerate(caps): _png(os.path.join(ov, f'c{i:02d}.png'), rows, CAP_PX, CAP_ROWS_Y[len(rows)])
    # 줄 구간 → 이어진 줄은 한 덩어리
    rng = []
    for l in p['scenes'][0]['lines']:
        if rng and abs(rng[-1][1] - l['src'][0]) < 0.02: rng[-1][1] = l['src'][1]
        else: rng.append(list(l['src']))
    tail = TAIL / 30   # 끝 여백(기존 TAIL 36프레임) — 롱폼 다음 줄이 새어 나오지 않게 마지막 화면 멈춤·무음
    total = sum(b - a for a, b in rng) + tail
    fc = []
    for i, (a, b) in enumerate(rng):
        fc.append(f'[0:v]trim=start={a:.3f}:end={b:.3f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b - a - 0.03:.3f}:d=0.03[a{i}]')
    fc.append(''.join(f'[v{i}][a{i}]' for i in range(len(rng))) + f'concat=n={len(rng)}:v=1:a=1[cv0][ca0]')
    fc.append(f'[cv0]tpad=stop_mode=clone:stop_duration={tail:.3f}[cv];[ca0]apad=pad_dur={tail:.3f}[ca]')
    fc.append(f'[cv]fps=30,scale={FG_W}:-2[fg]')
    fc.append('[1:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,eq=brightness=-0.10[bg]')
    fc.append(f'[bg][fg]overlay={FG_X}:{FG_Y}:shortest=0[s0];[s0][2:v]overlay=0:0[s1]')
    last = 's1'
    for i, (a, b, _) in enumerate(caps):
        fc.append(f"[{last}][{3 + i}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[s{i + 2}]"); last = f's{i + 2}'
    ins = ['-i', p['video'], '-i', os.path.join(VID, 'public', p['bg']['src']), '-loop', '1', '-i', os.path.join(ov, 'title.png')]
    for i in range(len(caps)): ins += ['-loop', '1', '-i', os.path.join(ov, f'c{i:02d}.png')]
    raw = os.path.join(d, 'raw.mp4'); mp4 = os.path.join(d, nm + '.mp4')
    script = os.path.join(d, 'cut_filter.txt'); open(script, 'w', encoding='utf-8').write(';\n'.join(fc))
    cmd = [FF, '-y', '-v', 'error', *ins, '-filter_complex_script', script, '-map', f'[{last}]', '-map', '[ca]', '-t', f'{total:.3f}',
           '-r', '30', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', raw]
    with render_lock(f'gen/shorts cut {nm}', wait_min=120):
        r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode or not os.path.exists(raw): print('CUT_FAIL', r.stderr[-800:]); return 1
    import shutil; shutil.copy(raw, mp4)
    print('음량 맞춤', loudnorm.fix(mp4))
    print(mp4); print('CUT_DONE'); return 0


RENDER_SH = r'''set -u
R={repo}; D={d}; N={nm}
cd $R/work/video
. $R/work/video/bundle_lib.sh
B=$(fm_bundle $D src/c1s_index.ts) || {{ echo BUNDLE_FAIL; exit 1; }}
END=$(( $(PYTHONIOENCODING=utf-8 py -3.12 -c "import json;p=json.load(open('$D/props.json',encoding='utf-8'));print(sum(s['frames'] for s in p['scenes']))") - 1 ))
for t in 1 2 3; do
  npx remotion render $B C1S $D/raw.mp4 --props=$D/props.json --frames=0-$END --pixel-format=yuv420p --concurrency=1 --timeout=120000 --offthreadvideo-cache-size-in-bytes=536870912 --offthreadvideo-video-threads=1 > $D/render_$t.log 2>&1 && break
  rm -f $D/raw.mp4; echo "retry $t"
done
fm_bundle_done $B
[ -f $D/raw.mp4 ] || {{ echo RENDER_FAIL; exit 1; }}
PYTHONIOENCODING=utf-8 py -3.12 $R/work/video/deess.py $D/raw.mp4 $D/$N.mp4 --chirp-short > $D/deess.log 2>&1; tail -3 $D/deess.log
echo RENDER_DONE
'''


def render(nm):
    """기존 쇼츠 렌더(research/cardshorts/h6s_before/render_1201.sh)와 같은 명령·설정, work/renderlock.py로 감쌈."""
    d = os.path.join(OUT, nm).replace('\\', '/')
    sh = os.path.join(OUT, nm, 'render.sh')
    open(sh, 'w', encoding='utf-8').write(RENDER_SH.format(repo=REPO.replace('\\', '/'), d=d, nm=nm))
    from renderlock import render_lock
    with render_lock(f'gen/shorts {nm}', wait_min=120):
        return subprocess.call(['bash', sh])


def gates(nm):
    """ytupload.upload(work/ytupload.py L30~)의 관문을 같은 순서·같은 함수로. 업로드(videos.insert)는 부르지 않는다."""
    d = os.path.join(OUT, nm); mp4 = os.path.join(d, nm + '.mp4'); p = json.load(open(os.path.join(d, 'props.json'), encoding='utf-8'))
    import aitell, ytplaceholder, lfrender, safezone, bgcheck, shortsdaily
    sys.path.insert(0, os.path.join(WORK, 'research', 'cardshorts')); import emptyscan
    sys.path.insert(0, VID); import loudnorm
    L = json.load(open(os.path.join(GEN, 'learn', p['gen']['from_ep'] + '.json'), encoding='utf-8')) if os.path.exists(os.path.join(GEN, 'learn', p['gen']['from_ep'] + '.json')) else {}
    title = ' '.join(p['question']) + ' #shorts'
    desc = (f"전체 계산: https://youtu.be/{L.get('videoId', '')}\n\n" if L.get('videoId') else '') + f"자료: {p['base']}\n배경 영상: {p['credits']}\nAI 음성 내레이션"
    res = []
    ok, msg, hits = aitell.gate_text(re.sub(r'https?://\S+', ' ', title + '\n\n' + desc), False); res.append(('AI 티(제목·설명)', ok, msg))
    other = [x for x in ytplaceholder.find(title + '\n' + desc) if x != 'VIDEOID']; res.append(('자리표시자', not other, str(other)))
    res.append(('화면(롱폼)',) + tuple(lfrender.screen_ok_for_upload(mp4)))
    res.append(('안전 영역',) + tuple(safezone.gate(mp4)))
    res.append(('0초 글자',) + tuple(emptyscan.gate_fade0(mp4)))
    if safezone.is_vertical(mp4): res.append(('A-49',) + tuple(shortsdaily.a49_check(mp4, os.path.join(d, 'review.md'))))
    res.append(('디자인',) + tuple(bgcheck.gate(mp4)))
    res.append(('음량',) + tuple(loudnorm.gate(mp4)))
    rep = [f'# {nm} ytupload 관문(업로드 안 함)', '', f'제목(시험): {title}', '', '| 관문 | 결과 | 메시지 |', '|---|---|---|'] + \
          [f'| {a} | {"통과" if o else "막힘"} | {str(m)[:200]} |' for a, o, m in res]
    open(os.path.join(d, 'gates.md'), 'w', encoding='utf-8').write('\n'.join(rep) + '\n')
    for a, o, m in res: print(f'  {"통과" if o else "막힘"} {a}: {str(m)[:160]}')
    return all(o for _, o, _ in res)


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'pick':
        for o in pick(a[1], only=[int(x) for x in a[2].split(',')] if len(a) > 2 else None): print('  ', o)
    elif a[0] == 'render': sys.exit(render(a[1]))
    elif a[0] == 'cut': sys.exit(render_cut(a[1]))
    elif a[0] == 'gates': sys.exit(0 if gates(a[1]) else 1)
