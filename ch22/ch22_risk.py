# 실제 월별 표본으로 위험 공시 숫자를 다시 내고, 모의 운용사 A의 초과수익을 풀어 본다.
import json, math, os, sys
from pathlib import Path

root = os.environ.get("AIPORT_ROOT")
if not root:
    print("사이트 소스가 없으면 ch22/out/ 출력을 읽는다"); sys.exit(2)
p = json.load(open(Path(root) / "src" / "data" / "data.json", encoding="utf-8"))["panel"]["krw"]
W = [0.2, 0.2, 0.5, 0.1]
h, u, nav = W[:], 1.0, []
for r in p["r"]:
    gross = sum(h[a] * (1 + r[a]) for a in range(4))
    h = [h[a] * (1 + r[a]) / gross for a in range(4)]
    u *= gross * (1 - 24 / 10000 / 12)
    nav.append(u)
    drifted = h[:]                                  # 재조정 전 비중(화면의 wt)
    if max(abs(h[a] - W[a]) for a in range(4)) > 0.05:
        h = W[:]
rets = [nav[t] / (nav[t - 1] if t else 1) - 1 for t in range(len(nav))]

def var_cvar(xs, conf):
    s = sorted(xs)
    q = max(1, math.ceil((1 - conf / 100) * len(s)))
    return -s[q - 1], -sum(s[:q]) / q, q

for win in (36, 60):
    for conf in (95, 99):
        v, c, q = var_cvar(rets[-win:], conf)
        print("최근 %d개월 %d%%: VaR %.2f%% CVaR %.2f%% (꼬리 %d개)" % (win, conf, v * 100, c * 100, q))

eq = (drifted[0] + drifted[1]) * -0.30
bond = drifted[2] * (-6 * 0.01 + 0.5 * 50 * 0.01 ** 2)
print("지금 비중 %s" % "/".join("%.1f" % (x * 100) for x in drifted))
print("주식 -30%%: %.2f%%  금리 +100bp: %.2f%%  합 %.2f%% = %.0f억"
      % (eq * 100, bond * 100, (eq + bond) * 100, (eq + bond) * 3000))
worst = min((nav[t] / (nav[t - 12] if t >= 12 else 1) - 1, t) for t in range(11, len(nav)))
y, m = 2001 + worst[1] // 12, worst[1] % 12 + 1
print("최악의 12개월 %.2f%% (%d-%02d까지)" % (worst[0] * 100, y, m))

q_end = p["n"] - 1 - (8 - 6)                        # 2026-08 기준 직전 분기 말은 6월
last = p["r"][q_end - 11:q_end + 1]
kospi = math.prod(1 + r[0] for r in last) - 1
mix = math.prod(1 + 0.75 * r[0] + 0.25 * r[3] for r in last) - 1
print("2026-06까지 12개월 국내 주식 %+.1f%%" % (kospi * 100))
print("주식 75%%·현금 25%% 혼합 %+.1f%%, 차이 %+.1f%%p" % (mix * 100, (mix - kospi) * 100))
