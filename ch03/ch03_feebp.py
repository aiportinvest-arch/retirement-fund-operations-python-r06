"""실제 비용 등가표로 보수를 가입자 bp로 바꾸고 시험 벡터와 맞춘다."""
import json
import os
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch03/out/ 출력을 읽는다")
    sys.exit(2)
root = Path(root)
fund = json.loads((root / "src/data/data.json").read_text(encoding="utf-8"))["fund"]
vec = json.loads((root / "src/vectors.json").read_text(encoding="utf-8"))


def table(k):
    return sorted((v["cost_diff_bp"], v["improve_bp"])
                  for v in fund["fee_eq"][k]["M4"].values())


def fee_bp(fee, k):
    pts = table(k)
    d = 40.7 - fee
    i = next((i for i in range(1, len(pts)) if d <= pts[i][0]), len(pts) - 1)
    (x0, y0), (x1, y1) = pts[i - 1], pts[i]
    return y0 + (d - x0) * (y1 - y0) / (x1 - x0)


print("원화 비용 등가표 (비용 차이 bp -> 개선 bp)")
for x, y in table("krw"):
    print(f"  {x:+7.1f} -> {y:+8.2f}")
for fee in (10, 24, 40.7, 80):
    mine = [fee_bp(fee, k) for k in ("krw", "usd")]
    ref = [vec["fee_to_bp"][str(fee)][k] for k in ("krw", "usd")]
    gap = max(abs(a - b) for a, b in zip(mine, ref))
    print(f"보수 {fee:5}bp: 원화 {mine[0]:+7.2f}  달러 {mine[1]:+7.2f}  벡터 차이 {gap:.0e}")

be = next(x for x in fund["break_even"]["krw"]
          if x["challenger"] == "M4" and x["break_even_cost"])
print(f"2권 손익분기 비용({be['baseline']} 대비): {be['break_even_cost'] * 100:.2f}%")
print("시험 벡터의 손익분기 규모(억):", f"{vec['breakeven']['aum_eok']:,.1f}")
