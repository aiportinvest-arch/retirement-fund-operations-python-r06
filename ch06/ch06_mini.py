"""가상 6개월 두 자산으로 재생·TWR·MWR·VaR 를 손계산처럼 따라간다."""
import math

RET = [(0.10, 0.00), (0.08, 0.01), (-0.12, 0.00),
       (-0.05, 0.01), (0.06, 0.00), (0.02, 0.01)]   # (주식, 채권) 가상 월 수익
W, BAND, FEE, CF = [0.5, 0.5], 0.04, 0.0024 / 12, 0.01

h, unit, units, flows, path = W[:], 1.0, 1.0, [-1.0], []
for m, r in enumerate(RET, 1):
    gross = sum(a * (1 + x) for a, x in zip(h, r))
    h = [a * (1 + x) / gross for a, x in zip(h, r)]
    unit *= gross * (1 - FEE)
    dev = max(abs(a - b) for a, b in zip(h, W))
    hit = dev > BAND
    print(f"{m}월 총수익 {gross - 1:+.2%}  주식 {h[0]:.2%}  이탈 {dev:.2%}  "
          f"{'재조정' if hit else '유지'}  단위가격 {unit:.4f}")
    if hit:
        h = W[:]
    units += CF / unit                              # 납입금이 좌수를 산다
    flows.append(-CF)
    path.append(unit)

value = units * unit
flows[-1] += value

def npv(r):
    return sum(x / (1 + r) ** t for t, x in enumerate(flows))

lo, hi = -0.2, 0.2
for _ in range(70):
    mid = (lo + hi) / 2
    if npv(mid) * npv(lo) > 0:
        lo = mid
    else:
        hi = mid

print(f"TWR(6개월) {unit - 1:+.3%}   MWR 월 {mid:+.4%} -> 6개월 {(1 + mid) ** 6 - 1:+.3%}")
rets = [b / a - 1 for a, b in zip([1.0] + path, path)]
s = sorted(rets)
for conf in (95, 80, 60):
    q = max(1, math.ceil((1 - conf / 100) * len(s)))
    print(f"VaR {conf}%  꼬리 {q}개  VaR {-s[q - 1]:.2%}  CVaR {-sum(s[:q]) / q:.2%}")
peak, mdd = 1.0, 0.0
for v in path:
    peak = max(peak, v)
    mdd = min(mdd, v / peak - 1)
print(f"최대 낙폭 {mdd:.2%}")
