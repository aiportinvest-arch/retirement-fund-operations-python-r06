"""보수 구간·집중도·위험 몫·교체 비용을 가상 입력으로 다시 쓴다."""
import math


def fee_bp(aum, b1=500, b2=1500, r=(30, 22, 15)):
    b2 = max(b1, b2)
    parts = (min(aum, b1), min(max(aum - b1, 0), b2 - b1), max(aum - b2, 0))
    return sum(x * y for x, y in zip(parts, r)) / aum


def risk_share(cov, w):
    cw = [sum(cov[i][j] * w[j] for j in range(len(w))) for i in range(len(w))]
    v = sum(w[i] * cw[i] for i in range(len(w)))
    return math.sqrt(v), [w[i] * cw[i] / v for i in range(len(w))]


def transition(sig, overlap=30, spread=8, comm=5, part=10, k=1.0, days=10, gain=0.5):
    tau = 1 - overlap / 100
    explicit = tau * 2 * (spread + comm)
    impact = tau * 2 * k * sig / math.sqrt(252) * math.sqrt(part / 100) * 1e4
    one_sigma = sig * math.sqrt(days / 252) * tau / 2 * 1e4
    total = explicit + impact
    return explicit, impact, one_sigma, total, total / (gain * 100 / 12)


for aum in (100, 500, 1200, 3000):
    print(f"수탁고 {aum:>4}억: 평균 보수 {fee_bp(aum):.2f}bp")
for w in ([40, 35, 25], [90, 5, 5], [25, 25, 25, 25]):
    s = [x / sum(w) for x in w]
    h = sum(x * x for x in s)
    print(f"배정 {w}: HHI {h:.3f} · 유효 개수 {1 / h:.2f}")
cov = [[0.0064, 0.0000, -0.0001], [0.0000, 0.0009, 0.0001], [-0.0001, 0.0001, 0.0001]]   # 가상(연)
te, sh = risk_share(cov, [0.40, 0.35, 0.25])
alone = sum(w * math.sqrt(cov[i][i]) for i, w in enumerate([0.40, 0.35, 0.25]))
print(f"결합 추적 오차 {te:.2%} · 가중합 {alone:.2%} · 분산 효과 {1 - te / alone:.0%}")
print("위험 몫", [f"{x:.1%}" for x in sh])
for sig in (0.10, 0.18, 0.40, 0.604):
    ex, im, risk, tot, pay = transition(sig)
    print(f"변동성 {sig:.1%}: 명시 {ex:.1f} + 충격 {im:.1f} = {tot:.1f}bp · ±{risk:.1f}bp · 회수 {pay:.1f}개월")
