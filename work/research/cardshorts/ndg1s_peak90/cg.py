# ndg1s_peak90 12/9 PD: ndg1s_2022/cg.py 사본, 질문·영상만 바꿈
import sys, os, json
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work')
sys.argv = ['ytbreak']   # ytbreak 본체 loop 안 돌게
import importlib.util
spec = importlib.util.spec_from_file_location('ytb', r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\ytbreak.py'); ytb = importlib.util.module_from_spec(spec); spec.loader.exec_module(ytb)
ytb.MODELS = ['gemini-3.1-flash-lite', 'gemini-flash-lite-latest', 'gemini-3-flash-preview']   # 11/20 07:2x flash 429 → lite
P = '이 쇼츠를 보고 한국어로 짧게 답하세요. 1) 처음 3초에 나오는 말(또는 화면 글) 그대로 2) 화면 형식(사람 실사·표·그래프·자막 위치 등) 3) 처음 말하는 숫자와 그 시각 4) 집값 숫자의 근거(실거래 신고인지 호가·뉴스·부동산원 지수 인용인지, 몇 건인지, 출처 표기 있는지) 5) 지금 값을 무엇과 비교하는지(2021년 꼭대기·전고점·전월·전년 등)와 단지 하나인지 지역 전체인지 6) 마지막 문장 그대로. 모르면 모른다고.'
IDS = ['0GWPKrzJ5m4', 'IDwVDHRn6vQ', '8wREFxqlSbQ', 'axhAZZBgd6o', 'T8Rr191BEVU', '_3-cu6X-rZE', '6i7sNTm9EzM', '1pUlOaBh4K0']
fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'compete_gemini.json')
out = json.load(open(fn, encoding='utf-8')) if os.path.exists(fn) else {}
for v in IDS:
    if v in out: continue
    m, t = ytb.ask(v, P, 3000)
    if t: out[v] = [m, t]; print('##', v, m, '\n', t[:900])
    json.dump(out, open(fn, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
