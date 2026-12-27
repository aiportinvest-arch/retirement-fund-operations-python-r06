"""실제 표본으로 유동성 화면의 숫자를 다시 만들고 사이트 함수 liqCase 와 맞춘다."""
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch17/out/ 출력을 읽는다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]) / "src"
p = json.loads((ROOT / "data" / "data.json").read_text(encoding="utf-8"))["panel"]["krw"]
R = p["r"]
ym = [f"{int(p['start'][:4]) + (int(p['start'][5:]) - 1 + t) // 12}-"
      f"{(int(p['start'][5:]) - 1 + t) % 12 + 1:02d}" for t in range(p["n"])]

shock, when = [], []
for a in range(3):                       # 자산마다 가장 나빴던 12개월
    worst, end = 0.0, None
    for e in range(11, p["n"]):
        c = 1.0
        for t in range(e - 11, e + 1):
            c *= 1 + R[t][a]
        if c - 1 < worst:
            worst, end = c - 1, ym[e]
    shock.append(worst)
    when.append(end)
shock.append(0.0)
for name, s, e in zip(("국내 주식", "해외 주식", "채권"), shock, when):
    print(f"{name}: 최악 12개월 {s:.1%} (끝 달 {e})")

target, h = [0.2, 0.2, 0.5, 0.1], [0.2, 0.2, 0.5, 0.1]
for r in R:                              # 5%p 범위를 벗어나면 되돌린다
    g = sum(h[a] * (1 + r[a]) for a in range(4))
    held = [h[a] * (1 + r[a]) / g for a in range(4)]
    h = held[:]
    if max(abs(h[a] - target[a]) for a in range(4)) > 0.05:
        h = target[:]
print("마지막 달 비중:", [round(x, 4) for x in held])

JS = r"""
const fs=require('fs'),L=fs.readFileSync(process.argv[1],'utf8').split(/\r?\n/);
const i=L.findIndex(l=>l.startsWith('  function liqCase('));let j=i;
while(L[j]!=='  }')j++;
const liq=new Function(L.slice(i,j+1).join('\n')+';return liqCase')();
const [w,sh]=JSON.parse(process.argv[2]),z=liq('krw',w,0.1,sh,0.5,0.1);
let br=null;
for(let r=0;r<=60;r++)if(br===null&&liq('krw',w,0.1,sh,0.5,r/100).altShare>0.15)br=r;
console.log(JSON.stringify([z,br]));
"""
out = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, str(ROOT / "app" / "fr.js"),
                      json.dumps([held, shock])], capture_output=True, text=True, check=True)
z, br = json.loads(out.stdout)
print(f"충격 뒤 평가 {z['tot'] - 1:.1%} · 환매액(5000억 기준) {z['R'] * 5000:.0f}억")
print(f"대체 비중 {z['altBefore']:.1%} → {z['altShare']:.1%} · 상한 넘는 환매율 {br}%")
