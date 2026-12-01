# sq1s_cash upload.json·이해 시험 입력 만들기 (PD 12/1) — props(video/sq1s_cash.json)에서 시각을 셈
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'sq1s_cash.json'), encoding='utf-8'))
TITLE = 'SCHD QQQ 반반, 1억이면 한 해 분배금은? #shorts'
FIRST = ('지금 1억을 넣으면 한 해 분배금(세금 떼기 전)은 SCHD(미국 배당 ETF) 298만원, QQQ(나스닥100 ETF) 47만원, 반반이면 172만원 정도예요. '
         '최근 4회 분배금을 11월 30일 종가로 나눠 셈했어요(SCHD 1.0550달러 ÷ 35.44달러 = 2.98%, QQQ 3.0910달러 ÷ 658.15달러 = 0.47%). '
         '미국 상품을 직접 사면 미국에서 15%를 먼저 떼어 SCHD 약 253만원, 반반 약 146만원, QQQ 약 40만원이 들어오고, 원화로는 받는 날 환율에 따라 달라져요.')
desc = '\n\n'.join([
    'https://youtu.be/qXwnz1RbLRk'.join(['전체 계산: ', '']),
    FIRST,
    '지난 4회 분배금으로 센 값이에요. 특정 상품을 사거나 팔라는 뜻이 아닙니다.',
    '자료: SCHD·QQQ 최근 4회 분배(배당락일 2025-12 ~ 2026-09, 나스닥 배당 자료) · 11월 30일 종가(야후 파이낸스) · 1억을 달러로 바꿔 넣었다고 침(환율 고정) · 파이어맵 계산\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'sq1s_cash', 'ep': 'SQ-1', 'from_long': 'qXwnz1RbLRk', 'mp4': 'work/video/out/sq1s_cash_c1_ds.mp4', 'publishAt': '2026-12-04T19:20:00+09:00',
      'publish_plan': '12/1 PD 배정 12/4 19:20(배당 축 — 원래 cc1s_TBD, CC-1 12/6으로 밀려 같은 축 SQ-1 #3로 채움) · 관문 기한 12/4 07:20 · sq1s_specs.md #3',
      'title': TITLE, 'description': desc, 'tags': 'SCHD,QQQ,SCHD 분배금,SCHD 배당금,미국 ETF,배당 ETF', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/sq1s_cash/cover_1201.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# 이해 시험 입력
out = [f'제목: {TITLE.replace(" #shorts", "")}', f'설명란 첫 줄(링크 다음): {FIRST}',
       f'0초 화면(큰 흰 글자, 실사 위): {" / ".join(p["question"])}  → 곧 답 칸: {" · ".join(p["answer"]["items"])} (작은 줄: {p["answer"]["label"]})', '',
       '시간 순서(말 = 내레이션, 칸 = 그때 화면에 뜨는 큰 글자, 배경은 계산기·사무실·서류 실사):']
t0 = 0
for s in p['scenes']:
    o = 0
    for l in s['lines']:
        out.append(f'  {(t0 + o) / 30:5.1f}초 말: {l["text"]}'); o += l['frames']
    for t in s['data']['tiles']:
        out.append(f'  {(t0 + t[3]) / 30:5.1f}초 칸: {t[0]} / {t[1]}')
    t0 += s['frames']
out.append(f'끝 3초 작은 글자(출처): {p["base"]}')
out.append(f'전체 길이 {t0 / 30:.1f}초')
open(os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else 'test_input1.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out)); print(len(TITLE.replace(' #shorts', '')), '자')
