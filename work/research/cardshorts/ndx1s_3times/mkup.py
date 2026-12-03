# ndx1s_3times upload.json·이해 시험 입력 만들기 (PD 12/3, sq1s_krw2022/mkup.py 사본) — props(video/ndx1s_3times.json)에서 시각을 셈
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'ndx1s_3times.json'), encoding='utf-8'))
TITLE = '나스닥100 고점 되찾는 데 1년 넘긴 3번, 공통점은? #shorts'
FIRST = ('나스닥100이 1986년부터 고점에서 10% 넘게 빠진 35번 가운데, 다시 고점을 되찾은 34번(나머지 1번은 10월 6일 고점에서 시작해 아직 안 끝난 지금 하락)을 바닥 깊이로 나눠 보면 '
         '되찾기까지 걸린 날수의 가운데 값이 −10~−20%는 98.5일, −20~−30%는 118.5일, −30%보다 깊으면 679일이었어요. '
         '1년을 넘긴 세 번(1987년 602일·2021년 756일·2000년 5,699일)은 모두 바닥이 −30%보다 깊었습니다. '
         '다만 1990년(−32.9%)은 205일 만에 되찾아, 깊다고 다 1년을 넘긴 건 아니에요.')
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/7jpGepPUpEU · 이번 주 값: 12월 1일 종가로 나스닥100은 10월 6일 고점보다 11.9% 아래(FRED, 12/3 확인)',
    FIRST,
    '지난 40년 동안 그랬다는 기록이에요. 지금 하락이 얼마나 갈지 말하는 것이 아니고, 특정 상품을 사거나 팔라는 뜻도 아닙니다.',
    '자료: FRED NASDAQ100(나스닥 OMX) 일별 종가 1986-01-02~ · 날수는 고점 날부터 그 값을 다시 넘은 날까지 달력 날(주말 포함) · 배당 빠진 가격 지수 · 파이어맵 계산\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'ndx1s_3times', 'ep': 'NDX-1', 'from_long': '7jpGepPUpEU', 'mp4': 'work/video/out/ndx1s_3times_c1_ds.mp4', 'publishAt': '2026-12-06T19:20:00+09:00',
      'publish_plan': 'slots 12/6 19:20 ndx1s(지수 축, copywriter 12/1 07:56) · 관문 기한 12/6 07:20 · ndx1s_specs.md #1',
      'title': TITLE, 'description': desc, 'tags': '나스닥100,나스닥 하락,QQQ,나스닥 회복,미국 주식', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/ndx1s_3times/cover_1203.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
out = [f'제목: {TITLE.replace(" #shorts", "")}', f'설명란 첫 줄(링크 다음): {FIRST}',
       f'0초 화면(큰 흰 글자, 실사 위): {" / ".join(p["question"])}  → 곧 답 칸: {" · ".join(p["answer"]["items"])} (작은 줄: {p["answer"]["label"]})', '',
       '시간 순서(말 = 내레이션, 칸 = 그때 화면에 뜨는 큰 글자, 배경은 비 오는 창·달력 넘기는 손·공책·눈길 실사):']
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
