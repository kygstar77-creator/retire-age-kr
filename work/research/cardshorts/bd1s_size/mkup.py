# bd1s_size upload.json·이해 시험 입력 (PD 12/18 04시, bd1s_flip/mkup.py 사본)
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'bd1s_size.json'), encoding='utf-8'))
TITLE = '분당 아파트 작은 집 vs 큰 집, 어디가 더 올랐을까? #shorts'
FIRST = ('분당 아파트 중 4년 동안 거래가 꾸준했던 146개 단지의 국토교통부 실거래 신고로, 2024년 11월까지 1년(선도지구 첫 발표 전)과 최근 1년(2026년 11월까지)의 면적당 가격을 비교했어요. '
         '전용 60㎡ 이하 작은 집은 60% 정도, 60~85㎡ 중간 크기는 46% 정도, 85㎡ 넘는 큰 집은 30% 정도 올랐습니다. 1996년 이전에 지은 단지만 봐도 62% 대 33%였고, 한 단지 안에 둘 다 있는 8곳은 8곳 모두 작은 집 쪽이 더 올랐죠. '
         '왜 그런지는 이 자료에도 정부 발표에도 나와 있지 않아요.')
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/umqAgDs7dFQ · 146곳 4년 실거래, 선도지구로 뽑힌 단지·동마다 오른 폭까지',
    FIRST,
    '값은 단지·면적대마다 면적당 가격의 가운데 값으로 바꿔 계산했고, 기간을 어디서 자르느냐에 따라 답이 달라져요. 특정 단지나 크기를 사거나 팔라는 뜻은 아닙니다.',
    '자료: 국토교통부 아파트 매매 실거래(2022-12~2026-11 계약, 2026-12-16 신고분, 공공데이터포털) · 성남시 선도지구 발표(2024-11, 기간 기준) · 파이어맵 계산(BD-1)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'bd1s_size', 'ep': 'BD-1', 'from_long': 'umqAgDs7dFQ', 'mp4': 'work/video/out/bd1s_size_c1_ds.mp4', 'publishAt': '2026-12-21T19:20:00+09:00',
      'publish_plan': '12/21 19:20 쇼츠(부동산 축) · BD-1(12/20 11:30 공개) 둘째 클립 · 질문: 분당 작은 집과 큰 집 중 어디가 더 올랐나',
      'title': TITLE, 'description': desc, 'tags': '분당 아파트,분당 집값,소형 아파트,평형별 집값', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/bd1s_size/cover_1218.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set', 'publishAt')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
out = [f'제목: {TITLE.replace(" #shorts", "")}', f'설명란 첫 줄(링크 다음): {FIRST}',
       f'0초 화면(큰 흰 글자, 실사 위): {" / ".join(p["question"])}  → 잠시 뒤 아래 칸: {" · ".join(p["answer"]["items"])} (작은 줄: {p["answer"]["label"]})', '',
       '시간 순서(말 = 내레이션, 칸 = 그때 화면에 뜨는 큰 글자, 배경은 한국 아파트 단지 원경·강 건너 아파트·유리창에 비친 거리 실사):']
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
