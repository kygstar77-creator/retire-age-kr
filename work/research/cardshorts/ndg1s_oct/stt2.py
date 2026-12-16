import sys,json,base64,urllib.request
sys.stdout.reconfigure(encoding='utf-8'); sys.path.insert(0,r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work'); import lfvoice
b=open(r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work\video\public\\'+sys.argv[1],'rb').read()
for m in ['gemini-3.1-flash-lite','gemini-flash-lite-latest']:
    body={'contents':[{'parts':[{'inlineData':{'mimeType':'audio/wav','data':base64.b64encode(b).decode()}},{'text':'Transcribe this Korean audio verbatim. Write numbers using digits.'}]}],'generationConfig':{'temperature':0}}
    try:
        r=json.load(urllib.request.urlopen(urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={lfvoice.key()}',data=json.dumps(body).encode(),headers={'Content-Type':'application/json'}),timeout=120))
        print(m,'|',r['candidates'][0]['content']['parts'][0].get('text','').strip()); break
    except Exception as e: print(m,'ERR',str(e)[:60])
