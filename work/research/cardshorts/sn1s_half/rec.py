# sn1s_half 줄 받기 (PD 12/18 10시) — SN-1 롱폼 녹음이 지워져(vidclean) 같은 줄을 SN-1 tts.json 그대로(Chirp 3 HD Charon 1.1) 다시 받음 · lfvoice.chirp_one
#   py -3.12 rec.py            → lines.json (키 · 자막 · 읽을 말 · audio · frames · f0)
import sys, os, json, hashlib
sys.stdout.reconfigure(encoding='utf-8')
W = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work'; sys.path.insert(0, W)
import lfvoice, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.join(W, 'research', 'longform', 'ep', 'SN-1')
cfg = json.load(open(os.path.join(EP, 'tts.json'), encoding='utf-8'))
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
NEW = {'NEW': ('S&P500과 나스닥100, 하나만 들까요, 반씩 나눌까요?', '에스앤피 오백과 나스닥 백, 하나만 들까요? 반씩 나눌까요?'),
       # v2 12/18 진행 담당: 사장님 금지 말('셌습니다'·'세 배 조금 넘게'·'줄 세워') 뺀 새 줄 — 숫자는 calc_half_1218.txt(가운데 x3.07 · 1억 → 30,666만원)
       'N4': ('처음에 1억을 반씩 넣고 10년 그대로 둔 경우입니다.', '처음에 일억을 반씩 넣고, 십 년 그대로 둔 경우입니다.'),
       # v3 12/18 편집 반려 1: '1억이 3억 666만 원' = aitell script [정밀 숫자] — 금액은 칸에 있으니 말에서 뺌(어림 말 넣지 않음) · v2는 rec_v2.py
       'N5': ('10년 뒤 가운데 값은 반반이 3.07배였어요.', '십 년 뒤 가운데 값은, 반반이 삼 점 영칠 배였어요.')}
# 12/18 받아쓰기(whisper turbo·제미나이 lite 둘 다) 6:4 '넣고'→'놓고', 6:10 '나스닥100이' 빠짐 → 쉼표만 더해 다시 받음(글·뜻 그대로)
SAY = {'6:4': '처음에 일억을 반씩 나누어 넣고, 그대로 뒀다고 놓고 셌습니다.', '6:10': '나스닥 백이 가장 나빴던, 이천년 이월 시작이면 반반은, 두 지수의 중간이었습니다.',
       '6:5': '십년 뒤 결과를 줄 세워 딱 가운데에 선 경우 반반은 세 배 조금 넘게 불었어요.'}   # 2차: '반반' 앞 쉼표가 '단반'으로 들림(귀 둘) → 쉼표 뺌
KEYS = ['NEW', '6:3', 'N4', 'N5', '6:6', '6:7', '6:8', '6:9', '6:10', '6:13']
# 12/18 진행 담당 (a): 녹음 전 말 관문 — 말 줄 전체에 aitell script, exit 0 아니면 녹음하지 않는다
import shortsay
_txt = [NEW[k][0] if k in NEW else V['sections'][int(k.split(':')[0])]['lines'][int(k.split(':')[1])]['text'] for k in KEYS]
_txt = [t.replace('나눠 넣고', '나누어 넣고') for t in _txt]
if shortsay.gate(_txt, 'sn1s_half 녹음 전'): sys.exit(6)
out = {}
for k in KEYS:
    if k in NEW: t, say = NEW[k]; old = None
    else:
        si, li = map(int, k.split(':')); l = V['sections'][si]['lines'][li]; t, say, old = l['text'], SAY.get(k, l['say']), l.get('f0')
    if k == '6:4': t = t.replace('나눠 넣고', '나누어 넣고')   # 자막 = 읽은 말
    h = hashlib.sha1((cfg['voice'] + str(cfg['speakingRate']) + say).encode()).hexdigest()[:16]
    fn = os.path.join(W, 'video', 'public', 'audio', 'sn1s', h + '.wav'); os.makedirs(os.path.dirname(fn), exist_ok=True)
    if not os.path.exists(fn): lfvoice.chirp_one(EP, cfg, say, fn, 'lfvoice:sn1s_half')
    a, sr = lfvoice.read(fn)
    out[k] = {'text': t, 'say': say, 'audio': 'audio/sn1s/' + h + '.wav', 'frames': int(np.ceil(len(a) / sr * 30)), 'f0': round(float(lfvoice.f0(a, sr)), 1), 'f0_long': old}
    print(k, out[k]['frames'], out[k]['f0'], old, t)
json.dump(out, open(os.path.join(HERE, 'lines.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('합', round(sum(v['frames'] for v in out.values()) / 30, 1), '초')
