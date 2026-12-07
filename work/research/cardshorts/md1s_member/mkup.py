# md1s_member upload.json·이해 시험 입력 (PD 12/7, ndx1s_dca/mkup.py 사본)
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(WORK, 'video', 'md1s_member.json'), encoding='utf-8'))
TITLE = '목동 재건축 14개 단지, 지금 사면 조합원이 될까? #shorts'
FIRST = ('투기과열지구에서는 재건축 조합설립인가가 난 뒤에 집을 산 사람은 원칙적으로 조합원이 될 수 없고, 새 아파트 대신 돈으로 보상(손실보상)을 받습니다(도시정비법 39조 2항·3항). '
         '지금 서울은 25개 구 전부가 투기과열지구예요. 서울시 정비몽땅 단계 칸으로 보면 목동 14개 단지 중 13곳이 이미 조합설립인가 단계이고, 3단지 한 곳만 추진위원회 단계입니다. '
         '그 3단지의 1년 거래는 23건에서 57건으로 두 배 넘게 늘었지만, 그 이유가 이 조항이라고 적힌 자료는 없고 7단지처럼 인가 뒤에도 거래가 75건에서 78건으로 거의 그대로인 단지도 있습니다. '
         '파는 쪽이 오래 살아온 1주택자이거나 상속·해외 이주 같은 법의 예외 7가지에 들면 조합원 지위가 넘어갈 수 있으니, 조합·구청에 먼저 확인하세요.')
desc = '\n\n'.join([
    '전체 계산: https://youtu.be/0cvGtrfgQbw · 14개 단지 실거래 값·거래 건수와 재건축 단계까지',
    FIRST,
    '법 조항과 지난 두 해 거래를 함께 놓은 기록이에요. 개별 거래의 조합원 지위는 조합·구청에서 확인해야 하고, 특정 단지를 사거나 팔라는 뜻이 아닙니다.',
    '자료: 국토교통부 아파트 매매 실거래가(2024-12~2026-11 계약, 2026-12-01에 받은 신고분, 해제 거래 뺌) · 단지마다 ㎡당 거래가를 줄 세운 가운데 값 · 파이어맵 계산(MD-1)\n배경 영상: ' + p['credits'] + '\nAI 음성 내레이션'])
up = {'name': 'md1s_member', 'ep': 'MD-1', 'from_long': '0cvGtrfgQbw', 'mp4': 'work/video/out/md1s_member_c1_ds.mp4', 'publishAt': None,
      'publish_plan': '12/9 19:20 쇼츠(부동산 축) · md1s_specs.md #2 · MD-1 클립 연속 2번째(질문 다름)',
      'title': TITLE, 'description': desc, 'tags': '목동 재건축,재건축 조합원,조합원 지위,투기과열지구', 'layout': 'c1clip', 'look': 'live',
      'title_review': {'understand': 'understand.md'}, 'cover': 'work/research/cardshorts/md1s_member/cover_1207.png'}
f = os.path.join(HERE, 'upload.json')
if os.path.exists(f):
    old = json.load(open(f, encoding='utf-8')); up.update({k: v for k, v in old.items() if k in ('id', 'uploaded_at', 'status', 'synth_insert_echo', 'synth_update_echo', 'cover_set', 'publishAt')})
json.dump(up, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
out = [f'제목: {TITLE.replace(" #shorts", "")}', f'설명란 첫 줄(링크 다음): {FIRST}',
       f'0초 화면(큰 흰 글자, 실사 위): {" / ".join(p["question"])}  → 곧 답 칸: {" · ".join(p["answer"]["items"])} (작은 줄: {p["answer"]["label"]})', '',
       '시간 순서(말 = 내레이션, 칸 = 그때 화면에 뜨는 큰 글자, 배경은 서울 아파트 단지·밤 아파트·서류 넘기는 손·빈 의자·공원·은행나무 실사):']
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
