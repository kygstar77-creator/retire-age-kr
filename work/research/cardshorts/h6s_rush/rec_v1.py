# h6s_rush 줄 받기 (PD 12/19 01시, sn1s_peak/rec.py 틀) — H-6 3장 줄을 12/19 새 실거래(calc_rush_out_1219.txt)로 다시 씀, H-6 tts.json 그대로(Chirp 3 HD Charon 1.1) · lfvoice.chirp_one
#   py -3.12 rec.py → lines.json · H-6 녹음은 vidclean으로 지워져 전부 새로 받음
import sys, os, json, hashlib
sys.stdout.reconfigure(encoding='utf-8')
W = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work'; sys.path.insert(0, W)
import lfvoice, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.join(W, 'research', 'longform', 'ep', 'H-6')
cfg = json.load(open(os.path.join(EP, 'tts.json'), encoding='utf-8'))
L = [('Q', '은마아파트, 거래가 1년 중 언제 몰렸을까요?', '은마 아파트, 거래가 일 년 중 언제 몰렸을까요?'),   # 1차 받아쓰기 두 귀 '음마/음 아파트' → 띄어 읽기
     ('N82', '2025년 12월부터 1년 동안 신고된 은마 매매는 82건이에요.', '이천 이십오 년 십이월부터 일 년 동안 신고된 은마 매매는, 팔십이 건이에요.'),   # 1차 제미나이 '2023년'
     ('N6', '8월까지는 한 달에 많아야 6건이었어요.', '팔월까지는 한 달에 많아야 여섯 건이었어요.'),
     ('N25', '그런데 9월에 12건, 10월에는 25건으로 늘었어요.', '그런데 구월에 열두 건, 시월에는 스물다섯 건으로 늘었어요.'),
     ('N53', '11월 16건까지 더하면, 석 달에 53건이 몰렸습니다.', '십일월 열여섯 건까지 더하면, 석 달에 쉰세 건이 몰렸습니다.'),
     ('N31', '10월 31일 하루에만 7건이 계약됐고요.', '시월 삼십일일 하루에만, 일곱 건이 계약됐고요.'),
     ('WHY', '7월 사업시행인가 뒤인 건 맞지만, 사람들이 왜 그때 사고팔았는지까지는 알 수 없어요.', '칠월 사업시행인가 뒤인 건 맞지만, 사람들이 왜 그때 사고팔았는지까지는 알 수 없어요.'),
     ('LATE', '11월 거래는 11월 말에 5건이던 게, 12월 19일엔 16건이 됐어요.', '십일월 거래는 십일월 말에 다섯 건이던 게, 십이월 십구일엔 열여섯 건이 됐어요.'),
     ('LAW', '계약하고 30일 안에만 신고하면 되니까, 늦게 올라온 거예요.', '계약하고 삼십 일 안에만 신고하면 되니까, 늦게 올라온 거예요.'),
     ('ADS', '중개 사이트에 올라온 매물 수는, 이렇게 신고된 거래 건수와 다른 숫자예요.', '중개 사이트에 올라온 매물 수는, 이렇게 신고된 거래 건수와 다른 숫자예요.'),
     ('END', '실제로 몇 건 팔렸는지는 매물 수 말고 신고 건수를 달마다 보시면 됩니다.', '실제로 몇 건 팔렸는지는, 매물 수 말고 신고 건수를 달마다 보시면 됩니다.')]
import shortsay
if shortsay.gate([t for _, t, _ in L], 'h6s_rush 녹음 전'): sys.exit(6)
out = {}
for k, t, say in L:
    h = hashlib.sha1((cfg['voice'] + str(cfg['speakingRate']) + say).encode()).hexdigest()[:16]
    fn = os.path.join(W, 'video', 'public', 'audio', 'h6s', h + '.wav'); os.makedirs(os.path.dirname(fn), exist_ok=True)
    if not os.path.exists(fn): lfvoice.chirp_one(EP, cfg, say, fn, 'lfvoice:h6s_rush')
    a, sr = lfvoice.read(fn)
    out[k] = {'text': t, 'say': say, 'audio': 'audio/h6s/' + h + '.wav', 'frames': int(np.ceil(len(a) / sr * 30)), 'f0': round(float(lfvoice.f0(a, sr)), 1)}
    print(k, out[k]['frames'], out[k]['f0'], t)
json.dump(out, open(os.path.join(HERE, 'lines.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('합', round(sum(v['frames'] for v in out.values()) / 30, 1), '초')
