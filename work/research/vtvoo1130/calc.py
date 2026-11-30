import json, pathlib, time
D = pathlib.Path(__file__).parent / "raw"
def load(t):
    j = json.loads((D / f"{t}.json").read_text())["chart"]["result"][0]
    out = {}
    for ts, a in zip(j["timestamp"], j["indicators"]["adjclose"][0]["adjclose"]):
        if a: out[time.strftime("%Y-%m-%d", time.gmtime(ts))] = a
    return out
vt, spy, veu = load("VT"), load("SPY"), load("VEU")
days = sorted(set(vt) & set(spy) & set(veu))
d0, d1 = days[0], days[-1]
print("기간", d0, d1, len(days), "거래일")
yrs = (time.mktime(time.strptime(d1, "%Y-%m-%d")) - time.mktime(time.strptime(d0, "%Y-%m-%d"))) / (365.25 * 86400)
for n, s in [("VT", vt), ("SPY", spy), ("VEU(미국 밖)", veu)]:
    m = s[d1] / s[d0]
    peak, mdd, mdd_day = 0, 0, ""
    for d in days:
        peak = max(peak, s[d]); dd = s[d] / peak - 1
        if dd < mdd: mdd, mdd_day = dd, d
    print(f"{n}: 1억 → {m*1e8/1e4:,.0f}만원  배수 {m:.2f}  연평균 {(m**(1/yrs)-1)*100:.2f}%  최대낙폭 {mdd*100:.1f}% ({mdd_day})")
# 2009-03 저점 이후 회복
# 해마다
print("\n해마다(배당 포함 수익률)")
years = sorted({d[:4] for d in days})
win = 0; tot = 0
for y in years:
    ds = [d for d in days if d[:4] == y]
    prev = [d for d in days if d[:4] < y]
    a = prev[-1] if prev else ds[0]
    b = ds[-1]
    rv, rs = vt[b]/vt[a]-1, spy[b]/spy[a]-1
    full = bool(prev) and y != d1[:4]
    tot += full; win += full and rv > rs
    print(y, f"VT {rv*100:6.1f}%  SPY {rs*100:6.1f}%  {'VT' if rv>rs else 'SPY'} {'(부분)' if not full else ''}")
print(f"온전한 해 {tot}해 중 VT가 이긴 해 {win}")
# 5년 굴린 구간(매 거래일 시작)
for N in (5, 10):
    w = l = 0; gaps = []
    for i, d in enumerate(days):
        y, m, dd = d.split("-")
        e = f"{int(y)+N}-{m}-{dd}"
        later = [x for x in days[i:] if x >= e]
        if not later: break
        e = later[0]
        rv, rs = vt[e]/vt[d], spy[e]/spy[d]
        gaps.append((rv - rs, d))
        if rv > rs: w += 1
        else: l += 1
    gaps.sort()
    print(f"{N}년 구간 {w+l}개 중 VT 승 {w} ({w/(w+l)*100:.1f}%)  SPY 최대 앞섬 시작일 {gaps[0][1]}  VT 최대 앞섬 시작일 {gaps[-1][1]} ({gaps[-1][0]*100:.1f}%p)")
