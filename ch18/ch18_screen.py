"""사이트의 liabProj·pvFrom 을 부르고, 실제 표본으로 적립비율 띠를 다시 만든다."""
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch18/out/ 출력을 읽는다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]) / "src"
V = json.loads((ROOT / "vectors.json").read_text(encoding="utf-8"))["plus11"]
JS = r"""
const fs=require('fs'),L=fs.readFileSync(process.argv[1],'utf8').split(/\r?\n/);
function pick(n){const i=L.findIndex(l=>l.startsWith('  function '+n+'('));let j=i;
 if(!/\}$/.test(L[i]))while(L[j]!=='  }')j++;return L.slice(i,j+1).join('\n');}
const F=new Function(['pmtOf','liabProj','pvFrom'].map(pick).join('\n')+
 ';return {liabProj,pvFrom}')();
const z=F.liabProj(JSON.parse(process.argv[2]));
console.log(JSON.stringify([z,[0,1,2,3,4,5,6,7,8,9,10].map(t=>F.pvFrom(z.net,3.5,t)),
 [2.5,3,3.5,4,4.5].map(d=>F.pvFrom(z.net,d,0))]));
"""
out = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, str(ROOT / "app" / "fr.js"),
                      json.dumps(V["li"])], capture_output=True, text=True, check=True)
z, Lt, by_rate = json.loads(out.stdout)
print(f"지금 자산 {z['A0']:.1f}억 · 10년 지급 {sum(z['out'][1:11]):.1f}억 · "
      f"1년 뒤 지급 {z['out'][1]:.1f}억")
print("시험 벡터와 최대 차이:",
      f"{max(abs(a - b) for a, b in zip(z['out'][:11], V['liab']['out10'])):.1e}")
for d, L0 in zip((2.5, 3, 3.5, 4, 4.5), by_rate):
    print(f"할인율 {d}%: 부채 {L0:7.1f}억  적립비율 {z['A0'] / L0:6.1%}")

R = json.loads((ROOT / "data" / "data.json").read_text(encoding="utf-8"))["panel"]["krw"]["r"]
w, cost = [0.2, 0.2, 0.5, 0.1], 24 / 10000 / 12
g = [sum(w[a] * r[a] for a in range(4)) - cost for r in R]
H, ends = 10, []
for start in range(0, len(g) - 12 * H + 1):
    A = z["A0"]
    for y in range(1, H + 1):
        grow = 1.0
        for m in range(12):
            grow *= 1 + g[start + 12 * (y - 1) + m]
        A = A * grow + z["contrib"][y] - z["out"][y]
    ends.append(A / Lt[H])


def q(xs, p):
    s = sorted(xs)
    pos = (len(s) - 1) * p
    lo = int(pos)
    return s[lo] + (s[min(len(s) - 1, lo + 1)] - s[lo]) * (pos - lo)


under = sum(x < 1 for x in ends) / len(ends)
print(f"시작 달 {len(ends)}개 · 10년 뒤 중위 {q(ends, 0.5):.1%} · 하위 10% "
      f"{q(ends, 0.1):.1%} · 100% 미만 {under:.0%}")
