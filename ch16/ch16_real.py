"""실제 표본에서 시장 지표 10개를 다시 계산하고 사이트의 종합 단계 이력(node)과 맞춘다."""
import json, math, os, subprocess, sys
from pathlib import Path

ROOT = Path(os.environ.get("AIPORT_ROOT", ""))
FR, DATA = ROOT / "src" / "app" / "fr.js", ROOT / "src" / "data" / "data.json"
if not FR.is_file() or not DATA.is_file():
    print("사이트 소스가 없으면 ch16/out/ 출력을 읽는다")
    sys.exit(2)
P = json.loads(DATA.read_text(encoding="utf-8"))["panel"]["krw"]
R, N = P["r"], P["n"]
idx = [[math.prod(1 + R[t][a] for t in range(i + 1)) for i in range(N)] for a in range(3)]
y, m = int(P["start"][:4]), int(P["start"][5:])
DATES = [f"{y + (m - 1 + i) // 12}-{(m - 1 + i) % 12 + 1:02d}" for i in range(N)]

def vol(a, i):
    xs = [R[t][a] for t in range(i - 11, i + 1)]
    mu = sum(xs) / 12
    return math.sqrt(sum((x - mu) ** 2 for x in xs) / 11 * 12)

def corr(i):
    x, z = [R[t][0] for t in range(i - 23, i + 1)], [R[t][2] for t in range(i - 23, i + 1)]
    mx, mz = sum(x) / 24, sum(z) / 24
    return sum((a - mx) * (b - mz) for a, b in zip(x, z)) / math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - mz) ** 2 for b in z))

def market(i):                                                  # (값, 방향, 경계 3개)
    q = lambda a: idx[a][i] / idx[a][i - 3] - 1 if i >= 3 else None
    peak = lambda a: idx[a][i] / max(idx[a][:i + 1]) - 1
    e = (-0.08, -0.15, -0.25)
    return [(q(0), -1, e), (q(1), -1, e), (vol(0, i) if i >= 11 else None, 1, (0.25, 0.32, 0.42)),
            (vol(1, i) if i >= 11 else None, 1, (0.18, 0.24, 0.32)), (peak(0), -1, (-0.15, -0.25, -0.40)),
            (peak(1), -1, (-0.12, -0.20, -0.35)), (q(2), -1, (-0.01, -0.025, -0.05)),
            (corr(i) if i >= 23 else None, 1, (0.2, 0.4, 0.6)),
            (math.prod(1 + R[t][4] for t in range(i - 11, i + 1)) - 1 if i >= 11 else None, 1, (0.035, 0.05, 0.07)),
            ((R[i][3] - R[i - 12][3]) * 12 if i >= 12 else None, 1, (0.01, 0.02, 0.03))]
JS = r"""
const fs=require('fs'), src=fs.readFileSync(process.argv[2],'utf8'), D=JSON.parse(fs.readFileSync(process.argv[3]));
function grab(n){let i=src.indexOf('function '+n+'('), d=0, j=src.indexOf('{',i);
  for(;;j++){if(src[j]=='{')d++; if(src[j]=='}'&&!--d)break;} return src.slice(i,j+1);}
eval(src.match(/var IND = \[\n[\s\S]*?\];/)[0]); var CPT0=[2,14,2,8,3], USDOFF=-1, MK={};
var p=D.panel.krw, y=+p.start.slice(0,4), m=+p.start.slice(5); p.dates=[];
for(let i=0;i<p.n;i++){p.dates.push(y+'-'+(m<10?'0':'')+m); if(++m>12){m=1;y++;}}
var P={krw:p}, S=Object.assign({sample:'krw',s0:0,wd:{y:0,pct:0},thOv:{},cpT:null},{ips:JSON.parse(process.argv[4])}), SIM;
eval(['normW','prepMarket','simulate','retAt','sensMul','thOf','indVal','stOf','compAt'].map(grab).join('\n'));
prepMarket('krw'); SIM=simulate('krw',S.ips,0);
console.log(JSON.stringify(p.dates.map((d,i)=>{const z=compAt(i); return [z.c,z.sc,z.scM,z.scF];})));
"""
ips = {"w": [20, 20, 50, 10], "band": 5, "rule": "band", "cost": 24, "sens": "mid", "cf": 0.6, "cfg": 3}
node = subprocess.run([os.environ.get("NODE", "node"), "-", str(FR), str(DATA), json.dumps(ips)],
                      input=JS, capture_output=True, text=True, encoding="utf-8", check=True)
H = json.loads(node.stdout)
mine = [sum(sum(1 for t in th if (v - t) * d >= 0) for v, d, th in market(i) if v is not None) for i in range(N)]
print("시장 점수가 다른 달", sum(a != h[2] for a, h in zip(mine, H)), "/", N)
known = [(i, h) for i, h in enumerate(H) if h[0] is not None]
high = sum(h[0] >= 2 for _, h in known)
ups = [DATES[i] for i in range(1, N) if H[i - 1][0] is not None and H[i][0] is not None and H[i][0] >= 2 > H[i - 1][0]]
print(f"단계를 낸 달 {len(known)} · 경고 이상 {high} ({high / len(known):.0%}) · 경고 진입 {len(ups)}번")
print("처음 단계를 낸 달", DATES[known[0][0]], "· 최근 진입", ups[-3:])
print("위기였던 달", [DATES[i] for i, h in known if h[0] == 3])
V = json.loads((ROOT / "src" / "vectors.json").read_text(encoding="utf-8"))["cases"][0]["comp"]
for d, z in V.items():
    c, sc, sm, sf = H[DATES.index(d)]
    print(f"{d}: 단계 {c} 점수 {sc}(시장 {mine[DATES.index(d)]}+기금 {sf}) · 벡터 {'일치' if (c, sc) == (z['c'], z['sc']) else '불일치'}")
