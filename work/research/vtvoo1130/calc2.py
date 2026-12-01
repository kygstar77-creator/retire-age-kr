import json, pathlib, time, urllib.request
D = pathlib.Path(__file__).parent / "raw"
def get(t, p1=946684800):
    f = D / f"{t}.json"
    if not f.exists():
        u = f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1={p1}&period2={int(time.time())}&interval=1d&events=div,split&includeAdjustedClose=true"
        f.write_bytes(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read())
    j = json.loads(f.read_text())["chart"]["result"][0]
    return {time.strftime("%Y-%m-%d", time.gmtime(ts)): a for ts, a in zip(j["timestamp"], j["indicators"]["adjclose"][0]["adjclose"]) if a}
vt, voo = get("VT"), get("VOO")
ds = sorted(set(vt) & set(voo)); a, b = ds[0], ds[-1]
print(f"VOO 설정 뒤 {a}~{b}: VT 1억→{vt[b]/vt[a]*1e4:,.0f}만원 · VOO 1억→{voo[b]/voo[a]*1e4:,.0f}만원")
efa = get("EFA_2000", 946684800) if False else None
# EFA (2001-08 상장), SPY 2000년부터
import shutil
u = lambda t: f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1=978307200&period2=1230768000&interval=1d&includeAdjustedClose=true"
for t in ["EFA", "SPY"]:
    f = D / f"{t}_2001_2008.json"
    if not f.exists():
        f.write_bytes(urllib.request.urlopen(urllib.request.Request(u(t), headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read())
def ld(f):
    j = json.loads(f.read_text())["chart"]["result"][0]
    return {time.strftime("%Y-%m-%d", time.gmtime(ts)): a for ts, a in zip(j["timestamp"], j["indicators"]["adjclose"][0]["adjclose"]) if a}
e, s = ld(D / "EFA_2001_2008.json"), ld(D / "SPY_2001_2008.json")
ds = sorted(set(e) & set(s)); a = [d for d in ds if d >= "2002-01-01"][0]; b = [d for d in ds if d <= "2007-12-31"][-1]
print(f"{a}~{b}: EFA(미국 밖 선진국) 1억→{e[b]/e[a]*1e4:,.0f}만원 · SPY 1억→{s[b]/s[a]*1e4:,.0f}만원  첫날 {ds[0]}")
# 방법 대조: 뱅가드 공시 10년 연평균(2026-11-30 기준(12/2 다시 받음), 시장가 아님 NAV) vs 우리 계산(시장가 adjclose)
for t, s in [("VT", vt), ("VOO", voo)]:
    ds = sorted(s); b = [d for d in ds if d <= "2026-11-30"][-1]; a = [d for d in ds if d <= "2016-11-30"][-1]
    print(f"방법 대조 {t} {a}~{b} 10년 연평균 {((s[b]/s[a])**0.1-1)*100:.2f}%")
# VOO로 5년 구간
ds = sorted(set(vt) & set(voo)); w = n = 0
for i, d in enumerate(ds):
    y, m, dd = d.split("-"); e = f"{int(y)+5}-{m}-{dd}"
    later = [x for x in ds[i:] if x >= e]
    if not later: break
    n += 1; w += vt[later[0]]/vt[d] > voo[later[0]]/voo[d]
print(f"VOO 기준 5년 구간 {n}개 중 VT 승 {w}")
