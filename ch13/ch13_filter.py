"""기관별 최적화의 거르는 순서를 가상 3자산 36개월 자료로 다시 쓴다."""
import math, random

random.seed(13)
MU, SD = [0.008, 0.003, 0.002], [0.050, 0.012, 0.001]          # 주식·채권·현금(월, 가상)
R = [[random.gauss(MU[a], SD[a]) for a in range(3)] for _ in range(36)]
FUND = {"목표": 6.0, "변동성": 7.0, "낙폭": -3.0, "주식상한": 60, "현금최소": 10}


def stats(w):
    xs = [sum(w[a] * r[a] for a in range(3)) for r in R]
    m = sum(xs) / len(xs)
    vol = math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1) * 12)
    u = peak = 1.0
    mdd = 0.0
    for x in xs:
        u *= 1 + x
        peak = max(peak, u)
        mdd = min(mdd, u / peak - 1)
    return m * 12, vol, mdd


grid = [(i / 20, j / 20, (20 - i - j) / 20) for i in range(21) for j in range(21 - i)]
step1 = [w for w in grid if w[0] * 100 <= FUND["주식상한"] + 1e-9 and w[2] * 100 >= FUND["현금최소"] - 1e-9]
step2 = [w for w in step1 if stats(w)[1] * 100 <= FUND["변동성"] + 1e-9]
ranked = sorted(step2, key=lambda w: -stats(w)[0])
print("눈금 5%p 조합", len(grid), "→ 비중 제약", len(step1), "→ 변동성 제약", len(step2))
for tried, w in enumerate(ranked, 1):
    r, v, m = stats(w)
    if m * 100 >= FUND["낙폭"] - 1e-9:
        print(f"낙폭 확인 {tried}번째에서 통과")
        print("비중(주식·채권·현금)", [round(x * 100) for x in w])
        print(f"연 평균 {r:.1%} · 연 변동성 {v:.1%} · 최대 낙폭 {m:.1%}")
        print("목표 수익", "충족" if r * 100 >= FUND["목표"] else "미달")
        break
else:
    print("제약을 모두 지키는 조합 없음")
