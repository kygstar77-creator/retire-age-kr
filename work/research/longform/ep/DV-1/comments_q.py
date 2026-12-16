# DV-1 경쟁 상위 롱폼 댓글 중 물음 — commentThreads.list 관련순 100개, 읽기만
import sys, json, re
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0, r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work')
import f2_coupang
yt = f2_coupang.service(); out = []
ids = ['gosYz3ho038','yRDpbgaZahc','Ce-kQw7i00M','CB6ibr4KEcc','L19qpJls9gs','HI5X5CU_pqA','eoadV3EJynU','afdiLwdumgA','KGOC_mfphu4','6ZTQdRN1oI8','wIEqhwbM0jc','XgJBWCm7UP8']
for v in ids:
    try: r = yt.commentThreads().list(part='snippet', videoId=v, order='relevance', maxResults=100, textFormat='plainText').execute()
    except Exception as e: print(v, 'ERR', str(e)[:200]); continue
    for it in r['items']:
        c = it['snippet']['topLevelComment']; s = c['snippet']; t = s['textDisplay'].replace('\n', ' ')
        if ('?' in t or re.search(r'(까요|나요|인가요|건가요|궁금)', t)) and re.search(r'(직장|지역|피부양|건보|건강보험|2천|2000|1000만|1천만|ISA|연금저축|분리과세|부부)', t):
            out.append(dict(v=v, id=c['id'], like=s['likeCount'], t=t[:300]))
out.sort(key=lambda x: -x['like'])
json.dump(out, open(r'research/longform/ep/DV-1/questions.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out))
for o in out[:30]: print(o['like'], o['v'], o['id'], '|', o['t'][:170])
