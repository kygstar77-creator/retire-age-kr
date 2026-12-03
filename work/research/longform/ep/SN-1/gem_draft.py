# SN-1 제미나이 초안(두 초안 비교, RULES 2장) — 여는 말·2장·3장·끝만(무료 한도 아낌). youtube-loop 12/3
import sys, os, json, time, urllib.request, urllib.error
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
import second_opinion as so
HERE = os.path.dirname(os.path.abspath(__file__))
res = open(os.path.join(HERE, 'research.md'), encoding='utf-8').read()
ask = """너는 한국어 유튜브 경제 채널 대본 작가다. 아래 자료조사(research.md)만 써서 'S&P500과 나스닥100, 아무 달에 넣고 10년 묻었다면' 편의
[0. 여는 말](30초), [2. 371번 전부], [3. S&P500이 이긴 27번], [8. 끝] 네 부분 대본을 써라.
규칙: 첫 문장 인사 금지, 질문으로 연다. 말하는 문장은 '- '로 시작, 한 줄에 숫자 1개(비교일 때만 2개). 정확한 값은 '[자막: …]' 줄로.
가상 인물·이름·경력 금지, 사라·팔라·비중 권유 금지, 자료에 없는 이유(거품·회사 이름) 금지. 해요체 말투, 50~60대가 한 번 듣고 이해하게.
끝 마지막 줄은 '토요일 오전 11시 반에는 부동산 이야기입니다. 그때 뵙겠습니다.'

[research.md]
"""
body = {'contents': [{'parts': [{'text': ask + res}]}]}
for m in [x for x in so.MODELS if 'lite' not in x]:
    try:
        r = json.load(urllib.request.urlopen(urllib.request.Request(
            f'https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={so.KEY}',
            data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'}), timeout=300))
        t = ''.join(p.get('text', '') for p in r['candidates'][0]['content']['parts'])
        open(os.path.join(HERE, 'script_gemini_v1.md'), 'w', encoding='utf-8').write(f'[{m} · {time.strftime("%Y-%m-%d %H:%M")}]\n' + t)
        print('저장', m); break
    except urllib.error.HTTPError as e: print(' ', m, e.code); time.sleep(5)
    except Exception as e: print(' ', m, str(e)[:100])
