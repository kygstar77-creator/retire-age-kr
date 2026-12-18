# sn1s_peak 줄 받기 (PD 12/18 13시, sn1s_half/rec.py 틀) — SN-1 3장 3:18~3:25 + 새 줄 3, SN-1 tts.json 그대로(Chirp 3 HD Charon 1.1) · lfvoice.chirp_one
#   py -3.12 rec.py            → lines.json (키 · 자막 · 읽을 말 · audio · frames · f0)
import sys, os, json, hashlib
sys.stdout.reconfigure(encoding='utf-8')
W = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work'; sys.path.insert(0, W)
import lfvoice, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.join(W, 'research', 'longform', 'ep', 'SN-1')
cfg = json.load(open(os.path.join(EP, 'tts.json'), encoding='utf-8'))
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
NEW = {'NEW': ('나스닥100 가장 비쌀 때 샀다면 S&P500이 더 나았을까요?', '나스닥 백 가장 비쌀 때 샀다면, 에스앤피 오백이 더 나았을까요?'),   # 꼴 관문 ⓐ 첫 줄 37자 > 35 → 35자 · '더' 빼면 whisper '나왔을까요'
       'NEW2': ('아무 달에나 사서 10년을 그냥 뒀다고 치고 전부 세어 봤어요.', '아무 달에나 사서, 십년을 그냥 뒀다고 치고, 전부 세어 봤어요.'),   # 받아쓰기 두 귀 '넣고'→'놓고' → '사서' · 2차 whisper '셌어요'→'샀어요' → '세어 봤어요',
       'NEW3': ('2001년 1월이 그중 하나예요.', '이천일년 일월이 그중 하나예요.'),
       # 1차 이해 시험(43·52·63): 3:25 끝 줄 'S&P500이 이긴 것도 아니었어요'가 2001 예외와 반대로 들림 3/3 → 두 쪽을 나눠 말하는 새 끝 줄
       'NEW4': ('고점이든 빠진 뒤든 대개는 나스닥100이 더 남았지만, 2001년처럼 둘 다 원금 아래로 끝난 10년도 있었어요.', '고점이든 빠진 뒤든 대개는 나스닥 백이 더 남았지만, 이천일년처럼 둘 다 원금 아래로 끝난 십년도 있었어요.')}   # 2차(47·58) 끝 줄 꼬임·앞과 부딪힘 2/2 → 앞과 같은 방향 + 둘 다 손해(58이 가장 와닿음)
# 12/18 받아쓰기(whisper turbo·제미나이 lite 둘 다) 6:4 '넣고'→'놓고', 6:10 '나스닥100이' 빠짐 → 쉼표만 더해 다시 받음(글·뜻 그대로)
# 1차 f0 NEW2 169.0·3:21 165.5(가운데 124 ±25% 밖) → 말 조금 바꿔 다시(뜻 같음, 자막 = 읽은 말)
SAY = {'3:21': '고점에서 삼십퍼센트 넘게 빠진 뒤 시작한 달에선, 쉰 번에 한 번꼴이었어요.'}   # 3차 '이었습니다' 153.8로 더 높아 '이었어요'(150.9) 되돌림 — SN-1 편 전체 가운데 기준 안 · 2차 '뒤에…이었고요' 162.7 → 끝 올림 뺌
TXT = {'3:21': '고점에서 30% 넘게 빠진 뒤 시작한 달에선 쉰 번에 한 번꼴이었어요.'}
# v5 12/18 편집 반려 2: '40% 넘게 빠져' → 원값 −41.0%(calc_out_1203 '예 (2001, 1) 시작 때 깊이 -41.0%') 그대로 '41%' · v4는 rec_v2.py
TXT['3:24'] = '그달 나스닥100은 이미 고점에서 41% 빠져 있었습니다.'
SAY['3:24'] = '그달 나스닥백은 이미 고점에서 사십일퍼센트 빠져 있었습니다.'
# v4 12/18 진행 담당: 사장님 금지 말('전부 세어 봤어요'·'따로 골랐어요') + 어림 말('열 번 중 두 번이 안 됐어요'·'쉰 번에 한 번꼴') → 사실표 값 그대로(78번 중 12번 · 154번 중 3번)
NEW.update({'N2': ('1986년부터 2016년까지, 아무 달에나 사서 10년 그대로 둔 371번을 비교했어요.', '천구백팔십육년부터 이천십육년까지, 아무 달에나 사서 십 년 그대로 둔 삼백칠십일 번을 비교했어요.'),
            'N18': ('나스닥100이 그때까지 가장 비쌌던 달을 고점이라고 할게요.', '나스닥 백이 그때까지 가장 비쌌던 달을, 고점이라고 할게요.'),
            'N20': ('그중에 S&P500이 이긴 건 12번이었어요.', '그중에 에스앤피 오백이 이긴 건, 열두 번이었어요.'),
            'N21': ('고점에서 30% 넘게 빠진 뒤 시작한 154번에선, S&P500이 3번 이겼습니다.', '고점에서 삼십 퍼센트 넘게 빠진 뒤 시작한 백오십사 번에선, 에스앤피 오백이 세 번 이겼습니다.')})
KEYS = ['NEW', 'N2', 'N18', '3:19', 'N20', 'N21', '3:22', 'NEW3', '3:24', 'NEW4']
# 12/18 진행 담당 (a): 녹음 전 말 관문 — 말 줄 전체에 aitell script, exit 0 아니면 녹음하지 않는다
import shortsay
_txt = [NEW[k][0] if k in NEW else TXT.get(k, V['sections'][int(k.split(':')[0])]['lines'][int(k.split(':')[1])]['text']) for k in KEYS]
if shortsay.gate(_txt, 'sn1s_peak 녹음 전'): sys.exit(6)
out = {}
for k in KEYS:
    if k in NEW: t, say = NEW[k]; old = None
    else:
        si, li = map(int, k.split(':')); l = V['sections'][si]['lines'][li]; t, say, old = TXT.get(k, l['text']), SAY.get(k, l['say']), l.get('f0')
    h = hashlib.sha1((cfg['voice'] + str(cfg['speakingRate']) + say).encode()).hexdigest()[:16]
    fn = os.path.join(W, 'video', 'public', 'audio', 'sn1s', h + '.wav'); os.makedirs(os.path.dirname(fn), exist_ok=True)
    if not os.path.exists(fn): lfvoice.chirp_one(EP, cfg, say, fn, 'lfvoice:sn1s_peak')
    a, sr = lfvoice.read(fn)
    out[k] = {'text': t, 'say': say, 'audio': 'audio/sn1s/' + h + '.wav', 'frames': int(np.ceil(len(a) / sr * 30)), 'f0': round(float(lfvoice.f0(a, sr)), 1), 'f0_long': old}
    print(k, out[k]['frames'], out[k]['f0'], old, t)
json.dump(out, open(os.path.join(HERE, 'lines.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('합', round(sum(v['frames'] for v in out.values()) / 30, 1), '초')
