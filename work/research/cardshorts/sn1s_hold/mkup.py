# sn1s_hold upload.json (PD 12/9, sn1s_27/mkup.py 틀)
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'sn1s_hold.json'), encoding='utf-8'))
LONG = 'D28H1ooOl6w'
TITLE = 'S&P500·나스닥100, 오래 둘수록 누가 더 남았을까? #shorts'
FIRST = ('S&P500과 나스닥100에 1986년부터 아무 달에나 한 번 넣었다고 치고, 5·10·15·20년 들고 있었을 때를 시작 달 전부로 셌어요. '
         'S&P500이 더 남긴 때는 5년 10.2%, 10년 7.3%, 15년 3.9%였고, 20년은 251번 중 딱 1번이었습니다. '
         '원금 아래로 끝난 때는 5년에 나스닥100 53번·S&P500 83번(431번 중), 10년엔 둘 다 28번, 15년엔 나스닥100의 1번뿐이었어요. '
         '대신 가장 나쁜 달에 시작했다면 5년 뒤 나스닥100은 34%만, S&P500은 79%가 남았습니다.')
desc = '\n\n'.join([
    f'전체 계산: https://youtu.be/{LONG} · 시작 달 전부·들고 있는 길이별 표까지',
    FIRST,
    '지난 가격을 센 비교이고, 앞으로 같다는 뜻이 아닙니다. 가격지수라 배당은 빠져 있어요. 특정 지수나 상품을 사거나 팔라는 뜻이 아닙니다.',
    '자료: FRED NASDAQ100(1986-01~) · Yahoo Finance ^GSPC · 월말 종가, 가격지수(2026-11 말까지) · 파이어맵 계산(SN-1)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'sn1s_hold', 'ep': 'SN-1', 'from_long': LONG, 'mp4': 'work/video/out/sn1s_hold_c1_ds.mp4', 'publishAt': '2026-12-14T19:20:00+09:00',
      'publish_plan': '12/14 19:20 쇼츠(지수 축) · SN-1 클립 #2 · 12/13 sn1s_27 다음(같은 롱폼 연속 2편째)',
      'title': TITLE, 'description': desc, 'tags': 'S&P500,나스닥100,S&P500 나스닥100 비교,미국 지수 장기투자', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/sn1s_hold/cover_1209.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(TITLE, len(TITLE.replace(' #shorts', '')), '자')
