"""비중 정수화, 봉인 관문, 대체 해시를 파이썬으로 다시 쓴 것 (가상 입력)."""
import hashlib
import math


def to_percent(weights):
    """내림한 뒤 모자란 %p 를 나머지가 큰 자산부터 1씩 준다."""
    total = sum(weights) or 1
    raw = [w / total * 100 for w in weights]
    out = [math.floor(x) for x in raw]
    order = sorted(range(len(raw)), key=lambda i: (out[i] - raw[i], i))
    for i in order[: 100 - sum(out)]:
        out[i] += 1
    return out


for w in ([20, 20, 50, 10], [1, 1, 1, 0], [30, 30, 30, 0], [33, 17, 41, 6]):
    plain = [round(x / sum(w) * 100) for x in w]
    print(f"입력 {w}: 반올림 합 {sum(plain):3d} / 큰 나머지 {to_percent(w)} 합 {sum(to_percent(w))}")


def try_seal(history, weights, body, why):
    if sum(weights) <= 0:
        return "거절: 비중 합 0"
    if history and history[-1][0] == body:
        return "거절: 바뀐 조항 없음"
    if history and not why.strip():
        return "거절: 이유 없음"
    history.append((body, why.strip() or "최초 제정"))
    return f"v{len(history)} 봉인 " + hashlib.sha256(body.encode()).hexdigest()[:12]


hist = []
for weights, body, why in (([0, 0, 0, 0], "A", ""), ([20, 20, 50, 10], "A", ""),
                           ([20, 20, 50, 10], "A", "다시"), ([25, 20, 45, 10], "B", " "),
                           ([25, 20, 45, 10], "B", "위원회 심의")):
    print(try_seal(hist, weights, body, why))


def fnv(text):
    h = 0x811C9DC5
    for ch in text:
        h = ((h ^ ord(ch)) * 0x01000193) & 0xFFFFFFFF
    return "fnv" + format(h, "x")


print("대체 해시:", fnv("abc"), "/", fnv("abd"))
