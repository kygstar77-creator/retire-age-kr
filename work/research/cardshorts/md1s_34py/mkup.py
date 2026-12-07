# md1s_34py upload.json·이해 시험 입력 (PD 12/8, md1s_member/mkup.py 사본)
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'md1s_34py.json'), encoding='utf-8'))
TITLE = '목동 재건축 34평, 1년 사이 얼마나 더 높게 팔렸을까? #shorts'
FIRST = ('목동 재건축 14개 단지에서 흔히 34평이라 부르는 전용 84㎡대만 골라 국토교통부 실거래가를 보면, 최근 1년(2025년 12월~2026년 11월 계약) 이 크기 거래가 잡힌 곳은 1·2·7·14단지 네 곳뿐입니다. '
         '거래값을 순서대로 세운 한가운데 값은 7단지가 29억 원 정도로 가장 높았고, 나머지 세 곳은 25억 원 안팎이었어요. '
         '그 전 1년과 비교할 만큼 거래가 있던 곳은 14단지 하나였는데, 그 전 1년 11건의 한가운데 값 20.45억 원에서 최근 1년 3건의 24.80억 원으로 4억 원 넘게 높게 팔렸습니다. '
         '다만 단지마다 거래가 1~3건뿐이라 시세로 부르기는 어렵고, 오른 이유가 적힌 자료도 없습니다.')
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/0cvGtrfgQbw · 14개 단지 실거래 값·거래 건수와 재건축 단계까지',
    FIRST,
    '지난 두 해 신고된 거래를 같은 크기끼리 놓은 기록이에요. 거래가 적어 한 건만 달라져도 값이 크게 바뀌고, 특정 단지를 사거나 팔라는 뜻이 아닙니다.',
    '자료: 국토교통부 아파트 매매 실거래가(2024-12~2026-11 계약, 2026-12-01에 받은 신고분, 해제 거래 뺌) · 84㎡대 거래가를 줄 세운 한가운데 값 · 파이어맵 계산(MD-1)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'md1s_34py', 'ep': 'MD-1', 'from_long': '0cvGtrfgQbw', 'mp4': 'work/video/out/md1s_34py_c1_ds.mp4', 'publishAt': None,
      'publish_plan': '12/11 19:20 쇼츠(부동산 축) · md1s_specs.md #3 · 12/10 NDG-1 뒤 MD-1 클립(질문 다름)',
      'title': TITLE, 'description': desc, 'tags': '목동 재건축,목동 34평,목동 아파트 실거래가,84㎡', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/md1s_34py/cover_1208.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set', 'publishAt')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
out = [f'제목: {TITLE.replace(" #shorts", "")}', f'설명란 첫 줄(링크 다음): {FIRST}',
       f'0초 화면(큰 흰 글자, 실사 위): {" / ".join(p["question"])}  → 곧 답 칸: {" · ".join(p["answer"]["items"])} (작은 줄: {p["answer"]["label"]})', '',
       '시간 순서(말 = 내레이션, 칸 = 그때 화면에 뜨는 큰 글자, 배경은 서울 아파트 단지·밤 아파트·서류 넘기는 손·빈 의자·공원 실사):']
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
