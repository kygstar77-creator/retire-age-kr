# h6s_jeonse(12/25 19:20) 12/19 PD: 강남구 전월세 2025.10~2026.12 다시 받아 raw/rt1219/에
import sys, os, json
sys.stdout.reconfigure(encoding='utf-8')
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE,'..','..','..','..'))
import rtmolit
OUT=os.path.join(HERE,'raw','rt1219')
MS=['202510','202511','202512','202601','202602','202603','202604','202605','202606','202607','202608','202609','202610','202611','202612']
for m in MS:
    rows=rtmolit.fetch('rent','11680',m)
    json.dump(rows,open(os.path.join(OUT,f'11680_{m}_rent.json'),'w',encoding='utf-8'),ensure_ascii=False)
    print(m,'rent',len(rows))
