# md1s_order upload.json·이해 시험 입력 (PD 12/18 16시, md1s_count/mkup.py 사본)
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'md1s_order.json'), encoding='utf-8'))
TITLE = '목동 재건축 14개 단지, 먼저 지정된 곳이 더 올랐을까? #shorts'
FIRST = ('목동 14개 단지 가운데 정비구역으로 가장 먼저 지정된 6단지(2024년 8월)는 ㎡당 가운데 값이 최근 1년(2025년 12월~2026년 11월)에 그 전 1년보다 26.9% 올랐고, 맨 끝에 지정된 2단지(2025년 12월)는 11.9%였습니다. '
         '그런데 2단지와 같은 날 지정된 3단지는 25.0% 올랐어요. 지정 순서대로 줄이 서지 않았고, 14개 단지는 모두 올랐어요. '
         '왜 단지마다 오른 폭이 다른지는 국토교통부 자료에 적혀 있지 않아 짐작으로 말하지 않았습니다.')
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/0cvGtrfgQbw · 목동 14개 단지 실거래 값·거래 건수와 재건축 단계까지',
    FIRST,
    '14개 단지 전부(㎡당 가운데 값, 최근 1년 vs 그 전 1년): 1단지 +18.6% · 2단지 +11.9% · 3단지 +25.0% · 4단지 +34.7% · 5단지 +3.8% · 6단지 +26.9% · 7단지 +16.8% · 8단지 +16.8% · 9단지 +10.5% · 10단지 +36.9% · 11단지 +25.2% · 12단지 +13.1% · 13단지 +10.9% · 14단지 +26.0% (5단지는 최근 1년 거래 7건, 6단지 10건이라 한두 건에 값이 흔들립니다)',
    '계산 방법: 국토교통부 실거래 신고(해제 뺌)를 단지마다 가격 순서로 세워 한가운데 값(㎡당)을 골라 앞뒤 1년을 비교했습니다. 정비구역 지정 날짜는 서울시 고시(토지이음) 기준이에요. 특정 단지를 사거나 팔라는 뜻이 아닙니다.',
    '자료: 국토교통부 실거래가(서울 양천구 아파트 매매, 2024-12~2026-11 계약, 2026-12-18 다시 받음, 해제 뺌) · 서울특별시고시 제2024-401호(6단지)·제2025-673~675호(1·2·3단지) · 파이어맵 계산(㎡당 가운데 값, MD-1)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'md1s_order', 'ep': 'MD-1', 'from_long': '0cvGtrfgQbw', 'mp4': 'work/video/out/md1s_order_c1_ds.mp4', 'publishAt': '2026-12-23T19:20:00+09:00',
      'publish_plan': '12/23 19:20 쇼츠(부동산 축) · 12/21·22 SN-1(지수) 다음 · MD-1 셋째(12/19 levy·12/20 count와 질문 다름: 지정 순서 vs 오른 폭)',
      'title': TITLE, 'description': desc, 'tags': '목동 재건축,목동6단지,목동3단지,재건축 정비구역 지정,아파트 실거래가', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/md1s_order/cover_1218.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set', 'publishAt')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
out = [f'제목: {TITLE.replace(" #shorts", "")}', f'설명란 첫 줄(링크 다음): {FIRST}',
       f'0초 화면(큰 흰 글자, 실사 위): {" / ".join(p["question"])}  → 잠시 뒤 아래 칸: {" · ".join(p["answer"]["items"])} (작은 줄: {p["answer"]["label"]})', '',
       '시간 순서(말 = 내레이션, 칸 = 그때 화면에 뜨는 큰 글자, 배경은 서울 아파트 단지 항공·밤 아파트 단지·봉투 여는 손·창가 의자·서류 넘기는 손·가을 공원·은행잎 실사):']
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
