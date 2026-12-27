"""10장: 성향 네 값을 제약 여섯 개로 바꾸는 식과 허용 범위(입력은 예시)."""
import json, os, sys
from pathlib import Path

ROOT = os.environ.get("AIPORT_ROOT")
if not ROOT:
    print("사이트 소스가 없으면 ch10/out/ 출력을 읽는다"); sys.exit(2)
V = json.load(open(Path(ROOT) / "src" / "vectors.json", encoding="utf-8"))["plus9"]

def cons(risk, horizon, liq, target):
    return {"vol": 3 + risk * 2.5,
            "eq": min(85, 15 + horizon * 2 + (risk - 3) * 10),
            "fx": min(45, 10 + risk * 7),
            "cash": liq,
            "mdd": -(4 + risk * 5),
            "tgt": target}

same = [cons(*p) == k for p, k in zip(V["ktp"], V["kt"])]
print(f"시험 벡터 {sum(same)}/{len(same)}개 일치")

print("\n위험허용(20년, 유동성 5%) | 변동성 | 주식 | 해외 | 낙폭")
for risk in range(1, 6):
    c = cons(risk, 20, 5, 0)
    print(f"{risk} | {c['vol']:>5.1f}% | {c['eq']:>3}% | {c['fx']:>3}% | {c['mdd']}%")

print("\n투자기간(위험허용 3) | 주식 상한")
for hz in (5, 10, 20, 30, 35, 40):
    print(f"{hz:>2}년 | {cons(3, hz, 5, 0)['eq']}%")

print("\n슬라이더 최솟값(위험허용 1, 3년) → 주식 상한",
      cons(1, 3, 5, 0)["eq"], "%, 0년을 넣으면",
      cons(1, 0, 5, 0)["eq"], "%")

def band(w_pct):
    return max(2, int(w_pct * 0.2 + 0.5))          # 사이트의 Math.round 와 같은 반올림

print("\n권고 비중 | 허용범위 | 하한~상한 | 상대 폭")
for w in (5, 10, 20, 35, 40, 55):
    b = band(w)
    print(f"{w:>3}% | ±{b}%p | {max(0, w - b)}~{min(100, w + b)}% | {b / w:.0%}")
