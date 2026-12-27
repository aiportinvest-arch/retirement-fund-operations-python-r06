"""실제 쟁점 결과에 추가 비용을 얹어 판정이 바뀌는지 보고, 화면 함수와 맞춘다."""
import json
import os
import subprocess
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch02/out/ 출력을 읽는다")
    sys.exit(2)
root = Path(root)
fund = json.loads((root / "src/data/data.json").read_text(encoding="utf-8"))["fund"]


def slope(k):
    """비용 차이(x)에 대한 가입자 개선(y)의 최소제곱 기울기."""
    pts = [(v["cost_diff_bp"], v["improve_bp"]) for v in fund["fee_eq"][k]["M4"].values()]
    mx = sum(x for x, _ in pts) / len(pts)
    my = sum(y for _, y in pts) / len(pts)
    return sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x, _ in pts)


def shift(row, extra, k):
    e = extra * slope(k)
    lo, hi = row["ci"][0] - e, row["ci"][1] - e
    return row["bp"] - e, "pass" if lo > 0 else "bad" if hi < 0 else "neu"


rows = fund["rows"]
both = [r for r in rows if r["krw"]["pass"] and r["usd"]["pass"]]
print("쟁점", len(rows), "개, 두 표본 모두 통과", len(both), "개")
for k in ("krw", "usd"):
    print(f"기울기 {k}: {slope(k):.4f}")
for extra in (1, -14, 40, 110):
    flips = [(r["pair"][0], k, shift(r[k], extra, k))
             for r in rows for k in ("krw", "usd")
             if shift(r[k], extra, k)[1] != r[k]["cat"]]
    print(f"추가 비용 {extra:+d}bp: 바뀐 칸 {len(flips)}개")
    for name, k, (bp, cat) in flips:
        print(f"   {name:5s} {k} {bp:+7.1f}bp -> {cat}")

# 같은 값을 화면 함수(fr.js)에서 꺼내 맞춘다
node_src = r"""
const fs=require('fs'), root=process.argv[1];
const src=fs.readFileSync(root+'/src/app/fr.js','utf8');
const D=JSON.parse(fs.readFileSync(root+'/src/data/data.json','utf8'));
const S={bpExtra:110}, SLOPE={};
eval(src.match(/^  \["krw", "usd"\]\.forEach\(function \(k\) \{ var t = D\.fund.*$/m)[0]);
eval(src.match(/^  function base3.*$/m)[0]);
const a=src.indexOf('  function adjBp('), b=src.indexOf('  function renderBp(');
eval(src.slice(a,b));
console.log(JSON.stringify(D.fund.rows.map(r=>[adjBp(r.krw,'krw').bp, adjBp(r.usd,'usd').bp])));
"""
out = subprocess.run([os.environ.get("NODE", "node"), "-e", node_src, str(root)],
                     capture_output=True, text=True, check=True).stdout
site = json.loads(out)
diff = max(abs(shift(r[k], 110, k)[0] - site[i][q])
           for i, r in enumerate(rows) for q, k in enumerate(("krw", "usd")))
print(f"화면 함수와 최대 차이(+110bp): {diff:.1e} bp")
