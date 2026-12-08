# -*- coding: utf-8 -*-
# SD-1 대본 v1 제미나이 검증(사실 대조 + 권유·정책 위험). 결과 review_gemini_v1.md. 제미나이 전부 막히면 종료코드 3.
import sys, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4]))
import crosscheck as cc
H = pathlib.Path(__file__).resolve().parent
L = H.parents[1] / 'loop' / 'slot1218'
kv = cc.load_key('gemini_key.txt')
facts = (H / 'research.md').read_text(encoding='utf-8')
for f in ('krw_calc_out_1208.txt', 'sd1_extra_out_1208.txt', 'pre_calc_out_1208.txt', 'schwab_xcheck_out_1208.txt'):
    p = L / f
    if p.exists(): facts += f'\n\n[{f}]\n' + p.read_text(encoding='utf-8')[:7000]
script = (H / 'script.md').read_text(encoding='utf-8')
system = ('너는 한국 금융 유튜브 대본 검증자다. 칭찬은 빼고 문제만. 사실표·계산 결과에 없는 숫자·사실, 사실표와 다른 숫자, 반올림이 틀린 말, '
          '오해를 부를 단정(환율·세금·배당 설명 포함), 계산 가정이 결론을 왜곡하는 곳, 지난 수익을 앞날처럼 말하는 곳, 투자 권유로 들릴 문장, 유튜브 금융 정책 위험을 찾는다. '
          '각 지적: 줄 인용 → 무엇이 틀렸나 → 고칠 문장. 마지막에 "업로드 막을 문제" 개수와 "고치면 좋은 것" 개수를 적어라.')
user = f'[사실표·계산 결과]\n{facts}\n\n[대본]\n{script}'
try:
    m, out = cc.gemini_chat(kv, system, user)
except Exception as e:
    print('GEMINI_FAIL', str(e)[:200]); sys.exit(3)
(H / 'review_gemini_v1.md').write_text(f'[{m} · {time.strftime("%Y-%m-%d %H:%M")}]\n' + out, encoding='utf-8')
print(m); print(out)
