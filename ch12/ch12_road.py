"""12장: 로드맵 자동 체크 사전과 한도 점검 세 줄(상태 값은 예시)."""
import json, os, sys
from pathlib import Path

ROOT = os.environ.get("AIPORT_ROOT")
if not ROOT:
    print("사이트 소스가 없으면 ch12/out/ 출력을 읽는다"); sys.exit(2)
V = json.load(open(Path(ROOT) / "src" / "vectors.json", encoding="utf-8"))["dyn3"]

def auto(age=False, w=False, ver=0, mgr=False, crisis=False, kinds=(), dmh=0, seal=False):
    k = lambda name: name in kinds
    return {"0:0": age, "0:2": w or ver > 0, "0:3": ver > 0, "1:0": mgr,
            "2:1": crisis or k("위기 단계"), "2:2": k("위탁 점검") or k("위탁 감시"),
            "3:0": k("위원회"), "3:1": k("공시"), "3:2": ver >= 2 or dmh > 0, "3:3": seal}

def on(d):
    return [key for key, value in d.items() if value]

for n, (state, want) in enumerate(zip(V["st"], V["auto"]), 1):
    got = auto(**state)
    print(f"상태 {n}: {len(on(got))}/10 {on(got)} 일치 {got == want}")

print("\n처음 연 화면(후보 한 곳이 모두 충족):", on(auto(mgr=True)))
print("비중 그대로 봉인 한 번 뒤:        ", on(auto(mgr=True, ver=1)))
print("두 번째 봉인판까지:              ", on(auto(mgr=True, ver=2)))
print("기록부에 '위원회' 한 줄:          ", on(auto(mgr=True, ver=1, kinds=("위원회",))))

def check(vol, dd, stage, vol_cap=8.0, mdd_cap=-14.0):
    return (vol > vol_cap, dd < mdd_cap, stage >= 2)

print("\n변동성·낙폭·단계 → 넘음(변동성, 낙폭, 단계) · 띠")
for case in [(17.1, -5.8, 2), (7.5, -5.0, 0), (6.0, -16.0, 1), (12.0, -15.0, 3), (8.0, -14.0, 1)]:
    over = check(*case)
    band = ["없음", "주황", "빨강"][over[0] + over[1]]       # 단계는 띠에 안 들어간다
    print(case, "→", over, band)
