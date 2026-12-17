# bd1s_flip upload.json·이해 시험 입력 (PD 12/18, md1s_levy/mkup.py 사본)
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'bd1s_flip.json'), encoding='utf-8'))
TITLE = '분당 선도지구 뽑힌 단지, 1년 만에 순서가 뒤집혔다? #shorts'
FIRST = ('분당 아파트 중 4년 동안 거래가 꾸준했던 146개 단지의 국토교통부 실거래 신고를 1년씩 끊어 봤어요. 2024년 11월 처음 발표된 선도지구 12곳(먼저 뽑힌 단지)은 발표 전 해 9.6%, 안 뽑힌 120곳은 5.9% 올랐고, 2026년 가을에 나중에 뽑힌 14곳은 따로 셌습니다. '
         '발표 뒤 첫해엔 먼저 뽑힌 단지가 24.7%, 안 뽑힌 단지가 8.4%로 세 배 가까이 벌어졌는데, 그다음 해엔 20.8% 대 29.0%로 순서가 바뀌었죠. '
         '발표 뒤 값이 이렇게 움직였다는 기록일 뿐, 발표 때문에 올랐다는 근거는 이 자료에도 정부 발표문에도 없어요.')
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/umqAgDs7dFQ · 146곳 4년 실거래, 같은 나이 단지끼리·집 크기별 비교까지',
    FIRST,
    '값은 단지마다 면적당 가격의 가운데 값으로 바꿔 계산했고, 기간을 어디서 자르느냐에 따라 답이 달라져요. 특정 단지를 사거나 팔라는 뜻은 아닙니다.',
    '자료: 국토교통부 아파트 매매 실거래(2022-12~2026-11 계약, 2026-12-16 신고분, 공공데이터포털) · 성남시 선도지구 발표(2024-11) · 파이어맵 계산(BD-1)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'bd1s_flip', 'ep': 'BD-1', 'from_long': 'umqAgDs7dFQ', 'mp4': 'work/video/out/bd1s_flip_c1_ds.mp4', 'publishAt': '2026-12-20T19:20:00+09:00',
      'publish_plan': '12/20 19:20 쇼츠(부동산 축) · BD-1(12/20 11:30 공개) 첫 클립 · 질문: 선도지구 뽑힌 단지가 더 올랐나(해마다 끊으면 뒤집힘)',
      'title': TITLE, 'description': desc, 'tags': '분당 선도지구,분당 재건축,선도지구 집값,1기 신도시', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/bd1s_flip/cover_1218.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set', 'publishAt')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
out = [f'제목: {TITLE.replace(" #shorts", "")}', f'설명란 첫 줄(링크 다음): {FIRST}',
       f'0초 화면(큰 흰 글자, 실사 위): {" / ".join(p["question"])}  → 잠시 뒤 아래 칸: {" · ".join(p["answer"]["items"])} (작은 줄: {p["answer"]["label"]})', '',
       '시간 순서(말 = 내레이션, 칸 = 그때 화면에 뜨는 큰 글자, 배경은 한국 아파트 단지 원경·강 건너 아파트·유리창에 비친 거리·창가 화분 실사):']
t0 = 0
for s in p['scenes']:
    o = 0
    for l in s['lines']:
        out.append(f'  {(t0 + o) / 30:5.1f}초 말: {l["text"]}'); o += l['frames']
    if s['kind'] == 'bars':
        out.append(f'  {(t0 + 6) / 30:5.1f}초 막대 그래프({s["data"]["head"]}): ' + ' · '.join(f'{b[0]} {b[2]}' for b in s['data']['bars']) + ' (주황 막대: ' + [b[0] for b in s['data']['bars'] if b[4] == 'accent'][0] + ')')
    for t in s['data'].get('tiles', []):
        out.append(f'  {(t0 + t[3]) / 30:5.1f}초 칸: {t[0]} / {t[1]}')
    t0 += s['frames']
out.append(f'끝 3초 작은 글자(출처): {p["base"]}')
out.append(f'전체 길이 {t0 / 30:.1f}초')
open(os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else 'test_input1.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out)); print(len(TITLE.replace(' #shorts', '')), '자')
