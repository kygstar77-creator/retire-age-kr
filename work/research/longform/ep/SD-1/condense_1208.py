# 자막을 120초 덩어리로 묶어 첫 120자만 — 장 재구성용(원본 raw/는 git add 금지)
import sys, os, re
sys.stdout.reconfigure(encoding='utf-8')
H=os.path.dirname(os.path.abspath(__file__)); W=int(sys.argv[1]); 
for vid in sys.argv[2:]:
    L=open(os.path.join(H,'raw',f'tx_{vid}.txt'),encoding='utf-8').read().splitlines()
    print('##',vid); blk={}
    for l in L:
        m=re.match(r'(\d+):(\d+) (.*)',l)
        if not m: continue
        s=int(m[1])*60+int(m[2]); blk.setdefault(s//W,[]).append(m[3])
    for k in sorted(blk): print(f'{k*W//60}:{k*W%60:02d}',' '.join(blk[k])[:150])
