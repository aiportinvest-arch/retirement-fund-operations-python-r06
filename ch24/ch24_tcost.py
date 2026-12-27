# 거래 비용을 다시 계산한다. 거래는 화면 소스의 처음 값 6건(가상 예시)을 읽는다.
import json, os, re, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch24/out/ 출력을 읽는다"); sys.exit(2)
base = Path(root) / "src"
src = (base / "app" / "fr.js").read_text(encoding="utf-8")
trades = json.loads(re.search(r"dbT: (\[\[.*?\]\]), dbTh", src).group(1))
V = json.load(open(base / "vectors.json", encoding="utf-8"))["plus12"]

def cost(t):
    _, side, qty, arrive, fill, fee = t
    s = 1 if side >= 0 else -1
    slip = s * (fill - arrive) / arrive * 10000
    return slip, slip + fee, abs(qty * fill)

def summary(rows, limit=15):
    c = [cost(t) for t in rows]
    value = sum(x[2] for x in c)
    wavg = sum(x[1] * x[2] for x in c) / value
    return c, wavg, sum(x[1] > limit for x in c), value

c, wavg, over, value = summary(trades)
for t, (slip, tot, nt) in zip(trades, c):
    print("%s %s 차이 %5.1f 총 %5.1f 비중 %4.1f%%"
          % (t[0][5:], "매수" if t[1] > 0 else "매도", slip, tot, nt / value * 100))
print("화면 6건: 가중 %.1fbp, 단순 %.1fbp, 15bp 초과 %d건"
      % (wavg, sum(x[1] for x in c) / len(c), over))
_, w4, o4, _ = summary(V["tr"])
print("벡터 4건: 가중 %.1fbp, 초과 %d건, 벡터 값과 일치 %s"
      % (w4, o4, abs(w4 - V["wavg"]) < 1e-12))
print("앞 4건이 화면 처음 4건과 같은가:", V["tr"] == trades[:4])
for limit in (10, 20, 30):
    print("기준 %dbp → 초과 %d건" % (limit, summary(trades, limit)[2]))
_, w5, _, _ = summary(trades[:5])
print("여섯째 거래를 빼면 가중 %.1fbp" % w5)
flip = [t[:1] + [-t[1]] + t[2:] for t in trades[5:]]
print("여섯째의 방향을 뒤집어 적으면 총 %.1fbp" % cost(flip[0])[1])
