# ndg1s_oct upload.json·이해 시험 입력 (PD 12/9, ndg1s_2022/mkup.py 사본)
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'ndg1s_oct.json'), encoding='utf-8'))
TITLE = '노도강 올해 첫 신고가, 가장 많이 나온 달은? #shorts'
FIRST = ('국토부 실거래로 노원·도봉·강북 아파트를 같은 단지·같은 면적끼리 묶어, 2026년 거래가 2021~2025년 최고가를 넘은 곳을 세어 봤어요. 369곳이 나왔고, 처음 넘은 달로 나누면 10월이 53곳으로 가장 많고, 그다음은 2월과 7월(각 42곳)입니다. '
         '10월 신고 거래는 846건으로 4월 1,614건의 절반쯤이었어요. 거래가 줄어든 달에도 새로 신고가를 쓰는 곳은 나올 수 있다는 뜻이에요.')
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/CYkdTnSjvFA',
    '긴 영상에서는 노도강 거래 건수, 꼭대기 대비 값, 신고가까지 봅니다.',
    FIRST,
    '여기서 한 곳은 단지와 면적 하나예요. 한 단지에 면적이 여럿이면 따로 셉니다. 같은 곳은 올해 처음 넘은 달에 한 번만 셌고, 역대 최고가가 아니라 2021~2025년 최고가와 견줬어요.',
    '신고가 = 같은 단지·같은 면적에서 2026년 거래가 2021~2025년 가장 비싼 값보다 높은 것. 한 번만 넘어도 셉니다. 그래서 신고가 곳이 많다고 그 동네 값이 다 올랐다는 뜻은 아니에요. 그 값에 몇 건이 팔렸는지 같이 보세요. 사거나 팔라는 뜻이 아닙니다.',
    '롱폼(12월 1일 받은 자료)에서는 355곳·10월 52곳이었고, 12월 17일 다시 받아 369곳·53곳이 됐어요. 늦게 신고된 거래 때문이며 앞으로도 조금 늘 수 있습니다.',
    '자료: 국토교통부 아파트 매매 실거래가(2021-01~2026-12 계약, 2026-12-17에 받은 2026년 신고분, 해제 거래 뺌) · 파이어맵 계산\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'ndg1s_oct', 'ep': 'NDG-1', 'from_long': 'CYkdTnSjvFA', 'mp4': 'work/video/out/ndg1s_oct_c1_ds.mp4', 'publishAt': '2026-12-18T19:20:00+09:00',
      'publish_plan': '12/18 19:20 · ',  'old_plan': '12/15 19:20 쇼츠(부동산 축) · ndg1s_specs.md #3 · 12/13·14 SN-1 클립 뒤 다른 롱폼, NDG-1 직전 클립(12/12)과 사흘 띄움',
      'title': TITLE, 'description': desc, 'tags': '노도강 신고가,노도강 아파트,노원구 아파트 가격,도봉구 아파트,아파트 전고점,노원구 아파트 실거래', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/ndg1s_oct/cover_1217.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set', 'publishAt')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
out = [f'제목: {TITLE.replace(" #shorts", "")}', f'설명란 첫 줄(링크 다음): {FIRST}',
       f'0초 화면(큰 흰 글자, 실사 위): {" / ".join(p["question"])}  → 곧 답 칸: {" · ".join(p["answer"]["items"])} (작은 줄: {p["answer"]["label"]})', '',
       '시간 순서(말 = 내레이션, 칸 = 그때 화면에 뜨는 큰 글자, 배경은 산 아래 아파트 단지 항공·해 질 녘 아파트·낙엽 쌓인 단지 실사):']
t0 = 0
for s in p['scenes']:
    o = 0
    for l in s['lines']:
        out.append(f'  {(t0 + o) / 30:5.1f}초 말: {l["text"]}'); o += l['frames']
    if s['kind'] == 'bars':
        out.append(f'  {(t0 + 6) / 30:5.1f}초 막대 그래프({s["data"]["head"]}): ' + ' · '.join(f'{b[0]} {b[2]}' for b in s['data']['bars']))
    for t in s['data'].get('tiles', []):
        out.append(f'  {(t0 + t[3]) / 30:5.1f}초 칸: {t[0]} / {t[1]}')
    t0 += s['frames']
out.append(f'끝 3초 작은 글자(출처): {p["base"]}')
out.append(f'전체 길이 {t0 / 30:.1f}초')
open(os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else 'test_input1.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out)); print(len(TITLE.replace(' #shorts', '')), '자')
