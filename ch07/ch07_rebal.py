"""재조정 규칙 일곱 개의 비용을 실제 표본으로 다시 계산한다."""
import json, os, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT 가 없다. ch07/out/ 의 출력을 읽는다.")
    sys.exit(2)
SRC = Path(os.environ["AIPORT_ROOT"]) / "src"
R = json.loads((SRC / "data" / "data.json").read_text("utf-8"))["panel"]["krw"]["r"]
VEC = json.loads((SRC / "vectors.json").read_text("utf-8"))["plus2"]["reb"]
W, FEE, N = [0.2, 0.2, 0.5, 0.1], 0.0024 / 12, len(R)
RULES = {"m": lambda mon, dv: True,
         "q": lambda mon, dv: mon % 3 == 0,
         "y": lambda mon, dv: mon == 12,
         "b3": lambda mon, dv: dv > 0.03,
         "b5": lambda mon, dv: dv > 0.05,
         "b10": lambda mon, dv: dv > 0.10,
         "none": lambda mon, dv: False}

def run(rule, tc):
    h, u, count, turn, drag = W[:], 1.0, 0, 0.0, 0.0
    for i, r in enumerate(R):
        g = sum(a * (1 + x) for a, x in zip(h, r))
        h = [a * (1 + x) / g for a, x in zip(h, r)]
        u *= g * (1 - FEE)
        gaps = [abs(a - b) for a, b in zip(h, W)]
        if RULES[rule](i % 12 + 1, max(gaps)) and max(gaps) > 1e-9:
            traded = sum(gaps) / 2
            u *= 1 - traded * tc / 10000
            drag += traded * tc / 10000
            count, turn, h = count + 1, turn + traded, W[:]
    years = N / 12
    return count, turn / years, drag / years * 10000, u ** (12 / N) - 1

print("규칙  횟수  연 회전율  비용(bp)  연환산(20bp)  연환산(80bp)")
worst = 0.0
for k in RULES:
    n, turn, drag, ann = run(k, 20)
    ann80 = run(k, 80)[3]
    print(f"{k:>4}  {n:4d}  {turn:9.1%}  {drag:8.1f}  {ann:12.2%}  {ann80:12.2%}")
    worst = max(worst, abs(ann - VEC[k]["ann"]), abs(n - VEC[k]["n"]))
print(f"vectors.json 과 연환산·횟수 최대 차이 {worst:.1e}")
gap = run("none", 20)[3] - run("b5", 20)[3]
print(f"재조정 없음 - 허용범위 5%p = {gap * 10000:.0f}bp")
