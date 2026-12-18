# W-1·G-1 쇼츠 예약 업로드 (10/12 PD, c1clips_up.py 그대로 — 롱폼 주소·편은 upload.json의 from_long·ep에서) — cardshorts/<편>/upload.json + review.md '판정: 통과' 줄이 있어야 올린다.
#   py -3.12 work/research/cardshorts/c1clips_up.py <편이름>            # videos.insert(private + publishAt) → videos.list로 확인 → log.jsonl 한 줄
#   py -3.12 work/research/cardshorts/c1clips_up.py <편이름> --replace     # 10/11 v2 교체: 새 판을 같은 publishAt으로 올린 뒤, 옛 예약 영상은 삭제하지 않고 publishAt만 빼서 비공개로 둔다
#                                                                          (review.md '판정(v2): 통과' 줄 필요 · log.jsonl의 그 편 줄 id를 새 것으로 바꾸고 replaced_id를 남김)
#   py -3.12 work/research/cardshorts/c1clips_up.py <편이름> --check [--fix]   # 올린 영상 상태만 다시 본다(--fix: AI 합성 표시 비었으면 다시 씀)
import os, sys, json, re, hashlib, datetime
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.normpath(os.path.join(HERE, '..', '..'))
REPO = os.path.dirname(WORK)
sys.path.insert(0, WORK)
import ytupload, aitell, ytplaceholder

KST = datetime.timezone(datetime.timedelta(hours=9))


def show(yt, vid):
    v = yt.videos().list(part='snippet,status,contentDetails', id=vid).execute()['items'][0]
    st, sn = v['status'], v['snippet']
    keys = ['uploadStatus', 'privacyStatus', 'publishAt', 'embeddable', 'publicStatsViewable', 'selfDeclaredMadeForKids', 'madeForKids', 'containsSyntheticMedia', 'license']
    print('확인 videos.list:', {k: st.get(k) for k in keys})
    print('  snippet:', {'title': sn['title'], 'categoryId': sn.get('categoryId'), 'defaultLanguage': sn.get('defaultLanguage'), 'defaultAudioLanguage': sn.get('defaultAudioLanguage')},
          '| 길이', v['contentDetails'].get('duration'))
    return v


STATUS_KEEP = ('privacyStatus', 'publishAt', 'embeddable', 'publicStatsViewable', 'selfDeclaredMadeForKids', 'license')


def fix_synth(vid, up):
    """AI 합성 표시(containsSyntheticMedia)를 force-ssl 토큰 videos.update로 한 번 더 쓰고, 응답에 True가 돌아오는지 본다.
    실측 10/10 aYCWFSzynJI: insert 본문에 True를 넣어도 videos.list는 이 필드를 아예 돌려주지 않는다(롱폼 eTjVs1vDTwg도 같음).
    update 응답은 True를 돌려준다 → 확인 근거는 update 응답. 아직 비공개(예약) 영상만 — publishAt·privacyStatus를 그대로 함께 보낸다."""
    import f2_coupang
    yt2 = f2_coupang.service()
    st = yt2.videos().list(part='status', id=vid).execute()['items'][0]['status']
    if st.get('privacyStatus') != 'private': print('고치지 않는다: 이미 공개된 영상', st.get('privacyStatus')); return
    body = {k: st[k] for k in STATUS_KEEP if k in st}
    body.update(privacyStatus='private', publishAt=up['publishAt'], containsSyntheticMedia=True)
    r = yt2.videos().update(part='status', body={'id': vid, 'status': body}).execute()
    echo = r['status'].get('containsSyntheticMedia')
    print('videos.update 응답 containsSyntheticMedia =', echo, '| publishAt', r['status'].get('publishAt'), '| privacy', r['status'].get('privacyStatus'))
    return echo


def unschedule(vid):
    """옛 예약 영상을 지우지 않고 publishAt만 뺀다 — status 전체를 넘긴다(privacy private · embeddable·publicStatsViewable·selfDeclaredMadeForKids·license 유지)."""
    import f2_coupang
    yt2 = f2_coupang.service()
    st = yt2.videos().list(part='status', id=vid).execute()['items'][0]['status']
    if st.get('privacyStatus') != 'private': print('건드리지 않는다: 이미 공개됨', vid, st.get('privacyStatus')); return None
    body = {k: st[k] for k in STATUS_KEEP if k in st and k != 'publishAt'}
    body.update(privacyStatus='private', containsSyntheticMedia=True)
    r = yt2.videos().update(part='status', body={'id': vid, 'status': body}).execute()['status']
    back = yt2.videos().list(part='status', id=vid).execute()['items'][0]['status']
    print('옛 영상', vid, '→ 응답', {k: r.get(k) for k in ('privacyStatus', 'publishAt')}, '| 다시 읽음',
          {k: back.get(k) for k in ('privacyStatus', 'publishAt', 'embeddable', 'publicStatsViewable', 'selfDeclaredMadeForKids')})
    return back


def gates(d, up):
    """A-49 + 음량 관문(shortsdaily.upload_gates). 이 편 폴더의 review.md를 바로 넘긴다 — mp4 이름 앞머리 짐작에 기대지 않음."""
    import shortsdaily
    ok, msgs = shortsdaily.upload_gates(os.path.join(REPO, up['mp4']), os.path.join(d, 'review.md'))
    for m in msgs: print(m)
    return ok, msgs

def main(name, check_only=False):
    d = os.path.join(HERE, name); up = json.load(open(os.path.join(d, 'upload.json'), encoding='utf-8'))
    yt = ytupload.service()
    if check_only:
        g_ok, g_msgs = gates(d, up)   # 12/1: --check도 A-49·음량을 먼저 잰다(올린 편 점검·올리기 전 점검)
        if not g_ok and '--fix' not in sys.argv: print('멈춤: A-49·음량 관문 걸림 — review.md 줄을 렌더 프레임으로 재서 채우거나 교체 판(--replace)'); return 15
        if not up.get('id'): print('아직 안 올림'); return 1
        v = show(yt, up['id'])
        if '--fix' in sys.argv: up['synth_update_echo'] = fix_synth(up['id'], up); v = show(yt, up['id'])
        up['status'] = {k: v['status'].get(k) for k in ('privacyStatus', 'publishAt', 'embeddable', 'publicStatsViewable', 'selfDeclaredMadeForKids')}
        json.dump(up, open(os.path.join(d, 'upload.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        return 0
    replace = '--replace' in sys.argv
    if up.get('id') and not replace: print('이미 올림:', up['id']); show(yt, up['id']); return 0
    if replace and (up.get('v') or 1) < 2: print('올리지 않는다: upload.json v가 2 이상 아님(새 판 mp4·제목 확인)'); return 3
    rv = open(os.path.join(d, 'review.md'), encoding='utf-8').read() if os.path.exists(os.path.join(d, 'review.md')) else ''
    mark = rf'^판정\(v{up["v"]}\): 통과' if replace else r'^판정: 통과'   # 10/14: v3부터도 같은 길(그 판 판정 줄)
    if not re.search(mark, rv, re.M): print('올리지 않는다: review.md에 판정 줄 없음', mark); return 3
    import w1g1clips_check as fc   # 10/14 꼴 관문 ⓐ~ⓓ(today.md 벤치마크 쇼츠 2판) — 새 편은 전부 통과, --replace(이미 잡힌 칸 고친 판)는 못 고친 항목이 review.md '꼴 관문 미반영: ⓐ…' 줄에 있어야
    hits = fc.form_check(name, up.get('layout', 'c1clip'), upload=not replace)
    if hits:
        unfixed = (re.search(r'^꼴 관문 미반영:(.*)$', rv, re.M) or [None, ''])[1]
        left = [h for h in hits if not (replace and h[0] in unfixed)]
        if left: print('올리지 않는다: 꼴 관문', *left, sep='\n  '); return 9
        print('꼴 관문: 고친 판 · 미반영 기록 있음 —', unfixed.strip())
    import emptyscan   # 10/15 회의 지시 ④: 0초 화면 빈 곳도 40% 이하
    e0 = emptyscan.frame0(os.path.join(REPO, up['mp4']))[0]
    if e0 > emptyscan.LIMIT0: print(f'올리지 않는다: 0초 화면 빈 곳 {e0:.0%} > {emptyscan.LIMIT0:.0%} — 첫 장에 칸·띠·답 숫자를 0초부터'); return 10
    old = up.get('id') if replace else None
    pub =datetime.datetime.fromisoformat(up['publishAt'])
    if pub <= datetime.datetime.now(KST) + datetime.timedelta(minutes=15): print('올리지 않는다: publishAt이 15분 안이거나 지났다', up['publishAt']); return 4
    title, desc = up['title'], up['description']
    if not up.get('from_long') or not desc.splitlines()[0].rstrip().startswith('전체 계산: https://youtu.be/' + up['from_long']): print('올리지 않는다: 설명 첫 줄에 롱폼 링크 없음'); return 5
    if '#shorts' not in title: print('올리지 않는다: 제목에 #shorts 없음'); return 5
    import disclaim   # 10/14 회의 지시: 끝 줄 면책(A23)을 뺀 대신 설명란 '권유 아님' 줄 필수
    if not disclaim.line(desc): print('올리지 않는다:', disclaim.NEED); return 5
    ok, msg, hits = aitell.gate_text(re.sub(r'https?://\S+', ' ', title + '\n\n' + desc), False)
    if not ok: aitell.refuse(msg, hits); return 6
    print(msg)
    props_f = os.path.join(REPO, 'work', 'video', name + '.json')   # 12/18 관문 구멍: 사장님 금지 말(쯤·정도·가까이·세는 과정·예고)을 제목·설명·말·자막 모두에(aitell.upload_owner_gate)
    if not os.path.exists(props_f): print('올리지 않는다: props 없음 — 말·자막을 잴 수 없다', props_f); return 6
    ok_o, m_o = aitell.upload_owner_gate(title, desc, json.load(open(props_f, encoding='utf-8')),   # 12/18 표지 글자(OCR)·표지가 mp4보다 먼저 만든 파일인지도
                                         cover=os.path.join(REPO, up['cover']) if up.get('cover') else None, mp4=os.path.join(REPO, up['mp4']))
    for x in m_o: print(x)
    if not ok_o: print('올리지 않는다: 사장님 금지 말(편집 통과로도 못 넘김)'); return 6
    import shortsay, tilesync   # 12/18 진행 담당 (a)(b): 말 전체 aitell script exit 0 · 칸이 숫자 말보다 먼저/안 보임/순서 뒤바뀜 없음(sn1s_half·sn1s_peak v2 반려)
    if shortsay.gate(shortsay.props_texts(name), name): print('올리지 않는다: 말 관문(aitell script)'); return 6
    if tilesync.main(name): print('올리지 않는다: 칸·말 맞춤'); return 7
    if ytplaceholder.find(title + '\n' + desc): print('올리지 않는다: 자리표시자', ytplaceholder.find(title + '\n' + desc)); return 7
    mp4 = os.path.join(REPO, up['mp4'])
    g_ok, _ = gates(d, up)   # 12/1 benchmark ②2: A-49(review.md 'A-49:'·'끝 줄:'·'0~3초 큰 글자:') + 음량 B-42 — ytupload.upload와 같은 값
    if not g_ok: print('올리지 않는다: A-49·음량 관문'); return 15
    import safezone   # 10/16 사장님 '숏츠는 영상이 왜 이렇게 잘려' — 글자 상자가 유튜브 버튼·제목 밑(위 288·아래 672·왼쪽 48·오른쪽 192px)이나 화면 끝에 있으면 막는다(research/cardshorts/safe-zone-1016.md)
    ok_sz, msg_sz = safezone.gate(mp4)
    print(msg_sz)
    if not ok_sz: print('올리지 않는다: 안전 영역 관문'); return 11
    import bgcheck   # 10/16 디자인 기준 v3: 모든 장면 뒤 실사 배경 + 자막 한 줄 72px 기준(research/visual/design-spec-1016.md)
    ok_bg, msg_bg = bgcheck.gate(mp4)
    print(msg_bg)
    if not ok_bg: print('올리지 않는다: 디자인 관문(배경·자막)'); return 12
    from googleapiclient.http import MediaFileUpload
    body = {'snippet': {'title': title[:100], 'description': desc[:5000], 'tags': [t.strip() for t in up['tags'].split(',') if t.strip()],
                        'categoryId': '27', 'defaultLanguage': 'ko', 'defaultAudioLanguage': 'ko'},
            'status': {'privacyStatus': 'private', 'publishAt': up['publishAt'], 'embeddable': True, 'publicStatsViewable': True,
                       'selfDeclaredMadeForKids': False, 'containsSyntheticMedia': True}}
    req = yt.videos().insert(part='snippet,status', body=body, media_body=MediaFileUpload(mp4, chunksize=8 * 1024 * 1024, resumable=True))
    res = None
    while res is None:
        status, res = req.next_chunk()
        if status: print(f'업로드 {int(status.progress() * 100)}%', flush=True)
    vid = res['id']; print('완료 https://youtu.be/' + vid)
    print('insert 응답 status:', res.get('status'))
    up['synth_insert_echo'] = res.get('status', {}).get('containsSyntheticMedia')
    import time
    for k in range(4):   # 10/17 00:2x d1s_when: 올린 직후 videos.update 403(처리 중) → 옛 예약을 못 풀고 멈춤. 기다렸다 다시
        try: up['synth_update_echo'] = fix_synth(vid, up); break
        except Exception as e:
            print('videos.update 다시 시도', k + 1, str(e)[:120]); time.sleep(30)
    if up.get('cover'): up['cover_set'] = ytupload.set_cover(yt, vid, os.path.join(REPO, up['cover']))   # 11/2 PD 쇼츠 표지 실측(벤치마크 today 지시, ytupload.set_cover 주석) — 공개 뒤 oardefault·oar2 비교
    v = show(yt, vid)
    if v['status'].get('publishAt') is None or v['status'].get('privacyStatus') != 'private': print('새 판 예약 확인 실패 — 옛 예약을 건드리지 않는다'); return 8
    if old:
        back = unschedule(old)
        up.setdefault('replaced', []).append({'id': old, 'unscheduled_at': datetime.datetime.now(KST).strftime('%Y-%m-%d %H:%M:%S'),
                                              'status_after': {k: (back or {}).get(k) for k in ('privacyStatus', 'publishAt')}})
    up.update(id=vid, uploaded_at=datetime.datetime.now(KST).strftime('%Y-%m-%d %H:%M:%S'), status={k: v['status'].get(k) for k in ('privacyStatus', 'publishAt', 'embeddable', 'publicStatsViewable', 'selfDeclaredMadeForKids')})
    json.dump(up, open(os.path.join(d, 'upload.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    spec = f'work/video/{name}.json'
    props = json.load(open(os.path.join(REPO, spec), encoding='utf-8'))
    seed = hashlib.md5('|'.join(l['audio'] for s in props['scenes'] for l in s['lines']).encode()).hexdigest()
    row = {'at': datetime.datetime.now().strftime('%Y-%m-%dT%H:%M:%S'), 'id': vid, 'title': title, 'audio_seed': seed, 'layout': up.get('layout', 'c1clip'), 'music': False,
           'facts': os.path.join(WORK, 'research', 'longform', 'ep', up['ep'], 'facts.txt').replace('\\', '/'), 'spec': spec,
           'd7_views': None, 'd7_subs': None, 'publishAt': up['publishAt'], 'from_long': up['from_long'], 'voice': up['ep'] + ' voice.json wav 재사용(Chirp 3 HD Charon, 새 녹음 없음)'}
    lp = os.path.join(HERE, 'log.jsonl')
    if old:   # 그 편 줄의 id를 새 것으로 바꾼다(옛 id는 replaced_id로 남김)
        rows = open(lp, encoding='utf-8').read().splitlines(); hit = 0
        for i, ln in enumerate(rows):
            try: o = json.loads(ln)
            except Exception: continue
            if o.get('id') == old: rows[i] = json.dumps(dict(row, replaced_id=old, first_at=o.get('at')), ensure_ascii=False); hit += 1
        if not hit: rows.append(json.dumps(dict(row, replaced_id=old), ensure_ascii=False))
        open(lp, 'w', encoding='utf-8', newline='\n').write('\n'.join(rows) + '\n'); print('log.jsonl 그 편 줄 id 바꿈', old, '→', vid)
    else:
        with open(lp, 'a', encoding='utf-8') as f: f.write(json.dumps(row, ensure_ascii=False) + '\n')
        print('log.jsonl 한 줄 추가')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], '--check' in sys.argv[2:]))
