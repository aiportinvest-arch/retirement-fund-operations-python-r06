"""창 통계·브린슨 분해·심플렉스 투영을 손으로 따라갈 수 있는 작은 입력으로 다시 쓴다."""
import math


def win(r, b):
    cr = math.prod(1 + x for x in r)
    cb = math.prod(1 + x for x in b)
    d = [x - y for x, y in zip(r, b)]
    mu = sum(d) / len(d)
    te = math.sqrt(sum((x - mu) ** 2 for x in d) / (len(d) - 1) * 12)
    ex = cr ** (12 / len(r)) - cb ** (12 / len(r))
    return ex, te, ex / te if te else 0.0


def brinson(wp, wb, rp, rb):
    total_b = sum(w * r for w, r in zip(wb, rb))
    return [((p - q) * (y - total_b), q * (x - y), (p - q) * (x - y)) for p, q, x, y in zip(wp, wb, rp, rb)]


def project(v):
    cum = theta = 0.0
    for k, x in enumerate(sorted(v, reverse=True), 1):
        cum += x
        if x - (cum - 1) / k > 0:
            theta = (cum - 1) / k
    return [max(0.0, x - theta) for x in v]


r = [0.02, -0.01, 0.015, 0.03, -0.02, 0.01]
b = [0.015, -0.005, 0.01, 0.02, -0.01, 0.012]
ex, te, ir = win(r, b)
print(f"6개월 창: 초과수익(연) {ex:+.2%} · 추적 오차 {te:.2%} · 정보비율 {ir:.2f}")

wp, wb = [0.40, 0.35, 0.25], [0.40, 0.30, 0.30]
rp, rb = [0.9024, 0.1704, -0.0829], [1.1712, 0.1847, -0.0833]   # 화면 표의 12개월 수익
rows = brinson(wp, wb, rp, rb)
for name, row in zip("ABC", rows):
    print(f"운용사 {name}: 배분 {row[0]:+.2%} 선택 {row[1]:+.2%} 상호 {row[2]:+.2%} 합계 {sum(row):+.2%}")
al, se, it = (sum(row[i] for row in rows) for i in range(3))
gap = sum(w * x for w, x in zip(wp, rp)) - sum(w * x for w, x in zip(wb, rb))
print(f"합계: 배분 {al:+.2%} 선택 {se:+.2%} 상호 {it:+.2%} · 세 효과 합 {al + se + it:+.2%} · 기금−BM {gap:+.2%}")
for v in ([0.5, 0.4, 0.3], [2, -1, 0.1, 0.2], [-1, -2, 5]):
    print("투영", v, "→", [round(x, 4) for x in project(v)])
