"""data.json 실제 표본으로 효율선 화면 숫자를 파이썬으로 내고 fr.js 함수와 맞춘다."""
import json, math, os, subprocess, sys
from pathlib import Path

if not os.environ.get("AIPORT_ROOT"):
    print("AIPORT_ROOT 가 없다. ch05/out/ 의 출력을 읽는다.")
    sys.exit(2)
SRC = Path(os.environ["AIPORT_ROOT"]) / "src"
R = json.loads((SRC / "data" / "data.json").read_text("utf-8"))["panel"]["krw"]["r"]
VEC = json.loads((SRC / "vectors.json").read_text("utf-8"))["plus1"]["krw"]
W = [0.2, 0.2, 0.5, 0.1]                        # 화면 처음 투자정책서

cols = [[row[a] for row in R] for a in range(4)]
mu = [sum(c) / len(c) for c in cols]
C = [[sum((p - mu[i]) * (q - mu[j]) for p, q in zip(cols[i], cols[j])) / (len(R) - 1)
      for j in range(4)] for i in range(4)]

def vol_rc(w):
    cw = [sum(C[i][j] * w[j] for j in range(4)) for i in range(4)]
    var = sum(w[i] * cw[i] for i in range(4))
    return math.sqrt(var * 12), [w[i] * cw[i] / var for i in range(4)]

pts = [[a / 10, b / 10, c / 10, (10 - a - b - c) / 10] for a in range(11)
       for b in range(11 - a) for c in range(11 - a - b)]
vr = [(vol_rc(x)[0], sum(p * m for p, m in zip(x, mu)) * 12) for x in pts]
best, n_eff = -math.inf, 0
for v, r in sorted(vr, key=lambda p: (p[0], -p[1])):
    if r > best + 1e-12:
        best, n_eff = r, n_eff + 1
vol, rc = vol_rc(W)

JS = r"""
const fs=require('fs'),src=fs.readFileSync(process.argv[1],'utf8');
const d=JSON.parse(fs.readFileSync(process.argv[2],'utf8')),P=d.panel;
function take(n){const i=src.indexOf('  function '+n+'('),e=src.indexOf('\n',i),
 one=src.slice(i,e);return one.split('{').length===one.split('}').length?one
 :src.slice(i,src.indexOf('\n  }\n',i)+4)}
eval(['AIDX','mean','assetRets','covMat','riskContrib','frontierGrid'].map(take).join('\n'));
const g=frontierGrid('krw',0,P.krw.n-1,10);
console.log(JSON.stringify([g.pts.length,g.pts.filter(o=>o.eff).length,
 riskContrib([0.2,0.2,0.5,0.1],g.cm.C).rc]));
"""
out = subprocess.run([os.environ.get("NODE", "node"), "-e", JS,
                      str(SRC / "app" / "fr.js"), str(SRC / "data" / "data.json")],
                     capture_output=True, text=True, encoding="utf-8", check=True).stdout
n_js, eff_js, rc_js = json.loads(out)

print(f"표본 {len(R)}개월  조합 {len(pts)}개  효율선 {n_eff}개")
print("지금 비중 연 변동성 %.2f%%" % (vol * 100))
print("위험 기여(국내주식·해외주식·국내채권·현금) " +
      " ".join(f"{x:.1%}" for x in rc))
print(f"fr.js  조합 {n_js}  효율선 {eff_js}  "
      f"기여 최대 차이 {max(abs(a - b) for a, b in zip(rc, rc_js)):.1e}")
print(f"vectors.json  효율선 {VEC['frontier']['n_eff']}  "
      f"기여 최대 차이 {max(abs(a - b) for a, b in zip(rc, VEC['ips_rc'])):.1e}")

five = [[a / 20, b / 20, c / 20, (20 - a - b - c) / 20] for a in range(21)
        for b in range(21 - a) for c in range(21 - a - b)]
best, n5 = -math.inf, 0
for v, r in sorted(((vol_rc(x)[0], sum(p * m for p, m in zip(x, mu)) * 12)
                    for x in five), key=lambda p: (p[0], -p[1])):
    if r > best + 1e-12:
        best, n5 = r, n5 + 1
print(f"눈금 5%p: 조합 {len(five)}개  효율선 {n5}개")
