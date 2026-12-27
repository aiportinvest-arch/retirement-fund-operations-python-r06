"""11장: 연합형 배분과 고친 배분의 성과, 다기관 세 곳의 최적 비중과 여유를 실제 표본으로 낸다."""
import json, math, os, subprocess, sys
from pathlib import Path

ROOT = os.environ.get("AIPORT_ROOT")
if not ROOT:
    print("사이트 소스가 없으면 ch11/out/ 출력을 읽는다"); sys.exit(2)
SRC = Path(ROOT) / "src"
R = [r[:4] for r in json.load(open(SRC / "data" / "data.json", encoding="utf-8"))["panel"]["krw"]["r"]]

def stats(w):                                      # 월 평균×12, 표본 표준편차×√12, 낙폭
    g = [sum(x * y for x, y in zip(w, r)) for r in R]
    m = sum(g) / len(g)
    vol = math.sqrt(sum((x - m) ** 2 for x in g) / (len(g) - 1) * 12)
    u = peak = 1.0; dd = 0.0
    for x in g:
        u *= 1 + x; peak = max(peak, u); dd = min(dd, u / peak - 1)
    return m * 12, vol, dd

base = [.35, .20, .35, .10]
raw = [.35, .20, .40, .10]                         # 채권만 +5%p
adj = [x / sum(raw) for x in raw]

JS = r"""
const fs=require('fs'),src=fs.readFileSync(process.env.FRJS,'utf8');
function grab(n){const i=src.indexOf('function '+n+'(');let j=src.indexOf('{',i),d=0;
 for(;j<src.length;j++){if(src[j]=='{')d++;else if(src[j]=='}'&&--d==0)break}return src.slice(i,j+1)}
const D=JSON.parse(fs.readFileSync(process.env.DATA)).panel;var P={krw:D.krw};const n=D.krw.n;
eval(['mean','AIDX','assetRets','covMat','riskContrib','frontierGrid','toFull','mixRets','mddOfW','optClient','kpStats','clSlack'].map(grab).join('\n'));
const G=frontierGrid('krw',0,n-1,5);
const cl=[["A",4,5,-10,30,15,10],["B",5.5,8,-18,50,25,5],["C",7,12,-30,75,40,0]];
console.log(JSON.stringify({s:kpStats('krw',[.35/1.05,.2/1.05,.4/1.05,.1/1.05],0,n-1),
 cl:cl.map(c=>{const z=optClient('krw',c,0,n-1,G);return {n:c[0],w:z.w,r:z.r,v:z.v,m:z.mdd,k:z.n,s:clSlack(z,c,false)}})}));
"""
env = dict(os.environ, FRJS=str(SRC / "app" / "fr.js"), DATA=str(SRC / "data" / "data.json"))
site = json.loads(subprocess.run([os.environ.get("NODE", "node")], input=JS, env=env, check=True,
                                 capture_output=True, text=True, encoding="utf-8").stdout)

for label, w in (("권고", base), ("채권+5", adj)):
    r, v, d = stats(w)
    print(f"{label}: 연 {r:.2%} 변동성 {v:.2%} 낙폭 {d:.2%}")
r, v, d = stats(adj)
print("사이트 kpStats 와 일치:", all(abs(a - b) < 1e-12 for a, b in
      zip((r, v, d), (site["s"]["r"], site["s"]["v"], site["s"]["mdd"]))))

over = [.35, .35, .35, .10]                        # 해외 +15%p 뒤 정규화
w = [x / sum(over) for x in over]
r, v, d = stats(w)
print(f"해외+15: 연 {r:.2%} 변동성 {v:.2%} 낙폭 {d:.2%}")
checks = [("변동성≤10.5", v <= .105), ("낙폭≥-19", d >= -.19),
          ("주식≤55", w[0] + w[1] <= .55), ("해외≤31", w[1] <= .31),
          ("현금≥7", w[3] >= .07)]
print("  " + " · ".join(f"{n} {'안' if ok else '넘음'}" for n, ok in checks))

print("\n기관 | 비중(국내·해외·채권·현금) | 연 | 후보 수 | 여유 0~5%p 칸 수")
for c in site["cl"]:
    tight = sum(1 for x in c["s"][1:] if x < 5 - 1e-9)
    print(f"{c['n']} | {[round(x * 100) for x in c['w']]} | {c['r']:.1%} | {c['k']} | {tight}")
    print("   여유(%p) " + " ".join(f"{x:+.2f}" for x in c["s"]))
