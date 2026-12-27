# 실제 월별 표본(data.json, 원화)으로 모의 운용을 다시 계산해 TWR·MWR·해마다 성과를 낸다.
import json, os, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch21/out/ 출력을 읽는다"); sys.exit(2)
p = json.load(open(Path(root) / "src" / "data" / "data.json", encoding="utf-8"))["panel"]["krw"]
W, BAND, COST, CF, CFG = [0.2, 0.2, 0.5, 0.1], 0.05, 24 / 10000 / 12, 0.006, 0.03
y0 = int(p["start"][:4])
year = [y0 + i // 12 for i in range(p["n"])]        # 표본은 1월에 시작

h, u, bm, units = W[:], 1.0, 1.0, 1.0
nav, bmv, av, flows = [], [], [], [-1.0]
for i, r in enumerate(p["r"]):
    gross = sum(h[a] * (1 + r[a]) for a in range(4))
    h = [h[a] * (1 + r[a]) / gross for a in range(4)]
    u *= gross * (1 - COST)                          # 기준가: 보수를 뗀다
    bm *= 1 + sum(W[a] * r[a] for a in range(4))     # BM: 정책 비중 매월 재조정
    if max(abs(h[a] - W[a]) for a in range(4)) > BAND:
        h = W[:]
    c = CF * (1 + CFG) ** (i / 12)                   # 이번 달 납입
    units += c / u
    flows.append(-c)
    nav.append(u); bmv.append(bm); av.append(units * u)

def ann(x, j, m):
    base = x[j - m] if j >= m else 1.0
    return (x[j] / base) ** (12 / m) - 1

def mwr(j, m):
    j0 = max(-1, j - m)
    fl = [-(1.0 if j0 < 0 else av[j0])] + [flows[t + 1] for t in range(j0 + 1, j + 1)]
    fl[-1] += av[j]
    lo, hi = -0.2, 0.2
    for _ in range(70):                              # 월 내부수익률 이분법
        mid = (lo + hi) / 2
        v = sum(f / (1 + mid) ** q for q, f in enumerate(fl))
        lo, hi = (mid, hi) if v > 0 else (lo, mid)
    return (1 + lo) ** 12 - 1

j = p["n"] - 1
print("표본 %s ~ %s, %d개월" % (p["start"], p["end"], p["n"]))
for name, m in (("1년", 12), ("3년", 36), ("5년", 60), ("10년", 120), ("전체", p["n"])):
    t, w, b = ann(nav, j, m), mwr(j, m), ann(bmv, j, m)
    print("%-3s TWR %6.2f%%  MWR %6.2f%%  BM %6.2f%%  초과 %+.2f%%p"
          % (name, t * 100, w * 100, b * 100, (t - b) * 100))

rows = []
for y in sorted(set(year)):
    a1 = year.index(y); a2 = a1 + year.count(y) - 1
    f = nav[a2] / (nav[a1 - 1] if a1 else 1) - 1
    g = bmv[a2] / (bmv[a1 - 1] if a1 else 1) - 1
    rows.append((y, a2 - a1 + 1, f - g))
up = [r for r in rows if r[2] > 0]
print("BM을 넘은 해 %d/%d, 마지막 해는 %d개월" % (len(up), len(rows), rows[-1][1]))
worst, best = min(rows, key=lambda r: r[2]), max(rows, key=lambda r: r[2])
print("차이가 가장 컸던 해: %d년 %+.2f%%p / %d년 %+.2f%%p"
      % (worst[0], worst[2] * 100, best[0], best[2] * 100))
