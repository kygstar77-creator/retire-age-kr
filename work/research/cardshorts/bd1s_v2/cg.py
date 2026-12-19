# bd1s_v2 12/19 PD: k1s_updays/cg.py 사본, 질문·영상만 바꿈
import sys, os, json
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work')
sys.argv = ['ytbreak']
import importlib.util
spec = importlib.util.spec_from_file_location('ytb', r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\ytbreak.py'); ytb = importlib.util.module_from_spec(spec); spec.loader.exec_module(ytb)
ytb.MODELS = ['gemini-3.1-flash-lite', 'gemini-flash-lite-latest', 'gemini-3-flash-preview']
P = ('이 쇼츠를 보고 한국어로 짧게 답하세요. 1) 처음 3초에 나오는 말(또는 화면 글) 그대로 2) 화면 형식(사람 실사·표·그래프·지도·자막 위치 등) '
     '3) 처음 말하는 숫자와 그 시각 4) 실거래가 같은 1차 자료로 단지끼리 비교하는지, 출처 표기 있는지 '
     '5) 집값이 오를지·떨어질지 전망이나 사라·팔라 말을 하는지 6) 마지막 문장 그대로. 모르면 모른다고.')
IDS = ['Rjl9IGun6L8', 'w0MM9bqTXZg', 'FS5T3JSMFYk', 'NNuUvbjQ5uA', 'pYgrU7qkwB8', 'CQZHI3tOOag']
fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'compete_gemini.json')
out = json.load(open(fn, encoding='utf-8')) if os.path.exists(fn) else {}
for v in IDS:
    if v in out: continue
    m, t = ytb.ask(v, P, 3000)
    if t: out[v] = [m, t]; print('##', v, m, '\n', t[:800])
    json.dump(out, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
