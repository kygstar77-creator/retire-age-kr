# -*- coding: utf-8 -*-
# SP-1 대본 제미나이 초안(Claude 초안과 비교용, RULES 대본 두 초안). 결과 draft/gemini_v1.md
import sys, time, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4]))
import crosscheck as cc
H = pathlib.Path(__file__).resolve().parent
kv = cc.load_key('gemini_key.txt')
facts = (H / 'research.md').read_text(encoding='utf-8').split('# [기록]')[0]
toc = (H / 'toc_compare.md').read_text(encoding='utf-8')
toc = toc[toc.find('# 우리 목차'):]
system = ('너는 한국어 재테크 유튜브 롱폼 대본 작가다. 50~60대가 한 번 듣고 이해하게 쓴다. 규칙: 첫 문장 인사 금지, 질문으로 연다, 답은 1분 안. '
          '말하는 줄은 "- "로 시작, 한 줄에 숫자 1개(비교할 때만 2개), 정밀 숫자는 [자막: ]에만. 사실표에 없는 숫자 금지, 환율 숫자 금지. '
          '사라·팔라·갈아타라·추천 금지, 앞날 전망 금지, 가상 인물 금지(조건으로만). 장마다 (화면: [판]/[실사]/[표] ...) 꼬리표. '
          '장 0~6, 12~14분 분량(말하는 줄 170~210개). 끝 줄은 "월요일 오전 11시 반에는..." 대신 "수요일 오전 11시 반에는 SCHD 이야기입니다. 그때 뵙겠습니다."')
user = f'[사실표]\n{facts}\n\n[목차]\n{toc}\n\n위 목차대로 대본 전체를 써라.'
try:
    m, out = cc.gemini_chat(kv, system, user)
except Exception as e:
    print('GEMINI_FAIL', str(e)[:200]); sys.exit(3)
(H / 'draft' / 'gemini_v1.md').write_text(f'[{m} · {time.strftime("%Y-%m-%d %H:%M")}]\n' + out, encoding='utf-8')
print(m, len(out))
