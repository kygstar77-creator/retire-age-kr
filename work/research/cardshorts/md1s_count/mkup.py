# md1s_count upload.json·이해 시험 입력 (PD 12/18, md1s_levy/mkup.py 사본) · v2 12/18 진행 담당: 금지 말(4%쯤·센 값·나눠) 뺌, 제목 4%→3.8%(사실표 값) · v1은 mkup_v1.py
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'md1s_count.json'), encoding='utf-8'))
TITLE = '목동 5단지 1년 3.8% 상승, 실제 거래는 몇 건이었을까? #shorts'
FIRST = ('목동 5단지의 ㎡당 가운데 가격은 최근 1년(2025년 12월~2026년 11월)에 그 전 1년보다 3.8% 올랐습니다. 최근 1년 실거래 신고는 해제를 빼고 7건이었고, 그 전 1년에는 54건이었어요. '
         '거래가 몇 건 안 되면 한두 건만 달라도 가운데 가격이 크게 흔들립니다. 그래서 단지 가격을 볼 때는 오른 퍼센트보다 거래가 몇 건이었는지 먼저 보는 게 좋아요. '
         '실제로 팔린 가격은 국토교통부 실거래가 공개시스템에서 단지·면적·계약 달로 볼 수 있고, 계약했다 취소된 거래는 해제라고 적혀 있습니다.')
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/0cvGtrfgQbw · 목동 14개 단지 실거래 값·거래 건수와 재건축 단계까지',
    FIRST,
    '내 단지를 볼 때: 단지와 면적을 고르고 최근 1년과 그 전 1년을 비교, 해제 거래는 빼기. 호가(부르는 가격)는 실제로 신고된 가격인지 따로 보세요. 특정 단지를 사거나 팔라는 뜻이 아닙니다.',
    '자료: 국토교통부 실거래가(서울 양천구 아파트 매매, 2024-12~2026-11 계약, 2026-12-18 다시 받음, 해제 뺌) · 파이어맵 계산(㎡당 가운데 값, MD-1)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'md1s_count', 'ep': 'MD-1', 'from_long': '0cvGtrfgQbw', 'mp4': 'work/video/out/md1s_count_c1_v2ds.mp4', 'v': 2, 'publishAt': '2026-12-20T19:20:00+09:00',
      'publish_plan': '12/20 19:20 쇼츠(부동산 축) · BD-1 클립 bd1s_flip 예약 풂(본편 비공개) 자리 · 12/19 md1s_levy 다음 MD-1 둘째(질문 다름: 건수 함정·실거래 확인법)',
      'title': TITLE, 'description': desc, 'tags': '목동 재건축,목동5단지,아파트 실거래가,실거래가 보는 법', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/md1s_count/cover_1218.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set', 'publishAt')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
out = [f'제목: {TITLE.replace(" #shorts", "")}', f'설명란 첫 줄(링크 다음): {FIRST}',
       f'0초 화면(큰 흰 글자, 실사 위): {" / ".join(p["question"])}  → 잠시 뒤 아래 칸: {" · ".join(p["answer"]["items"])} (작은 줄: {p["answer"]["label"]})', '',
       '시간 순서(말 = 내레이션, 칸 = 그때 화면에 뜨는 큰 글자, 배경은 서울 아파트 단지·밤 아파트·서류 넘기는 손·봉투 여는 손·창가 의자·공원·은행잎 실사):']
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
