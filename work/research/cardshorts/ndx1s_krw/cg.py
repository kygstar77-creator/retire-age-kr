# ndx1s_krw 12/9 PD: ndx1s_dca/cg.py 사본, 질문·영상만 바꿈
import sys, os, json
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work')
sys.argv = ['ytbreak']   # ytbreak 본체 loop 안 돌게
import importlib.util
spec = importlib.util.spec_from_file_location('ytb', r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\ytbreak.py'); ytb = importlib.util.module_from_spec(spec); spec.loader.exec_module(ytb)
ytb.MODELS = ['gemini-3.1-flash-lite', 'gemini-flash-lite-latest', 'gemini-3-flash-preview']   # 11/20 07:2x flash 429 → lite
P = '이 쇼츠를 보고 한국어로 짧게 답하세요. 1) 처음 3초에 나오는 말(또는 화면 글) 그대로 2) 화면 형식(사람 실사·표·그래프·자막 위치 등) 3) 처음 말하는 숫자와 그 시각 4) 나스닥·미국 주식 하락을 달러 기준과 원화 기준으로 나눠 세는지, 원화로 센 고점 날이 달러 고점 날과 다르다고 말하는지, 언제 샀느냐에 따라 원화 손실이 달라진다고 말하는지, 출처 표기 있는지 5) 환율 앞날 예측이나 사라·팔라 권유가 있는지 6) 마지막 문장 그대로. 모르면 모른다고.'
IDS = ['CdpnP2PEfe4', 'pAMuOyzLAcM', 'NKxsG_D1LJk', 'q_zPdY8zQcg', 'VbCzRhZWIBU', 'aYbFR_50U44', 'H4YlybE1EaQ']
fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'compete_gemini.json')
out = json.load(open(fn, encoding='utf-8')) if os.path.exists(fn) else {}
for v in IDS:
    if v in out: continue
    m, t = ytb.ask(v, P, 3000)
    if t: out[v] = [m, t]; print('##', v, m, '\n', t[:900])
    json.dump(out, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
