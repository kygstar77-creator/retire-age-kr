# ndg1s_peak90 이해 시험 입력(PD 12/9) — props에서 화면 글자·말을 시각 순서로
import sys, os, json
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
p = json.load(open(os.path.join(W, 'video', 'ndg1s_peak90.json'), encoding='utf-8'))
fr = sum(s['frames'] for s in p['scenes'])
o = [f"[쇼츠 {fr / 30:.1f}초 · 세로 영상 · 실사 배경 위 큰 흰 글자, 사람 목소리 내레이션]", f"[0초 화면 위 제목] {' / '.join(p['question'])}", '']
at = 0
for s in p['scenes']:
    o.append(f"[{at / 30:.0f}초~] 화면 큰 글자: " + ' → '.join(f'{t[0]} : {t[1]}' for t in s['data']['tiles']))
    o += [f"  말: {l['text']}" for l in s['lines']]; o.append(''); at += s['frames']
o.append(f"[끝 화면] {p['answer']['label']} — {' / '.join(p['answer']['items'])}")
o.append(f"[끝 3초 작은 출처] {p['base']}")
print('\n'.join(o))
