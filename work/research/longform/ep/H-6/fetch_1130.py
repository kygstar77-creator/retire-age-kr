# h6s_before(12/1 19:20) 올리기 전 확인(11/30 PD): 강남구 매매 2025.10~2026.11 전부 다시 받아 raw/rt1130/에(전월세는 rt1125 사본)
import sys, os, json, shutil
sys.stdout.reconfigure(encoding='utf-8')
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE,'..','..','..','..'))
import rtmolit
OUT=os.path.join(HERE,'raw','rt1130')
MS=['202510','202511','202512','202601','202602','202603','202604','202605','202606','202607','202608','202609','202610','202611']
for m in MS:
    rows=rtmolit.fetch('trade','11680',m)
    old=json.load(open(os.path.join(HERE,'raw','rt1125',f'11680_{m}_trade.json'),encoding='utf-8'))
    json.dump(rows,open(os.path.join(OUT,f'11680_{m}_trade.json'),'w',encoding='utf-8'),ensure_ascii=False)
    shutil.copy(os.path.join(HERE,'raw','rt1125',f'11680_{m}_rent.json'),OUT)
    print(m,'trade',len(old),'->',len(rows))
