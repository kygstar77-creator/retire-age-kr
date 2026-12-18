# h6s_jeonse upload.json (PD 12/19, h6s_rush/mkup.py 사본)
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'h6s_jeonse.json'), encoding='utf-8'))
TITLE = '은마아파트 전월세 신고, 162건에서 3건으로 줄었다? #shorts'
FIRST = open(os.path.join(HERE, 'desc_v1.txt'), encoding='utf-8').read().strip()
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/YE6FXSezHXc · 은마아파트 34평 1년 실거래 전부',
    FIRST,
    '내 단지 숫자는 국토부 실거래가 공개시스템 → 아파트 전월세에서 단지 이름으로 찾아 달마다 볼 수 있어요. 특정 아파트를 사거나 팔라는, 전세를 구하라는 뜻은 아닙니다.',
    '자료: 국토교통부 아파트 전월세 실거래(12월 19일 받음, 계약한 달 기준) · 부동산 거래신고 등에 관한 법률 제6조의2(계약일부터 30일 안 신고)·시행령 제4조의3(신고 대상 금액, 금액 변동 없는 갱신 제외) · 강남구 보도자료(7월 2일 사업시행계획인가) · 파이어맵 계산(H-6)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'h6s_jeonse', 'ep': 'H-6', 'from_long': 'YE6FXSezHXc', 'mp4': 'work/video/out/h6s_jeonse_c1ds.mp4', 'v': 1, 'publishAt': '2026-12-25T19:20:00+09:00',
      'publish_plan': '12/25 19:20 쇼츠(부동산 축) · 빈 칸 · H-6 넷째 클립(전월세 신고 건수 달마다), 전월세 실거래 12/19 새로 받음',
      'title': TITLE, 'description': desc, 'tags': '은마아파트,은마아파트 전세,은마 전월세,대치동 전세,전월세 신고,재건축 이주', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/h6s_jeonse/cover_1219.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set', 'publishAt')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(TITLE.replace(' #shorts', '')), '자 ·', len(desc), '자 설명')
