# h6s_rush upload.json (PD 12/19, sn1s_peak/mkup.py 틀)
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'h6s_rush.json'), encoding='utf-8'))
TITLE = '은마아파트 거래 82건, 1년 중 언제 몰렸을까? #shorts'
FIRST = open(os.path.join(HERE, 'desc_v1.txt'), encoding='utf-8').read().strip()
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/YE6FXSezHXc · 은마아파트 34평 1년 실거래 전부',
    FIRST,
    '매물 수(중개 사이트에 팔려고 내놓은 집)와 신고된 거래 건수는 서로 다른 숫자. 팔린 건수는 국토부 실거래가 공개시스템에서 단지 이름으로 찾아 달마다 볼 수 있어요. 특정 아파트를 사거나 팔라는 뜻은 아닙니다.',
    '자료: 국토교통부 아파트 매매 실거래(12월 19일 받음, 취소된 계약·공공기관 매수 뺌) · 부동산 거래신고 등에 관한 법률 제3조(계약일부터 30일 안 신고) · 파이어맵 계산(H-6)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'h6s_rush', 'ep': 'H-6', 'from_long': 'YE6FXSezHXc', 'mp4': 'work/video/out/h6s_rush_c1ds.mp4', 'v': 1, 'publishAt': '2026-12-24T19:20:00+09:00',
      'publish_plan': '12/24 19:20 쇼츠(부동산 축) · 빈 칸 · H-6 셋째 클립(거래 몰린 달·늦은 신고), 실거래 12/19 새로 받음',
      'title': TITLE, 'description': desc, 'tags': '은마아파트,은마아파트 실거래가,은마 거래량,아파트 실거래가 조회,재건축', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/h6s_rush/cover_1219.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set', 'publishAt')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(TITLE.replace(' #shorts', '')), '자 ·', len(desc), '자 설명')
