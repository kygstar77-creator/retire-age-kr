# 정밀 값으로 다시 — QQQ: 나스닥 배당 API(raw/QQQ_nasdaq_div.json) · SCHD 최근 4회: 2차 두 곳(team_12 블로그·topdividendetfs, 슈왑 공식 403) 0.2782·0.2569·0.2525·0.2665 · 종가 Yahoo 11/30
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
schd4 = [0.2782, 0.2569, 0.2525, 0.2665]; ps = 35.44
q = json.load(open('raw/QQQ_nasdaq_div.json', encoding='utf-8'))['data']['dividends']['rows']
qq = sorted((r['exOrEffDate'][6:] + r['exOrEffDate'][:2] + r['exOrEffDate'][3:5], float(r['amount'].strip('$'))) for r in q)
q4 = [a for _, a in qq[-4:]]; pq = 658.15
ys, yq = sum(schd4)/ps, sum(q4)/pq
print(f'SCHD 4회 합 {sum(schd4):.4f}$ ÷ {ps} = {ys*100:.2f}% → 1억 {ys*1e4:.0f}만원 · 15% 뗀 {ys*1e4*.85:.0f}만 · 분기 평균 {ys*1e4/4:.0f}만 · 달로 {ys*1e4/12:.1f}만')
print(f'QQQ 4회 {q4} 합 {sum(q4):.5f}$ ÷ {pq} = {yq*100:.2f}% → 1억 {yq*1e4:.0f}만원 · 15% 뗀 {yq*1e4*.85:.0f}만 · 달로 {yq*1e4/12:.1f}만')
print(f'반반 {(ys+yq)/2*1e4:.0f}만원 · 15% 뗀 {(ys+yq)/2*1e4*.85:.0f}만 · 달로 {(ys+yq)/2*1e4/12:.1f}만')
yr = {}
for d, a in qq: yr[d[:4]] = yr.get(d[:4], 0) + a
print('QQQ 해마다 주당(나스닥, 배당락 연도):', {y: round(v, 4) for y, v in yr.items() if '2020' <= y <= '2025'})
print(f'QQQ 2021→2025 주당 {yr["2021"]:.4f}→{yr["2025"]:.4f} {(yr["2025"]/yr["2021"]-1)*100:+.1f}% · 종가 2021-11-30 393.82→658.15 {(658.15/393.82-1)*100:+.1f}%')
s21, s25 = 0.75, 1.047  # Yahoo(소수 셋째 자리 반올림 값, 분할 반영)
print(f'SCHD 2021→2025 주당 {s21}→{s25} {(s25/s21-1)*100:+.1f}%(Yahoo 반올림 값) · 종가 25.31→35.44 {(35.44/25.31-1)*100:+.1f}%')
print(f'5년 전(2021-11-30) 산 값 대비 지금 한 해: SCHD {sum(schd4)/25.31*100:.2f}% · QQQ {sum(q4)/393.82*100:.2f}%')
print(f'월 100만원(세전)에 필요한 돈: SCHD {1200/ys/1e4:.2f}억 · 반반 {1200/((ys+yq)/2)/1e4:.2f}억 · QQQ {1200/yq/1e4:.1f}억')
