# sn1s_peak upload.json (PD 12/18, md1s_count/mkup.py 틀)
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'sn1s_peak.json'), encoding='utf-8'))
TITLE = '나스닥100 고점에 샀다면, S&P500이 더 나았을까? #shorts'
FIRST = open(os.path.join(HERE, 'desc_v3.txt'), encoding='utf-8').read().strip()
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/D28H1ooOl6w · S&P500·나스닥100 10년 371번 전부',
    FIRST,
    '계산 기준: 한 번에 넣고 10년 그대로 · 고점 = 나스닥100이 그달까지 가장 비쌌던 달 · 배당·환율·수수료·세금은 넣지 않은 가격지수 값입니다. 특정 상품을 사거나 팔라는 뜻이 아닙니다.',
    '자료: FRED NASDAQ100(1986-01~) · Yahoo ^GSPC · 월말 값 · 파이어맵 계산(SN-1)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'sn1s_peak', 'ep': 'SN-1', 'from_long': 'D28H1ooOl6w', 'mp4': 'work/video/out/sn1s_peak_c1_v2ds.mp4', 'v': 2, 'publishAt': '2026-12-22T19:20:00+09:00',
      'publish_plan': '12/22 19:20 쇼츠(지수 축) · 빈 칸 끼움 · SN-1 다섯째 클립(고점 질문, 본편 실제 댓글)',
      'title': TITLE, 'description': desc, 'tags': 'S&P500,나스닥100,나스닥100 고점,미국 지수 ETF,장기투자', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/sn1s_peak/cover_1218.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set', 'publishAt')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(TITLE.replace(' #shorts', '')), '자 ·', len(desc), '자 설명')
