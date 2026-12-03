# 대본·자막 구조 특징 — 경쟁 영상(outlier.py)과 우리 대본(scriptcheck.py)을 같은 자로 잰다(2026-12-03).
# 특징마다 '왜 재는가'의 출처를 FEATURES에 붙였다(SOURCES.md 번호). 특징은 가설일 뿐이다 —
# 규칙이 되는 것은 outlier.py 통계에서 위·아래 영상 차이가 유의한 것뿐(rules.json candidates), 확정은 우리 실측(craftloop.py).
# 입력: lines = [(시작초, 문장)] 시간순, window = 잴 구간 길이(초), title = 영상 제목, meta = {'dur': 초, 'description': 설명란}
import re

NUM = re.compile(r'\d[\d,.]*')                       # 숫자(아라비아 숫자) — retention.NUM과 같은 식
# 물음 문장: work/gen/topics.py QMARK(제목 물음 판정)와 같은 끝말 + 말끝 '까요/나요/죠?' — 자동 받아쓰기는 물음표가 빠질 때가 있어 끝말도 본다
QEND = re.compile(r'[?？]\s*$|(일까|할까|을까|ㄹ까|까요|나요|는가|인가|뭘까|을까요|ㄹ까요|는지요)\s*[.!]?\s*$')
GREET = re.compile(r'안녕하세요')                     # C-37 정의 속 인사 예문 '안녕하세요, 파이어맵입니다'의 인사 말
YOU = re.compile(r'여러분|당신')                     # Mayer 개인화 원칙(SOURCES B10): 시청자를 2인칭으로 부르는 대화체
CHAP = re.compile(r'(?m)^\s*\(?(\d{1,2}:)?\d{1,2}:\d{2}\)?\s')   # 설명란 타임스탬프 줄(유튜브 챕터 문서 A2: 0:00부터, 3개 이상)
TOKEN = re.compile(r'[가-힣A-Za-z0-9&]{2,}')

# 이름 → (설명, 출처 번호 SOURCES.md, 어느 쪽이 '더 좋은지'는 정하지 않음 — 통계가 정한다)
FEATURES = {
    'first_question':   ('첫 문장이 물음', 'A5(유튜브 2014 훅 4가지 ①질문으로 시작) · C-37'),
    'greet_15s':        ('첫 15초 안에 인사(안녕하세요)', 'A5(2011 첫 15초: 브랜딩은 뒤로) · RET-greeting · C-37'),
    'topic_5s':         ('첫 5초 안에 제목 낱말이 나온 비율', 'A5(2014: 무엇을 볼지 첫 5초 안에)'),
    't_first_number':   ('첫 숫자가 나온 시각(초, 구간 안에 없으면 구간 길이)', 'RET-numbers2plus · R-INTRO-30S(우리 실측)'),
    'numbers_per_min':  ('구간 안 분당 숫자 수', 'aitell script 숫자 밀도(10/4 경쟁 12편) · RET-numbers2plus'),
    'questions_per_min': ('구간 안 분당 물음 문장 수', 'B12(Kang 2009 호기심·정보 격차)'),
    'you_per_min':      ('구간 안 분당 2인칭(여러분·당신)', 'B10(Mayer 개인화 d=1.00)'),
    'chars_per_sec':    ('말 빠르기(글자/초, 공백 뺌)', 'B6(Guo 2014 말 속도)'),
    'sent_chars':       ('문장 평균 글자 수', 'B10(Mayer 분절 d=0.67) — 문장 길이는 과제 지시'),
    'cuts_per_min':     ('구간 안 분당 화면 전환(Gemini가 1fps로 본 것)', 'B7(Kim 2014 피크 61%가 화면 전환) · 2512.21402 표 5'),
    'dur_min':          ('영상 길이(분)', 'B6(Guo 2014 6분) · B7(Kim 2014 길이↑ 이탈↑)'),
    'chapters':         ('설명란 챕터 수(0:00부터 3개 이상일 때만 셈, 아니면 0)', 'A2(유튜브 챕터 공식 조건)'),
    # 12/3 legacy 이식(CUTOVER B4 '첫 90초만 본다'): 옛 copywriter 제목 실측(titlestudy) 자리 — 구간과 상관없는 제목 꼴. 규칙 여부는 통계가 정한다.
    'title_question':   ('제목이 물음으로 끝남', 'registry C-29(유튜브 770편 물음표 32%, rel 1.02 vs 0.98 — 규칙 없음)'),
    'title_numbers':    ('제목 속 숫자 개수', 'registry C-28(유튜브 770편 숫자 64.5%, 0개 0.92·1개 1.05·2개 1.06)'),
    'title_chars':      ('제목 글자 수(공백 뺌)', 'registry C-27(770편 중앙 51자, 길이별 rel 0.90~1.09)'),
}


def is_question(s): return bool(QEND.search(s.strip()))


def title_tokens(title):
    return [t for t in TOKEN.findall(title or '') if not t.isdigit() or len(t) >= 2]


def chapters(description):
    ts = CHAP.findall(description or '')
    lines = [l for l in (description or '').splitlines() if CHAP.match(l)]
    if len(lines) < 3 or not re.match(r'\s*\(?0?0?:?0?0:00', lines[0]): return 0   # 공식: 첫 타임스탬프 00:00, 오름차순 3개 이상
    return len(lines)


def compute(lines, window, title='', meta=None, cuts=None):
    """lines: [(초, 문장)] → {특징: 값}. window 안 문장만 쓴다(롱폼은 처음 90초, 쇼츠는 영상 전체 또는 90초)."""
    meta = meta or {}
    L = [(t, s.strip()) for t, s in lines if s and s.strip() and t < window]
    out = {}
    if title:   # 제목 꼴은 자막 구간과 상관없이 잰다
        t = re.sub(r'#[^\s#]+', '', title).strip()
        out['title_question'] = 1.0 if is_question(t) else 0.0
        out['title_numbers'] = len(NUM.findall(t))
        out['title_chars'] = len(re.sub(r'\s', '', t))
    if not L: return out
    span = max(1.0, min(window, (meta.get('dur') or window)))
    mins = span / 60
    first = L[0][1]
    out['first_question'] = 1.0 if is_question(first) else 0.0
    out['greet_15s'] = 1.0 if any(GREET.search(s) for t, s in L if t < 15) else 0.0
    tt = title_tokens(title)
    if tt:
        head = ' '.join(s for t, s in L if t < 5)
        out['topic_5s'] = round(sum(1 for w in tt if w[:max(2, len(w) - 1)] in head) / len(tt), 3)
    nums = [t for t, s in L if NUM.search(s)]
    out['t_first_number'] = round(nums[0], 1) if nums else round(span, 1)
    out['numbers_per_min'] = round(sum(len(NUM.findall(s)) for t, s in L) / mins, 2)
    out['questions_per_min'] = round(sum(1 for t, s in L if is_question(s)) / mins, 2)
    out['you_per_min'] = round(sum(len(YOU.findall(s)) for t, s in L) / mins, 2)
    chars = sum(len(re.sub(r'\s', '', s)) for t, s in L)
    last_t = L[-1][0]   # 마지막 문장은 끝 시각을 모른다 → 마지막 문장 앞까지 글자 ÷ 마지막 문장 시작 시각
    if last_t > 5: out['chars_per_sec'] = round((chars - len(re.sub(r'\s', '', L[-1][1]))) / last_t, 2)
    out['sent_chars'] = round(chars / len(L), 1)
    if cuts is not None: out['cuts_per_min'] = round(sum(1 for c in cuts if c < span) / mins, 2)
    if meta.get('dur'): out['dur_min'] = round(meta['dur'] / 60, 2)
    if 'description' in meta: out['chapters'] = chapters(meta['description'])
    return out


def mmss(s):
    """'1:05'·'01:05'·'0:01:05'·'65' → 초"""
    p = [int(x) for x in re.findall(r'\d+', str(s))]
    if not p: return None
    t = 0
    for x in p[-3:]: t = t * 60 + x
    return t
