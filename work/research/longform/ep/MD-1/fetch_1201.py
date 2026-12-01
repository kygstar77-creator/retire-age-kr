# MD-1(목동 재건축) 1일차: 양천구 매매 2024.12~2026.11 국토부 실거래 받기 → raw/rt1201/ (youtube-loop 12/1)
import sys, os, json
sys.stdout.reconfigure(encoding='utf-8')
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE,'..','..','..','..'))
import rtmolit
OUT=os.path.join(HERE,'raw','rt1201'); os.makedirs(OUT,exist_ok=True)
ms=[]; y,m=2024,12
while (y,m)<=(2026,11):
    ms.append(f'{y}{m:02d}'); m+=1
    if m==13: y,m=y+1,1
for mm in ms:
    rows=rtmolit.fetch('trade','11470',mm)
    json.dump(rows,open(os.path.join(OUT,f'11470_{mm}_trade.json'),'w',encoding='utf-8'),ensure_ascii=False)
    print(mm,len(rows))
