# ndg1s_wolgye upload.json·이해 시험 입력 (PD 12/7, md1s_member/mkup.py 사본)
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'ndg1s_wolgye.json'), encoding='utf-8'))
TITLE = '노도강 아파트 신고가, 어느 동네에서 가장 많이 나왔을까? #shorts'
FIRST = ('국토부 실거래로 노원·도봉·강북에서 2026년에 거래가 있는 아파트 묶음(같은 단지·같은 면적) 1,105곳을 보면, 2021~2025년 최고가를 넘은 신고가 묶음은 355곳, 셋 중 하나 정도였어요. '
         '월계동은 97곳 중 43곳으로 절반 가까이였고, 신고가를 넘은 거래가 많은 순으로 여덟 묶음을 세면 여덟 곳 모두 월계동입니다. '
         '한진한화그랑빌 85㎡는 그전 최고가 10억 5천만원이었는데 2026년에 12억 5천만원 거래가 나왔고, 그전 최고를 넘은 거래가 36건이에요. '
         '다만 최고가를 넘은 거래가 한 건만 있어도 신고가 묶음에 들어가니, 신고가 뉴스를 보면 그 값에 몇 건이 팔렸는지 같이 보세요.')
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/CYkdTnSjvFA · 노도강 거래 건수·꼭대기 대비 값·신고가까지',
    FIRST,
    '실거래 기록을 센 것이에요. 오른 이유는 실거래 자료에 나오지 않고, 특정 단지를 사거나 팔라는 뜻이 아닙니다.',
    '자료: 국토교통부 아파트 매매 실거래가(2021-01~2026-11 계약, 2026-12-01에 받은 신고분, 해제 거래 뺌) · 신고가 = 2026년 거래가 같은 단지·같은 면적의 2021~2025년 최고가를 넘은 것 · 파이어맵 계산(NDG-1)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'ndg1s_wolgye', 'ep': 'NDG-1', 'from_long': 'CYkdTnSjvFA', 'mp4': 'work/video/out/ndg1s_wolgye_c1_ds.mp4', 'publishAt': None,
      'publish_plan': '12/10 19:20 쇼츠(부동산 축) · ndg1s_specs.md #1 · 12/8·12/9 MD-1 클립 뒤 다른 롱폼',
      'title': TITLE, 'description': desc, 'tags': '노도강 아파트,월계동 아파트,신고가,노원구 아파트 실거래', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/ndg1s_wolgye/cover_1207.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set', 'publishAt')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
out = [f'제목: {TITLE.replace(" #shorts", "")}', f'설명란 첫 줄(링크 다음): {FIRST}',
       f'0초 화면(큰 흰 글자, 실사 위): {" / ".join(p["question"])}  → 곧 답 칸: {" · ".join(p["answer"]["items"])} (작은 줄: {p["answer"]["label"]})', '',
       '시간 순서(말 = 내레이션, 칸 = 그때 화면에 뜨는 큰 글자, 배경은 산 아래 아파트 단지 항공·해 질 녘 아파트·공사 크레인·고가 전철·낙엽 실사):']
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
