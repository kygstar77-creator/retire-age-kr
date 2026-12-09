# sn1s_won upload.json (PD 12/9, sn1s_27/mkup.py 틀)
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'sn1s_won.json'), encoding='utf-8'))
LONG = 'D28H1ooOl6w'
TITLE = 'S&P500·나스닥100, 원화로 세면 승자가 바뀔까? #shorts'
FIRST = ('S&P500과 나스닥100에 1986년부터 아무 달에나 한 번 넣고 10년 들고 있었다고 치고, 시작 달 371번 전부를 원/달러 환율로 다시 셌어요. '
         '더 남은 쪽은 나스닥100 344번·S&P500 27번이었고, 원화로 세도 승자가 바뀐 달은 0번이었습니다. 같은 달에 사고팔면 두 지수에 같은 환율이 곱해지기 때문이에요. '
         '바뀐 건 원금보다 줄어든 횟수였어요. 달러로는 둘 다 28번, 원화로는 나스닥100 29번·S&P500 48번입니다. '
         'S&P500은 달러로 원금을 겨우 넘긴 때가 많아서, 1998년 무렵과 2001년 무렵 환율이 높을 때 시작한 10년이 원화로는 원금 아래로 내려갔습니다.')
desc = '\n\n'.join([
    f'전체 계산: https://youtu.be/{LONG} · 5·10·15·20년 표와 원화 계산까지',
    FIRST,
    '지난 가격을 센 비교이고, 앞으로 같다는 뜻이 아닙니다. 가격지수라 배당은 빠져 있어요. 특정 지수나 상품을 사거나 팔라는 뜻이 아닙니다.',
    '자료: FRED 원/달러 환율 DEXKOUS(연준 H.10) · FRED NASDAQ100(1986-01~) · Yahoo Finance ^GSPC · 월말 값, 가격지수(2026-11 말까지) · 파이어맵 계산(SN-1)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'sn1s_won', 'ep': 'SN-1', 'from_long': LONG, 'mp4': 'work/video/out/sn1s_won_c1_ds.mp4', 'publishAt': '2026-12-16T19:20:00+09:00',
      'publish_plan': '12/16 19:20 쇼츠(지수 축) · SN-1 클립 #3 · 12/15 ndg1s_peak90(부동산) 다음 — 같은 롱폼 연속 아님',
      'title': TITLE, 'description': desc, 'tags': 'S&P500,나스닥100,S&P500 환율,미국 ETF 환율', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/sn1s_won/cover_1209.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(TITLE, len(TITLE.replace(' #shorts', '')), '자')
