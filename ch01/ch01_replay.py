"""실제 자료로 업무 지도 칸의 숫자를 다시 내고 화면·시험 벡터와 맞춘다."""
import json
import os
import re
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch01/out/ 출력을 읽는다")
    sys.exit(2)
root = Path(root)
data = json.loads((root / "src/data/data.json").read_text(encoding="utf-8"))
vec = json.loads((root / "src/vectors.json").read_text(encoding="utf-8"))
js = (root / "src/app/fr.js").read_text(encoding="utf-8")

panel = data["panel"]["krw"]
w = [0.2, 0.2, 0.5, 0.1]
hold, nav, bm, rebal = w[:], [], [], []
u = b = 1.0
for i, r in enumerate(panel["r"]):
    gross = sum(hold[a] * (1 + r[a]) for a in range(4))
    hold = [hold[a] * (1 + r[a]) / gross for a in range(4)]
    u *= gross * (1 - 0.0024 / 12)          # 연 24bp 를 매달 뺀다
    b *= 1 + sum(w[a] * r[a] for a in range(4))
    if max(abs(hold[a] - w[a]) for a in range(4)) > 0.05:
        rebal.append(i)
        hold = w[:]
    nav.append(u)
    bm.append(b)


def month(i):
    y, m = map(int, panel["start"].split("-"))
    k = y * 12 + m - 1 + i
    return f"{k // 12}-{k % 12 + 1:02d}"


gap = (nav[-1] / nav[-13]) - (bm[-1] / bm[-13])
case = vec["cases"][0]
print("표본", panel["start"], "~", panel["end"], panel["n"], "개월")
print("재조정", len(rebal), "회, 마지막", month(rebal[-1]))
print(f"1년 BM 대비 {gap * 100:+.1f}%p, 누적(시작=100) {nav[-1] * 100:.1f}")
print("시험 벡터와 같은가:", len(rebal) == case["reb"],
      abs(nav[-1] / case["nav_end"] - 1) < 1e-9)
print("2026-08 종합 단계 번호:", case["comp"]["2026-08"]["c"], "(2 = 경고)")

# 위탁 점검 두 줄: 화면 코드에 있는 예시 운용사 세 곳과 기준값
mgrs = json.loads(re.search(r"mgr: (\[\[.*?\]\]),", js).group(1))
th = json.loads(re.search(r"mth: (\[.*?\])", js).group(1))
for m in mgrs:
    ok = [m[2] >= th[0], m[3] <= th[1], m[4] <= th[2],
          m[5] >= th[3], m[6] >= th[4], bool(m[7])]
    print(m[0], "미충족", ok.count(False), "개")

items = data["status"]["items"]
print("제도 항목", len(items), "개, 추진",
      sum(x["s"] == "추진" for x in items), "건")
html = (root / "site/fundretirement/index.html").read_text(encoding="utf-8")
print("화면(panel) 수:", len(re.findall(r'class="panel" id="p-', html)))
