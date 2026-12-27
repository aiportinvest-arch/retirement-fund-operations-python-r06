# 분배 순서와 KS-PME를 가상 입력으로 다시 쓰고, 사이트 함수(node)와 맞춘다.
import json, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch21/out/ 출력을 읽는다"); sys.exit(2)
src = (Path(root) / "src" / "app" / "fr.js").read_text(encoding="utf-8")

def water(C, G, M, M2, H, Ca, Cu):
    call = [0.3, 0.3, 0.25, 0.15] + [0] * 6
    dist = [0, 0, 0, 0.05, 0.1, 0.15, 0.2, 0.2, 0.15, 0.15]
    cap = owed = paid = 0.0
    T = [0.0] * 5                       # 원금, 우선수익, 따라잡기, LP 몫, GP 몫
    for y in range(10):
        fee = M * C if y < 5 else M2 * sum(call[:y + 1]) * C
        cap += call[y] * C + fee; paid += call[y] * C + fee; owed += cap * H
        d = dist[y] * C * G
        a = min(d, cap); cap -= a; d -= a
        b = min(d, owed); owed -= b; d -= b
        T[0] += a; T[1] += b
        seg = min(d, max(0, T[1] * Ca / (1 - Ca) - T[2]) / Cu)
        T[2] += seg * Cu; d -= seg
        T[3] += seg * (1 - Cu) + d * (1 - Ca); T[4] += d * Ca
    return T, (T[0] + T[1] + T[3]) / paid

def cut(name):                          # 함수 한 개를 소스에서 잘라 낸다
    i = src.index("  function %s(" % name); k = src.index("{", i); depth = 0
    for k in range(k, len(src)):
        depth += {"{": 1, "}": -1}.get(src[k], 0)
        if depth == 0:
            return src[i:k + 1]

cases = [dict(C=100, G=1.8, M=2, M2=1.5, H=8, Ca=20, Cu=100),
         dict(C=50, G=2.4, M=1.5, M2=1, H=6, Ca=25, Cu=50)]   # 가상 조건
cf = [[0, 40, 0, 0], [1, 30, 0, 0], [2, 0, 20, 0], [3, 0, 30, 45]]   # 가상 현금흐름
index = {2015: 1.00, 2016: 1.10, 2017: 1.21, 2018: 1.15}             # 가상 지수
code = "\n".join(cut(n) for n in ("irr", "pfFlows", "pfWater", "pmeDetail"))
code += "\nconst a=%s, cf=%s, ix=%s;" % (json.dumps(cases), json.dumps(cf), json.dumps(index))
code += "console.log(JSON.stringify([a.map(o=>pfWater(o)), pmeDetail(cf,2015,ix).ks]))"
out = subprocess.run([os.environ.get("NODE", "node"), "-"], input=code, text=True,
                     encoding="utf-8", capture_output=True, check=True).stdout
js_w, js_ks = json.loads(out)

for o, z in zip(cases, js_w):
    T, tv = water(o["C"], o["G"], *(o[k] / 100 for k in ("M", "M2", "H", "Ca", "Cu")))
    same = all(abs(x - y) < 1e-9 for x, y in zip(T, z["tiers"])) and abs(tv - z["tvN"]) < 1e-9
    print("약정 %d, 보수 전 %.1f배: %s" % (o["C"], o["G"], " · ".join("%.1f" % x for x in T)))
    print("  순 TVPI %.2f, 성과보수 %.1f, 사이트 함수와 일치 %s" % (tv, T[2] + T[4], same))

end = max(index)
num = sum((r[2] + (r[3] if r is cf[-1] else 0)) * index[end] / index[2015 + r[0]] for r in cf)
den = sum(r[1] * index[end] / index[2015 + r[0]] for r in cf)
tvpi = (sum(r[2] for r in cf) + cf[-1][3]) / sum(r[1] for r in cf)
print("분자 %.2f / 분모 %.2f → KS-PME %.4f (TVPI %.4f)" % (num, den, num / den, tvpi))
print("사이트 함수 KS-PME %.4f, 일치 %s" % (js_ks, abs(js_ks - num / den) < 1e-12))
