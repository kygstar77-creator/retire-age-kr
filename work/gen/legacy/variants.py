# 카페 글 갈림길 2개를 고정 갈래 Thompson(optimize.arm_for)으로 — CUTOVER D16·D17 (2026-12-03 이식)
# 왜 변형인가(카페 readCount 재분석 12/3):
#   형식 ② 계산 사례형 — 기간 A(9/9~10/19) 2.15배, 기간 B(10/20~) 0.91배 → 뒤집혔다. 한쪽으로 못 박지 않는다.
#   제목 물음 끝 — 기간 A 1.74배, 기간 B 0.81배 → 뒤집혔다. research/titlerule.md(12/2): 네이버 상위 제목 71% 명사 끝·우리 83% 물음 끝.
#   10/20 뒤로는 어느 속성도 조회를 가르지 않았다 → 고르는 일은 실지표(optimize cafe_post 꼴: log readCount ÷ 사흘 지난 글 중앙값)에 맡긴다.
# 옛 규칙 그대로 지키는 것: 형식은 '오늘 가장 덜 쓴 것'(firemap-write SKILL 126행 — 같은 템플릿 반복 = 네이버 스팸 기준)
#   → 오늘 가장 덜 쓴 형식들 안에서만 Thompson이 고른다.
# 쓰는 곳(cafe 담당 파일, 한 줄): gen/cafe/run.py 에서 inst = FB.O.instruction_for('cafe_post', a.item) 바로 다음 줄
#   inst = (inst or '') + __import__('legacy.variants', fromlist=['x']).cafe_text(a.item)
#   (글 번호는 따로 안 붙여도 된다 — optimize.collect가 cafe_post 배정의 ext를 같은 item으로 가져온다)
import datetime, os, sys
GEN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if GEN not in sys.path: sys.path.insert(0, GEN)
import optimize as O

# 형식 이름은 work/pick.py 200행 그대로, 설명은 firemap-write SKILL 형식 4종·가상 인물 금지 문장("퇴직금 3억을 넣었다면")에서.
FORMS = {
    'form1': '① 원문 정리형 — 공식 발표·법령·공시 원문을 출처와 함께 정리해 전한다',
    'form2': '② 계산 사례형 — 조건 하나(예: "퇴직금 3억을 넣었다면")를 놓고 실제 숫자로 끝까지 계산해 보인다',
    'form3': '③ 일정형 — 날짜(신청·지급·마감)를 앞세워 언제 무엇을 하는지 순서대로 적는다',
    'form4': '④ 통계·기록형 — 공식 통계·기록 숫자를 모아 흐름을 보인다',
}
# 끝맺음 두 갈래. 문장은 research/titlerule.md(12/2 실측) 표현에서.
ENDS = {
    'noun': '제목은 명사로 끝낸다(네이버 상위 제목 71%가 명사 끝 — research/titlerule.md)',
    'question': '제목은 독자가 궁금해할 물음으로 끝낸다(…얼마일까? 꼴)',
}


def _today_counts(task, arms):
    S = O.load(task); d = datetime.datetime.now(O.KST).strftime('%Y-%m-%d')
    n = {a: 0 for a in arms}
    for x in S['assign']:
        if str(x.get('at', '')).startswith(d) and x['arm'] in n: n[x['arm']] += 1
    return n


def form_for(item):
    n = _today_counts('cafe_form', FORMS); lo = min(n.values())
    return O.arm_for('cafe_form', item, FORMS, pool=[a for a in FORMS if n[a] == lo])


def title_end_for(item):
    return O.arm_for('cafe_title_end', item, ENDS)


def cafe_text(item):
    """카페 글 지시문 끝에 붙일 두 줄(형식·제목 끝맺음). 같은 item이면 늘 같은 갈래."""
    f, e = form_for(item), title_end_for(item)
    return f'\n글 형식: {FORMS[f]}\n{ENDS[e]}\n'


if __name__ == '__main__':
    print(cafe_text(sys.argv[1] if len(sys.argv) > 1 else 'test-item'))
