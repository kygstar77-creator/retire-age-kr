# ndg1s_wolgye 12/2 PD: h6s_gangnam/cg.py 사본, 질문·영상만 바꿈
import sys, os, json
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work')
sys.argv = ['ytbreak']   # ytbreak 본체 loop 안 돌게
import importlib.util
spec = importlib.util.spec_from_file_location('ytb', r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\ytbreak.py'); ytb = importlib.util.module_from_spec(spec); spec.loader.exec_module(ytb)
ytb.MODELS = ['gemini-3.1-flash-lite', 'gemini-flash-lite-latest', 'gemini-3-flash-preview']   # 11/20 07:2x flash 429 → lite
P = '이 쇼츠를 보고 한국어로 짧게 답하세요. 1) 처음 3초에 나오는 말(또는 화면 글) 그대로 2) 화면 형식(사람 실사·표·그래프·자막 위치 등) 3) 처음 말하는 숫자와 그 시각 4) 숫자의 근거(실거래 신고인지 호가·뉴스 인용인지, 몇 건인지, 출처 표기 있는지) 5) 거래량을 어느 기간과 비교하는지(전월·전년 같은 달·연간 등)와 “거래 절벽·급감” 같은 말을 쓰는지 6) 마지막 문장 그대로. 모르면 모른다고.'
IDS = ['n9eyqE6FYWs', '62ZmmNRA-m0', '-0XSZEcdjIM', 'R_8LLQZygVA', 'Q5HPGUnrdJ4', 'B6zBDJaKOrM', 'U509Rrmj0j4']
fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'compete_gemini.json')
out = json.load(open(fn, encoding='utf-8')) if os.path.exists(fn) else {}
for v in IDS:
    if v in out: continue
    m, t = ytb.ask(v, P, 3000)
    if t: out[v] = [m, t]; print('##', v, m, '\n', t[:900])
    json.dump(out, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
