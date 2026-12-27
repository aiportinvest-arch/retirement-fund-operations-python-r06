"""10장: 5%p 눈금 조합에서 제약을 지키며 연 평균이 가장 높은 배분을 실제 원화 표본으로 찾는다."""
import json, math, os, subprocess, sys
from pathlib import Path

ROOT = os.environ.get("AIPORT_ROOT")
if not ROOT:
    print("사이트 소스가 없으면 ch10/out/ 출력을 읽는다"); sys.exit(2)
SRC = Path(ROOT) / "src"
R = [r[:4] for r in json.load(open(SRC / "data" / "data.json", encoding="utf-8"))["panel"]["krw"]["r"]]
T = len(R)
mu = [sum(r[a] for r in R) / T for a in range(4)]
C = [[sum((r[a] - mu[a]) * (r[b] - mu[b]) for r in R) / (T - 1)
      for b in range(4)] for a in range(4)]

def grid(step):
    n = 100 // step
    for i in range(n + 1):
        for j in range(n + 1 - i):
            for k in range(n + 1 - i - j):
                yield [x * step / 100 for x in (i, j, k, n - i - j - k)]

def mdd(w):
    u = peak = 1.0; worst = 0.0
    for r in R:
        u *= 1 + sum(x * y for x, y in zip(w, r)); peak = max(peak, u)
        worst = min(worst, u / peak - 1)
    return worst

def best(vol, eq, fx, cash, dd, step=5):
    ok = []
    for w in grid(step):
        v = math.sqrt(12 * sum(w[a] * C[a][b] * w[b] for a in range(4) for b in range(4)))
        if (v * 100 <= vol + 1e-9 and (w[0] + w[1]) * 100 <= eq + 1e-9
                and w[1] * 100 <= fx + 1e-9 and w[3] * 100 >= cash - 1e-9):
            ok.append((12 * sum(x * y for x, y in zip(w, mu)), v, w))
    ok.sort(key=lambda o: -o[0])
    for rank, (ret, v, w) in enumerate(ok, 1):
        if mdd(w) * 100 >= dd - 1e-9:
            return w, ret, v, mdd(w), len(ok), rank
    return None

JS = r"""
const fs=require('fs'),src=fs.readFileSync(process.env.FRJS,'utf8');
function grab(n){const i=src.indexOf('function '+n+'(');let j=src.indexOf('{',i),d=0;
 for(;j<src.length;j++){if(src[j]=='{')d++;else if(src[j]=='}'&&--d==0)break}return src.slice(i,j+1)}
const D=JSON.parse(fs.readFileSync(process.env.DATA)).panel;var P={krw:D.krw};
eval(['mean','AIDX','assetRets','covMat','riskContrib','frontierGrid','toFull','mixRets','mddOfW','optClient'].map(grab).join('\n'));
const n=D.krw.n,G=frontierGrid('krw',0,n-1,5);
const z=optClient('krw',['',5.5,10.5,-19,55,31,5],0,n-1,G);console.log(JSON.stringify(z.w.concat([z.r,z.v,z.mdd])));
"""
env = dict(os.environ, FRJS=str(SRC / "app" / "fr.js"), DATA=str(SRC / "data" / "data.json"))
out = subprocess.run([os.environ.get("NODE", "node")], input=JS, env=env,
                     capture_output=True, text=True, encoding="utf-8", check=True).stdout
site = json.loads(out)

w, ret, v, dd, n_ok, rank = best(10.5, 55, 31, 5, -19)
print("전체 조합:", sum(1 for _ in grid(5)), "· 네 제약 통과:", n_ok, "· 낙폭까지 통과한 순위:", rank)
print("파이썬 비중", [round(x * 100) for x in w], f"연 {ret:.2%} 변동성 {v:.2%} 낙폭 {dd:.2%}")
print("사이트 비중", [round(x * 100) for x in site[:4]], "연 {:.2%} 변동성 {:.2%} 낙폭 {:.2%}".format(*site[4:]))
u = 1.0
for r in R:
    u *= 1 + sum(a * b for a, b in zip([.35, .2, .4, .05], r))
print(f"복리 연수익률 {u ** (12 / T) - 1:.2%} (산술 연 평균 {ret:.2%})")
for step in (10, 5):
    w, ret, v, dd, *_ = best(10.5, 55, 31, 5, -19, step)
    print(f"눈금 {step:>2}%p: {[round(x * 100) for x in w]} 연 {ret:.2%}")
print("\n한도를 하나씩 바꿔 보기 (국내주식·해외주식·채권·현금)")
for label, args in [("변동성 9.5%", (9.5, 55, 31, 5, -19)), ("낙폭 -15%", (10.5, 55, 31, 5, -15)),
                    ("주식 상한 45%", (10.5, 45, 31, 5, -19)), ("해외 상한 45%", (10.5, 55, 45, 5, -19))]:
    w, ret, v, dd, *_ = best(*args)
    print(f"{label}: {[round(x * 100) for x in w]} 연 {ret:.2%} 낙폭 {dd:.1%}")
