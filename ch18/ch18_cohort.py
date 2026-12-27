"""부채 굴리기의 뼈대: 두 무리, 할인, 필요 수익률의 가장 작은 근(모두 가상)."""


def project(cohorts, years, rr, cr, exit_rate, retire):
    net = [0.0] * (years + 1)
    co = [dict(c) for c in cohorts]
    for y in range(1, years + 1):
        for c in co:
            if c["n"] <= 0:
                continue
            c["B"] = c["B"] * (1 + rr) + c["w"] * cr
            net[y] -= c["n"] * c["w"] * cr          # 들어오는 부담금
            c["a"] += 1
            if c["a"] >= retire:                    # 전액 일시금
                net[y] += c["n"] * c["B"]
                c["n"] = 0
                continue
            leave = c["n"] * exit_rate
            net[y] += leave * c["B"]
            c["n"] -= leave
    return net


def pv(net, d):
    return sum(v / (1 + d) ** u for u, v in enumerate(net) if u > 0)


def smallest_root(f, lo=-0.99, hi=2.0, step=0.001):
    x0, f0 = lo, f(lo)
    for i in range(1, round((hi - lo) / step) + 1):
        x1 = lo + i * step
        f1 = f(x1)
        if (f0 < 0) != (f1 < 0):
            a, b = x0, x1
            for _ in range(60):
                m = (a + b) / 2
                a, b = (m, b) if (f(m) < 0) == (f0 < 0) else (a, m)
            return (a + b) / 2
        x0, f0 = x1, f1
    return None


two = [{"a": 40, "n": 100, "B": 3000.0, "w": 5000.0},
       {"a": 57, "n": 100, "B": 9000.0, "w": 6000.0}]
net = project(two, 25, 0.04, 0.0833, 0.05, 60)
print("해마다 순지급(만 원), 1~5년:", [round(v) for v in net[1:6]])
asset = sum(c["n"] * c["B"] for c in two)
for d in (0.025, 0.035, 0.045):
    print(f"할인율 {d:.1%}: 부채 {pv(net, d):9.0f}  적립비율 {asset / pv(net, d):.1%}")
r = smallest_root(lambda x: asset - pv(net, x))
print(f"적립비율을 100%로 만드는 할인율 {r:.2%}")

flows = [-100.0, 230.0, -131.9]          # 부호가 두 번 바뀌는 흐름
g = lambda x: sum(v / (1 + x) ** t for t, v in enumerate(flows))
a = smallest_root(g)
b = smallest_root(g, lo=a + 0.002)
print(f"근이 둘인 예: {a:.2%} 와 {b:.2%} · 작은 쪽을 고른다")
