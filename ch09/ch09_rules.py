"""9장: 주식 비중 규칙 셋과 유동성 사다리(입력은 예시)."""
clamp = lambda x, lo, hi: max(lo, min(hi, x))


def eq_member(age):            # 가입자 화면 "하향"(은퇴 60)
    return clamp(0.2 + 0.02 * (60 - age), 0.2, 0.8)


def eq_dflt(age):              # 디폴트 비교 "생애주기"
    return clamp((110 - age) / 100, 0.2, 0.9)


def eq_design(age):            # 목표일 설계: 80→30, 25년
    return 0.3 + 0.5 * clamp((60 - age) / 25, 0, 1)


print("나이  하향  생애주기  설계")
for age in (25, 35, 45, 55, 65):
    print(f"{age:>3} {eq_member(age):>6.0%}"
          f"{eq_dflt(age):>8.0%}{eq_design(age):>7.0%}")

# 해마다의 순지급(억 원): 화면 표의 가상 기금 값
need = [137.0, 23.1, 29.2, 34.5, 39.1,
        42.9, 46.1, 48.8, 51.0, 52.7]
print("\n맞춤  지금 살 금액  모자람")
for n in (3, 5, 7, 10):
    buy = sum(v / 1.035 ** u
              for u, v in enumerate(need[:n], 1))
    print(f"{n:>2}년 {buy:>10.1f} {sum(need[n:]):>9.1f}")
print(f"첫해 몫: {need[0] / sum(need[:5]):.0%} (앞 5년 가운데)")
