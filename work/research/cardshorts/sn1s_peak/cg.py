# sn1s_peak 12/18 PD: sn1s_half/cg.py 사본, 질문·영상만 바꿈
import sys, os, json
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work')
sys.argv = ['ytbreak']   # ytbreak 본체 loop 안 돌게
import importlib.util
spec = importlib.util.spec_from_file_location('ytb', r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\ytbreak.py'); ytb = importlib.util.module_from_spec(spec); spec.loader.exec_module(ytb)
ytb.MODELS = ['gemini-3.1-flash-lite', 'gemini-flash-lite-latest', 'gemini-3-flash-preview']
P = ('이 쇼츠를 보고 한국어로 짧게 답하세요. 1) 처음 3초에 나오는 말(또는 화면 글) 그대로 2) 화면 형식(사람 실사·표·그래프·자막 위치 등) '
     '3) 처음 말하는 숫자와 그 시각 4) 고점(가장 비쌀 때)에 산 경우를 말하는지, 시작 시점을 하나만 골랐는지 여러 시작 시점을 다 셌는지, S&P500과 나스닥100 중 어느 쪽이 나았다고 하는지, 출처 표기 있는지 '
     '5) 원금보다 줄어든 경우(손해 난 기간)를 말하는지 6) 마지막 문장 그대로. 모르면 모른다고.')
IDS = ['NlT54PYBO78', 'k9zNIp0iX-Y', 'oScRSblvMKk', 'rHXAaVHkUF0', 'qUT1YfoyEUE', 'NVBAblBFMeE']
fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'compete_gemini.json')
out = json.load(open(fn, encoding='utf-8')) if os.path.exists(fn) else {}
for v in IDS:
    if v in out: continue
    m, t = ytb.ask(v, P, 3000)
    if t: out[v] = [m, t]; print('##', v, m, '\n', t[:700])
    json.dump(out, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
