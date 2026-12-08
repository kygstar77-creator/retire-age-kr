# SN-1 meta.json — video/sn1.json(장 시작)·voice.json·bg_used.json(실사 출처) → meta.json + desc_1208.txt(editor 설명란 서명용)
#   py -3.12 work/research/longform/ep/SN-1/sn1meta.py   (sn1props.py 다음에. 장 카드·녹음·숫자가 바뀌면 다시)
# 12/8 16시 PD: MD-1 md1meta.py 꼴.
#   제목 = copywriter copy/sn1/titles.md 12/6 1위 B2(새 심사관 3/3, 결론 숫자 없음 C-36·검색어 맨 앞 C-30·숫자 3 C-28)
#   썸네일 = visual/SN-1-thumb/sn1_h.png(visual 12/8 09:07 본안, 짝 비교 h 2/2)
#   설명 첫 두 줄 = calc_out_1203.txt 값(아래 assert) + research.md S1·S2·S4 — 12/9 올리기 전 확인에서 바뀌면 FIRST2만 고친다
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
EP = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(EP, '..', '..', '..', '..', '..'))
VID = os.path.join(ROOT, 'work', 'video')
PP = os.path.join(VID, 'sn1.json')
V = json.load(open(os.path.join(EP, 'voice.json'), encoding='utf-8'))
MP = os.path.join(EP, 'meta.json')
m = json.load(open(MP, encoding='utf-8')) if os.path.exists(MP) else {}

# 숫자는 calc_out_1203.txt에서 읽어 맞는지 본다(사실표 기계 대조)
CO = open(os.path.join(EP, 'calc_out_1203.txt'), encoding='utf-8').read()
assert '[10년] 시작 371번 ((1986, 1)~(2016, 11)) · 나스닥100 더 남음 344 · S&P500 더 남음 27 (7.3%)' in CO
assert 'S&P500이 이긴 시작 달 덩어리: 1998-11~2001-01(27)' in CO
assert '손해(배수<1) 나스닥100 28번 · S&P500 28번' in CO
assert '원화(DEXKOUS) 371번: 손해 나스닥100 29 · S&P500 48 · 승패 뒤집힘 0' in CO

TITLES = ['S&P500과 나스닥100, 언제 사든 10년 묻었다면 어느 쪽이 더 불어났을까? 내가 산 달 찾아보기',
          'S&P500과 나스닥100, 언제 사든 10년 묻었다면 어느 쪽이 더 불어났을까?']   # 2위 A2: 노출 2,200회 넘어 중앙 아래면 한 번 바꿈(E-20)
THUMB = os.path.join(ROOT, 'work', 'research', 'visual', 'SN-1-thumb', 'sn1_h.png')
TL = json.load(open(THUMB + '.lines.json', encoding='utf-8'))
THUMB_TOP, THUMB_TEXT = TL['top'], ' / '.join(TL['lines'])
SC = open(os.path.join(EP, 'script.md'), encoding='utf-8').read()
HEADS = [re.sub(r'^\[?\d+\.\s*|\]$', '', h).strip() for h in re.findall(r'^## (\[\d.+)$', SC, re.M)]
HEADS[0] = '여는 말'; HEADS[-1] = '정리'
assert len(HEADS) == 9, HEADS

chapters, CH, note = [], '', 'sn1.json 없음 — sn1props.py → sn1meta.py 다시'
if os.path.exists(PP):
    P = json.load(open(PP, encoding='utf-8')); fps = P.get('fps', 30)
    starts = [0] + list(P['strip']['starts'])
    assert len(starts) == len(HEADS), (len(starts), len(HEADS))
    chapters = [[round(st / fps), h] for st, h in zip(starts, HEADS)]
    assert all(b[0] - a_[0] >= 10 for a_, b in zip(chapters, chapters[1:])), chapters
    fmt = lambda f: f"{int(f / fps) // 60}:{int(f / fps) % 60:02d}"
    CH = '\n'.join(f"{fmt(st)} {h}" for st, h in zip(starts, HEADS))
    note = f"video/sn1.json strip.starts(sn1props.py) — props 길이 {round(sum(s['frames'] for s in P['scenes']) / fps, 1)}초"

FIRST2 = ["S&P500과 나스닥100에 1986년 1월부터 2016년 11월까지 아무 달에나 넣고 꼭 10년 뒤에 뺐다고 치고, 시작 달 371번을 모두 셌어요.",
          "나스닥100이 더 남은 시작 달이 344번, S&P500이 더 남은 시작 달은 27번(1998년 11월~2001년 1월 한 덩어리)이었습니다. 원화로 다시 세도 승패가 뒤집힌 달은 없었고, 원금 아래로 끝난 달 수만 달라졌어요."]
DIS = '특정 지수나 상품을 사거나 팔라는 뜻이 아닙니다. 지난 가격을 센 비교 자료이고, 가격지수라 배당은 빠져 있습니다.'
tpl = '\n'.join(FIRST2) + '\n' + DIS + '''

카페에 올린 5·10·15·20년 전체 표와 시작 연도별 표: {CAFE}
파이어맵: https://firemap.kr/?utm_source=youtube&utm_medium=description&utm_campaign=sn-1

{CHAPTERS}

출처(지수 2026.11 말 종가까지)
· 나스닥100 일별 종가(NASDAQ OMX Group): FRED NASDAQ100 https://fred.stlouisfed.org/series/NASDAQ100
· 나스닥100 지수 설명(비금융 대형 100곳): Nasdaq https://indexes.nasdaqomx.com/Index/Overview/NDX
· S&P500 월봉 종가(2차): Yahoo Finance ^GSPC https://finance.yahoo.com/quote/%5EGSPC/history/
· S&P500 월평균(2차 대조): Robert Shiller U.S. Stock Markets 1871-Present http://www.econ.yale.edu/~shiller/data.htm
· 원/달러 환율(연준 H.10): FRED DEXKOUS https://fred.stlouisfed.org/series/DEXKOUS
· 분배금 재투자 대조(2차): Yahoo Finance QQQ·SPY 수정 종가
{STOCK}
계산 가정: 어느 달 말 종가에 넣고 꼭 10년 뒤 같은 달 말 종가에 뺌 · 두 지수 다 값이 있는 1986-01부터, 10년이면 2016-11 시작까지 371번 · 가격지수(배당 빠짐) · 원화 = 넣을 때와 뺄 때 그달 말 원/달러 환율로 바꿈 · 지수 2026-11 말 종가까지

내레이션은 AI 음성 내레이션(Google Cloud Text-to-Speech Chirp 3 HD)이에요. 숫자는 모두 위 원문에서 가져와 파이어맵이 계산했습니다.'''
bu = os.path.join(EP, 'bg_used.json')
src = json.load(open(bu, encoding='utf-8'))
if isinstance(src, dict): src = list(src.values())
tc = os.path.join(ROOT, 'work', 'research', 'visual', 'SN-1-thumb', 'credits.json')
if os.path.exists(tc):
    t = json.load(open(tc, encoding='utf-8'))
    src += (list(t.values()) if isinstance(t, dict) else t)
credits = list(dict.fromkeys(c['desc_line'] for c in src if isinstance(c, dict) and c.get('desc_line')))
cafe = m.get('cafe_url') or 'https://cafe.naver.com/firemap'
desc = tpl.replace('{CAFE}', cafe).replace('{CHAPTERS}', CH or '(챕터 — sn1.json 뒤)').replace('{STOCK}', '\n'.join(credits))
m.update({
    'ep': 'SN-1', 'series': '지수 — S&P500·나스닥100',
    'title': TITLES[0], 'title_by': "copywriter copy/sn1/titles.md 12/6 1위 B2(새 심사관 하나만 누른다면 3/3) · 결론 숫자 없음 C-36", 'title_candidates': TITLES,
    'thumb_text_top': THUMB_TOP, 'thumb_text': THUMB_TEXT, 'thumb': THUMB,
    'thumb_status': "visual 12/8 09:07 본안 sn1_h(밝은 판, 짝 비교 a2 대비 2/2) · 근거 visual/SN-1-thumb/notes.md·judge/pair_thumb_1208.md",
    'desc_first2': FIRST2, 'desc_first2_src': "calc_out_1203.txt(371·344·27·1998-11~2001-01·뒤집힘 0·28/28→29/48) assert · research.md S1·S2·S4 · 12/9 올리기 전 확인에서 바뀌면 고침",
    'tags': ['S&P500', '나스닥100', 'S&P500 나스닥100 비교', '미국 지수 장기투자', 'QQQ SPY'],
    'desc_tpl': tpl, 'desc': desc, 'chapter_titles': HEADS, 'chapters': chapters, 'chapters_note': note,
    'voice': f"Chirp 3 HD Charon {V.get('speakingRate')} · {V.get('done')}줄 · {V.get('seconds')}초",
    'missing': V.get('missing', 0),
    'publishAt': '2026-12-10T11:30:00+09:00', 'privacy': 'private', 'privacy_note': '예약 공개(private+publishAt) — 정해진 시각에 공개로 바뀜',
    'paid': False, 'coupang': None, 'synthetic': True, 'veo': False,
    'synthetic_note': 'AI 음성 내레이션 → containsSyntheticMedia True. AI 생성 그림 없음(판·격자는 calc 값으로 그림, 실사는 Pexels)',
    'answers': {
        'q1_바꿔끼우기': "아니오 — FRED 나스닥100 1차 일별 종가로 1986년부터 시작 달 371번(5·10·15·20년 모두)을 직접 세고 원/달러(DEXKOUS)로 다시 셈. 경쟁 13편은 기간 수익률 한두 개 비교(toc_compare).",
        'q2_연달아보기': '예 — 앞 편 12/8 MD-1(부동산 재건축)과 축이 다르고, 지수 축 앞 편 NDX-1(12/4, 고점 뒤 본전 기간)과 질문(두 지수 시작 달별 승패)이 다름.',
        'q3_약속이행': "예 — 제목·썸네일의 '어느 쪽이 더'는 2장(371번 중 344·27)이 답하고, '내가 산 달 찾아보기'는 2장 격자(해·달 칸)가 답한다.",
        'q4_조언으로들리나': "아니오 — 금지 말 0, 6장 반반은 지난 셈만, 끝·설명에 '권유 아님' 줄.",
        'q5_사람의몫': "예 — 'S&P500이 이긴 27번은 1998-11~2001-01 한 덩어리'·'원화로 세면 승자는 안 바뀌고 원금 되찾기만 바뀐다'는 원자료로 갈라 낸 우리 판단."},
    'endscreen': {'how': 'Studio 최종 화면 — 업로드 뒤', 'status': '미정 — 채팅 세션 몫'},
    'made_by': 'firemap-video-producer', 'made_at': '2026-12-08',
    'video': os.path.join(VID, 'out', 'sn1_ds.mp4').replace('\\', '/'),
    'click_ok': [],
    'todo': '12/8 16시 PD 첫 판 — 남은 것: 렌더(16:19~) → screen·bgcheck·deess·눈 검사·scorecard → editor 설명란 서명(desc_1208.txt) → 12/9 올리기 전 확인(youtube-loop) → cafe_url → gate·예약 12/10 11:30'})
json.dump(m, open(MP, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
open(os.path.join(EP, 'desc_1208.txt'), 'w', encoding='utf-8').write(m['title'] + '\n\n' + desc + '\n')
print(CH or note); print(f'설명 {len(desc)}자 · 실사 출처 {len(credits)}줄 · missing {m["missing"]} · 제목 {len(m["title"])}자')
