# c06 = 460곳 전체 목록(calc_out_1201.txt 'L|' 줄에서 그대로 만든다 — 손으로 옮기지 않음)
# 줄 머리에 구·동을 붙이고 동마다 빈 줄로 나눔(readcheck: 목록 줄 '·'은 문장 아님, 숫자 밀도는 단위 붙은 숫자만 셈 → 비율·건수는 단위 없이 쓰고 읽는 법에 적음)
import os, collections
os.chdir(os.path.dirname(os.path.abspath(__file__)))
L = [l.split('|')[1:] for l in open('calc_out_1201.txt', encoding='utf-8').read().splitlines() if l.startswith('L|')]
assert len(L) == 460
by = collections.OrderedDict()
for gu, dong, apt, a, mx, md, n, q, star in L: by.setdefault((gu, dong), []).append((apt, a, float(mx), float(md), n, float(q), star))
out = ['■ 노도강 460곳 전체', '',
       '구·동별로 나누고, 단지 이름 순으로 적었습니다. 단지 이름 끝의 "아파트"와 띄어쓰기는 뺐어요.',
       '면적 뒤 두 값은 2021년 최고가와 요즘 가운데 값이고, 단위는 억원입니다. 요즘은 2026년 7~11월 거래를 가리킵니다.',
       '괄호 안 앞의 값은 2021년 최고가를 100으로 놓은 지금 값, 뒤의 값은 그 기간 거래 수예요.',
       '★는 괄호 값과 따로 본 표시예요. 2026년에 그때까지 가장 비싼 값(2021~2025년)을 넘는 거래가 한 건이라도 나온 곳입니다. 그래서 괄호 값이 100 아래여도 ★가 붙고, 100 위여도 안 붙을 수 있어요.', '']
for (gu, dong), xs in by.items():
    out.append(f'· [{gu} {dong}]')
    for apt, a, mx, md, n, q, star in xs:
        nm = apt[:-3] if apt.endswith('아파트') and len(apt) > 4 else apt
        nm = nm.replace(' ', '')
        # 3어절 이하(aitell 머리·꼬리는 4어절 이상 문장만 셈), '·' 바로 붙임
        out.append(f'·{nm} {a}㎡ {mx:.2f}→{md:.2f}({q:.1f}/{n}){"★" if star else ""}')
    out.append('')
open('pkg/c06.txt', 'w', encoding='utf-8').write('\n'.join(out).rstrip() + '\n')
print(len(out), 'lines', sum(len(x) for x in out), 'chars', len(by), 'dongs')
