# ndg1s_peak90 upload.json·이해 시험 입력 (PD 12/9, ndg1s_2022/mkup.py 사본)
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'ndg1s_peak90.json'), encoding='utf-8'))
TITLE = '노도강 아파트값, 2021년 꼭대기의 몇 %까지 왔을까 #shorts'
FIRST = ('국토부 실거래로 노원·도봉·강북 아파트를 같은 단지·같은 면적끼리 묶어, 2021년에 가장 비싸게 팔린 한 건과 2026년 7~11월 거래의 가운데 값을 비교했어요. '
         '요즘 거래가 세 건 이상인 460곳을 모아 보면 가운데쯤이 2021년 꼭대기의 90% 정도입니다. 꼭대기와 같거나 이미 넘은 곳이 85곳, 꼭대기의 80%도 안 되는 곳이 71곳, 나머지는 80~100% 사이로 묶음마다 크게 갈려요. '
         '그래서 “노도강 다 빠졌다”도 “다 회복했다”도 세 구 전체에는 안 맞고, 내 단지·내 면적으로 따로 봐야 합니다.')
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/CYkdTnSjvFA · 노도강 거래 건수·꼭대기 대비 값·신고가까지',
    FIRST,
    '구마다 가운데 값(2021년 최고가 대비): 노원구 91.7%(286곳) · 도봉구 85.5%(127곳) · 강북구 92.1%(47곳)',
    '내 단지는 국토교통부 실거래가 공개시스템(rt.molit.go.kr)에서 단지·전용면적으로 찾아볼 수 있어요. 가운데 값은 거래를 싼 것부터 비싼 것까지 줄 세웠을 때 한가운데 값이라 한두 건 튀는 거래에 덜 흔들려요(거래가 3건도 안 된 묶음은 셈에서 뺐어요). 2021년 값은 그해 가장 비싸게 팔린 한 건이라, 요즘 가운데 값과 견주면 가장 깐깐하게 잰 숫자예요. 값이 오르거나 내린 이유는 실거래 자료에 나오지 않습니다. 사거나 팔라는 뜻이 아닙니다.',
    '자료: 국토교통부 아파트 매매 실거래가(2021-01~2026-11 계약, 2026-12-01에 받은 신고분, 해제 거래 뺌) · 묶음 = 같은 단지·같은 전용면적, 2026년 7~11월 거래 3건 이상 · 파이어맵 계산(NDG-1)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'ndg1s_peak90', 'ep': 'NDG-1', 'from_long': 'CYkdTnSjvFA', 'mp4': 'work/video/out/ndg1s_peak90_c1_ds.mp4', 'publishAt': None,
      'publish_plan': '12/15 19:20 쇼츠(부동산 축) · ndg1s_specs.md #3 · 12/13·14 SN-1 클립 뒤 다른 롱폼, NDG-1 직전 클립(12/12)과 사흘 띄움',
      'title': TITLE, 'description': desc, 'tags': '노도강 아파트,노원구 아파트 가격,도봉구 아파트,아파트 전고점,노원구 아파트 실거래', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/ndg1s_peak90/cover_1209.png'}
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
