# h6s_jeonse 줄 받기 (PD 12/19 04시, h6s_rush/rec.py 틀) — H-6 5장 줄을 12/19 새 전월세 실거래(longform/ep/H-6/calc_jeonse_out_1219.txt)로 다시 씀, H-6 tts.json 그대로(Chirp 3 HD Charon 1.1) · lfvoice.chirp_one
#   py -3.12 rec.py [--dry] → lines.json
import sys, os, json, hashlib
sys.stdout.reconfigure(encoding='utf-8')
W = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work'; sys.path.insert(0, W)
HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.join(W, 'research', 'longform', 'ep', 'H-6')
sys.path.insert(0, HERE); from lines_v3 import L   # v1·v2 말은 rec_v1.py·rec_v2.py
import shortsay
if shortsay.gate([t for _, t, _ in L], 'h6s_jeonse 녹음 전'): sys.exit(6)
if '--dry' in sys.argv: sys.exit(0)
import lfvoice, numpy as np
cfg = json.load(open(os.path.join(EP, 'tts.json'), encoding='utf-8'))
out = {}
for k, t, say in L:
    h = hashlib.sha1((cfg['voice'] + str(cfg['speakingRate']) + say).encode()).hexdigest()[:16]
    fn = os.path.join(W, 'video', 'public', 'audio', 'h6s', h + '.wav'); os.makedirs(os.path.dirname(fn), exist_ok=True)
    if not os.path.exists(fn): lfvoice.chirp_one(EP, cfg, say, fn, 'lfvoice:h6s_jeonse')
    a, sr = lfvoice.read(fn)
    out[k] = {'text': t, 'say': say, 'audio': 'audio/h6s/' + h + '.wav', 'frames': int(np.ceil(len(a) / sr * 30)), 'f0': round(float(lfvoice.f0(a, sr)), 1)}
    print(k, out[k]['frames'], out[k]['f0'], t)
json.dump(out, open(os.path.join(HERE, 'lines.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('합', round(sum(v['frames'] for v in out.values()) / 30, 1), '초')
