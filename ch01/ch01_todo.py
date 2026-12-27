"""업무 지도의 할 일 목록 규칙을 파이썬으로 다시 쓴 것 (가상 입력)."""

BANNED = ["\uac1c\uc778\uc815\ubcf4", "\uaddc\uc815", "\uc9c0\uce68",
          "\ubc29\ud5a5\uc131", "Lorem", "TODO"]


def module_rows(sealed, stage, excess_gap, path):
    """(이름, 다음 할 일, 경고) 여덟 줄. excess_gap 은 1년 수익률 - BM."""
    if stage >= 2:
        risk = "임시 위원회(5영업일 안)"
    elif stage == 1:
        risk = "주의 지표 다음 달 관찰"
    else:
        risk = "정기 관찰"
    return [
        ("제도 대응", "개정안 국회 상태 확인", False),
        ("수탁법인 설립", "인가 준비 점검 15개 남음", False),
        ("투자정책서", "하한 재심의" if sealed else "초안을 봉인해 해시 남기기", not sealed),
        ("상품·포트폴리오", "마지막 재조정 확인", False),
        ("위험관리", risk, stage >= 2),
        ("성과평가·공시", "월말 보고서 내보내기", excess_gap < -0.02),
        ("가입자", "보수 영향 확인", path == "cash"),
        ("수탁자책임", "점검표 10개 남음", False),
    ]


def todo_list(rows, linked, done=()):
    todo = [f"{name}: {nxt}" for name, nxt, warn in rows if warn]
    todo += ["제도: " + rows[0][1], "수탁자책임: " + rows[7][1]] + linked
    return [t for t in todo if t not in done]


LINKED = ["위탁 점검 B", "위탁 점검 C", "인가 요건"]
CASES = [
    ("처음 상태(봉인 전, 경고)", False, 2, 0.008, "fixed"),
    ("투자정책서 봉인 뒤", True, 2, 0.008, "fixed"),
    ("봉인 + 종합 단계 정상", True, 0, 0.008, "fixed"),
    ("원리금 경로 + BM 대비 -3%p", False, 2, -0.03, "cash"),
]
for label, sealed, stage, gap, path in CASES:
    left = todo_list(module_rows(sealed, stage, gap, path), LINKED)
    print(f"{label}: {len(left)}건 / 맨 앞 = {left[0]}")

left = todo_list(module_rows(False, 2, 0.008, "fixed"), LINKED,
                 done=("제도: 개정안 국회 상태 확인",))
print("제도 줄에 체크한 뒤:", len(left), "건")

for text in ["투자정책서 제6장 절차", "TODO: 문구 다듬기", "내부 \uc9c0\uce68에 따라"]:
    hit = [w for w in BANNED if w in text]
    print("문구 점검:", "통과" if not hit else f"걸림 {len(hit)}개")
