# ndx1s_krw upload.json·이해 시험 입력 만들기 (PD 12/9, ndx1s_dca/mkup.py 사본) — props(video/ndx1s_krw.json)에서 시각을 셈
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'ndx1s_krw.json'), encoding='utf-8'))
TITLE = '나스닥100 하락, 원화 기준 고점은 왜 6월 말이었을까? #shorts'
FIRST = ('나스닥100은 2026년 10월 6일 고점에서 11월 20일 바닥까지 달러로 20% 조금 못 미치게 빠졌어요. '
         '지수에 그날그날 원/달러 매매기준율을 곱해 원화로 다시 세면, 가장 비쌌던 날은 10월이 아니라 6월 30일이었습니다. '
         '그날부터 11월 20일까지 원화로는 −28.6%였어요. 그사이 환율이 1,541.5원에서 1,330.8원으로 내려왔기 때문입니다. '
         '달러 고점이던 10월 6일에 넣었다면 원화로도 −21.5%로 달러와 비슷했어요. 원화로 세면 고점 날부터 달라집니다.')
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/7jpGepPUpEU · 고점에서 10% 넘게 빠진 35번, 되찾기까지 며칠',
    FIRST,
    '이번 하락 한 번을 원화로 다시 센 기록이에요. 환율이 앞으로 어떻게 될지, 원화로 산 사람이 늘 더 잃는다는 뜻도, 특정 상품을 사거나 팔라는 뜻도 아닙니다.',
    '자료: FRED NASDAQ100(나스닥 OMX) 일별 종가 × 한국은행 ECOS 주요국 통화의 대원화환율 원/미국달러 매매기준율(같은 날짜) · 원화 고점 2026-06-30 → 2026-11-20 · 달러 고점 2026-10-06 · 배당 빠진 가격 지수 · 수수료·세금·환전 비용 빠짐 · FRED H.10 환율로 세도 −28.3% · 파이어맵 계산(NDX-1 calc3)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'ndx1s_krw', 'ep': 'NDX-1', 'from_long': '7jpGepPUpEU', 'mp4': 'work/video/out/ndx1s_krw_c1_ds.mp4', 'publishAt': '2026-12-17T19:20:00+09:00',
      'publish_plan': '12/17 19:20 쇼츠 칸(지수 축) · ndx1s_specs.md #2 · 12/16 SN-1 클립 다음, 다른 롱폼',
      'title': TITLE, 'description': desc, 'tags': '나스닥100,나스닥 환율,원달러 환율,환차손,QQQ', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/ndx1s_krw/cover_1209.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
out = [f'제목: {TITLE.replace(" #shorts", "")}', f'설명란 첫 줄(링크 다음): {FIRST}',
       f'0초 화면(큰 흰 글자, 실사 위): {" / ".join(p["question"])}  → 곧 답 칸: {" · ".join(p["answer"]["items"])} (작은 줄: {p["answer"]["label"]})', '',
       '시간 순서(말 = 내레이션, 칸 = 그때 화면에 뜨는 큰 글자, 배경은 비 오는 창·공책 쓰는 손·숲길 뒷모습·동전 병 실사):']
t0 = 0
for s in p['scenes']:
    o = 0
    for l in s['lines']:
        out.append(f'  {(t0 + o) / 30:5.1f}초 말: {l["text"]}'); o += l['frames']
    if s['kind'] == 'bars':
        out.append(f'  {(t0 + 6) / 30:5.1f}초 막대 그래프({s["data"]["head"]}): ' + ' · '.join(f'{b[0]} {b[2]}' for b in s['data']['bars']) + ' (마지막 막대 주황)')
    for t in s['data'].get('tiles', []):
        out.append(f'  {(t0 + t[3]) / 30:5.1f}초 칸: {t[0]} / {t[1]}')
    t0 += s['frames']
out.append(f'끝 3초 작은 글자(출처): {p["base"]}')
out.append(f'전체 길이 {t0 / 30:.1f}초')
open(os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else 'test_input1.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out)); print(len(TITLE.replace(' #shorts', '')), '자')
