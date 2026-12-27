"""사이트의 부채 현금흐름으로 LDI 화면과 곡선 충격 화면의 숫자를 다시 만든다."""
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch19/out/ 출력을 읽는다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]) / "src"
V = json.loads((ROOT / "vectors.json").read_text(encoding="utf-8"))["plus11"]
JS = r"""
const fs=require('fs'),L=fs.readFileSync(process.argv[1],'utf8').split(/\r?\n/);
function pick(n){const i=L.findIndex(l=>l.startsWith('  function '+n+'('));let j=i;
 if(!/\}$/.test(L[i]))while(L[j]!=='  }')j++;return L.slice(i,j+1).join('\n');}
const F=new Function(['pmtOf','liabProj','pvFrom','durOf','bondLoss','curveShock']
 .map(pick).join('\n')+';return {liabProj,pvFrom,durOf,bondLoss,curveShock}')();
const z=F.liabProj(JSON.parse(process.argv[2]));
const b=[0,0,0];for(let u=1;u<z.net.length;u++){const pv=z.net[u]/1.035**u;
 b[u<=3?0:u<=10?1:2]+=-u/1.035*pv;}
const rows=[0,1,2,3].map(k=>{const dy=F.curveShock(k,50);let dA=0,dL=0;
 [[2,.3],[5,.4],[12,.3]].forEach(([D,w],q)=>{
  dA+=z.A0*.5*w*F.bondLoss(D,D*D/10,dy[q]);dL+=b[q]*dy[q];});return [dA,dL,dA-dL];});
console.log(JSON.stringify([z.A0,F.pvFrom(z.net,3.5,0),F.durOf(z.net,3.5),b,rows]));
"""
out = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, str(ROOT / "app" / "fr.js"),
                      json.dumps(V["li"])], capture_output=True, text=True, check=True)
A, L, D, b, rows = json.loads(out.stdout)
print(f"자산 {A:.1f} · 부채 {L:.1f} · 듀레이션 {D:.2f}년 "
      f"(시험 벡터 {V['liab']['dur']:.2f}년)")
for wB, DB in ((0.5, 7), (0.5, 12), (0.7, 12), (0.7, 15)):
    hr, need = A * wB * DB / (L * D), 0.8 * L * D / (A * DB)
    up = -A * wB * DB * 0.01 + L * D * 0.01
    print(f"채권 {wB:.0%}·{DB:2d}년: 헤지 {hr:4.0%}  필요 비중 {need:4.0%}  "
          f"+100bp 잉여 {up:+6.1f}억")
print("칸별 부채 민감도(억):", [round(v) for v in b],
      f"· 합 {-sum(b):.0f} = 부채×듀레이션 {L * D:.0f}")
for name, (dA, dL, dS) in zip(("평행", "가팔라짐", "평탄화", "중기만"), rows):
    print(f"{name}: 자산 {dA:+6.1f}  부채 {dL:+6.1f}  잉여 {dS:+6.1f}")
