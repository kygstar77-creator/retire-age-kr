# 연속으로 앞선 구간·11월 변화 (calc.py 결과 재사용)
import json, datetime, sys
sys.stdout.reconfigure(encoding='utf-8')
exec(open('calc.py', encoding='utf-8').read().split("res = {}")[0].replace("open(f'raw/{t}_{iv}.json', 'w', encoding='utf-8').write(json.dumps(j))", "pass"))
def path(w):
    return run(w, end=LAST)
a = path(.5)[1:]; b = path(0.0)[1:]
lab = ['H' if x > y else 'Q' for (_, x), (_, y) in zip(a, b)]
runs = []; cur = None
for (d, _), l in zip(a, lab):
    if cur and cur[0] == l: cur[2] = d; cur[3] += 1
    else:
        cur = [l, d, d, 1]; runs.append(cur)
for r in runs: print(r)
print('반반 앞', lab.count('H'), 'QQQ 앞', lab.count('Q'), '전체', len(lab))
q = S['QQQ']; s = S['SCHD']
print('11월 QQQ %.2f%%  SCHD %.2f%%' % ((q[LAST]/q[END_OCT]-1)*100, (s[LAST]/s[END_OCT]-1)*100))
print('10월말 차이', (a[-2][1]-b[-2][1])*1e8, '11/30 차이', (a[-1][1]-b[-1][1])*1e8)
