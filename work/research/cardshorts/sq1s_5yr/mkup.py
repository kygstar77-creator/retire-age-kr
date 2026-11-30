# sq1s_5yr upload.json·이해 시험 입력 만들기 (PD 11/30) — props(video/sq1s_5yr.json)에서 시각을 셈
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'sq1s_5yr.json'), encoding='utf-8'))
TITLE = 'SCHD QQQ 반반 vs QQQ만, 5년 전 1억이면? #shorts'
FIRST = ('5년 전(2021년 10월 말) 1억을 QQQ(나스닥100 ETF)와 SCHD(미국 배당 ETF)에 반반 넣고 해마다 반반으로 다시 맞췄다면 5년 뒤(2026년 10월 말) 1억 8,162만원, QQQ만 넣었다면 1억 8,426만원이었어요(차이 263만원). '
         '끝값은 거의 같았지만 고점 대비 가장 깊이 빠진 폭은 반반 −24.0%, QQQ만 −32.6%였어요. 15년 전에 1억을 넣었다면 SCHD만 6.77억, 반반 10.10억, QQQ만 13.56억으로 QQQ만이 앞섭니다.')
desc = '\n\n'.join([
    'https://youtu.be/qXwnz1RbLRk'.join(['전체 계산: ', '']),
    FIRST,
    '특정 상품을 사거나 팔라는 뜻이 아닙니다. 지난 값만 정리했습니다.',
    '자료: 야후 파이낸스 수정 종가(분배 재투자, 2021-10말 → 2026-10말) · 1억을 달러로 바꿔 넣었다고 침(환율 고정) · 세전 · 파이어맵 계산\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'sq1s_5yr', 'ep': 'SQ-1', 'from_long': 'qXwnz1RbLRk', 'mp4': 'work/video/out/sq1s_5yr_c1_ds.mp4', 'publishAt': '2026-12-02T19:20:00+09:00',
      'publish_plan': '11/28 PD 배정 12/2 19:20(지수 축, genre-gap-1128) · 회의 11/30 21:31 알림 관문 기한 12/2 07:20 · sq1s_specs.md #1',
      'title': TITLE, 'description': desc, 'tags': 'SCHD,QQQ,SCHD QQQ,나스닥100,미국 ETF', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/sq1s_5yr/cover_1130.png'}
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
