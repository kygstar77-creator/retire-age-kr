# ndx1s_dca 12/4 PD: h6s_gangnam/cg.py 사본, 질문·영상만 바꿈
import sys, os, json
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work')
sys.argv = ['ytbreak']   # ytbreak 본체 loop 안 돌게
import importlib.util
spec = importlib.util.spec_from_file_location('ytb', r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\ytbreak.py'); ytb = importlib.util.module_from_spec(spec); spec.loader.exec_module(ytb)
ytb.MODELS = ['gemini-3.1-flash-lite', 'gemini-flash-lite-latest', 'gemini-3-flash-preview']   # 11/20 07:2x flash 429 → lite
P = '이 쇼츠를 보고 한국어로 짧게 답하세요. 1) 처음 3초에 나오는 말(또는 화면 글) 그대로 2) 화면 형식(사람 실사·표·그래프·자막 위치 등) 3) 처음 말하는 숫자와 그 시각 4) 한꺼번에(거치식) 넣은 것과 매달(적립식) 넣은 것을 비교하는지, 고점에서 시작한 경우인지, 원금 회복(본전)까지 걸린 기간을 날수·달수로 말하는지, 출처 표기 있는지 5) 매달 넣은 쪽이 왜 빨리 회복하는지 이유를 말하는지 6) 마지막 문장 그대로. 모르면 모른다고.'
IDS = ['BFqRJdWxW9A', 'XhI2DlW7kV0', 'Huglwa5YWJU', 'm_DjgGSqLkY', 'ZDgNA_0hvUg', '5Pg4uP2WeaQ', 'ZyVGXt5tEpk']
fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'compete_gemini.json')
out = json.load(open(fn, encoding='utf-8')) if os.path.exists(fn) else {}
for v in IDS:
    if v in out: continue
    m, t = ytb.ask(v, P, 3000)
    if t: out[v] = [m, t]; print('##', v, m, '\n', t[:900])
    json.dump(out, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
