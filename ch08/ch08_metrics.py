"""대체자산 성과 지표를 현금흐름과 실제 국내 주식 표본으로 계산해 fr.js 와 맞춘다."""
import json, os, subprocess, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT 가 없다. ch08/out/ 의 출력을 읽는다.")
    sys.exit(2)
SRC = Path(os.environ["AIPORT_ROOT"]) / "src"
P = json.loads((SRC / "data" / "data.json").read_text("utf-8"))["panel"]["krw"]
VEC = json.loads((SRC / "vectors.json").read_text("utf-8"))["plus2"]

index, level = {}, 1.0
for t, r in enumerate(P["r"]):                  # 12월 말 지수만 남긴다
    level *= 1 + r[0]
    if t % 12 == 11:
        index[2001 + t // 12] = level

def irr(flows):
    lo, hi = -0.99, 2.0
    for _ in range(200):
        mid = (lo + hi) / 2
        value = sum(c / (1 + mid) ** t for t, c in enumerate(flows))
        lo, hi = (mid, hi) if value > 0 else (lo, mid)
    return mid

def metrics(cf, y0):
    end = cf[-1][3]
    calls, dist = sum(r[1] for r in cf), sum(r[2] for r in cf)
    net = [r[2] - r[1] + (end if r is cf[-1] else 0) for r in cf]
    grow = [index[y0 + cf[-1][0]] / index[y0 + r[0]] for r in cf]
    paid = sum(r[1] * g for r, g in zip(cf, grow))
    got = sum((r[2] + (end if r is cf[-1] else 0)) * g for r, g in zip(cf, grow))
    alpha = irr([x * g for x, g in zip(net, grow)])
    return {"dpi": dist / calls, "tvpi": (dist + end) / calls, "irr": irr(net),
            "pme": got / paid, "alpha": alpha}

for key, name in (("alt", "화면 처음 현금흐름"), ("alt_mid", "중간 평가액이 있는 흐름")):
    v = VEC[key]
    m = metrics(v["cf"], v["y0"])
    diff = max(abs(m[k] - v[k]) for k in ("dpi", "tvpi", "irr", "pme"))
    print(f"{name}({v['y0']}년 시작)")
    print(f"  DPI {m['dpi']:.2f}  TVPI {m['tvpi']:.2f}  IRR {m['irr']:.1%}  "
          f"KS-PME {m['pme']:.3f}  직접 알파 {m['alpha']:.1%}")
    print(f"  vectors.json 과 최대 차이 {diff:.1e}")

wrong = VEC["alt_mid"]["cf"]
bad = (sum(r[2] for r in wrong) + sum(r[3] for r in wrong)) / sum(r[1] for r in wrong)
print(f"중간 평가액까지 더한 잘못된 TVPI {bad:.2f}")
for y0 in (2008, 2012, 2016):
    m = metrics(VEC["alt"]["cf"], y0)
    print(f"같은 흐름, {y0}년 시작: KS-PME {m['pme']:.2f}  직접 알파 {m['alpha']:.1%}")
