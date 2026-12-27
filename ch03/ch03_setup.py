"""설립 10년 손익과 손익분기 규모 (화면 처음 값)."""


def run(fee=24, aum=3000.0, flow=1500, ret=4, fixed=25, varbp=6, years=10):
    rows, cum = [], 0.0
    for year in range(1, years + 1):
        nxt = aum * (1 + ret / 100) + flow
        avg = (aum + nxt) / 2
        fx = fixed * 1.03 ** (year - 1)
        rev, cost = avg * fee / 10000, fx + avg * varbp / 10000
        cum += rev - cost
        be_year = fx / ((fee - varbp) / 10000) if fee > varbp else None
        rows.append((year, nxt, avg, rev, cost, cum, be_year))
        aum = nxt
    return rows


def first_black(rows):
    return next((r[0] for r in rows if r[3] >= r[4]), None)


print("연차  기말    평균   수입  비용   누적  그해분기")
for y, end, avg, rev, cost, cum, be in run():
    print(f"{y:3d}{end:8,.0f}{avg:8,.0f}{rev:6.1f}{cost:6.1f}{cum:7.1f}{be:8,.0f}")
print("연간 흑자", first_black(run()), "년차")

print("보수bp  연간흑자  첫해식 손익분기(억)  10년 누적")
for fee in (15, 20, 24, 30, 40):
    rows = run(fee)
    y = first_black(rows)
    print(f"{fee:5d} {str(y) + '년차' if y else '없음':>8} "
          f"{25 / ((fee - 6) / 10000):14,.0f} {rows[-1][5]:12.1f}")

for flow in (500, 1500, 3000):
    y = first_black(run(flow=flow))
    print(f"순유입 {flow:4d}억: 연간 흑자 {str(y) + '년차' if y else '10년 안 없음'}")

print("유형 예시값(보수·고정비·변동비)으로 눌렀을 때")
for name, fee, fixed, varbp in (("금융기관 개방형", 24, 25, 6), ("연합형", 15, 18, 5),
                                ("공공기관 개방형", 10, 14, 4)):
    rows = run(fee, fixed=fixed, varbp=varbp)
    y = first_black(rows)
    print(f"  {name}: 흑자 {str(y) + '년차' if y else '없음'}")
    print(f"    손익분기 {fixed / ((fee - varbp) / 10000):,.0f}억, "
          f"10년 누적 {rows[-1][5]:.1f}억")
