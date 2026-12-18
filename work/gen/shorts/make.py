# 롱폼 완성본 → 쇼츠(구간 고르기·첫 3초 고리·자막) — SamurAIGPT/AI-Youtube-Shorts-Generator(MIT) 방식. 출처·바꾼 곳: SOURCE.txt
#   py -3.12 work/gen/shorts/make.py pick H-6          # 구간 후보(원본 get_highlights) → out/<이름>/ props·SRT·review.md
#   py -3.12 work/gen/shorts/make.py render <이름>     # renderlock 안에서 C1S 렌더 → deess(기존 쇼츠와 같음) → out/<이름>/<이름>.mp4
#   py -3.12 work/gen/shorts/make.py gates <이름>      # ytupload.upload의 관문을 같은 순서로 — 업로드는 하지 않는다
# 순서(원본 pipeline.py _run_local): transcript → get_highlights → top = sorted(score)[:num_clips] → 자르기.
import json, os, re, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__)); GEN = os.path.dirname(HERE); WORK = os.path.dirname(GEN); REPO = os.path.dirname(WORK)
VID = os.path.join(WORK, 'video'); EPS = os.path.join(WORK, 'research', 'longform', 'ep'); OUT = os.path.join(HERE, 'out')
sys.path.insert(0, HERE); sys.path.insert(0, WORK); sys.path.append(GEN)   # GEN은 맨 뒤 — work/gen/selfcheck.py·run.py가 work/의 같은 이름을 가리지 않게(12/3 카페 담당 실측)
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
    """meta.json video. 그 파일이 지워졌으면(12/3 h6_dsl1125.mp4 사라짐) work/video/out/<편>.mp4 — 길이가 롱폼 props 합과 0.1초 안일 때만(같은 줄 시각)."""
    m = json.load(open(os.path.join(EPS, ep, 'meta.json'), encoding='utf-8'))
    v = m.get('video')
    if v and os.path.exists(v): return v
    alt = os.path.join(VID, 'out', ep.replace('-', '').lower() + '.mp4')
    if os.path.exists(alt) and abs(stock_dur(alt) - transcript_of(ep)['duration']) < 0.1: return alt
    raise AssertionError(f'{ep} 롱폼 완성본 없음: meta.json {v} · {alt}')


def cut_props(name, ep, T, h, lines):
    """잘라 쓰기 props — 줄마다 롱폼 시각(src) · 배경 실사 한 컷(build_props와 같은 실사 고르기·글자 검사)."""
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()
    L = [{'n': i + 1, 'text': s['text'], 'frames': s['frames'], 'src': [round(s['start'], 3), round(s['end'], 3)], 'kind': s['kind']} for i, s in enumerate(lines)]
    fr = sum(l['frames'] for l in L) + TAIL
    b0 = next((s['broll'] for s in lines if s['broll']), None)
    if not b0: raise RuntimeError(f'{name}: 이 편에 남은 실사 없음')
    # 12/3 coordinator: 롱폼 실사(문·벽)가 주제와 무관 → 주제 배경(topicbg.py, 옛 쇼츠 bg_plan 눈 검사 클립 재사용)을 먼저, 없으면 그 편 롱폼 실사
    import topicbg
    mt = json.load(open(os.path.join(EPS, ep, 'meta.json'), encoding='utf-8')).get('title', '')
    tlog = []
    try: tc = topicbg.candidates(' '.join([mt, h.get('hook_sentence') or '', lines[0]['text']]), tlog)
    except Exception as e: tc = []; tlog.append(f'주제 배경 실패 {type(e).__name__}: {str(e)[:80]}')
    rejected, cut, need = [], None, fr / 30 + 0.5
    for b in tc + broll_order(T, b0):
        src = os.path.join(VID, 'public', b['src']); d = stock_dur(src)
        st = float(b.get('start') or 0); us = min(float(b.get('usable') or d), d - st)
        cid = os.path.splitext(os.path.basename(src))[0]
        k = f'bg/gen/cut/{cid}_{st:.1f}_u{us:.1f}_r{fr}.mp4'; cp = os.path.join(VID, 'public', k)
        if not os.path.exists(cp):
            os.makedirs(os.path.dirname(cp), exist_ok=True)
            enc = ['-an', '-r', '30', '-vf', 'scale=-2:1920', '-c:v', 'libx264', '-g', '10', '-bf', '0', '-crf', '18', '-pix_fmt', 'yuv420p']
            if us >= need: subprocess.run([FF, '-y', '-v', 'error', '-ss', f'{st:.2f}', '-i', src, '-t', f'{need:.2f}', *enc, cp], check=True)
            else:   # 쓸 수 있는 길이만 잘라 두고 그 조각을 되풀이(눈 검사 뒤 구간 — 표지판 등 — 이 나오지 않게)
                seg = cp[:-4] + '_seg.mp4'
                subprocess.run([FF, '-y', '-v', 'error', '-ss', f'{st:.2f}', '-i', src, '-t', f'{us:.2f}', *enc, seg], check=True)
                subprocess.run([FF, '-y', '-v', 'error', '-stream_loop', '-1', '-i', seg, '-t', f'{need:.2f}', '-c', 'copy', cp], check=True)
                os.remove(seg)
        hz = bg_hits(cp)
        if hz: rejected.append({'src': b['src'], 'hits': hz[:3]}); continue
        cut = {'src': k, 'stock': b['src'], 'license': b.get('license', ''), 'why': b.get('why', '그 편 롱폼 실사')}; break
    if not cut: raise RuntimeError(f'{name}: 안전 영역에 안 걸리는 실사가 이 편에 없다 — {[r["src"] for r in rejected]}')
    m = re.search(r'[(](.*)[)]', cut['license'])
    return {'mode': 'cut', 'fps': 30, 'name': name, 'question': two_lines(h['hook_sentence'] or lines[0]['text']), 'base': base_line(ep),
            'video': source_video(ep), 'scenes': [{'lines': L, 'frames': fr}], 'bg': cut,
            'credits': (m.group(1).strip() if m else cut['stock']) + ' (Pexels License)', 'gen': {'from_ep': ep, 'highlight': h, 'bg_rejected': rejected, 'bg_topic': tlog}}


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


def lf_cap_top():
    """롱폼 자막 띠 윗변(1920×1080 기준 y) — 짐작하지 않고 롱폼 렌더 코드(work/video/src/motion/TallyFrame.tsx TallyCaption)에서 읽는다.
    띠 = 아래에서 bottom px 위, 상자 높이 = 글자 최대 크기 × lineHeight + 위아래 padding. H6.tsx가 TallyCaption을 쓴다(H6.tsx import)."""
    src = open(os.path.join(VID, 'src', 'motion', 'TallyFrame.tsx'), encoding='utf-8').read()
    cap = src[src.index('export const TallyCaption'):]; cap = cap[:cap.index('};') + 2]
    size = src[src.index('const capSize'):]; size = size[:size.index('\n')]
    bottom = int(re.search(r'bottom:\s*(\d+)', cap)[1]); lh = float(re.search(r'lineHeight:\s*([\d.]+)', cap)[1])
    pad = int(re.search(r"padding:\s*'(\d+)px", cap)[1]); mx = int(re.search(r'Math\.min\((\d+),', size)[1])
    return 1080 - bottom - int(round(mx * lh + 2 * pad))   # 지금 값: 1080 - 56 - (60×1.25 + 20) = 929


def _norm(t): return re.sub(r'[^0-9A-Za-z가-힣]', '', t)


def _lcs(a, b):
    best = 0; prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b): cur.append(prev[j] + 1 if x == y else 0)
        best = max(best, max(cur)); prev = cur
    return best


def dup_gate(nm):
    """잘라 쓰기 자체 관문(12/3 coordinator) — (1) 롱폼 영역 아래끝(자막 띠를 잘라 낸 자리)에 글자 상자가 남았나(safezone.boxes, 1초마다)
    (2) 같은 문장 두 번: 그 줄이 나오는 롱폼 장면의 화면 글자(h6.json scene data의 글자 값 — say·title·cap 등)가 말 줄의 60% 이상을 그대로 품나.
    RapidOCR 기본 인식 모델은 한글을 못 읽어(12/3 시험: '号34，84m2') 글자 대조는 렌더 재료(props)로 한다."""
    import safezone
    d = os.path.join(OUT, nm); p = json.load(open(os.path.join(d, 'props.json'), encoding='utf-8')); mp4 = os.path.join(d, nm + '.mp4')
    fx, fy, fw, fh = (p.get('layout') or {}).get('fg') or [FG_X, FG_Y, FG_W, int(round(lf_cap_top() * FG_W / 1920))]   # 배치마다 롱폼 자리
    y1 = fy + fh
    left = []
    for t, img in safezone.frames(mp4, 1.0):
        for bx in safezone.boxes(img):
            if bx[0] >= fx - 6 and bx[2] <= fx + fw + 6 and fy <= (bx[1] + bx[3]) / 2 <= y1 + 6 and bx[3] >= y1 - 14:
                left.append({'t': round(t, 1), 'box': [int(v) for v in bx]})
    P = json.load(open(os.path.join(VID, p['gen']['from_ep'].replace('-', '').lower() + '.json'), encoding='utf-8'))
    T = transcript_of(p['gen']['from_ep']); dup = []
    for l in p['scenes'][0]['lines']:
        sg = next(s for s in T['segments'] if abs(s['start'] - l['src'][0]) < 0.01)
        strs = []
        walk = lambda x: [walk(v) for v in x.values()] if isinstance(x, dict) else ([walk(v) for v in x] if isinstance(x, list) else (strs.append(x) if isinstance(x, str) else None))
        walk({k: v for k, v in P['scenes'][sg['scene']].get('data', {}).items() if k not in ('src', 'pic', 'license')})
        a = _norm(l['text'])
        for s_ in strs:
            n = _lcs(a, _norm(s_))
            if a and n >= 0.6 * len(a): dup.append({'line': l['text'], 'screen': s_, 'same': n})
    title = ' '.join(p['question'])   # (3) 위 제목과 같은 문장이 아래 자막으로 같이 뜨나 — 실제로 띄운 자막 덩어리(captions)로
    shown = {}   # 실제로 띄운 자막(captions)을 줄 단위로 다시 묶어 비교 — '뒀어요.' 같은 짧은 덩어리 오탐(12/3 gen_h6_2) 막기, 8글자 미만은 문장으로 안 본다
    for a_, b_, rows in captions(p): shown.setdefault(next(l['text'] for l in p['scenes'][0]['lines'] if _norm(' '.join(rows)) in _norm(l['text'])), a_)
    for line, a_ in shown.items():
        if len(_norm(line)) >= 8 and (same_text(line, title) or same_text(title, line)): dup.append({'caption': line, 'title': title, 't': round(a_, 2)})
    ok = not left and not dup
    msg = (f'자막 겹침 관문 {"통과" if ok else "걸림"}: 롱폼 자막 띠(y {lf_cap_top()}~, TallyFrame.tsx) 잘라 냄 · 띠 자리 남은 글자 {len(left)}프레임 · 같은 문장(롱폼 화면·제목) {len(dup)}건'
           + (f' — {left[:2]} {dup[:2]}' if not ok else ''))
    return ok, msg


def same_text(a, b, th=0.6):
    """a(정규화)의 th 이상이 b 안에 그대로 있나 — 같은 문장 두 번 판정(LCS)."""
    a, b = _norm(a), _norm(b)
    return bool(a) and _lcs(a, b) >= th * len(a)


CLAUSE_END = ('는데', '은데', '지만', '니까', '면서', '어서', '아서', '해서', '고', '면', '며', '서')


def _cap_chunks(text):
    """자막 덩어리(2행 이하)를 문장 단위로 — 12/3 '요즘은 34억을 조금'처럼 문장 중간에서 끊기지 않게.
    문장부호(. ? ! ,) 뒤 → 그래도 2행 넘으면 절 끝(는데·지만·고·면·서·며 …로 끝나는 어절) 뒤에서 나누고, 2행 안에 드는 만큼 앞에서부터 묶는다.
    절 하나가 혼자 2행을 넘을 때만 예전처럼 행 단위로 자른다."""
    fits = lambda t: len(_rows(t, CAP_PX, CAP_W)) <= 2
    pieces = []
    for sent in re.split(r'(?<=[.?!,])\s+', text.strip()):
        if fits(sent): pieces.append(sent); continue
        cur = []
        for w in sent.split():
            cur.append(w)
            if re.sub(r'[^가-힣]', '', w).endswith(CLAUSE_END): pieces.append(' '.join(cur)); cur = []
        if cur: pieces.append(' '.join(cur))
    out, cur = [], ''
    for pc in pieces:
        t = (cur + ' ' + pc).strip()
        if cur and not fits(t): out.append(cur); cur = pc
        else: cur = t
    if cur: out.append(cur)
    chunks = []
    for c in out:
        rows = _rows(c, CAP_PX, CAP_W); chunks += [rows[i:i + 2] for i in range(0, len(rows), 2)]
    return chunks


def captions(p):
    """줄마다 2행 이하 덩어리로 나누고, 그 줄 길이를 글자 수 비율로 나눠 [(시작초, 끝초, 행들)].
    위 제목(고리 질문)과 같은 줄은 자막을 띄우지 않는다 — 같은 문장이 화면에 두 번(12/3 coordinator: 실패)."""
    out, t = [], 0.0; title = ' '.join(p['question'])
    for l in p['scenes'][0]['lines']:
        rows = _rows(l['text'], CAP_PX, CAP_W); dur = l['frames'] / 30
        if len(_norm(l['text'])) >= 8 and same_text(l['text'], title): t += dur; continue
        chunks = _cap_chunks(l['text'])
        n = sum(len(''.join(c)) for c in chunks) or 1; a = t
        for c in chunks:
            b = a + dur * len(''.join(c)) / n; out.append((a, b, c)); a = b
        t += dur
    return out


# ── 화면 배치 후보(12/3 사장님 "다른 AI 도구들이 하는 대로 베껴라") — 고르지 않고 gen/optimize.py layout_for(Thompson)에 올린다 ──
#   fill        : SamurAIGPT/AI-Youtube-Shorts-Generator local/clipper.py _reframe_vertical(MIT, 원문 work/gen/shorts/LICENSE) —
#                 목표 비율이 원본보다 좁으면 crop_h=src_h·crop_w=int(crop_h×9/16), 짝수 내림, 얼굴(Haar 1.1·5·40×40) 가장 큰 것 가운데,
#                 얼굴이 한 번도 없으면 화면 가운데. 원본은 프레임마다 EMA 0.15로 따라가지만 여기 롱폼(판·차트)엔 얼굴이 거의 없어 구간 전체 가운데값 하나.
#                 = OpusClip "Fill"(help.opus.pro apply-the-layouts: 9:16을 가득 채우게 자르고 말하는 사람에 맞춤)
#   fit43_*     : OpusClip "Fit"(help.opus.pro: 원본을 4:3으로 자르고 위아래를 불투명 여백으로 채움, 세로 가운데) +
#                 Background 조절(help.opus.pro editor-background-controls: None/Blur/Color/Image) 셋 — image=그 편 실사(지금 쓰는 것), blur=롱폼 자체 흐림, color=검정
#   pad16_image : 지금까지 쓰던 배치(16:9 그대로, 좌우 48 여백, y 380, 배경 그 편 실사) — Fit+Image+Padding 꼴
#   Vizard: AI 리프레임(얼굴·화자 추적)만 공개, Fit/Fill 문서 못 찾음 · Klap: 확인 안 함 · Opus render-preferences API 문서: 못 읽음
LAYOUTS = {
    'pad16_image': '16:9 그대로 984 너비 · y 380 · 배경 실사(지금까지 쓰던 것)',
    'fit43_image': 'OpusClip Fit(4:3 자름·세로 가운데) + Background Image(그 편 실사)',
    'fit43_blur': 'OpusClip Fit(4:3 자름·세로 가운데) + Background Blur(롱폼 흐림)',
    'fit43_color': 'OpusClip Fit(4:3 자름·세로 가운데) + Background Color(검정)',
    'fill': 'SamurAIGPT _reframe_vertical / OpusClip Fill(9:16 가득, 얼굴 없으면 가운데)',
    'fit43_image_pad': 'OpusClip Fit(4:3 자름) + Background Image + Padding(좌우 48 — 지금 배치의 여백·위치 y 380)',
}


def _even(v): return int(v) // 2 * 2


def face_cx(video, rng, src_w=1920, src_h=None):
    """SamurAIGPT _reframe_vertical의 얼굴 찾기(Haar frontalface_default, scaleFactor 1.1·minNeighbors 5·minSize 40×40, 가장 큰 얼굴)를
    구간마다 1초 간격으로 — 찾은 얼굴 가운데 x의 중앙값, 하나도 없으면 None(원본: 화면 가운데)."""
    import cv2, imageio_ffmpeg, numpy as np
    hx = os.path.join(os.path.dirname(cv2.__file__), 'data', 'haarcascade_frontalface_default.xml')
    if not os.path.exists(hx): return 'no_cascade'   # 깔린 opencv 5.0에 Haar 파일이 없다(12/3) — 내려받기는 막혀 있어 원본의 '얼굴 없음' 경로(가운데)로
    xml = open(hx, 'rb').read().decode('utf-8')   # 한글 경로라 메모리로 읽음
    fs = cv2.FileStorage(xml, cv2.FILE_STORAGE_READ | cv2.FILE_STORAGE_MEMORY); cc = cv2.CascadeClassifier(); cc.read(fs.getFirstTopLevelNode())
    FF = imageio_ffmpeg.get_ffmpeg_exe(); xs = []
    for a, b in rng:
        t = a + 0.5
        while t < b:
            r = subprocess.run([FF, '-v', 'error', '-ss', f'{t:.2f}', '-i', video, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
            img = cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_GRAYSCALE) if r.stdout else None
            if img is not None:
                if src_h: img = img[:src_h]
                f = cc.detectMultiScale(img, scaleFactor=1.1, minNeighbors=5, minSize=(40, 40))
                if len(f): x, y, w, h = max(f, key=lambda z: z[2] * z[3]); xs.append(x + w / 2)
            t += 1.0
    return sorted(xs)[len(xs) // 2] if xs else None


def layout_geom(name, video=None, rng=None):
    """배치 이름 → 롱폼(자막 띠 잘라 낸 1920×lf_cap_top()) 자르기 (w,h,x,y)·얹을 자리 (x,y,w,h)·배경 종류."""
    sw, sh = 1920, lf_cap_top()
    if name == 'pad16_image':
        h = _even(sh * FG_W / sw); return {'crop': [sw, sh, 0, 0], 'fg': [FG_X, FG_Y, FG_W, h], 'bg': 'image'}
    if name == 'fit43_image_pad':
        cw = _even(sh * 4 / 3); return {'crop': [cw, sh, (sw - cw) // 2, 0], 'fg': [FG_X, FG_Y, FG_W, _even(FG_W * 3 / 4)], 'bg': 'image'}
    if name.startswith('fit43_'):
        cw = _even(sh * 4 / 3); h = _even(1080 * 3 / 4)
        return {'crop': [cw, sh, (sw - cw) // 2, 0], 'fg': [0, _even((1920 - h) / 2), 1080, h], 'bg': name.split('_')[1]}
    if name == 'fill':
        ratio = 9 / 16
        if ratio < sw / sh: cw, ch = _even(sh * ratio), _even(sh)
        else: cw, ch = _even(sw), _even(sw / ratio)
        cx = face_cx(video, rng, sw, sh) if video else None
        x = int(min(max((cx if isinstance(cx, (int, float)) else sw / 2) - cw / 2, 0), sw - cw))
        return {'crop': [cw, ch, x, 0], 'fg': [0, 0, 1080, 1920], 'bg': 'none', 'face_cx': cx}
    raise KeyError(name)


def render_cut(nm, layout='pad16_image'):
    """롱폼 완성본에서 줄 구간을 잘라 이어 붙이고(trim·concat) 9:16에 얹어 인코딩 → loudnorm.fix(B-42). work/renderlock.py로 감쌈.
    layout = LAYOUTS 중 하나(make.py auto는 optimize.layout_for가 고른다)."""
    import imageio_ffmpeg
    sys.path.insert(0, VID); import loudnorm
    from renderlock import render_lock
    FF = imageio_ffmpeg.get_ffmpeg_exe()
    d = os.path.join(OUT, nm); pf = os.path.join(d, 'props.json'); p = json.load(open(pf, encoding='utf-8'))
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
    if not os.path.exists(p['video']): p['video'] = source_video(p['gen']['from_ep'])
    G = layout_geom(layout, p['video'], rng); p['layout'] = dict(G, name=layout)
    json.dump(p, open(pf, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    tail = TAIL / 30   # 끝 여백(기존 TAIL 36프레임) — 롱폼 다음 줄이 새어 나오지 않게 마지막 화면 멈춤·무음
    total = sum(b - a for a, b in rng) + tail
    fc = []
    for i, (a, b) in enumerate(rng):
        fc.append(f'[0:v]trim=start={a:.3f}:end={b:.3f},setpts=PTS-STARTPTS[v{i}];[0:a]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b - a - 0.03:.3f}:d=0.03[a{i}]')
    fc.append(''.join(f'[v{i}][a{i}]' for i in range(len(rng))) + f'concat=n={len(rng)}:v=1:a=1[cv0][ca0]')
    fc.append(f'[cv0]tpad=stop_mode=clone:stop_duration={tail:.3f}[cv];[ca0]apad=pad_dur={tail:.3f}[ca]')
    (cw, ch, cx, cy), (fx, fy, fw, fh) = G['crop'], G['fg']
    fc.append(f'[cv]fps=30,crop={cw}:{ch}:{cx}:{cy},scale={fw}:{fh}[fgs]')   # 롱폼 자체 자막 띠(y {lf_cap_top()}~)는 ch에서 이미 빠짐(12/3)
    if G['bg'] == 'image':
        fc.append('[1:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,eq=brightness=-0.10[bg];[fgs]null[fg]')
    elif G['bg'] == 'blur':   # OpusClip Background Blur — 롱폼 자체를 가득 채워 흐림
        fc.append('[fgs]split[fg][fgb];[fgb]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=30:3,eq=brightness=-0.15[bg]')
    elif G['bg'] == 'color':  # OpusClip Background Color — 검정
        fc.append(f'color=c=black:s=1080x1920:r=30:d={total + 1:.3f}[bg];[fgs]null[fg]')
    else:                     # fill — 배경 없음(롱폼이 화면 전체)
        fc.append(f'color=c=black:s=1080x1920:r=30:d={total + 1:.3f}[bg];[fgs]null[fg]')
    fc.append(f'[bg][fg]overlay={fx}:{fy}:shortest=0[s0];[s0][2:v]overlay=0:0[s1]')
    last = 's1'
    for i, (a, b, _) in enumerate(caps):
        fc.append(f"[{last}][{3 + i}:v]overlay=0:0:enable='between(t,{a:.3f},{b - 0.001:.3f})'[s{i + 2}]"); last = f's{i + 2}'
    ins = ['-i', p['video'], '-i', os.path.join(VID, 'public', p['bg']['src']), '-loop', '1', '-i', os.path.join(ov, 'title.png')]
    for i in range(len(caps)): ins += ['-loop', '1', '-i', os.path.join(ov, f'c{i:02d}.png')]
    raw = os.path.join(d, 'raw.mp4'); mp4 = os.path.join(d, nm + '.mp4')
    script = os.path.join(d, 'cut_filter.txt'); open(script, 'w', encoding='utf-8').write(';\n'.join(fc))
    cmd = [FF, '-y', '-v', 'error', *ins, '-filter_complex_script', script, '-map', f'[{last}]', '-map', '[ca]', '-t', f'{total:.3f}',
           '-r', '30', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', raw]
    with render_lock(f'gen/shorts cut {nm} {layout}', wait_min=120):
        r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode or not os.path.exists(raw): print('CUT_FAIL', r.stderr[-800:]); return 1
    import shutil; shutil.copy(raw, mp4)
    m = loudnorm.fix(mp4); print('음량 맞춤', m)
    if m.get('TP', -99) > -1:   # 12/3 gen_h6_2: 13줄 이어 붙인 자리에서 참 피크 +1.0이 fix 뒤에도 남음 → 소리만 리미터(-2 dB) 한 번 더
        tmp = os.path.join(d, 'lim.mp4')
        subprocess.run([FF, '-y', '-v', 'error', '-i', mp4, '-map', '0:v:0', '-map', '0:a:0', '-c:v', 'copy', '-af', 'alimiter=limit=0.79:level=false',
                        '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', tmp], check=True)
        shutil.move(tmp, mp4); print('리미터 뒤', loudnorm.measure(mp4))
    print(mp4, layout); print('CUT_DONE'); return 0


def frames(nm, ts=(1, 10, 20, 22)):
    """눈으로 볼 프레임 t01·t10·… png와 한 장 모음 sheet.jpg(out/<이름>/). 한글 경로라 imencode로 쓴다."""
    import cv2, imageio_ffmpeg, numpy as np
    FF = imageio_ffmpeg.get_ffmpeg_exe(); d = os.path.join(OUT, nm); mp4 = os.path.join(d, nm + '.mp4'); ims = []
    for t in ts:
        r = subprocess.run([FF, '-v', 'error', '-ss', str(t), '-i', mp4, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'], capture_output=True)
        if not r.stdout: continue
        open(os.path.join(d, f't{t:02d}.png'), 'wb').write(r.stdout)
        ims.append(cv2.resize(cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR), (360, 640)))
    if ims: open(os.path.join(d, 'sheet.jpg'), 'wb').write(cv2.imencode('.jpg', np.hstack(ims), [cv2.IMWRITE_JPEG_QUALITY, 85])[1].tobytes())
    return [os.path.join(d, f't{t:02d}.png') for t in ts]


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


def meta(p):
    """올릴 제목·설명·롱폼 videoId(learn/<편>.json) — gates와 auto가 같은 값을 쓴다."""
    f = os.path.join(GEN, 'learn', p['gen']['from_ep'] + '.json'); L = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else {}
    # C5(CUTOVER, video-producer SKILL 202행 '해시태그 빼고 35자·숫자 1~2'): 말을 새로 짓지 않고 화면 질문(두 줄)에서 고른다 —
    #   통째 → '?' 있는 줄 → 나머지 줄 순서로 처음 통과하는 것. 하나도 없으면 RuntimeError(gen/legacy/shorts.py title_check)
    tc = __import__('legacy.shorts', fromlist=['x']).title_check
    cands = [' '.join(p['question'])] + sorted(p['question'], key=lambda r: '?' not in r)
    title = next((c + ' #shorts' for c in cands if not tc(c + ' #shorts')), None)
    if title is None:
        bad = tc(cands[0] + ' #shorts'); raise RuntimeError('; '.join(bad))
    desc = (f"전체 계산: https://youtu.be/{L.get('videoId', '')}\n\n" if L.get('videoId') else '') + f"자료: {p['base']}\n배경 영상: {p['credits']}\nAI 음성 내레이션"
    return title, desc, L.get('videoId')


def facts_check(nm):
    """사실 관문(12/3 coordinator '틀리면 그 구간은 내보내지 않는다'): out/<이름>/facts.json(화면 숫자를 국토교통부 실거래 원자료로 다시 받아 본 기록).
    ok false → 막음. 숫자가 화면(제목·줄)에 있는데 기록이 없거나 기록의 줄이 지금 줄과 다르면 '확인 안 함'으로 막음."""
    d = os.path.join(OUT, nm); p = json.load(open(os.path.join(d, 'props.json'), encoding='utf-8'))
    lines = [l['text'] for s in p['scenes'] for l in s['lines']]
    f = os.path.join(d, 'facts.json'); F = json.load(open(f, encoding='utf-8')) if os.path.exists(f) else None
    if F and F.get('lines') and F['lines'] != lines: F = None
    if F is None:
        if re.search(r'\d', ' '.join(p['question'] + lines)): return False, '화면 숫자 사실 확인 안 함(facts.json 없음·구간 바뀜)'
        return True, '화면에 숫자 없음'
    return bool(F.get('ok')), (F.get('why') or '')[:200]


def gates(nm):
    """ytupload.upload(work/ytupload.py L30~)의 관문을 같은 순서·같은 함수로. 업로드(videos.insert)는 부르지 않는다."""
    d = os.path.join(OUT, nm); mp4 = os.path.join(d, nm + '.mp4'); p = json.load(open(os.path.join(d, 'props.json'), encoding='utf-8'))
    import aitell, ytplaceholder, lfrender, safezone, bgcheck, shortsdaily
    sys.path.insert(0, os.path.join(WORK, 'research', 'cardshorts')); import emptyscan
    sys.path.insert(0, VID); import loudnorm
    res = [('사실(facts.json)',) + tuple(facts_check(nm))]
    try: title, desc, _ = meta(p); res.append(('쇼츠 제목 C5', True, title))
    except RuntimeError as e: title, desc = ' '.join(p['question']), ''; res.append(('쇼츠 제목 C5', False, str(e)))
    ok, msg, hits = aitell.gate_text(re.sub(r'https?://\S+', ' ', title + '\n\n' + desc), False); res.append(('AI 티(제목·설명)', ok, msg))
    ok_o, m_o = aitell.upload_owner_gate(title, desc, p); res.append(('사장님 금지 말(제목·설명·말·자막, 12/18)', ok_o, ' / '.join(m_o[:3])))
    other = [x for x in ytplaceholder.find(title + '\n' + desc) if x != 'VIDEOID']; res.append(('자리표시자', not other, str(other)))
    res.append(('화면(롱폼)',) + tuple(lfrender.screen_ok_for_upload(mp4)))
    res.append(('안전 영역',) + tuple(safezone.gate(mp4)))
    res.append(('0초 글자',) + tuple(emptyscan.gate_fade0(mp4)))
    if safezone.is_vertical(mp4): res.append(('A-49',) + tuple(shortsdaily.a49_check(mp4, os.path.join(d, 'review.md'))))
    res.append(('디자인',) + tuple(bgcheck.gate(mp4)))
    res.append(('음량',) + tuple(loudnorm.gate(mp4)))
    if p.get('mode') == 'cut': res.append(('자막 겹침(gen/shorts 자체)',) + tuple(dup_gate(nm)))
    rep = [f'# {nm} ytupload 관문(업로드 안 함)', '', f'제목(시험): {title}', '', '| 관문 | 결과 | 메시지 |', '|---|---|---|'] + \
          [f'| {a} | {"통과" if o else "막힘"} | {str(m)[:200]} |' for a, o, m in res]
    open(os.path.join(d, 'gates.md'), 'w', encoding='utf-8').write('\n'.join(rep) + '\n')
    for a, o, m in res: print(f'  {"통과" if o else "막힘"} {a}: {str(m)[:160]}')
    return all(o for _, o, _ in res)


# ── 한 명령(12/3): 롱폼 고르기 → 구간 고르기 → 배치(Thompson) → 렌더 → 관문 → 올리기(ytupload.upload) → 칸 장부 ──────────────
#   py -3.12 work/gen/shorts/make.py auto [편] [--upload]
#   기본은 시험(dry): ytupload.upload를 그대로 부르되 service()를 가로채 videos.insert 앞에서 멈춘다(관문 9개는 ytupload 코드 그대로 돈다),
#   칸 장부는 진짜 research/slots.json 대신 out/<이름>/slot_entry.json에 쓴다(slots.json은 patrol·health·naverpost·aitell·cafe가 읽는다).
#   --upload: 진짜 올림(private) → c1clips_up.fix_synth로 publishAt·containsSyntheticMedia True → log.jsonl 한 줄 → optimize.link → slots.json 칸 채움.
class DryRun(Exception): pass


def latest_eps():
    """meta.json에 완성본(video)이 있고 롱폼 props(work/video/<편>.json)가 있는 편, 완성본 최신순."""
    out = []
    for ep in os.listdir(EPS):
        f = os.path.join(EPS, ep, 'meta.json')
        if not os.path.exists(f): continue
        try: v = json.load(open(f, encoding='utf-8')).get('video')
        except Exception: continue
        if v and os.path.exists(v) and os.path.exists(os.path.join(VID, ep.replace('-', '').lower() + '.json')): out.append((os.path.getmtime(v), ep))
    return [ep for _, ep in sorted(out, reverse=True)]


def next_slot(S, kind='shorts'):
    """lead_hours 지난 첫 빈 칸(gates_ok 없음) — 없으면 cadence 시각으로 마지막 칸 다음 날."""
    import datetime
    now = datetime.datetime.now(); lead = datetime.timedelta(hours=S['lead_hours'][kind])
    for x in sorted(S['slots'], key=lambda x: x['at']):
        if x['kind'] == kind and not x.get('gates_ok') and datetime.datetime.strptime(x['at'], '%Y-%m-%d %H:%M') >= now + lead: return x['at'], 'fill'
    last = max(datetime.datetime.strptime(x['at'], '%Y-%m-%d %H:%M') for x in S['slots'] if x['kind'] == kind)
    return (last + datetime.timedelta(days=1)).strftime('%Y-%m-%d %H:%M'), 'new'


def upload_stage(nm, at, live=False):
    import ytupload
    # C4(CUTOVER): 옛 shortsdaily.publish 순서 그대로 — 경쟁(C6, auto에서) 뒤 shortsdaily.gate()(감사 정지 스위치·하루 DAY_CAP편·MIN_GAP_H 간격),
    #   SHORTS_FORCE=1이면 넘김(옛 코드 그대로). 막히면 올리지 않는다(시험도 같은 판정을 받는다).
    import shortsdaily
    g4 = shortsdaily.gate()
    if g4 and os.environ.get('SHORTS_FORCE') != '1': return {'ok': False, 'dry': not live, 'msg': f'쇼츠 하루 한도(shortsdaily.gate, C4): {g4}'}
    d = os.path.join(OUT, nm); p = json.load(open(os.path.join(d, 'props.json'), encoding='utf-8'))
    title, desc, _ = meta(p)
    # ytupload의 A-49 관문(shortsdaily.a49_review)은 research/cardshorts/<mp4 이름 앞머리>/review.md만 찾는다 — 기존 쇼츠와 같은 자리에 둔다(mp4는 .gitignore)
    import shutil
    cs = os.path.join(WORK, 'research', 'cardshorts', nm); os.makedirs(cs, exist_ok=True)
    mp4 = os.path.join(cs, nm + '.mp4'); shutil.copy(os.path.join(d, nm + '.mp4'), mp4); shutil.copy(os.path.join(d, 'review.md'), os.path.join(cs, 'review.md'))
    if not live:
        real = ytupload.service
        def stop(): raise DryRun()
        ytupload.service = stop
        try: ytupload.upload(mp4, title, desc, privacy='private', props=p)
        except DryRun: return {'ok': True, 'dry': True, 'msg': 'ytupload.upload 관문 전부 통과 → videos.insert 직전에 멈춤(시험)'}
        except SystemExit as e: return {'ok': False, 'dry': True, 'msg': f'ytupload.upload 관문이 막음(exit {e.code})'}
        finally: ytupload.service = real
        return {'ok': False, 'dry': True, 'msg': 'service()를 안 부름 — 확인 필요'}
    import datetime
    sys.path.insert(0, os.path.join(WORK, 'research', 'cardshorts')); import c1clips_up
    try: vid = ytupload.upload(mp4, title, desc, privacy='private', props=p)
    except SystemExit as e: return {'ok': False, 'dry': False, 'msg': f'ytupload.upload 관문이 막음(exit {e.code})'}
    pub = datetime.datetime.strptime(at, '%Y-%m-%d %H:%M').replace(tzinfo=datetime.timezone(datetime.timedelta(hours=9))).isoformat()
    echo = c1clips_up.fix_synth(vid, {'publishAt': pub})
    _, _, long_id = meta(p)
    row = {'at': datetime.datetime.now().strftime('%Y-%m-%dT%H:%M:%S'), 'id': vid, 'title': title, 'layout': 'gen/' + p['layout']['name'], 'music': False,
           'facts': os.path.join(EPS, p['gen']['from_ep'], 'facts.txt').replace('\\', '/'), 'spec': f'work/gen/shorts/out/{nm}/props.json',
           'd7_views': None, 'd7_subs': None, 'publishAt': pub, 'from_long': long_id, 'synth_update_echo': echo}
    open(os.path.join(WORK, 'research', 'cardshorts', 'log.jsonl'), 'a', encoding='utf-8').write(json.dumps(row, ensure_ascii=False) + '\n')
    import optimize
    optimize.link('shorts_pick', nm.rsplit('_', 1)[0], vid); optimize.link('shorts_layout', nm, vid)
    return {'ok': True, 'dry': False, 'id': vid, 'publishAt': pub, 'msg': 'https://youtu.be/' + vid}


def slot_stage(nm, at, how, up, live=False):
    import datetime
    d = os.path.join(OUT, nm); p = json.load(open(os.path.join(d, 'props.json'), encoding='utf-8'))
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M')
    e = {'at': at, 'kind': 'shorts', 'item': f"{nm} ({p['gen']['from_ep']} 잘라 쓰기 · 배치 {p['layout']['name']}) — " + (f"예약 {up.get('id')}" if up.get('id') else '시험(올리지 않음)'),
         'owner': 'gen/shorts make.py auto', 'gates_ok': now if up['ok'] else None, 'note': f"make.py auto {now}: {up['msg']}", 'how': how}
    if not live:
        json.dump({'dry': True, 'would_write': 'work/research/slots.json', 'entry': e}, open(os.path.join(d, 'slot_entry.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        return os.path.join(d, 'slot_entry.json')
    f = os.path.join(WORK, 'research', 'slots.json'); S = json.load(open(f, encoding='utf-8'))
    x = next((x for x in S['slots'] if x['kind'] == 'shorts' and x['at'] == at), None)
    if x: x.update({k: v for k, v in e.items() if k != 'how'})
    else: S['slots'].append({k: v for k, v in e.items() if k != 'how'})
    tmp = f + '.tmp'; json.dump(S, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(tmp, f)
    return f


def auto(ep=None, live=False):
    """사람 손 없이 쇼츠 한 편. 막히면 이유를 남기고 다음 후보(배치 → 구간 → 편)로."""
    import optimize
    log = {'start': __import__('datetime').datetime.now().isoformat(timespec='seconds'), 'live': live, 'steps': []}
    say = lambda *m: (print(' ', *m), log['steps'].append(' '.join(str(x) for x in m)))
    try: optimize.collect('shorts_layout'); say('배치 점수 모음(ytanalytics averageViewPercentage)')
    except Exception as e: say('배치 점수 모으기 실패(사전분포 없이 뽑음):', str(e)[:120])
    S = json.load(open(os.path.join(WORK, 'research', 'slots.json'), encoding='utf-8'))
    for e in ([ep] if ep else latest_eps()):
        say('롱폼', e)
        for i in range(1, NUM_CLIPS + 1):
            unit = f"gen_{e.replace('-', '').lower()}_{i}"; d = os.path.join(OUT, unit)
            spec = f'work/gen/shorts/out/{unit}/props.json'
            if any(r.get('spec') == spec for r in (json.loads(l) for l in open(os.path.join(WORK, 'research', 'cardshorts', 'log.jsonl'), encoding='utf-8') if l.strip())):
                say(unit, '이미 올림'); continue
            if not live and ep is None and os.path.exists(os.path.join(d, 'slot_entry.json')): say(unit, '이미 시험함'); continue
            got = pick(e, only=[i])
            if not got: say(unit, '구간 없음(끝 판정 통과 짝 없음)'); continue
            nm = got[0][0]; say('구간', got[0])
            pp = json.load(open(os.path.join(OUT, nm, 'props.json'), encoding='utf-8'))
            try:   # C6(CUTOVER): 재료 고른 직후 경쟁 쇼츠 5편 — 미만이면 만들지 않는다. 검색어 = 화면 질문(경쟁 제목은 gen/yt/cache에만)
                q0 = ' '.join(pp['question']).rstrip('?'); w = re.sub(r'[^\w\s]', ' ', pp['question'][0]).split()
                for q in dict.fromkeys([q0, pp['question'][0], ' '.join(w[:2]), w[0]]):   # 옛 관문 문구 '검색어를 넓힌다' — 화면 질문에서 점점 짧게(새 말 안 지음)
                    ok6, why6 = __import__('legacy.shorts', fromlist=['x']).compete(nm, q)
                    if ok6: break
                if not ok6: raise RuntimeError(why6)
                say('경쟁', why6)
                meta(pp)   # C5 제목 — 렌더 전에 먼저 걸러 렌더를 아낀다
                okf, whyf = facts_check(nm)
                if not okf: raise RuntimeError('사실: ' + whyf)
            except RuntimeError as err: say(nm, '만들지 않음:', str(err)[:200]); continue   # 'as e'는 편 변수 e를 지운다(12/3 UnboundLocalError)
            tried = []
            while True:
                lay = optimize.layout_for(nm, LAYOUTS, exclude=tried)
                if not lay: say(nm, '남은 배치 없음'); break
                say('배치', lay, '(Thompson)')
                try: rc = render_cut(nm, lay)
                except Exception as err:   # renderlock.Busy(다른 렌더가 120분 넘게 잡음) — 배치 탓이 아니니 관문 기록에 넣지 않고 이번 회차를 멈춘다
                    if type(err).__name__ != 'Busy': raise
                    say('렌더 줄 막힘 — 이번 회차 멈춤:', str(err)[:120]); return 2
                if rc: optimize.layout_gate(nm, lay, False, '렌더 실패'); tried.append(lay); continue
                ok = gates(nm); g = open(os.path.join(d, 'gates.md'), encoding='utf-8').read()
                optimize.layout_gate(nm, lay, ok, ' / '.join(l for l in g.splitlines() if '| 막힘 |' in l))
                if ok: break
                say(lay, '관문 막힘 →', [l.split('|')[1].strip() for l in g.splitlines() if '| 막힘 |' in l]); tried.append(lay)
            if not lay: continue
            frames(nm)
            at, how = next_slot(S); up = upload_stage(nm, at, live); say('올리기', up)
            if not up['ok']: continue
            say('칸 장부', slot_stage(nm, at, how, up, live), at, how)
            log.update(done=nm, layout=lay, slot=at)
            json.dump(log, open(os.path.join(d, 'auto.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
            return 0
    say('이번에 낼 쇼츠 없음'); return 1


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] == 'pick':
        for o in pick(a[1], only=[int(x) for x in a[2].split(',')] if len(a) > 2 else None): print('  ', o)
    elif a[0] == 'render': sys.exit(render(a[1]))
    elif a[0] == 'cut': sys.exit(render_cut(a[1], a[2] if len(a) > 2 else 'pad16_image'))
    elif a[0] == 'frames': print(frames(a[1]))
    elif a[0] == 'auto':
        args = [x for x in a[1:] if not x.startswith('--')]
        sys.exit(auto(args[0] if args else None, live='--upload' in a))
    elif a[0] == 'gates': sys.exit(0 if gates(a[1]) else 1)
