# 원고 검사 2개 — CUTOVER D5(구어 아닌 말)·B42(가상 인물) (2026-12-03 이식)
#   D5: firemap-write SKILL 317행 "원고를 다 쓰면 aitell.py spoken <pkg>를 돌려 걸린 말을 '바꿀 말'로 고친다"
#       (말 목록 work/data/not_spoken.json, 근거 longform/spoken-words-1019.md 사람 자막 134편 vs 우리 68편). 판정은 aitell.spoken_check 그대로.
#   B42: copywriter·video-producer·write SKILL "가상 인물 설정 금지(10/21·10/13 사장님) — 이름·나이·직업을 붙인 가상 인물(손품 씨, 가상 부부,
#       정우 씨 등)을 만들지 않는다. 계산 예시는 '예산 9억이라면'처럼 조건으로만." gen/fix.py는 사실표 밖 '발언'만 잡는다 → 인물 꼴 자체를 잡는다.
# 쓰는 곳(담당 파일, 한 줄씩):
#   gen/cafe/gates.py run() 의 return out 바로 위:
#     add('legacy.cafecheck(구어·가상 인물)', __import__('legacy.cafecheck', fromlist=['x']).check(pkg))
#   gen/fix.py 대본 검사 목록(⑤-2 구어 아닌 말 다음):
#     out += [('가상 인물 (옛 SKILL 10/21)', m) for m in __import__('legacy.cafecheck', fromlist=['x']).persona_msgs(open(md, encoding='utf-8').read())]
#   (gen이 sys.path에 있어야 한다 — run.py·cafe/run.py는 이미 넣는다.)
import os, re, sys
GEN = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); WORK = os.path.dirname(GEN)
for p in (GEN, WORK):
    if p not in sys.path: sys.path.insert(0, p)

# 'OO 씨' — 사람 이름 뒤 '씨'. 사람 아닌 '-씨' 낱말(날씨·솜씨·아저씨…)은 뺀다.
NOT_NAME = {'날', '솜', '말', '맵', '마음', '아저', '아가', '아주머', '불', '글', '꽃', '홀', '섭', '화', '맘', '말솜'}
SSI = re.compile(r'(?<![가-힣])([가-힣]{1,3})\s?씨(?:는|가|의|도|에게|네|와|랑|처럼|를|은|라면)?(?![가-힣앗])')
COUPLE = re.compile(r'가상(?:의)?\s?(?:인물|부부|가족|사례\s?인물)|가상\s?[가-힣]{1,3}\s?씨')
NAME_AGE = re.compile(r'(?<![가-힣])[가-힣]{2,3}\s?\(\s?\d{2}\s?(?:세|살)?\s?\)')        # 김정우(58) · 정우(58세)
AGE_JOB = re.compile(r'(?<!\d)\d{2}\s?(?:세|살)\s?(?:직장인|부장|과장|차장|회사원|공무원|교사|자영업자)\s?[가-힣]{2,3}\s?씨')   # 58세 회사원 정우 씨


def persona(text):
    """[(줄 번호, 걸린 말, 줄)] — 이름·나이·직업을 붙인 가상 인물 꼴."""
    out = []
    for i, l in enumerate(text.splitlines(), 1):
        for rx in (COUPLE, NAME_AGE, AGE_JOB):
            m = rx.search(l)
            if m: out.append((i, m.group(0), l.strip())); break
        else:
            for m in SSI.finditer(l):
                if m.group(1) not in NOT_NAME and not m.group(1).endswith(('아저', '아가')):
                    out.append((i, m.group(0).strip(), l.strip())); break
    return out


def persona_msgs(text):
    hits = persona(text)
    if not hits: return []
    return ['이름·나이·직업을 붙인 가상 인물 — 조건으로 바꾼다("퇴직금 3억을 넣었다면"):\n' +
            '\n'.join(f'  {i}줄 "{w}": {l[:80]}' for i, w, l in hits[:8])]


def _pkg_text(pkg):
    import aitell
    t, _ = aitell.pkg_text(pkg)
    return t


def spoken_msgs(text):
    import aitell
    sp, _ = aitell.spoken_check([x for x in text.splitlines() if x.strip()])
    if not sp: return []
    return [f'구어 아닌 말 {len(sp)}곳(data/not_spoken.json) — 바꿀 말로 고친다(숫자·법 이름·상품명은 그대로):\n' +
            '\n'.join(f"  {i}줄 '{w}' → {to}: {l.strip()[:70]}" for w, i, l, to in sp[:10])]


def check(pkg):
    """카페 묶음(pkg 폴더) → 문제 문장 목록(빈 목록 = 통과)."""
    t = _pkg_text(pkg)
    tp = os.path.join(pkg, 'title.txt')
    if os.path.exists(tp): t = open(tp, encoding='utf-8').read() + '\n' + t
    return spoken_msgs(t) + persona_msgs(t)


if __name__ == '__main__':
    for a in sys.argv[1:]:
        r = check(a) if os.path.isdir(a) else spoken_msgs(open(a, encoding='utf-8').read()) + persona_msgs(open(a, encoding='utf-8').read())
        print(a, '통과' if not r else '\n'.join(r))
