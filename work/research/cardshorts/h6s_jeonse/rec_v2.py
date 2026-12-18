# h6s_jeonse 줄 받기 (PD 12/19 04시, h6s_rush/rec.py 틀) — H-6 5장 줄을 12/19 새 전월세 실거래(longform/ep/H-6/calc_jeonse_out_1219.txt)로 다시 씀, H-6 tts.json 그대로(Chirp 3 HD Charon 1.1) · lfvoice.chirp_one
#   py -3.12 rec.py [--dry] → lines.json
import sys, os, json, hashlib
sys.stdout.reconfigure(encoding='utf-8')
W = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work'; sys.path.insert(0, W)
HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.join(W, 'research', 'longform', 'ep', 'H-6')
L = [('Q', '은마아파트 전월세 신고, 1년 사이 얼마나 줄었을까요?', '은마 아파트 전월세 신고, 일 년 사이 얼마나 줄었을까요?'),   # 이해 1차 3/3 '계약 0건'=거래가 끊긴 건지 → '신고'로
     ('CTX', '은마는 올해 7월, 재건축 계획이 구청 허가를 받은 단지예요.', '은마는 올해 칠월, 재건축 계획이 구청 허가를 받은 단지예요.'),   # 이해 1차 3/3 재건축 맥락·'사업시행인가' 모름 → 강남구 보도자료 S14
     ('HOW', '전세와 월세 신고 건수는, 계약한 달을 기준으로 봤어요.', '전세와 월세 신고 건수는, 계약한 달을 기준으로 봤어요.'),
     ('N162', '가장 많던 2025년 12월엔 162건이었어요.', '가장 많던 이천 이십오 년 십이월엔, 백육십이 건이었어요.'),
     ('N20', '올해 9월엔 20건으로 줄었고요.', '올해 구월엔 스무 건으로 줄었고요.'),
     ('N3', '10월 계약은 신고 기한 30일이 지났는데도 3건뿐이에요.', '시월 계약은 신고 기한 삼십 일이 지났는데도, 세 건뿐이에요.'),   # 이해 1차 3/3 '9일 전' 막힘 → 뺌, 기한과 한 줄로
     ('N0', '11월 계약은 12월 19일까지 0건인데, 아직 기한 안인 날도 있어서 확정은 아니에요.', '십일월 계약은 십이월 십구일까지 영 건인데, 아직 기한 안인 날도 있어서 확정은 아니에요.'),   # 이해 1차 2/3 11월 0건 믿어도 되나
     ('RENEW', '보증금과 월세를 그대로 두고 기간만 늘린 계약은 신고하지 않아서, 이 숫자에 들어가지 않아요.', '보증금과 월세를 그대로 두고 기간만 늘린 계약은 신고하지 않아서, 이 숫자에 들어가지 않아요.'),   # 시행령 4조의3① 괄호 — 함정
     ('BEFORE', '이 줄어듦은 허가가 난 여름에 갑자기 시작된 게 아니에요.', '이 줄어듦은 허가가 난 여름에 갑자기 시작된 게 아니에요.'),
     ('N2_6', '2월부터 6월까지도, 한 달 52건에서 71건 사이였어요.', '이월부터 유월까지도, 한 달 쉰두 건에서 일흔한 건 사이였어요.'),   # 이해 1차 3/3 화면 52~71·말 50건대 다름 → 같게
     ('WHY', '왜 줄었는지도, 전셋값이 어떻게 될지도 이 숫자로는 알 수 없어요.', '왜 줄었는지도, 전셋값이 어떻게 될지도, 이 숫자로는 알 수 없어요.'),   # 이해 1차 2/3 '시장 얼어붙음·전셋값 요동' 암시 → h6s_rush WHY 틀
     ('ADS', '다른 영상들은 이주할 가구 수를 많이 말하는데, 이 숫자는 이미 신고된 계약이에요.', '다른 영상들은 이주할 가구 수를 많이 말하는데, 이 숫자는 이미 신고된 계약이에요.'),   # 이해 1차 3/3 등식 화면·'앞으로의 일'이 이주 임박 암시
     ('END', '국토부 실거래가 공개시스템의 아파트 전월세에서, 단지 이름으로 찾아 보시면 돼요.', '국토부 실거래가 공개시스템의 아파트 전월세에서, 단지 이름으로 찾아 보시면 돼요.')]   # 이해 1차 1/3 어느 메뉴인지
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
