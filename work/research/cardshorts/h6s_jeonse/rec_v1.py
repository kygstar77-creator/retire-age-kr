# h6s_jeonse 줄 받기 (PD 12/19 04시, h6s_rush/rec.py 틀) — H-6 5장 줄을 12/19 새 전월세 실거래(longform/ep/H-6/calc_jeonse_out_1219.txt)로 다시 씀, H-6 tts.json 그대로(Chirp 3 HD Charon 1.1) · lfvoice.chirp_one
#   py -3.12 rec.py [--dry] → lines.json
import sys, os, json, hashlib
sys.stdout.reconfigure(encoding='utf-8')
W = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work'; sys.path.insert(0, W)
HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.join(W, 'research', 'longform', 'ep', 'H-6')
L = [('Q', '은마아파트 세입자 계약, 1년 사이 얼마나 줄었을까요?', '은마 아파트 세입자 계약, 일 년 사이 얼마나 줄었을까요?'),
     ('HOW', '은마 전세와 월세 신고를 계약한 달마다 세 봤어요.', '은마 전세와 월세 신고를, 계약한 달마다 세 봤어요.'),
     ('N162', '가장 많던 2025년 12월엔 162건이었어요.', '가장 많던 이천 이십오 년 십이월엔, 백육십이 건이었어요.'),
     ('N20', '올해 9월엔 20건으로 줄었고요.', '올해 구월엔 스무 건으로 줄었고요.'),
     ('N3', '10월 계약은 3건, 그것도 모두 10월 9일 전이에요.', '시월 계약은 세 건, 그것도 모두 시월 구일 전이에요.'),
     ('N0', '11월 계약은 12월 19일까지 한 건도 신고되지 않았어요.', '십일월 계약은 십이월 십구일까지, 한 건도 신고되지 않았어요.'),
     ('LAW', '전월세는 계약하고 30일 안에 신고해야 해서, 10월 계약은 그 기한이 이미 지났어요.', '전월세는 계약하고 삼십 일 안에 신고해야 해서, 시월 계약은 그 기한이 이미 지났어요.'),
     ('BEFORE', '이 줄어듦은 여름에 갑자기 시작된 게 아니에요.', '이 줄어듦은 여름에 갑자기 시작된 게 아니에요.'),
     ('N2_6', '사업시행인가가 난 7월 전, 2월부터 6월까지도 한 달 50건대에서 70건대였어요.', '사업시행인가가 난 칠월 전, 이월부터 유월까지도, 한 달 오십 건대에서 칠십 건대였어요.'),
     ('WHY', '왜 줄었는지는 신고 자료에 없어요.', '왜 줄었는지는 신고 자료에 없어요.'),
     ('ADS', '유튜브에선 이주할 가구 수 이야기가 많은데요, 그건 앞으로의 일이고, 이 숫자는 이미 신고된 계약이에요.', '유튜브에선 이주할 가구 수 이야기가 많은데요, 그건 앞으로의 일이고, 이 숫자는 이미 신고된 계약이에요.'),
     ('END', '전월세 신고 건수는 국토부 실거래가 공개시스템에서 단지 이름으로 찾아 보시면 돼요.', '전월세 신고 건수는 국토부 실거래가 공개시스템에서 단지 이름으로 찾아 보시면 돼요.')]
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
