"""듀레이션·헤지 비율·곡선 충격을 작은 가상 부채에 적용한다."""


def pvs(net, d):
    return [(u, v / (1 + d) ** u) for u, v in enumerate(net) if u > 0]


def duration(net, d):
    s = sum(x for _, x in pvs(net, d))
    return sum(u * x for u, x in pvs(net, d)) / s / (1 + d)


net = [0.0] + [50.0] * 5 + [40.0] * 10 + [20.0] * 15     # 30년 순지급(억)
d = 0.035
L = sum(x for _, x in pvs(net, d))
D = duration(net, d)
print(f"부채 {L:.1f}억 · 수정 듀레이션 {D:.2f}년")

A, w, DB = 600.0, 0.5, 7.0
ratio = A * w * DB / (L * D)
need = 0.8 * L * D / (A * DB)
print(f"헤지 비율 {ratio:.1%} · 80%에 필요한 채권 비중 {need:.1%}")
for bp in (-100, -10, 10, 100):
    dy = bp / 10000
    lin = -A * w * DB * dy + L * D * dy
    exact = sum(x for _, x in pvs(net, d + dy)) - L
    bond = -DB * dy * A * w
    print(f"{bp:+4d}bp  1차 근사 {lin:+7.2f}억  부채를 다시 할인 {bond - exact:+7.2f}억")

b = [0.0, 0.0, 0.0]                                       # 1~3년, 4~10년, 11년~
for u, x in pvs(net, d):
    b[0 if u <= 3 else 1 if u <= 10 else 2] += -u / (1 + d) * x
print("칸별 부채 민감도(억):", [round(v) for v in b])
s = 0.005
for name, dy in (("평행", (s, s, s)), ("가팔라짐", (-s, 0, s)),
                 ("평탄화", (s, 0, -s)), ("중기만", (0, s, 0))):
    print(name, "부채 변화", round(sum(k * y for k, y in zip(b, dy)), 1), "억")
