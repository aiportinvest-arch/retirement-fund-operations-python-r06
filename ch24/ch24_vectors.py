# 화면 대 파이썬 대조를 작게 다시 만든다: 사이트 함수(node)와 vectors.json 을 비교한다.
import json, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch24/out/ 출력을 읽는다"); sys.exit(2)
base = Path(root) / "src"
src = (base / "app" / "fr.js").read_text(encoding="utf-8")
V = json.load(open(base / "vectors.json", encoding="utf-8"))

def cut(name):
    i = src.index("  function %s(" % name); k = src.index("{", i); depth = 0
    for k in range(k, len(src)):
        depth += {"{": 1, "}": -1}.get(src[k], 0)
        if depth == 0:
            return src[i:k + 1]

def same(a, e, tol=1e-9):
    if isinstance(e, dict):
        return all(same(a.get(k), v, tol) for k, v in e.items())
    if isinstance(e, list):
        return len(a) == len(e) and all(same(x, y, tol) for x, y in zip(a, e))
    if isinstance(e, (int, float)) and not isinstance(e, bool):
        return a is not None and abs(a - e) <= tol * max(1, abs(e))
    return a == e

tr, pl = V["plus12"]["tr"], V["plus13"]
job = {"tcost": "%s.map(tcost)" % json.dumps(tr),
       "pme": "pmeDetail(%s,2012,%s).ks" % (json.dumps(pl["cf"]), json.dumps(pl["iy"])),
       "years": "perfYears(%s,%s,%s,3,2,27)"}
dates = ["%d-%02d" % (2001 + i // 12, i % 12 + 1) for i in range(40)]
d9 = V["dyn9"]
job["years"] = job["years"] % (json.dumps(d9["nav"]), json.dumps(d9["bm"]), json.dumps(dates))
code = "\n".join(cut(n) for n in ("irr", "pmeDetail", "tcost", "perfYears"))
code += "\nconsole.log(JSON.stringify({%s}))" % ",".join("%s:%s" % kv for kv in job.items())
out = subprocess.run([os.environ.get("NODE", "node"), "-"], input=code, text=True,
                     encoding="utf-8", capture_output=True, check=True).stdout
got = json.loads(out)

want = {"tcost": V["plus12"]["tcost"], "pme": pl["pme"]["ks"], "years": d9["yrs"]}
for k in want:
    print("%-6s 일치: %s" % (k, same(got[k], want[k])))
bent = json.loads(json.dumps(want["tcost"]))
bent[0]["tot"] += 1e-6
print("기대값을 1e-6 비틀면 일치:", same(got["tcost"], bent))
bent[0]["tot"] = want["tcost"][0]["tot"] * (1 + 1e-12)
print("기대값을 1e-12 비틀면 일치:", same(got["tcost"], bent))
print("벡터 묶음 %d개: %s …" % (len(V), ", ".join(list(V)[1:6])))
