"""설립 누적 적자에서 필요 자본과 빈 요건 수를 다시 낸다 (가정 입력)."""
import json
import os
import sys
from pathlib import Path


def lowest_cum(aum, flow, ret, fee, fixed, varbp):
    """10년 누적 손익의 가장 낮은 값(억)."""
    cum = low = 0.0
    for year in range(10):
        nxt = aum * (1 + ret / 100) + flow
        avg = (aum + nxt) / 2
        cum += avg * fee / 10000 - (fixed * 1.03 ** year + avg * varbp / 10000)
        low, aum = min(low, cum), nxt
    return low


def checklist(low, capital, staff=2, system=70, it=0):
    need = max(50, -low * 1.2)                 # 최소 50억, 적자의 120%
    have_need = [(staff, 3), (1, 1), (1, 1), (it, 1), (system, 100), (capital, need)]
    return need, sum(h < n for h, n in have_need)


BASE = dict(aum=3000, flow=1500, ret=4, fee=24, fixed=25, varbp=6)
SMALL = dict(aum=500, flow=200, ret=3, fee=15, fixed=30, varbp=8)
for name, u in (("기본", BASE), ("소형", SMALL)):
    low = lowest_cum(**u)
    for capital in (40, 60, 120):
        need, short = checklist(low, capital)
        print(f"{name} 자본 {capital:3d}: 누적 최저 {low:7.1f}, 필요 {need:6.1f}, "
              f"여유 {capital - need:+7.1f}, 빈 요건 {short}")

need, short = checklist(lowest_cum(**BASE), 100, staff=3, system=100, it=1)
print(f"모두 채운 경우: 필요 {need:.1f}, 빈 요건 {short}")

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch02/out/ 출력을 읽는다")
    sys.exit(2)
vec = json.loads((Path(root) / "src/vectors.json").read_text(encoding="utf-8"))["dyn4"]
for u, d in zip(vec["su"], vec["def"]):
    print("시험 벡터와 차이:", f"{abs(lowest_cum(**u) - d['minCum']):.1e}")
items = json.loads((Path(root) / "src/data/data.json").read_text(encoding="utf-8"))
count = {}
for x in items["status"]["items"]:
    count[x["s"]] = count.get(x["s"], 0) + 1
print("제도 상태 수:", ", ".join(f"{k} {v}" for k, v in count.items()))
