"""11장: 위원회 조정의 정규화와 제약 여유. 사이트의 시험 벡터와 맞춘다."""
import json, os, sys
from pathlib import Path

ROOT = os.environ.get("AIPORT_ROOT")
if not ROOT:
    print("사이트 소스가 없으면 ch11/out/ 출력을 읽는다"); sys.exit(2)
V = json.load(open(Path(ROOT) / "src" / "vectors.json", encoding="utf-8"))

def adjust(w, adj, idx):
    v = [max(0.0, w[a] + adj[a] / 100) if a in idx else 0.0 for a in range(4)]
    total = sum(v) or 1
    return [x / total for x in v]

def pct(xs):
    return [round(x * 100, 1) for x in xs]

for (w, adj, idx), want in zip(V["dyn8"]["cases"], V["dyn8"]["out"]):
    got = adjust(w, adj, idx)
    ok = all(abs(a - b) < 1e-12 for a, b in zip(got, want))
    print(f"비중 {pct(w)} 조정 {adj} → {pct(got)} 일치 {ok}")

union = [.35, .20, .35, .10]                       # 연합형 권고 배분
for label, adj in [("채권 +5", [0, 0, 5, 0]), ("채권 +5, 주식 -5", [-5, 0, 5, 0]),
                   ("해외 +15", [0, 15, 0, 0])]:
    print(f"연합형 {label}: {pct(adjust(union, adj, [0, 1, 2, 3]))}")

def slack(z, c, usd):
    w = z["w"]
    return [z["r"] * 100 - c[1], c[2] - z["v"] * 100, z["mdd"] * 100 - c[3],
            c[4] - (w[0] + w[1]) * 100, None if usd else c[5] - w[1] * 100,
            w[3] * 100 - c[6]]

z, c = V["dyn9"]["z"], V["dyn9"]["c"]
names = ["수익", "변동성", "낙폭", "주식", "해외", "현금"]
for k, usd in enumerate((False, True)):
    got = slack(z, c, usd)
    ok = all(a == b or abs(a - b) < 1e-9 for a, b in zip(got, V["dyn9"]["slack"][k]))
    text = " ".join(f"{n} {'–' if v is None else format(v, '+.1f')}" for n, v in zip(names, got))
    print(("달러" if usd else "원화"), text, "일치", ok)
