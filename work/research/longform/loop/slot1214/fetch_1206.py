# 12/14 칸 후보 B(분당 재건축) 자료 확인: 성남 분당구(41135) 매매 2024.12~2026.11 국토부 실거래 (youtube-loop 12/6)
import sys, os, json
sys.stdout.reconfigure(encoding='utf-8')
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE,'..','..','..','..'))
import rtmolit
OUT=os.path.join(HERE,'raw'); os.makedirs(OUT,exist_ok=True)
y,m=2024,12; tot=0
while (y,m)<=(2026,11):
    mm=f'{y}{m:02d}'; p=os.path.join(OUT,f'41135_{mm}_trade.json')
    if not os.path.exists(p):
        rows=rtmolit.fetch('trade','41135',mm); json.dump(rows,open(p,'w',encoding='utf-8'),ensure_ascii=False)
    else: rows=json.load(open(p,encoding='utf-8'))
    tot+=len(rows); print(mm,len(rows))
    m+=1
    if m==13: y,m=y+1,1
print('합',tot)
