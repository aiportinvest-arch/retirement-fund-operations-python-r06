"""실제 표본으로 재생기 화면 숫자를 내고 fr.js 의 simulate 와 달마다 맞춘다."""
import json, os, subprocess, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT 가 없다. chNN/out/ 의 출력을 읽는다.")
    sys.exit(2)
SRC = Path(os.environ["AIPORT_ROOT"]) / "src"
P = json.loads((SRC / "data" / "data.json").read_text("utf-8"))["panel"]["krw"]
CASE = json.loads((SRC / "vectors.json").read_text("utf-8"))["cases"][0]
W, BAND, FEE = [0.2, 0.2, 0.5, 0.1], 0.05, 0.0024 / 12

def run(band):
    h, u, peak, mdd, nav, log = W[:], 1.0, 1.0, 0.0, [], []
    for i, r in enumerate(P["r"]):
        g = sum(a * (1 + x) for a, x in zip(h, r))
        h = [a * (1 + x) / g for a, x in zip(h, r)]
        u *= g * (1 - FEE)
        dev = max(abs(a - b) for a, b in zip(h, W))
        if dev > band and dev > 1e-9:
            y, m = divmod(2001 * 12 + i, 12)
            log.append((f"{y}-{m + 1:02d}", dev))
            h = W[:]
        nav.append(u)
        peak = max(peak, u)
        mdd = min(mdd, u / peak - 1)
    return nav, mdd, log

nav, mdd, log = run(BAND)

JS = r"""
const fs=require('fs'),src=fs.readFileSync(process.argv[1],'utf8');
const d=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),P=d.panel;
for(const k of ['krw','usd']){let y=+P[k].start.slice(0,4),m=+P[k].start.slice(5,7);P[k].dates=[];
 for(let i=0;i<P[k].n;i++){P[k].dates.push(y+'-'+String(m).padStart(2,'0'));
 if(++m>12){m=1;y++}}}
function take(n){const i=src.indexOf('  function '+n+'('),e=src.indexOf('\n',i),
 one=src.slice(i,e);return one.split('{').length===one.split('}').length?one
 :src.slice(i,src.indexOf('\n  }\n',i)+4)}
const S={wd:{y:0,pct:0}},USDOFF=P.usd.dates.indexOf(P.krw.dates[0]);
eval(['normW','simulate'].map(take).join('\n'));
const s=simulate('krw',{w:[20,20,50,10],band:5,rule:'band',cost:24,cf:0.6,cfg:3},0);
console.log(JSON.stringify([s.nav,s.reb.length]));
"""
out = subprocess.run([os.environ.get("NODE", "node"), "-e", JS,
                      str(SRC / "app" / "fr.js"), str(SRC / "data" / "data.json")],
                     capture_output=True, text=True, encoding="utf-8", check=True).stdout
js_nav, js_reb = json.loads(out)

n = len(nav)
print(f"표본 {P['start']}~{P['end']} {n}개월")
print(f"누적 {nav[-1] - 1:+.1%}  연환산 {nav[-1] ** (12 / n) - 1:.1%}  "
      f"최대 낙폭 {mdd:.1%}  재조정 {len(log)}회")
print("처음 3회 " + ", ".join(f"{d}({v:.1%})" for d, v in log[:3]))
print("마지막 3회 " + ", ".join(f"{d}({v:.1%})" for d, v in log[-3:]))
print(f"fr.js 와 단위가격 최대 차이 {max(abs(a - b) for a, b in zip(nav, js_nav)):.1e}"
      f"  재조정 {js_reb}회")
print(f"vectors.json 끝값 차이 {abs(nav[-1] - CASE['nav_end']):.1e}"
      f"  재조정 {CASE['reb']}회")

print("허용범위  재조정  연환산    MDD  끝값(시작=100)")
for band in (0.0, 0.01, 0.03, 0.05, 0.07, 0.10, 1.0):
    v, d, moves = run(band)
    name = "없음" if band == 1.0 else f"±{band:.0%}p"
    print(f"{name:>6}  {len(moves):5d}  {v[-1] ** (12 / n) - 1:6.2%}  {d:6.1%}  {v[-1] * 100:8.1f}")
