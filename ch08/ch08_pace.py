"""약정 모형을 빈티지 표로 다시 쓰고 약정률을 바꿔 본다."""
import json, os, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT 가 없다. chNN/out/ 의 출력을 읽는다.")
    sys.exit(2)
SRC = Path(os.environ["AIPORT_ROOT"]) / "src"
VEC = json.loads((SRC / "vectors.json").read_text("utf-8"))["plus2"]["pace"]

def vintage(size, life=10, bow=2.5, growth=0.10, years=15):
    """약정 size 한 건의 나이별 (납입, 분배, 평가액, 미납)."""
    left, nav, rows = size, 0.0, []
    for age in range(1, years + 1):
        rate = 0.25 if age == 1 else 0.333 if age == 2 else 0.5 if age <= 10 else 1.0
        call = rate * left if age <= life else 0.0
        left -= call
        grown = nav * (1 + growth)
        dist = grown * min(1.0, (age / life) ** bow)
        nav = grown + call - dist
        rows.append((call, dist, nav, left))
    return rows

def pace(cmt, total=0.05, old=0.10, cap=0.15, years=15):
    unit, A, books, out = vintage(1.0), 1.0, [], []
    for y in range(1, years + 1):
        books.append(cmt * A)                   # 해마다 그해 기금 크기 기준 약정
        nav = sum(c * unit[y - 1 - k][2] for k, c in enumerate(books))
        unf = sum(c * unit[y - 1 - k][3] for k, c in enumerate(books))
        nav += old * 1.10 ** y * max(0.0, 1 - y / 10)
        A *= 1 + total
        out.append((nav / A, unf / A))
    first = next((y for y, (s, _) in enumerate(out, 1) if s > cap), None)
    return out, first

print("한 건(약정 100)의 나이별 흐름")
for age, (c, d, n, l) in enumerate(vintage(100.0)[:10], 1):
    print(f"  {age:2d}년  납입 {c:5.1f}  분배 {d:5.1f}  평가액 {n:5.1f}  미납 {l:5.1f}")
out, first = pace(0.04)
print(f"4% 약정: 15년 {out[-1][0]:.2%}  최고 {max(s for s, _ in out):.2%}  "
      f"상한 초과 {first}년차  미납 {out[-1][1]:.2%}")
print(f"비중+미납 최고 {max(s + u for s, u in out):.2%}")
print(f"vectors.json 과 15년 비중 차이 {abs(out[-1][0] - VEC['share_end']):.1e}")
print("약정률  15년 비중  최고 비중  비중+미납 최고  상한 초과")
for c in (0.02, 0.025, 0.03, 0.035, 0.04, 0.05):
    out, first = pace(c)
    print(f"{c:5.1%}  {out[-1][0]:8.1%}  {max(s for s, _ in out):8.1%}  "
          f"{max(s + u for s, u in out):13.1%}  {first or '없음'}")
