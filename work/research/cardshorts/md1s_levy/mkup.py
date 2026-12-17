# md1s_levy upload.json·이해 시험 입력 (PD 12/17, md1s_34py/mkup.py 사본)
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'md1s_levy.json'), encoding='utf-8'))
TITLE = '목동 재건축 분담금, 내 몫은 언제 알 수 있을까? #shorts'
FIRST = ('재건축 집주인마다 내야 할 분담금 추산액은 법으로 알려 주는 때가 정해져 있습니다. 도시정비법 72조는 사업시행계획인가가 고시된 날부터 90일 안에(한 번, 30일까지 늘릴 수 있음) 집주인에게 분담금 추산액을 알리게 해요. '
         '목동 재건축 14개 단지는 서울시 정비몽땅 기준 13곳이 조합설립인가 단계, 3단지가 추진위원회 단계이고 사업시행인가까지 간 곳은 아직 없습니다. '
         '가장 앞선 6단지는 사업시행계획 인가를 신청해 양천구가 11월 19일부터 12월 3일까지 주민 공람을 했고, 인가는 아직입니다. '
         '전세로 사는 분이 궁금한 이주는 관리처분인가 뒤의 일이라, 지금 공식 이주 날짜가 나온 단지는 없어요.')
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/0cvGtrfgQbw · 14개 단지 실거래 값·거래 건수와 재건축 단계까지',
    FIRST,
    '기사·영상에서 보이는 환급·분담 숫자는 이 통지보다 앞선 추정치라 단지·평형마다 달라질 수 있어요. 내 단지 단계는 정비몽땅에서 단지 이름으로 확인하세요. 특정 단지를 사거나 팔라는 뜻이 아닙니다.',
    '자료: 도시정비법 72조(시행 2026-07-01, 국가법령정보센터) · 서울시 정비몽땅 단지별 진행 단계(2026-12-02 확인) · 양천구 공고 2026-11-19(아주경제·한국주택경제 보도), 6단지 인가 여부 2026-12-17 다시 확인 · 파이어맵 정리(MD-1)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'md1s_levy', 'ep': 'MD-1', 'from_long': '0cvGtrfgQbw', 'mp4': 'work/video/out/md1s_levy_c1_ds.mp4', 'publishAt': '2026-12-19T19:20:00+09:00',
      'publish_plan': '12/19 19:20 쇼츠(부동산 축) · md1s_specs.md 예비 #4 · 12/18 NDG-1 뒤 MD-1 클립(질문 다름: 분담금·이주 시점)',
      'title': TITLE, 'description': desc, 'tags': '목동 재건축,재건축 분담금,사업시행인가,목동6단지', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/md1s_levy/cover_1217.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set', 'publishAt')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
out = [f'제목: {TITLE.replace(" #shorts", "")}', f'설명란 첫 줄(링크 다음): {FIRST}',
       f'0초 화면(큰 흰 글자, 실사 위): {" / ".join(p["question"])}  → 잠시 뒤 아래 칸: {" · ".join(p["answer"]["items"])} (작은 줄: {p["answer"]["label"]})', '',
       '시간 순서(말 = 내레이션, 칸 = 그때 화면에 뜨는 큰 글자, 배경은 서울 아파트 단지·계산기 누르는 손·봉투 여는 손·밤 아파트·공원 실사):']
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
