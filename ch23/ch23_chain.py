# 기록 해시 사슬을 다시 쓰고, 시험 벡터(vectors.json)와 사이트 함수(node)에 맞춘다.
import hashlib, json, os, subprocess, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch23/out/ 출력을 읽는다"); sys.exit(2)
base = Path(root) / "src"
src = (base / "app" / "fr.js").read_text(encoding="utf-8")
V = json.load(open(base / "vectors.json", encoding="utf-8"))

def chain(recs):
    prev, out = "0" * 64, []
    for r in recs:
        line = "|".join((prev, r["at"], r["kind"], r["text"]))
        h = hashlib.sha256(line.encode("utf-8")).hexdigest()
        out.append({"prev": prev, "h": h}); prev = h
    return out

def first_bad(filed):
    for q, (mine, theirs) in enumerate(zip(chain(filed), filed)):
        if (mine["h"], mine["prev"]) != (theirs["h"], theirs["prev"]):
            return q
    return -1

def cut(name):
    i = src.index("  function %s(" % name); k = src.index("{", i); depth = 0
    for k in range(k, len(src)):
        depth += {"{": 1, "}": -1}.get(src[k], 0)
        if depth == 0:
            return src[i:k + 1]

recs = V["plus12"]["rec"]
mine = chain(recs)
print("시험 벡터 기록 %d건, 파이썬 재계산 일치: %s" % (len(recs), mine == V["plus12"]["chain"]))
for q, (r, c) in enumerate(zip(recs, mine), 1):
    print("%d %-5s 앞 %s… 이 줄 %s…" % (q, r["kind"], c["prev"][:12], c["h"][:12]))
code = "const window = globalThis;\n" + "\n".join(cut(n) for n in ("sha256", "chainOf"))
code += "\nchainOf(%s).then(c=>console.log(JSON.stringify(c.map(x=>x.h))))" % json.dumps(recs)
out = subprocess.run([os.environ.get("NODE", "node"), "-"], input=code, text=True,
                     encoding="utf-8", capture_output=True, check=True).stdout
print("사이트 chainOf(node) 일치:", json.loads(out) == [c["h"] for c in mine])

filed = [dict(r, **c) for r, c in zip(recs, mine)]
for q in range(3):
    bad = [dict(x) for x in filed]
    bad[q]["text"] += " (고침)"
    print("%d번 내용을 고침 → 처음 어긋나는 번호 %d" % (q + 1, first_bad(bad) + 1))

# 고친 사람이 뒤의 해시까지 모두 다시 만들면?
forged = [dict(r) for r in recs]
forged[1]["text"] += " (고침)"
forged = [dict(r, **c) for r, c in zip(forged, chain(forged))]
print("전부 다시 만든 파일의 검사 결과:", first_bad(forged), "(-1 = 통과)")
print("끝 해시 %s… → %s…" % (mine[-1]["h"][:12], forged[-1]["h"][:12]))
