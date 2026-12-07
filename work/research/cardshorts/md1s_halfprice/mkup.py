# md1s_halfprice upload.json·이해 시험 입력 (PD 12/7, ndx1s_dca/mkup.py 사본)
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'md1s_halfprice.json'), encoding='utf-8'))
TITLE = '목동 재건축 14개 단지, 거래 반으로 줄었는데 값은? #shorts'
FIRST = ('목동 재건축 14개 단지의 실거래 신고를 세어 보니, 2024년 12월~2025년 11월 805건이던 거래가 2025년 12월~2026년 11월 415건으로 거의 반이 됐어요. '
         '그런데 집 크기를 맞춘 1㎡당 가운데 값은 14곳 모두 그 전 해보다 높았고, 단지들을 오른 순서로 세운 한가운데가 +17.8%였습니다. '
         '가장 많이 오른 10단지는 +36.9%, 가장 적은 5단지는 +3.8%인데, 5단지는 최근 1년 거래가 7건뿐이라 몇 건에 값이 흔들립니다. '
         '거래가 왜 줄었는지, 값이 왜 올랐는지는 국토부 자료에 적혀 있지 않습니다.')
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/0cvGtrfgQbw · 14개 단지 재건축 단계와 지금 사면 조합원이 되는지까지',
    FIRST,
    '지난 두 해를 센 기록이에요. 앞으로 값이 어떻게 될지는 알 수 없고, 특정 단지를 사거나 팔라는 뜻이 아닙니다.',
    '자료: 국토교통부 아파트 매매 실거래가(2024-12~2026-11 계약, 2026-12-01에 받은 신고분, 해제 거래 뺌) · 단지마다 ㎡당 거래가를 줄 세운 가운데 값 · 파이어맵 계산(MD-1)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'md1s_halfprice', 'ep': 'MD-1', 'from_long': '0cvGtrfgQbw', 'mp4': 'work/video/out/md1s_halfprice_c1_ds.mp4', 'publishAt': None,
      'publish_plan': '12/8 19:20 쇼츠(부동산 축) · md1s_specs.md #1 · NDX-1 클립 연속 2편 뒤 다른 롱폼',
      'title': TITLE, 'description': desc, 'tags': '목동 재건축,목동 아파트,목동 실거래가,재건축 아파트', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/md1s_halfprice/cover_1207.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set', 'publishAt')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
out = [f'제목: {TITLE.replace(" #shorts", "")}', f'설명란 첫 줄(링크 다음): {FIRST}',
       f'0초 화면(큰 흰 글자, 실사 위): {" / ".join(p["question"])}  → 곧 답 칸: {" · ".join(p["answer"]["items"])} (작은 줄: {p["answer"]["label"]})', '',
       '시간 순서(말 = 내레이션, 칸 = 그때 화면에 뜨는 큰 글자, 배경은 저녁 도시·밤 아파트 단지·계산기·서류·은행잎 실사):']
t0 = 0
for s in p['scenes']:
    o = 0
    for l in s['lines']:
        out.append(f'  {(t0 + o) / 30:5.1f}초 말: {l["text"]}'); o += l['frames']
    if s['kind'] == 'bars':
        out.append(f'  {(t0 + 6) / 30:5.1f}초 막대 그래프({s["data"]["head"]}): ' + ' · '.join(f'{b[0]} {b[2]}' for b in s['data']['bars']) + ' (마지막 막대 주황)')
    for t in s['data'].get('tiles', []):
        out.append(f'  {(t0 + t[3]) / 30:5.1f}초 칸: {t[0]} / {t[1]}')
    t0 += s['frames']
out.append(f'끝 3초 작은 글자(출처): {p["base"]}')
out.append(f'전체 길이 {t0 / 30:.1f}초')
open(os.path.join(HERE, sys.argv[1] if len(sys.argv) > 1 else 'test_input1.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out)); print(len(TITLE.replace(' #shorts', '')), '자')
