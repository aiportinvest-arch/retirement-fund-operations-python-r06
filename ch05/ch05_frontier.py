"""가상 3자산으로 위험 기여와 효율선을 다시 쓴다(표준 라이브러리만)."""
import math

NAMES = ["주식", "채권", "현금"]
MU = [0.008, 0.003, 0.002]                      # 가상 월 평균 수익
SD = [0.050, 0.012, 0.001]                      # 가상 월 표준편차
RHO = [[1, -0.2, 0], [-0.2, 1, 0], [0, 0, 1]]   # 가상 상관
C = [[RHO[i][j] * SD[i] * SD[j] for j in range(3)] for i in range(3)]

def vol_rc(w):
    cw = [sum(C[i][j] * w[j] for j in range(3)) for i in range(3)]
    var = sum(w[i] * cw[i] for i in range(3))
    return math.sqrt(var * 12), [w[i] * cw[i] / var for i in range(3)]

def grid(step):
    n = round(100 / step)
    for a in range(n + 1):
        for b in range(n - a + 1):
            yield [a * step / 100, b * step / 100, (n - a - b) * step / 100]

def efficient(points):
    """변동성 오름차순으로 훑어 수익 최고 기록을 깨는 점만 남긴다."""
    best, keep = -math.inf, []
    for v, r, w in sorted(points, key=lambda p: (p[0], -p[1])):
        if r > best + 1e-12:
            keep.append((v, r, w))
            best = r
    return keep

w = [0.4, 0.5, 0.1]
vol, rc = vol_rc(w)
print(f"비중 40/50/10  연 변동성 {vol:.2%}")
for name, x, c in zip(NAMES, w, rc):
    print(f"  {name} 비중 {x:.0%} -> 위험 기여 {c:6.1%}")
print(f"  기여 합 {sum(rc):.6f}")

for step in (20, 10, 5):
    pts = [(vol_rc(x)[0], sum(p * m for p, m in zip(x, MU)) * 12, x)
           for x in grid(step)]
    eff = efficient(pts)
    print(f"눈금 {step:2d}%p  조합 {len(pts):4d}개  효율선 {len(eff):3d}개  "
          f"최저 변동성 {eff[0][0]:.2%}  최고 수익 {eff[-1][1]:.2%}")
