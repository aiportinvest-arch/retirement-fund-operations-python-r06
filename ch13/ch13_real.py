"""화면과 같은 기관 3곳 최적화를 실제 표본으로 다시 계산하고 사이트 함수(node)와 맞춘다."""
import json, math, os, subprocess, sys
from pathlib import Path

ROOT = Path(os.environ.get("AIPORT_ROOT", ""))
FR, DATA = ROOT / "src" / "app" / "fr.js", ROOT / "src" / "data" / "data.json"
if not FR.is_file() or not DATA.is_file():
    print("사이트 소스가 없으면 chNN/out/ 출력을 읽는다")
    sys.exit(2)
P = json.loads(DATA.read_text(encoding="utf-8"))["panel"]["krw"]
R, N = P["r"], P["n"]
CL = {"A": (4, 5, -10, 30, 15, 10), "B": (5.5, 8, -18, 50, 25, 5), "C": (7, 12, -30, 75, 40, 0)}


def best(c, step=5):                                  # c = 목표, 변동성, 낙폭, 주식, 해외, 현금
    mu = [sum(r[a] for r in R) / N for a in range(4)]
    cov = [[sum((r[a] - mu[a]) * (r[b] - mu[b]) for r in R) / (N - 1) for b in range(4)] for a in range(4)]
    u, out = 100 // step, []
    for i in range(u + 1):
        for j in range(u + 1 - i):
            for k in range(u + 1 - i - j):
                w = [x * step / 100 for x in (i, j, k, u - i - j - k)]
                v = math.sqrt(sum(w[a] * cov[a][b] * w[b] for a in range(4) for b in range(4)) * 12)
                if (v * 100 <= c[1] + 1e-9 and (w[0] + w[1]) * 100 <= c[3] + 1e-9
                        and w[1] * 100 <= c[4] + 1e-9 and w[3] * 100 >= c[5] - 1e-9):
                    out.append((12 * sum(w[a] * mu[a] for a in range(4)), v, w))
    for ret, v, w in sorted(out, key=lambda o: -o[0])[:300]:
        nav = peak = 1.0
        mdd = 0.0
        for r in R:
            nav *= 1 + sum(w[a] * r[a] for a in range(4))
            peak = max(peak, nav)
            mdd = min(mdd, nav / peak - 1)
        if mdd * 100 >= c[2] - 1e-9:
            return len(out), [round(x * 100) for x in w], ret, v, mdd


JS = r"""
const fs=require('fs'), src=fs.readFileSync(process.argv[2],'utf8'), D=JSON.parse(fs.readFileSync(process.argv[3]));
function grab(n){let i=src.indexOf('function '+n+'('), d=0, j=src.indexOf('{',i);
  for(;;j++){if(src[j]=='{')d++; if(src[j]=='}'&&!--d)break;} return src.slice(i,j+1);}
eval(['mean','assetRets','covMat','riskContrib','AIDX','toFull','frontierGrid','mixRets','mddOfW','optClient'].map(grab).join('\n'));
var P=D.panel, n=P.krw.n, G=frontierGrid('krw',0,n-1,5), out={};
for (const [k,c] of Object.entries(JSON.parse(process.argv[4]))) { const z=optClient('krw',[k].concat(c),0,n-1,G); out[k]=[z.n,z.w,z.r,z.v,z.mdd]; }
console.log(JSON.stringify(out));
"""
node = subprocess.run([os.environ.get("NODE", "node"), "-", str(FR), str(DATA), json.dumps(CL)],
                      input=JS, capture_output=True, text=True, encoding="utf-8", check=True)
site = json.loads(node.stdout)
print(f"표본 {P['start']}~{P['end']} {N}개월")
for k, c in CL.items():
    n, w, ret, v, mdd = best(c)
    s = site[k]
    same = n == s[0] and w == [round(x * 100) for x in s[1]] and max(abs(ret - s[2]), abs(v - s[3]), abs(mdd - s[4])) < 1e-12
    print(f"{k}: 후보 {n} · 비중 {w} · {ret:.1%} / {v:.1%} / {mdd:.1%} · 사이트 함수와 {'일치' if same else '불일치'}")
for label, pos in (("주식 상한", 3), ("해외 주식 상한", 4)):
    print(f"{label}을 10%p 올릴 때")
    for k, c in CL.items():
        n, w, ret, v, mdd = best(c[:pos] + (c[pos] + 10,) + c[pos + 1:])
        print(f"  {k}: 비중 {w} · 연 평균 {ret:.2%} (후보 {n})")
print("자산군 연 평균 / 연 변동성")
for a, name in enumerate(["국내 주식", "해외 주식", "국내 채권", "현금성"]):
    m = sum(r[a] for r in R) / N
    sd = math.sqrt(sum((r[a] - m) ** 2 for r in R) / (N - 1) * 12)
    print(f"  {name}: {m * 12:.2%} / {sd:.2%}")
