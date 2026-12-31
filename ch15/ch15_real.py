"""상관·중복, 위험 몫, 수수료, 교체 비용 화면의 숫자를 실제 표본에서 다시 계산한다."""
import json, math, os, subprocess, sys
from pathlib import Path

ROOT = Path(os.environ.get("AIPORT_ROOT", ""))
FR, DATA = ROOT / "src" / "app" / "fr.js", ROOT / "src" / "data" / "data.json"
if not FR.is_file() or not DATA.is_file():
    print("사이트 소스가 없으면 ch15/out/ 출력을 읽는다")
    sys.exit(2)
JS = r"""
const fs=require('fs'), src=fs.readFileSync(process.argv[2],'utf8'), D=JSON.parse(fs.readFileSync(process.argv[3]));
function grab(n){let i=src.indexOf('function '+n+'('), d=0, j=src.indexOf('{',i);
  for(;;j++){if(src[j]=='{')d++; if(src[j]=='}'&&!--d)break;} return src.slice(i,j+1);}
eval(src.match(/var MT = \[.*\];/)[0]); eval(['clamp','mrand','gauss','mmBase','mmW','mmSeries'].map(grab).join('\n'));
var p=D.panel.krw, y=+p.start.slice(0,4), m=+p.start.slice(5); p.dates=[];
for(let i=0;i<p.n;i++){p.dates.push(y+'-'+(m<10?'0':'')+m); if(++m>12){m=1;y++;}}
var P={krw:p}, MM=eval(src.match(/mm: (\[\[[\s\S]*?\]\]), *\n/)[1]);
console.log(JSON.stringify(MM.map(x=>({m:x, s:mmSeries('krw',x,2016)}))));
"""
node = subprocess.run([os.environ.get("NODE", "node"), "-", str(FR), str(DATA)],
                      input=JS, capture_output=True, text=True, encoding="utf-8", check=True)
Z = json.loads(node.stdout)
W = [z["m"][5] / 100 for z in Z]                                     # 실제 배정
E = [[r - b for r, b in zip(z["s"]["r"][-36:], z["s"]["b"][-36:])] for z in Z]
mu = [sum(e) / 36 for e in E]
C = [[sum((E[i][t] - mu[i]) * (E[j][t] - mu[j]) for t in range(36)) / 35 * 12 for j in range(3)] for i in range(3)]
cw = [sum(C[i][j] * W[j] for j in range(3)) for i in range(3)]
var = sum(W[i] * cw[i] for i in range(3))
alone = sum(W[i] * math.sqrt(C[i][i]) for i in range(3))
print(f"결합 추적 오차 {math.sqrt(var):.2%} · 가중합 {alone:.2%} · 분산 효과 {1 - math.sqrt(var) / alone:.0%}")
print("개별 추적 오차", [f"{math.sqrt(C[i][i]):.2%}" for i in range(3)])
print("위험 몫", [f"{W[i] * cw[i] / var:.1%}" for i in range(3)])
for i, j in ((0, 1), (0, 2), (1, 2)):
    print(f"초과수익 상관 {'ABC'[i]}-{'ABC'[j]} {C[i][j] / math.sqrt(C[i][i] * C[j][j]):+.2f}")
nav = [1.0]
for b in Z[0]["s"]["b"]:
    nav.append(nav[-1] * (1 + b))
xs = [nav[t] / nav[t - 1] - 1 for t in range(len(nav) - 12, len(nav))]
m12 = sum(xs) / 12
sig = math.sqrt(sum((x - m12) ** 2 for x in xs) / 11 * 12)
tau, impact = 0.7, 0.7 * 2 * sig / math.sqrt(252) * math.sqrt(0.10) * 1e4
total = tau * 2 * 13 + impact
print(f"교체(A): 변동성 {sig:.1%} · 충격 {impact:.1f}bp · 합계 {total:.1f}bp · 회수 {total / (0.5 * 100 / 12):.1f}개월")
print(f"금액: {total / 1e4 * 3000 * W[0]:.2f}억 원")
V = json.loads((ROOT / "src" / "vectors.json").read_text(encoding="utf-8"))["plus10"]
fees = [(min(a, 500) * 30 + min(max(a - 500, 0), 1000) * 22 + max(a - 1500, 0) * 15) / a for a in (100, 500, 1200, 3000)]
print("보수 시험 벡터와", "일치" if all(abs(x - y) < 1e-9 for x, y in zip(fees, V["fee"])) else "불일치")
