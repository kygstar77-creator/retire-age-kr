# 대본 숫자 기계 대조 — 대본에 나오는 숫자가 전부 사실표에 있는지 본다(RULES 2장, 2026-09-30 루프 2회차).
#   py -3.12 work/scriptnum.py <대본.md> <facts.txt> [더 볼 파일 ...]
# 맞다고 보는 경우: 사실표 숫자를 대본 자릿수로 반올림하면 같다(82 ← 82.08, 13.7 ← 13.74, 13 ← 12.81).
# "끝자리 0" 무시(16.90 = 16.9). 쉼표 무시(1,679 = 1679). 대본의 '숫자 출처' 절(--- 아래)과 (화면: …)은 보지 않는다.
# 판정은 사람이 한다 — "사실표에 없음"으로 나온 숫자는 사실표에 근거를 더하거나 대본에서 뺀다.
import sys, re
from decimal import Decimal, ROUND_HALF_UP
sys.stdout.reconfigure(encoding='utf-8')

NUM = re.compile(r'(?<![\w.])-?\d[\d,]*(?:\.\d+)?')
PRICE = re.compile(r'(\d[\d,]*(?:\.\d+)?)\s*(조|억|만)\s*(\d[\d,]*)\s*(천만|백만|천|만)?(?![\d])')
UNIT = {'조': Decimal(10)**12, '억': Decimal(10)**8, '만': Decimal(10)**4, '천만': Decimal(10)**7, '백만': Decimal(10)**6, '천': Decimal(1000), '': Decimal(1)}

def nums(text):
    out = []
    for m in NUM.finditer(text):
        s = m.group(0).replace(',', '').lstrip('-')
        try: out.append(Decimal(s))
        except Exception: pass
    return out

def places(d):
    t = d.normalize().as_tuple()
    return max(0, -t.exponent)

def main():
    if len(sys.argv) < 3:
        print(__doc__ or '사용법: scriptnum.py 대본 사실표 [...]'); sys.exit(2)
    script = open(sys.argv[1], encoding='utf-8').read().split('\n---', 1)[0]
    fact_text = '\n'.join(open(p, encoding='utf-8').read() for p in sys.argv[2:])
    facts = set(nums(fact_text))
    bad, total = [], 0
    for ln, line in enumerate(script.splitlines(), 1):
        if not line.lstrip().startswith('-'): continue          # 말하는 문장만(제목·장 이름 빼고)
        body = re.sub(r'\(화면[^)]*\)', ' ', line)
        # 12/18 사장님 '먼저 뽑힌 단지' — 이름에 붙은 차수('선도지구 1차·2차'·'1기 신도시')는 값이 아니라 대조하지 않는다(aitell NAME_ORD와 같은 식)
        body = re.sub(r'(?<![\d.,])\d{1,2}(?:\s*[·,]\s*\d{1,2})*\s*차(?![이례])|(?<![\d.,])\d\s*기\s*신도시', ' ', body)
        # 가격 '12억 6천'·'3억 5천만'은 값 하나(12.6억) — 앞 단위로 환산해 대조한다(쪼개서 12·6을 따로 맞추면 틀린 값도 통과)
        def one(m):
            nonlocal total
            a, ua, b, ub = Decimal(m.group(1).replace(',', '')), m.group(2), Decimal(m.group(3).replace(',', '')), m.group(4) or ''
            tu = UNIT[ua] / 10 if ua in ('억', '조') and ub == '천' else UNIT[ua] / 10**4 if ua in ('억', '조') and not ub else UNIT[ub]   # '12억 6천'의 천 = 천만
            v = a + b * tu / UNIT[ua]; total += 1
            q = Decimal(1).scaleb(-places(v))
            if not (v in facts or any(f.quantize(q, rounding=ROUND_HALF_UP) == v.normalize().quantize(q) for f in facts)):
                bad.append((ln, m.group(0), body.strip()[:90]))
            return ' '
        body = PRICE.sub(one, body)
        for m in NUM.finditer(body):
            raw = m.group(0); total += 1
            d = Decimal(raw.replace(',', '').lstrip('-'))
            q = Decimal(1).scaleb(-places(d))
            ok = d in facts or any(f.quantize(q, rounding=ROUND_HALF_UP) == d.normalize().quantize(q) for f in facts)
            if not ok: bad.append((ln, raw, body.strip()[:90]))
    print(f'대본 숫자 {total}개 · 사실표에 없음 {len(bad)}개')
    for ln, raw, ctx in bad: print(f'  {ln}행 {raw} — {ctx}')
    sys.exit(1 if bad else 0)

if __name__ == '__main__': main()
