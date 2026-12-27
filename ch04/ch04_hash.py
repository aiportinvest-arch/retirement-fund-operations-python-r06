"""화면 함수가 만든 투자정책서 글을 파이썬에서 해시해 시험 벡터와 맞춘다."""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch04/out/ 출력을 읽는다")
    sys.exit(2)
root = Path(root)

NODE_SRC = r"""
const fs=require('fs');
const src=fs.readFileSync(process.argv[1]+'/src/app/fr.js','utf8');
const line=re=>src.match(re)[0];
eval(line(/^  var ASSET = .*$/m)); eval(line(/^  var TGT = .*$/m));
eval(line(/^  var RULE = .*$/m));  eval(line(/^  var SENS = .*$/m));
eval(line(/^  function pct100.*$/m)); eval(line(/^  function docText.*$/m));
const f=(v,d)=>Number(v).toFixed(d);
const a=src.indexOf('  function ipsDoc('), b=src.indexOf('  function docText(');
eval(src.slice(a,b));
const init=eval('({'+src.match(/\n    ips: \{([\s\S]*?)\},\r?\n    ver:/)[1]+'})');
const cases=JSON.parse(process.argv[2]);
console.log(JSON.stringify(cases.map(c=>ipsDoc(Object.assign({},init,c)))));
"""

CASES = [("v1 처음 값", {}), ("허용범위 5 -> 3", {"band": 3}),
         ("비중 25/20/45/10", {"w": [25, 20, 45, 10]}), ("총비용 24 -> 25bp", {"cost": 25}),
         ("환헤지 50% 추가", {"hedge": 50}), ("비중 합 0", {"w": [0, 0, 0, 0]})]
out = subprocess.run(
    [os.environ.get("NODE", "node"), "-e", NODE_SRC, str(root),
     json.dumps([c for _, c in CASES])],
    capture_output=True, text=True, encoding="utf-8", check=True).stdout
docs = json.loads(out)


def text(doc):
    return "\n\n".join(title + "\n" + body for title, body in doc)


base = docs[0]
for (name, _), doc in zip(CASES, docs):
    t = text(doc)
    changed = [title.split()[0] for (title, body), (_, old) in zip(doc, base) if body != old]
    digest = hashlib.sha256(t.encode("utf-8")).hexdigest()
    print(f"{name}: {len(t)}자  {digest[:16]}  바뀐 장 {', '.join(changed) or '없음'}")

vec = json.loads((root / "src/vectors.json").read_text(encoding="utf-8"))["ips_default"]
full = hashlib.sha256(text(base).encode("utf-8")).hexdigest()
print("벡터와 같은가:", full == vec["sha256"], len(text(base)) == vec["chars"])
