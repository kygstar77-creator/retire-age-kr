# sq1s_krw2022 upload.json·이해 시험 입력 만들기 (PD 12/2, sq1s_cash/mkup.py 사본) — props(video/sq1s_krw2022.json)에서 시각을 셈
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'sq1s_krw2022.json'), encoding='utf-8'))
TITLE = '나스닥100 2022년, 원화로 세면 얼마나 빠졌을까? #shorts'
FIRST = ('QQQ(나스닥100 ETF)는 2022년 한 해 달러로 32.6% 빠졌지만, 원화로 세면(2021년 12월 말 → 2022년 12월 말) 27.9% 빠졌어요. '
         '그사이 원/달러 환율이 2021년 12월 말 1,185.5원에서 가장 높을 때인 2022년 9월 말 1,434.8원까지 올랐다가 12월 말 1,267.3원이었어요(한국은행 월말 매매기준율). '
         '1,185.5원에 바꾼 달러를 12월 말 1,267.3원에 되바꾸면 원화로 더 받으니, 원화로 센 낙폭이 달러로 센 것보다 작았던 거예요. 환율이 반대로 내리면 원화로 센 낙폭이 더 커져요.')
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/qXwnz1RbLRk · 이번 주 값: 12월 1일 원/달러 매매기준율 1,333.7원(한국은행 ECOS, 12/2 확인)',
    FIRST,
    '지난 환율이 그렇게 움직였다는 이야기예요. 환율이나 주가의 앞날을 말하는 것이 아니고, 특정 상품을 사거나 팔라는 뜻도 아닙니다.',
    '자료: QQQ 월말 값(야후 파이낸스, 분배금 다시 넣음) · 원/달러 월말 매매기준율(한국은행 ECOS 731Y001) · 1억원을 넣는 날 환율로 달러로 바꿨다고 침, 세금·환전 수수료 뺌 안 함 · 파이어맵 계산\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'sq1s_krw2022', 'ep': 'SQ-1', 'from_long': 'qXwnz1RbLRk', 'mp4': 'work/video/out/sq1s_krw2022_c1_ds.mp4', 'publishAt': '2026-12-05T19:20:00+09:00',
      'publish_plan': '11/28 PD 배정 12/5 19:20(지수 축, genre-gap-1128) · 관문 기한 12/5 07:20 · sq1s_specs.md #2',
      'title': TITLE, 'description': desc, 'tags': '나스닥100,QQQ,환율,원달러 환율,미국 ETF,나스닥 환율', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/sq1s_krw2022/cover_1202.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
# 이해 시험 입력
out = [f'제목: {TITLE.replace(" #shorts", "")}', f'설명란 첫 줄(링크 다음): {FIRST}',
       f'0초 화면(큰 흰 글자, 실사 위): {" / ".join(p["question"])}  → 곧 답 칸: {" · ".join(p["answer"]["items"])} (작은 줄: {p["answer"]["label"]})', '',
       '시간 순서(말 = 내레이션, 칸 = 그때 화면에 뜨는 큰 글자, 배경은 밤 도시·사무실·계산기 실사):']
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
