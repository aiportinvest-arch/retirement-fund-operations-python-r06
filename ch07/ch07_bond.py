"""가상 채권의 정확한 가격 변화와 듀레이션·볼록성 근사를 비교한다."""

COUPON, YIELD, YEARS = 0.035, 0.035, 7          # 가상: 액면 100, 연 1회 이표

def price(y):
    cash = [COUPON * 100] * YEARS
    cash[-1] += 100
    return sum(c / (1 + y) ** t for t, c in enumerate(cash, 1))

def dur_cvx(y):
    cash = [COUPON * 100] * YEARS
    cash[-1] += 100
    pv = [c / (1 + y) ** t for t, c in enumerate(cash, 1)]
    p = sum(pv)
    dur = sum(t * v for t, v in enumerate(pv, 1)) / p / (1 + y)
    cvx = sum(t * (t + 1) * v for t, v in enumerate(pv, 1)) / p / (1 + y) ** 2
    return dur, cvx

p0 = price(YIELD)
D, C = dur_cvx(YIELD)
print(f"가격 {p0:.2f}  수정 듀레이션 {D:.3f}  볼록성 {C:.2f}")
print("금리 변화  정확값   1차 근사  2차 근사  2차 오차")
for bp in (-200, -100, 100, 200, 300):
    dy = bp / 10000
    exact = price(YIELD + dy) / p0 - 1
    first = -D * dy
    second = first + 0.5 * C * dy * dy
    print(f"{bp:+6d}bp  {exact:7.2%}  {first:8.2%}  {second:8.2%}  "
          f"{(second - exact) * 10000:+6.1f}bp")

# 화면 처음 값(듀레이션 6, 볼록성 50)을 그대로 넣은 계산
AUM, WB = 5000, 0.526                           # 억원, 2026-08 채권 비중(화면 53%)
chg = -6 * 0.01 + 0.5 * 50 * 0.01 ** 2
print(f"화면 값: 채권 {chg:.2%}  기금 {WB * chg:.2%}  금액 {WB * chg * AUM:.0f}억")
