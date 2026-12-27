# 비용 공시 표를 다시 계산한다. 보수·수탁고·가입자 수는 화면 처음 값(가상 예시)이다.
FUND_EOK, MEMBERS, YEARS = 3000, 2000, 20
# (운용사, 보수 bp, 실제 배정 %)  — 모의 운용사 세 곳
MGR = [("A", 35, 40), ("B", 25, 35), ("C", 15, 25)]
OTHER = [("OCIO 자문", 8), ("수탁", 2), ("사무관리", 4), ("거래 비용", 6), ("감사·전산", 2)]

def weighted_fee(rows):
    total = sum(max(0, a) for _, _, a in rows) or 1
    return sum(max(0, a) / total * fee for _, fee, a in rows)

def table(mgr_bp, other):
    return [("위탁 운용", mgr_bp)] + other

rows = table(weighted_fee(MGR), OTHER)
total = sum(bp for _, bp in rows)
for name, bp in rows:
    eok = FUND_EOK * bp / 10000
    print("%-7s %5.1f bp  연 %5.2f억  1인당 %5.1f만" % (name, bp, eok, eok * 10000 / MEMBERS))
eok = FUND_EOK * total / 10000
print("합계    %5.1f bp  연 %5.2f억  1인당 %5.1f만" % (total, eok, eok * 10000 / MEMBERS))
print("투자정책서 상한 24bp 대비 %+.1f bp" % (total - 24))

keep = (1 - total / 10000) ** YEARS
print("%d년 누적 영향 %.2f%%  (수익률 가정 없음)" % (YEARS, (keep - 1) * 100))
for r in (0.0, 0.05, 0.08):
    gross, net = (1 + r) ** YEARS, ((1 + r) * (1 - total / 10000)) ** YEARS
    print("  연 %d%% 가정: %.3f배 → %.3f배, 차이 %.3f, 비율 %.2f%%"
          % (r * 100, gross, net, gross - net, (net / gross - 1) * 100))

swap = [("A", 35, 25), ("B", 25, 35), ("C", 15, 40)]
print("배정을 A 25 · C 40 으로 바꾸면 위탁 보수 %.2f → %.2f bp"
      % (weighted_fee(MGR), weighted_fee(swap)))
