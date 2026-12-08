# ndg1s_2022 upload.json·이해 시험 입력 (PD 12/8, ndg1s_wolgye/mkup.py 사본)
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'ndg1s_2022.json'), encoding='utf-8'))
TITLE = '노도강 아파트 거래, 정말 끊겼을까? 해마다 세어 보면 #shorts'
FIRST = ('국토부 실거래로 노원·도봉·강북 아파트 매매를 해마다 세어 보면, 2026년은 11월까지 10,975건으로 집값이 한창 오르던 2021년 한 해(6,588건)보다 많아요. '
         '진짜로 거래가 끊겼던 해는 2022년으로, 열두 달을 다 합쳐도 1,469건이었습니다. 그 조짐은 2021년에 이미 보여, 1월 969건이던 한 달 거래가 12월에는 107건까지 줄었어요. '
         '그러니 거래가 끊겼다는 뉴스를 보시면, 어느 달과 비교한 건지 먼저 보세요(2026년 안에서도 4월 1,612건 → 9월 709건처럼 달마다 차이가 큽니다). 최근 “거래 급감” 쇼츠·기사는 대개 전월이나 4월 vs 9월처럼 달끼리 비교해요.')
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/CYkdTnSjvFA · 노도강 거래 건수·꼭대기 대비 값·신고가까지',
    FIRST,
    '해마다 합계: 2021년 6,588건 · 2022년 1,469건 · 2023년 4,467건 · 2024년 6,348건 · 2025년 8,355건 · 2026년(1~11월) 10,975건 (화면 막대는 2021·2022·2025·2026 네 해)',
    '실거래 신고 건수를 센 것이에요. 거래는 계약 뒤 30일 안에 신고하니 11월 숫자는 더 늘어나고, 거래가 늘거나 준 이유는 실거래 자료에 나오지 않습니다. 사거나 팔라는 뜻이 아닙니다.',
    '자료: 국토교통부 아파트 매매 실거래가(2021-01~2026-11 계약, 2026-12-01에 받은 신고분, 해제 거래 뺌) · 신고가 = 2026년 거래가 같은 단지·같은 면적의 2021~2025년 최고가를 넘은 것 · 파이어맵 계산(NDG-1)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'ndg1s_2022', 'ep': 'NDG-1', 'from_long': 'CYkdTnSjvFA', 'mp4': 'work/video/out/ndg1s_2022_c1_ds.mp4', 'publishAt': None,
      'publish_plan': '12/12 19:20 쇼츠(부동산 축) · ndg1s_specs.md #2 · 12/11 MD-1 클립 뒤 다른 롱폼, NDG-1 직전 클립(12/10)과 하루 띄움',
      'title': TITLE, 'description': desc, 'tags': '노도강 아파트,노원구 아파트 거래량,아파트 거래량,노원구 아파트 실거래', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/ndg1s_2022/cover_1208.png'}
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
