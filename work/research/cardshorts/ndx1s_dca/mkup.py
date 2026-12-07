# ndx1s_dca upload.json·이해 시험 입력 만들기 (PD 12/4, ndx1s_3times/mkup.py 사본) — props(video/ndx1s_dca.json)에서 시각을 셈
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'ndx1s_dca.json'), encoding='utf-8'))
TITLE = '나스닥100 고점에 한꺼번에 vs 매달 넣었다면, 본전은 언제? #shorts'
FIRST = ('나스닥100이 2021년 11월 19일 고점을 찍은 날 한꺼번에 넣은 돈은 본전까지 756일(두 해 남짓)이 걸렸어요. '
         '같은 날부터 매달 19일 같은 돈을 넣었다면 본전은 490일(1년 넉 달쯤) 만에 돌아와 266일 먼저였습니다. '
         '가장 깊이 빠졌을 때 넣은 돈 대비 손실도 한꺼번에 −35.6%, 매달 −22.6%였어요. 값이 내린 달에 같은 돈으로 더 많이 샀기 때문입니다. '
         '매달 넣는 쪽의 본전은 그때까지 넣은 돈 합계를 평가액이 다시 넘은 날이에요. 달러 기준 지수 값이고, 원화로 세면 한꺼번에 588일·매달 482일이었습니다. '
         '목돈 대부분을 고점 날 한 번에 넣었다면 본전은 756일 쪽에 가깝습니다.')
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/7jpGepPUpEU · 고점에서 10% 넘게 빠진 35번, 되찾기까지 며칠',
    FIRST,
    '2021년 하락 한 번을 센 기록이에요. 지금 하락의 본전 날은 아직 알 수 없고, 매달 넣는 방법이 늘 빠르다는 뜻도, 특정 상품을 사거나 팔라는 뜻도 아닙니다.',
    '자료: FRED NASDAQ100(나스닥 OMX) 일별 종가 · 2021-11-19 고점부터 매달 19일(그날 없으면 다음 거래일) 같은 돈 · 본전 = 가장 깊이 빠진 뒤 평가액이 넣은 돈 합계를 처음 다시 넘은 날, 고점 날부터 달력 날(주말 포함) · 배당 빠진 가격 지수 · 수수료·세금 빠짐 · 파이어맵 계산(NDX-1 calc2)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'ndx1s_dca', 'ep': 'NDX-1', 'from_long': '7jpGepPUpEU', 'mp4': 'work/video/out/ndx1s_dca_c1_ds.mp4', 'publishAt': None,
      'publish_plan': '쇼츠 비축(지수 축) · ndx1s_specs.md #3 · 12/6 ndx1s_3times 다음 칸',
      'title': TITLE, 'description': desc, 'tags': '나스닥100,적립식,거치식,나스닥 적립식,QQQ', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/ndx1s_dca/cover_1204.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
out = [f'제목: {TITLE.replace(" #shorts", "")}', f'설명란 첫 줄(링크 다음): {FIRST}',
       f'0초 화면(큰 흰 글자, 실사 위): {" / ".join(p["question"])}  → 곧 답 칸: {" · ".join(p["answer"]["items"])} (작은 줄: {p["answer"]["label"]})', '',
       '시간 순서(말 = 내레이션, 칸 = 그때 화면에 뜨는 큰 글자, 배경은 비 오는 창·공책·숲길·동전 병 실사):']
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
