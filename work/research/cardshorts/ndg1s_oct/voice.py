# 지워진 NDG-1 줄 다시 받기 — voice.json say 그대로, tts.json(Charon 1.1)
import sys, os, json
sys.stdout.reconfigure(encoding='utf-8')
W = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work'; sys.path.insert(0, W)
import lfvoice, numpy as np
EP = os.path.join(W, 'research', 'longform', 'ep', 'NDG-1')
cfg = json.load(open(os.path.join(EP, 'tts.json'), encoding='utf-8'))
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
out = {}
for k in ('2:1', '2:2', '2:3', '4:2', '4:18', '4:20'):
    s, i = map(int, k.split(':')); l = V['sections'][s]['lines'][i]
    fn = os.path.join(W, 'video', 'public', l['audio'])
    os.makedirs(os.path.dirname(fn), exist_ok=True)
    if not os.path.exists(fn): lfvoice.chirp_one(EP, cfg, l.get('say') or l['text'], fn, 'lfvoice:ndg1s_oct')
    a, sr = lfvoice.read(fn)
    out[k] = {'text': l['text'], 'audio': l['audio'], 'frames': int(np.ceil(len(a) / sr * 30))}
    print(k, l.get('say') and 'say', out[k]['frames'], l['frames'], round(float(lfvoice.f0(a, sr))), l['audio'])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lines.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
