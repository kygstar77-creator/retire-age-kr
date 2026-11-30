import json, urllib.request, time, pathlib
D = pathlib.Path(__file__).parent / "raw"
for t in ["VT", "SPY", "VOO", "VXUS", "VEU"]:
    u = f"https://query1.finance.yahoo.com/v8/finance/chart/{t}?period1=1199145600&period2={int(time.time())}&interval=1d&events=div,split&includeAdjustedClose=true"
    r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    b = urllib.request.urlopen(r, timeout=30).read()
    (D / f"{t}.json").write_bytes(b)
    j = json.loads(b)["chart"]["result"][0]
    ts = j["timestamp"]
    print(t, len(ts), time.strftime("%Y-%m-%d", time.gmtime(ts[0])), time.strftime("%Y-%m-%d", time.gmtime(ts[-1])), j["indicators"]["adjclose"][0]["adjclose"][-1])
