"""한 지표의 단계와 종합 단계를 가상 값으로 다시 쓴다."""

def stage(v, th, direction):                  # direction -1: 낮을수록 나쁨, +1: 높을수록 나쁨
    return sum(1 for t in th if (v - t) * direction >= 0)

def composite(stages, rule=(2, 14, 2, 8, 3)):
    known = [s for s in stages if s is not None]
    if len(known) < 4:
        return None
    n_crisis_min, sc_crisis, n_warn_min, sc_warn, sc_watch = rule
    score = sum(known)
    warn = sum(s >= 2 for s in known)
    crisis = sum(s == 3 for s in known)
    if crisis >= n_crisis_min or score >= sc_crisis:
        return "위기"
    if warn >= n_warn_min or score >= sc_warn:
        return "경고"
    return "주의" if score >= sc_watch else "정상"

DOWN = (-0.08, -0.15, -0.25)
UP = (0.25, 0.32, 0.42)
for v in (-0.05, -0.08, -0.1499, -0.15, -0.30):
    print(f"3개월 수익 {v:+.2%} → 단계 {stage(v, DOWN, -1)}")
for mult, name in ((0.8, "민감"), (1.0, "보통"), (1.25, "둔감")):
    th = [t * mult for t in UP]
    print(f"{name}: 변동성 27% → 단계 {stage(0.27, th, 1)} · 경계 {[round(t * 100, 1) for t in th]}")
cases = {"한 지표만 위기": [3, 0, 0, 0], "경고 두 개": [2, 2, 0, 0], "주의 셋": [1, 1, 1, 0],
         "주의 여덟": [1] * 8, "위기 두 개": [3, 3, 0, 0], "자료 3개": [3, 3, 3]}
for name, st in cases.items():
    print(f"{name}: 점수 {sum(st)} → 기본 {composite(st)} · 엄격 {composite(st, (1, 10, 1, 5, 2))}")
