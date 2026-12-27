"""사이트 함수로 연금화·인출·가입자 이동 화면의 숫자를 다시 만든다."""
import json
import os
import subprocess
import sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("사이트 소스가 없으면 ch20/out/ 출력을 읽는다")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]) / "src"
JS = r"""
const fs=require('fs'),path=require('path'),root=process.argv[1];
const L=fs.readFileSync(path.join(root,'app','fr.js'),'utf8').split(/\r?\n/);
const rd=f=>JSON.parse(fs.readFileSync(path.join(root,f),'utf8'));
function pick(n){const i=L.findIndex(l=>l.startsWith('  function '+n+'('));let j=i;
 if(!/\}$/.test(L[i].replace(/\s*\/\/.*$/,'')))while(L[j]!=='  }')j++;
 return L.slice(i,j+1).join('\n');}
const names=['clamp','pmtOf','liabProj','survG','lifeFactor','annCmp','guardPath',
 'conPlan','mrand','drawPaths','pool12','qtl'];
const F=new Function(names.map(pick).join('\n')+';return {'+names+'}')();
const V=rd('vectors.json').plus11,R=rd('data/data.json').panel.krw.r;
const a=F.annCmp(20000,.03,20,60,88,.05,.04);
const con=F.conPlan({age:30,ret:60,wage:4000,wg:.03,cr:.0833,rr:.04,tgt:.2,ay:10});
const g=R.map(r=>.2*r[0]+.2*r[1]+.5*r[2]+.1*r[3]-.0024/12);
const pool=F.pool12(g,0,R.length-1),paths=F.drawPaths(pool,30,500,97);
const o={rate:.07,floor:.8,cap:1.3,band:.2,adj:.1};
const dry=on=>paths.filter(p=>F.guardPath(p,{...o,guard:on}).dep>=0).length/500;
const z=F.liabProj({...V.li,open:true,Y:20}),A=[z.A0];
for(let y=1;y<=20;y++){const out=z.out[y]+(y===3?(z.wd[y]+z.to[y])*2:0);
 A.push(A[y-1]*1.04+z.contrib[y]-out);}
const outS=z.out[3]+(z.wd[3]+z.to[3])*2;
console.log(JSON.stringify({a,con,n:pool.length,on:dry(true),off:dry(false),
 cov:(A[2]*.05+z.contrib[3])/outS,A3:A[2],c3:z.contrib[3],outS,
 vec:V.ann[0],g:V.guard.map(x=>[x.dep,x.pays.reduce((s,v)=>s+v,0)])}));
"""
out = subprocess.run([os.environ.get("NODE", "node"), "-e", JS, str(ROOT)],
                     capture_output=True, text=True, check=True)
d = json.loads(out.stdout)
a, c = d["a"], d["con"]
print(f"월 지급: 종신 {a['life'] / 12:.1f} · 확정 {a['fixed'] / 12:.1f} · "
      f"정률 {a['wd'] / 12:.1f} (만 원)")
print(f"기대 총액: 종신 {a['eL']:.0f} · 확정 {a['eF']:.0f} · "
      f"벡터와 종신 차이 {abs(a['life'] - d['vec']['life']):.1e}")
print(f"필요 납입률 {c['req']:.2%} · 은퇴 때 {c['B']:.0f} · 목표 {c['need']:.0f}")
print(f"12개월 수익 {d['n']}개 · 30년 소진 확률: 감액 {d['on']:.1%} · 고정 {d['off']:.1%}")
print(f"3년 뒤 충격: (자산 {d['A3']:.1f}×5% + 부담금 {d['c3']:.1f}) ÷ 유출 {d['outS']:.1f}"
      f" = {d['cov']:.2f}배")
for name, (dep, tot) in zip(("가드레일 켬", "가드레일 끔"), d["g"]):
    print(f"시험 경로 {name}: 고갈 연차 {'없음' if dep < 0 else dep + 1} · 지급 합 {tot:.3f}")
