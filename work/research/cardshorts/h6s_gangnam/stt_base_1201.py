# 대조: 롱폼 H-6 같은 자리 옛 녹음 2줄(readback 통과분)을 같은 모델로 받아쓰기 — 새 줄 걸림이 모델 탓인지 가르기
import sys, os, json, base64, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.normpath(os.path.join(HERE, '..', '..', '..')); sys.path.insert(0, WORK)
import lfvoice
K = lfvoice.key()
for a in ['audio/h-6/13372b267bab60be.wav', 'audio/h-6/b68c6a06bc2b4814.wav']:
    b = open(os.path.join(WORK, 'video', 'public', a), 'rb').read()
    body = {'contents': [{'parts': [{'inlineData': {'mimeType': 'audio/wav', 'data': base64.b64encode(b).decode()}}, {'text': 'Transcribe this Korean audio verbatim, including fillers and partial syllables at the edges. Write numbers exactly as spoken using digits.'}]}], 'generationConfig': {'temperature': 0}}
    r = json.load(urllib.request.urlopen(urllib.request.Request(f'https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent?key={K}', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'}), timeout=120))
    print(a, '|', r['candidates'][0]['content']['parts'][0].get('text', '').strip())
