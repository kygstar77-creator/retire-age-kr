# 이해 시험 입력 글 만들기 (sn1s_half.json → test_inputN.txt)
import json, sys, os
sys.stdout.reconfigure(encoding='utf-8')
W = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work'
p = json.load(open(os.path.join(W, 'video', 'sn1s_half.json'), encoding='utf-8'))
TITLE = sys.argv[1]; DESC = sys.argv[2]; out = sys.argv[3]
o = [f'제목: {TITLE}', f'설명란 첫 줄(링크 다음): {DESC}',
     f"0초 화면(큰 흰 글자, 실사 위): {' / '.join(p['question'])}  → 잠시 뒤 아래 칸: {' · '.join(p['answer']['items'])} (작은 줄: {p['answer']['label']})", '',
     '시간 순서(말 = 내레이션, 칸 = 그때 화면에 뜨는 큰 글자, 배경은 저울 위 체스·공책에 적는 손·유리병에 떨어지는 동전·스도쿠 푸는 손·비 오는 창·겨울 숲길·커튼 여는 창 실사):']
t0 = 0
for s in p['scenes']:
    off = 0
    for l in s['lines']:
        o.append(f"   {(t0 + off) / 30:5.1f}초 말: {l['text']}"); off += l['frames']
    for t in s['data']['tiles']:
        o.append(f"   {(t0 + t[3]) / 30:5.1f}초 칸: {t[0]} / {t[1]}")
    t0 += s['frames']
o.append(f"끝 3초 작은 글자(출처): {p['base']}")
o.append(f'전체 길이 {t0 / 30:.1f}초')
open(out, 'w', encoding='utf-8').write('\n'.join(o)); print('\n'.join(o))
