# k1s_updays upload.json (PD 12/19, h6s_jeonse/mkup.py 사본)
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'k1s_updays.json'), encoding='utf-8'))
TITLE = '코스피 가장 많이 오른 날 8번, 모두 -5% 빠진 날 뒤였다? #shorts'
FIRST = open(os.path.join(HERE, 'desc_v1.txt'), encoding='utf-8').read().strip()
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/bBoh8J1Ru_4',
    FIRST,
    '직접 보려면 한국은행 경제통계시스템(ECOS)의 「주식시장(일)」 통계표에서 KOSPI지수를 고르면 일별 종가가 나와요. 지금 사거나 팔라는 뜻은 아닙니다.',
    '자료: 한국은행 경제통계시스템 주식시장(일) KOSPI지수(12월 19일 받음) · 파이어맵 계산(KOSPI-1)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'k1s_updays', 'ep': 'KOSPI-1', 'from_long': 'bBoh8J1Ru_4', 'mp4': 'work/video/out/k1s_updays_c1ds.mp4', 'v': 1, 'publishAt': '2026-12-26T19:20:00+09:00',
      'publish_plan': '12/26 19:20 쇼츠(지수 축) · 빈 칸 · KOSPI-1 넷째 클립(하루 상승 상위 8일 앞의 급락), ECOS 일별 종가 12/19 새로 받음',
      'title': TITLE, 'description': desc, 'tags': '코스피,코스피지수,코스피 급등,코스피 급락,코스피 폭락,서킷브레이커,지수투자', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/k1s_updays/cover_1219.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set', 'publishAt')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(TITLE.replace(' #shorts', '')), '자 ·', len(desc), '자 설명')
