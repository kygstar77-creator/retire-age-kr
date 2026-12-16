# BD-1: 선도지구 발표(2024-11-27) 전 1년 실거래 2023-12~2024-11 분당구(41135) 매매 받기. raw_pre/ 저장. youtube-loop 12/7 08시
import sys, os, json
sys.stdout.reconfigure(encoding='utf-8')
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE,'..','..','..','..'))
import rtmolit
OUT=os.path.join(HERE,'raw_pre'); os.makedirs(OUT,exist_ok=True)
y,m=2022,12; tot=0
while (y,m)<=(2024,11):
    mm=f'{y}{m:02d}'; p=os.path.join(OUT,f'41135_{mm}_trade.json')
    if not os.path.exists(p):
        rows=rtmolit.fetch('trade','41135',mm); json.dump(rows,open(p,'w',encoding='utf-8'),ensure_ascii=False)
    else: rows=json.load(open(p,encoding='utf-8'))
    tot+=len(rows); print(mm,len(rows))
    m+=1
    if m==13: y,m=y+1,1
print('합',tot)
