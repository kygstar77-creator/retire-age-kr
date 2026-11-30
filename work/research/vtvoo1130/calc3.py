import json, pathlib, time
D = pathlib.Path(__file__).parent / "raw"
for t in ["VT", "VOO"]:
    j = json.loads((D / f"{t}.json").read_text())["chart"]["result"][0]
    dv = sorted(j["events"]["dividends"].values(), key=lambda x: x["date"])
    last = j["timestamp"][-1]; px = j["indicators"]["quote"][0]["close"][-1]
    yr = [x for x in dv if x["date"] > last - 365 * 86400]
    s = sum(x["amount"] for x in yr)
    print(t, "최근 1년 분배", len(yr), "번", [(time.strftime('%Y-%m-%d', time.gmtime(x['date'])), round(x['amount'], 4)) for x in yr], f"합 {s:.4f} / 종가 {px:.2f} = {s/px*100:.2f}%")
