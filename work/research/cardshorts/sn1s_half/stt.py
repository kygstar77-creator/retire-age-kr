# sn1s_half 받아쓰기(제미나이, md1s_count/stt.py 사본 — 줄 전부) · 키는 출력하지 않음
import sys, os, json, base64, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..')); sys.path.insert(0, WORK)
import lfvoice
K = lfvoice.key()
L = json.load(open(os.path.join(HERE, 'lines.json'), encoding='utf-8'))
ks = sys.argv[1:] or list(L)
for k in ks:
    f = os.path.join(WORK, 'video', 'public', L[k]['audio'])
    for m in (os.environ.get('M1','gemini-3-flash-preview'), 'gemini-flash-latest', 'gemini-3.1-flash-lite'):
        b = open(f, 'rb').read()
        body = {'contents': [{'parts': [{'inlineData': {'mimeType': 'audio/wav', 'data': base64.b64encode(b).decode()}}, {'text': 'Transcribe this Korean audio verbatim, including fillers and partial syllables at the edges. Write numbers exactly as spoken using digits.'}]}], 'generationConfig': {'temperature': 0}}
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={K}', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'}), timeout=120))
            print(k, m, '|', r['candidates'][0]['content']['parts'][0].get('text', '').strip()); break
        except Exception as e: print(k, m, 'ERR', str(e)[:80])
    print('   원문 |', L[k]['text'])
