"""연금 계수·가드레일·필요 납입률을 짧게 다시 쓴다(입력은 가상)."""
from math import exp


def survive(x, t, mode, spread=10):
    return exp(exp((x - mode) / spread) * (1 - exp(t / spread)))


def factor(x, rate, mode):
    return sum(survive(x, k, mode) / (1 + rate) ** k for k in range(1, 121 - x))


def guard(returns, on, rate=0.07):
    bal, amt, paid = 1.0, rate, []
    for y, r in enumerate(returns):
        if on and y and bal > 0:
            now = amt / bal
            if now > rate * 1.2:
                amt *= 0.9
            elif now < rate * 0.8:
                amt *= 1.1
            amt = min(max(amt, rate * 0.8), rate * 1.3)
        pay = min(amt, bal)
        bal = (bal - pay) * (1 + r)
        paid.append(pay)
    return paid


for mode in (84, 88, 92):
    f = factor(65, 0.025, mode)
    print(f"최빈 사망 {mode}세: 65세 계수 {f:5.2f}  1억 원 월 {10000 * 0.95 / f / 12:.1f}만 원"
          f"  90세 생존 {survive(65, 25, mode):.0%}")

path = [-0.3, -0.1, 0.05, 0.1] + [0.02] * 16
for on in (False, True):
    paid = guard(path, on)
    empty = next((y + 1 for y, v in enumerate(paid) if v < 1e-9), None)
    print("가드레일", "켬" if on else "끔", f"지급 합 {sum(paid):.3f}",
          f"마지막 {paid[-1]:.3f}", "지급 0이 되는 해", empty)

wage, grow, rr, years = 4500.0, 0.02, 0.03, 25
fv, last = 0.0, wage
for _ in range(years):
    fv = fv * (1 + rr) + wage
    last, wage = wage, wage * (1 + grow)
need = 0.2 * last * (1 - (1 + rr) ** -15) / rr
print(f"25년 · 목표 {need:.0f}만 원 · 필요 납입률 {need / fv:.2%}")
