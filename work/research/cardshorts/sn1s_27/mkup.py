# sn1s_27 upload.json (PD 12/9, ndg1s_2022/mkup.py 틀)
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'sn1s_27.json'), encoding='utf-8'))
LONG = 'D28H1ooOl6w'
TITLE = 'S&P500이 이긴 27번, 언제 산 돈이었을까? #shorts'
FIRST = ('S&P500과 나스닥100에 1986년 1월부터 아무 달에나 넣고 꼭 10년 뒤에 뺐다고 치면, 시작 달 371번 가운데 S&P500이 더 남긴 건 27번이었어요. '
         '27번은 1998년 11월부터 2001년 1월까지 한 덩어리로 붙어 있고, 그 앞(1998년 10월까지) 시작분에선 0번, 2001년 2월부터 시작한 190번은 전부 나스닥100이 더 남겼습니다. '
         '이 무렵 시작한 돈은 모두 2000년 골짜기를 지났고, 그때 나스닥100은 고점에서 바닥까지 80% 넘게, S&P500은 절반 가까이 빠졌어요.')
desc = '\n\n'.join([
    f'전체 계산: https://youtu.be/{LONG} · 371번 전부·들고 있는 길이·원화로 다시 센 표까지',
    FIRST,
    '지난 가격을 센 비교이고, 왜 그렇게 갈렸는지는 지수 숫자로 알 수 없습니다. 가격지수라 배당은 빠져 있어요. 특정 지수나 상품을 사거나 팔라는 뜻이 아닙니다.',
    '자료: FRED NASDAQ100(1986-01~) · Yahoo Finance ^GSPC · 월말 종가, 가격지수(2026-11 말까지) · 파이어맵 계산(SN-1)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'sn1s_27', 'ep': 'SN-1', 'from_long': LONG, 'mp4': 'work/video/out/sn1s_27_c1_ds.mp4', 'publishAt': '2026-12-13T19:20:00+09:00',
      'publish_plan': '12/13 19:20 쇼츠(지수 축) · SN-1 클립 #1 · 12/11 MD-1·12/12 NDG-1 클립(부동산) 뒤',
      'title': TITLE, 'description': desc, 'tags': 'S&P500,나스닥100,S&P500 나스닥100 비교,미국 지수 장기투자', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/sn1s_27/cover_1209.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(TITLE, len(TITLE.replace(' #shorts', '')), '자')
