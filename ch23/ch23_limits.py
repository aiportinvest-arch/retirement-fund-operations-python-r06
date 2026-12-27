# 한도 위반을 '구간'으로 묶는 규칙을 실제 표본에 다시 적용한다(배분·변동성·낙폭).
import json, math, os, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch23/out/ 출력을 읽는다"); sys.exit(2)
p = json.load(open(Path(root) / "src" / "data" / "data.json", encoding="utf-8"))["panel"]["krw"]
W = [0.2, 0.2, 0.5, 0.1]
h, u, nav, drift = W[:], 1.0, [], []
for r in p["r"]:
    gross = sum(h[a] * (1 + r[a]) for a in range(4))
    h = [h[a] * (1 + r[a]) / gross for a in range(4)]
    u *= gross * (1 - 24 / 10000 / 12)
    nav.append(u)
    drift.append(max(abs(h[a] - W[a]) for a in range(4)))
    if drift[-1] > 0.05:
        h = W[:]

def vol12(t):
    x = [nav[s] / (nav[s - 1] if s else 1) - 1 for s in range(t - 11, t + 1)]
    mu = sum(x) / 12
    return math.sqrt(sum((v - mu) ** 2 for v in x) / 11 * 12)

def drawdown(t):
    return nav[t] / max([1.0] + nav[:t + 1]) - 1

def spans(flags):
    out, start = [], None
    for t, on in enumerate(flags + [False]):
        if on and start is None:
            start = t
        if not on and start is not None:
            out.append((start, t - 1)); start = None
    return out

def month(t):
    return "%d-%02d" % (2001 + t // 12, t % 12 + 1)

rules = [("배분 허용범위 5%p", [d > 0.05 + 1e-9 for d in drift]),
         ("12개월 변동성 10%", [t >= 12 and vol12(t) > 0.10 for t in range(len(nav))]),
         ("낙폭 한도 -15%", [drawdown(t) < -0.15 for t in range(len(nav))])]
for name, flags in rules:
    s = spans(flags)
    print("%s: 위반한 달 %d개 → 구간 %d건" % (name, sum(flags), len(s)))
    for a, b in s[-3:]:
        print("   %s ~ %s (%d개월)%s" % (month(a), month(b), b - a + 1,
                                        " 진행 중" if b == len(flags) - 1 else ""))
print("가장 깊은 낙폭 %.1f%%" % (min(drawdown(t) for t in range(len(nav))) * 100))
for cap in (0.08, 0.10, 0.12):
    f = [t >= 12 and vol12(t) > cap for t in range(len(nav))]
    print("변동성 한도 %d%%: %d건, %d개월" % (cap * 100, len(spans(f)), sum(f)))
