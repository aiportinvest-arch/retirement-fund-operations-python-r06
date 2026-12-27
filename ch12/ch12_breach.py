"""12장: 공공기관형 권고 배분을 운용했다 치고 12개월 변동성·낙폭이 한도를 넘는 달을 센다."""
import json, math, os, subprocess, sys
from pathlib import Path

ROOT = os.environ.get("AIPORT_ROOT")
if not ROOT:
    print("사이트 소스가 없으면 ch12/out/ 출력을 읽는다"); sys.exit(2)
SRC = Path(ROOT) / "src"
P = json.load(open(SRC / "data" / "data.json", encoding="utf-8"))["panel"]["krw"]
R = [r[:4] for r in P["r"]]
I0810 = (2008 - 2001) * 12 + 9                     # 2001-01 부터 센 2008-10

def nav_of(w, band=0.05, cost_bp=24):
    h, u, nav = w[:], 1.0, []
    for r in R:
        gross = sum(x * (1 + y) for x, y in zip(h, r))
        h = [x * (1 + y) / gross for x, y in zip(h, r)]
        u *= gross * (1 - cost_bp / 10000 / 12)
        if max(abs(a - b) for a, b in zip(h, w)) > band: h = w[:]
        nav.append(u)
    return nav

def vol(nav, j, m=12):
    x = [nav[t] / (nav[t - 1] if t else 1) - 1 for t in range(j - m + 1, j + 1)]
    mean = sum(x) / m
    return math.sqrt(sum((v - mean) ** 2 for v in x) / (m - 1) * 12)

def draw(nav, j):
    return nav[j] / max([1.0] + nav[:j + 1]) - 1

def breaches(nav, m=12, end=None):
    cnt = [(vol(nav, t, m) > .08) + (draw(nav, t) < -.14) for t in range(m, end or len(nav))]
    return sum(c > 0 for c in cnt), sum(c == 2 for c in cnt), len(cnt)

now, then = [.25, .10, .45, .20], [.30, 0.0, .55, .15]     # 2026-08 / 2008-10 에 고른 비중
for label, w in (("2026-08 까지로 고른 배분", now), ("2008-10 까지로 고른 배분", then)):
    nav = nav_of(w); j = len(nav) - 1
    any_, both, n = breaches(nav)
    print(f"{label}: 전 구간 넘은 달 {any_}/{n}(둘 다 {both}) · 2008-10 변동성 {vol(nav, I0810):.1%} 낙폭 {draw(nav, I0810):.1%}")
nav = nav_of(now); j = len(nav) - 1
print(f"2026-08: 12개월 변동성 {vol(nav, j):.1%}, 낙폭 {draw(nav, j):.1%}")
print("2008-10 까지만 세면: %d/%d" % (breaches(nav, end=I0810 + 1)[0], breaches(nav, end=I0810 + 1)[2]))
for m in (6, 12, 36):
    a, b, n = breaches(nav, m)
    print(f"창 {m:>2}개월: 넘은 달 {a}/{n} ({a / n:.0%})")

JS = r"""
const fs=require('fs'),src=fs.readFileSync(process.env.FRJS,'utf8');
function grab(n){const i=src.indexOf('function '+n+'(');let j=src.indexOf('{',i),d=0;
 for(;j<src.length;j++){if(src[j]=='{')d++;else if(src[j]=='}'&&--d==0)break}return src.slice(i,j+1)}
const D=JSON.parse(fs.readFileSync(process.env.DATA)).panel;var S={wd:{y:0,pct:0}},USDOFF=-1;
const dates=[];for(let i=0;i<D.krw.n;i++)dates.push(2001+Math.floor(i/12)+'-'+String(i%12+1).padStart(2,'0'));
var P={krw:Object.assign({dates},D.krw)};
eval(['normW','simulate','volAt'].map(grab).join('\n'));
const s=simulate('krw',{w:[25,10,45,20],band:5,rule:'band',cost:24},0,{nowd:true});
console.log(volAt(s.nav,s.L-1,12), s.nav[s.L-1]);
"""
env = dict(os.environ, FRJS=str(SRC / "app" / "fr.js"), DATA=str(SRC / "data" / "data.json"))
out = subprocess.run([os.environ.get("NODE", "node")], input=JS, env=env, check=True,
                     capture_output=True, text=True, encoding="utf-8").stdout.split()
print("사이트 함수와 일치:", abs(float(out[0]) - vol(nav, j)) < 1e-12 and abs(float(out[1]) - nav[j]) < 1e-9)
