import sys,json,os; sys.argv=['x','--whisper','turbo']; W=r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work'; sys.path.insert(0,W)
sys.stdout.reconfigure(encoding='utf-8')
import lfvoice
L=json.load(open('lines.json',encoding='utf-8'))
for k,v in L.items(): print(k,'|',lfvoice.tx_whisper(os.path.join(W,'video','public',v['audio'])))
