"""9장: 부트스트랩 적립을 다시 짜서 맞추고, 단계를 한 달 늦춰 본다."""
import json, os, subprocess, sys
from pathlib import Path
if not (ROOT := os.environ.get("AIPORT_ROOT")):
    print("사이트 소스가 없으면 ch09/out/ 출력을 읽는다")
    sys.exit(2)
SRC = Path(ROOT) / "src"
DATA = SRC / "data" / "data.json"
R = json.loads(DATA.read_text("utf-8"))["panel"]["krw"]["r"]
M = 0xFFFFFFFF

def rng(s):                                  # mulberry32
    def nxt():
        nonlocal s
        s = (s + 0x6D2B79F5) & M
        t = ((s ^ s >> 15) * (1 | s)) & M
        t ^= (t + (t ^ t >> 7) * (61 | t)) & M
        return (t ^ t >> 14) / 2**32
    return nxt

def sim(fee=24):
    rnd, T, fin = rng(20261126), 300, []
    for _ in range(400):
        bal, wage, cpi, t = 0.0, 1.0, 1.0, 0
        while t < T:
            b0 = int(rnd() * (len(R) - 12))  # 시작 달
            for kr, fx, bd, mm, inf in R[b0:b0 + 12]:
                if t == T: break
                g = .4 * (kr + fx) / 2 + .6 * (5 * bd + mm) / 6
                bal *= 1 + g - fee / 120000
                bal += wage * 8.33 / 1200
                cpi *= 1 + inf
                t += 1
                if t % 12 == 0: wage *= 1.03
        fin.append(bal / cpi)
    fin.sort()
    return [fin[int(q * 399)] for q in (.1, .5, .9)]

JS = """const fs=require('fs'),E=process.env;
const src=fs.readFileSync(E.FRJS,'utf8');
function cut(i,a,b){let j=src.indexOf(a,i),d=0;
 for(;;j++){if(src[j]==a)d++;else if(src[j]==b&&!--d)break}
 return src.slice(i,j+1)}
var P=JSON.parse(fs.readFileSync(E.DATA)).panel,MK={},
 COMP=[],CPT0=[2,14,2,8,3],USDOFF=-1,IND;
P.krw.dates=P.krw.r.map((_,i)=>(2001+(i/12|0))+'-'+
 String(i%12+1).padStart(2,'0'));
var S={sample:'krw',s0:0,thOv:{},wd:{y:0,pct:0},ips:{
 w:[20,20,50,10],band:5,rule:'band',cost:24,sens:'mid'},
 mem:{age:35,ret:60,contrib:8.33,wage:3,n:400,path:'fixed'}};
eval(cut(src.indexOf('var IND = ['),'[',']'));
eval(['clamp','normW','rng','eqShare','memberSim','retAt',
 'prepMarket','simulate','sensMul','thOf','indVal','stOf',
 'compAt','qtl','dflPaths'].map(n=>
 cut(src.indexOf('function '+n+'('),'{','}')).join(';'));
const z=memberSim(24),k=z.Y-1;
prepMarket('krw');var SIM=simulate('krw',S.ips,0);
for(let i=0;i<P.krw.n;i++)COMP.push(compAt(i));
const risk=()=>{const x=dflPaths('krw',20,50,45).res[2];
 return [qtl(x,.5),qtl(x,.1)]};
const same=risk();COMP=[null,...COMP.slice(0,-1)];
console.log(JSON.stringify({m:[z.P10[k],z.P50[k],z.P90[k]],
 same,lag:risk()}))"""
env = dict(os.environ, DATA=str(DATA),
           FRJS=str(SRC / "app" / "fr.js"))
site = json.loads(subprocess.check_output(
    [os.environ.get("NODE", "node")], input=JS.encode(),
    env=env))
base = sim()
print("파이썬 10/50/90%:", *[f"{v:.4f}" for v in base])
print("사이트 10/50/90%:", *[f"{v:.4f}" for v in site["m"]])
print(f"보수 24bp 효과: {base[1]/sim(fee=0)[1]-1:+.1%}")
last = max(b0 + 11 for b0 in range(len(R) - 12))
print(f"뽑히는 마지막 칸 {last} / 표본 끝 칸 {len(R)-1}")
print("위험 연동 중위·하위10% 같은 달: {:.3f} {:.3f}".format(
      *site["same"]))
print("위험 연동 중위·하위10% 직전 달: {:.3f} {:.3f}".format(
      *site["lag"]))
