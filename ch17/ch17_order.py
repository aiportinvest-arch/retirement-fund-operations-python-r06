"""파는 차례와 전술 기울기를 표준 라이브러리로 다시 쓴다(입력은 모두 가상)."""

ORDER = (3, 2, 0, 1)                       # 현금성 → 채권 → 국내 주식 → 해외 주식
TILT = {0: 0.05, 1: 0.0, 2: -0.10, 3: -0.20}


def liq_case(wt, alt, sh, beta, red):
    v = [w * (1 - alt) * (1 + s) for w, s in zip(wt, sh)]
    av = alt * (1 + (sh[0] + sh[1]) / 2 * beta)
    total = sum(v) + av
    need, sell = red * total, [0.0] * 4
    for a in ORDER:
        sell[a] = min(need, v[a])
        need -= sell[a]
    after = total - red * total + need
    return av / after if after > 0 else 1.0, sell, need


def tilted(w0, stage):
    eq = w0[0] + w0[1]
    e2 = min(max(eq + TILT[stage], 0.0), 1.0)
    rest = 1 - e2
    nb = w0[2] + w0[3]
    return [w0[0] * e2 / eq, w0[1] * e2 / eq, rest * w0[2] / nb, rest * w0[3] / nb]


wt, sh = [0.25, 0.25, 0.40, 0.10], [-0.40, -0.20, -0.05, 0.0]
print("가상 기금: 유동 비중", wt, "대체 12%, 충격", sh)
for red in (0.0, 0.2, 0.4, 0.6, 0.8):
    share, sell, short = liq_case(wt, 0.12, sh, 0.5, red)
    print(f"환매 {red:4.0%}  대체 비중 {share:6.1%}  판 곳 "
          f"{[round(x, 3) for x in sell]}  모자람 {short:.3f}")
first = next(r for r in range(81)
             if liq_case(wt, 0.12, sh, 0.5, r / 100)[0] > 0.15)
print("상한 15%를 처음 넘는 환매율:", first, "%")

w0 = [0.2, 0.2, 0.5, 0.1]
for st, name in enumerate(("정상", "주의", "경고", "위기")):
    print(name, "비중", [round(x, 3) for x in tilted(w0, st)])
