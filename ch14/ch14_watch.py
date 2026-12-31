"""모의 운용사 감시 표를 실제 표본에서 다시 계산한다. 월 수익 계열은 사이트 함수(node)가 만든다."""
import json, math, os, subprocess, sys
from pathlib import Path

ROOT = Path(os.environ.get("AIPORT_ROOT", ""))
FR, DATA = ROOT / "src" / "app" / "fr.js", ROOT / "src" / "data" / "data.json"
if not FR.is_file() or not DATA.is_file():
    print("사이트 소스가 없으면 ch14/out/ 출력을 읽는다")
    sys.exit(2)
P = json.loads(DATA.read_text(encoding="utf-8"))["panel"]["krw"]
F = [row[:4] for row in P["r"]]
JS = r"""
const fs=require('fs'), src=fs.readFileSync(process.argv[2],'utf8'), D=JSON.parse(fs.readFileSync(process.argv[3]));
function grab(n){let i=src.indexOf('function '+n+'('), d=0, j=src.indexOf('{',i);
  for(;;j++){if(src[j]=='{')d++; if(src[j]=='}'&&!--d)break;} return src.slice(i,j+1);}
eval(src.match(/var MT = \[.*\];/)[0]); eval(['clamp','mrand','gauss','mmBase','mmW','mmSeries'].map(grab).join('\n'));
var p=D.panel.krw, y=+p.start.slice(0,4), m=+p.start.slice(5); p.dates=[];
for(let i=0;i<p.n;i++){p.dates.push(y+'-'+(m<10?'0':'')+m); if(++m>12){m=1;y++;}}
var P={krw:p}, MM=eval(src.match(/mm: (\[\[[\s\S]*?\]\]), *\n/)[1]);
console.log(JSON.stringify(MM.map(x=>({m:x, wb:mmBase('krw',x), s:mmSeries('krw',x,2016)}))));
"""
node = subprocess.run([os.environ.get("NODE", "node"), "-", str(FR), str(DATA)],
                      input=JS, capture_output=True, text=True, encoding="utf-8", check=True)


def rbsa(y, X, iters=400):                                   # 비중 0 이상·합 1 회귀
    G = [[sum(x[a] * x[b] for x in X) for b in range(4)] for a in range(4)]
    c = [sum(x[a] * v for x, v in zip(X, y)) for a in range(4)]
    step, w = 1 / sum(G[a][a] for a in range(4)), [0.25] * 4
    for _ in range(iters):
        v = [w[a] - step * (sum(G[a][b] * w[b] for b in range(4)) - c[a]) for a in range(4)]
        cum = theta = 0.0
        for k, x in enumerate(sorted(v, reverse=True), 1):
            cum += x
            if x - (cum - 1) / k > 0:
                theta = (cum - 1) / k
        w = [max(0.0, x - theta) for x in v]
    return w


def flags(r, b, wb, rw, j):                                  # 네 신호(36·36·36·24개월)
    ex = te = None
    if j >= 35:
        d = [r[t] - b[t] for t in range(j - 35, j + 1)]
        mu = sum(d) / 36
        te = math.sqrt(sum((x - mu) ** 2 for x in d) / 35 * 12)
        ex = math.prod(1 + r[t] for t in range(j - 35, j + 1)) ** (1 / 3) - math.prod(1 + b[t] for t in range(j - 35, j + 1)) ** (1 / 3)
    win = rw[max(0, j - 35):j + 1]
    dd = win[-1] / max([1.0] + win) - 1
    sd = None
    if j >= 23:
        w = rbsa(r[j - 23:j + 1], F[j - 23:j + 1])
        sd = sum(abs(w[a] - wb[a]) for a in range(4)) / 2
    hit = [ex is not None and ex < -0.01, te is not None and te > 0.04, dd < -0.08, sd is not None and sd > 0.20]
    return hit, (ex, te, dd, sd)


names = ["초과수익", "추적오차", "낙폭", "스타일"]
for z in json.loads(node.stdout):
    r, b, wb, m = z["s"]["r"], z["s"]["b"], z["wb"], z["m"]
    rw = []
    for x, y in zip(r, b):
        rw.append((rw[-1] if rw else 1.0) * (1 + x) / (1 + y))
    hit, (ex, te, dd, sd) = flags(r, b, wb, rw, P["n"] - 1)
    run = 0
    for j in range(P["n"] - 1, -1, -1):
        if not any(flags(r, b, wb, rw, j)[0]):
            break
        run += 1
    state = "정상" if not any(hit) else "해지 검토" if run >= 6 else "주의"
    on = "·".join(n for n, h in zip(names, hit) if h) or "-"
    print(f"{m[0]}: 초과 {ex:+.2%} 오차 {te:.1%} 낙폭 {dd:.1%} 이탈 {sd:.1%} 연속 {run} → {state} ({on})")
    cr = math.prod(1 + x for x in r[-12:]) - 1
    cb = math.prod(1 + x for x in b[-12:]) - 1
    w36 = rbsa(r[-36:], F[-36:])
    print(f"  12개월 운용사 {cr:+.2%} / 위탁 BM {cb:+.2%} · 36개월 스타일 {[round(x * 100, 1) for x in w36]}")
