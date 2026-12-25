# 13-02 §3 — matches AND·OR 결합, 5단계 구체성 우선순위, 3단계 타이브레이크 판정 흐름도
# 타입 스펙: type-flowchart
# 근거: Gateway API v1.7.1 apis/v1/httproute_types.go (HTTPRouteRule.Matches 우선순위·타이브레이크·404)
# RegularExpression 우선순위는 명세상 implementation-specific 이므로 5단계 밖 별도 주석 상자로 명시했다.
import sys; sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 704
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 13-02 §3",
    "matches 결합과 구체성 우선순위 판정",
    "HTTP 요청이 Host 일치 뒤 matches 내부 AND·항목 간 OR 판정을 거쳐, 후보가 없으면 404를 받고 "
    "여럿이면 Gateway 전체 Route 기준 5단계 구체성 우선순위와 3단계 타이브레이크로 단일 규칙을 고르는 흐름도입니다.",
    lead="판정 범위는 한 HTTPRoute가 아니라 해당 Gateway에 붙은 모든 적용 가능 Route 전체입니다",
)

def diamond(cx, cy, hw, hh, txt, c=INFO):
    pts = f"{cx},{cy-hh} {cx+hw},{cy} {cx},{cy+hh} {cx-hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.2"/>')
    d.t(cx, cy + 5, txt, 13, INK, KR, "middle", 600)

# 시작 oval
d.o.append(f'<rect x="116" y="100" width="288" height="48" rx="24" fill="{INFO}14" stroke="{INFO}" stroke-width="1.2"/>')
d.t(260, 129, "시작: HTTP 요청 (Host 일치)", 13, INK, KR, "middle", 600)

# Step 1: matches 결합
d.arrow([(260, 148), (260, 178)], INFO, "info")
d.tone(68, 180, 384, 68, INFO, r=6, op="12", sw=1.1)
d.t(260, 206, "1. matches 3층 결합 평가", 13, INK, KR, "middle", 600)
d.t(260, 230, "한 항목 내부: AND  ·  배열 항목 간: OR", 12, MUTED, KR, "middle")

# Decision 1: 후보 규칙?
d.arrow([(260, 248), (260, 274)], INFO, "info")
diamond(260, 312, 68, 36, "후보 규칙?", INFO)

# Right exit: 0개 -> 404
d.arrow([(328, 312), (464, 312)], BAD, "bad")
d.t(396, 302, "0개 (미매칭)", 12, BAD, KR, "middle", 600)
d.tone(468, 284, 212, 56, BAD, r=6, op="14", sw=1.2)
d.t(574, 308, "HTTP 404 반환", 13, BAD, KR, "middle", 600)
d.t(574, 328, "규칙 미일치 필수 응답", 12, MUTED, KR, "middle")

# Down exit: 1개 이상 -> Step 2 (focal ACC)
d.arrow([(260, 348), (260, 380)], ACC, "acc")
d.t(272, 368, "1개 이상", 12, ACC, KR, "start", 600)

# Step 2: 5단계 구체성 우선순위 (focal)
d.tone(36, 384, 464, 112, ACC, r=6, op="16", sw=1.5)
d.t(268, 410, "2. 구체성 5단계 우선순위 (Gateway 전체 Route)", 13, ACC, KR, "middle", 600)
d.t(268, 438, "1 Exact > 2 최장 PathPrefix > 3 Method", 12, INK, KR, "middle")
d.t(268, 466, "4 Header 수 > 5 QueryParam 수", 12, INK, KR, "middle")

# Side note: RegularExpression
d.box(556, 400, 324, 80, PAPER2, RULE, 1.0, 6)
d.t(718, 428, "RegularExpression (구현별)", 13, MUTED, KR, "middle", 600)
d.t(718, 452, "정규식 방언 · 우선순위 위치는", 12, MUTED, KR, "middle")
d.t(718, 470, "구현체별 정의 (5단계 고정 밖)", 12, MUTED, KR, "middle")
d.line(500, 440, 556, 440, RULE, 1.0, "4 4")

# Decision 2: 동률 남음?
d.arrow([(260, 496), (260, 522)], INFO, "info")
diamond(260, 560, 68, 36, "동률 남음?", INFO)

# Right exit (Yes -> Step 3 타이브레이크 -> 최종 실행)
d.arrow([(328, 560), (404, 560)], WARN, "warn")
d.t(366, 550, "동률", 12, WARN, KR, "middle", 600)

d.tone(408, 524, 276, 72, WARN, r=6, op="12", sw=1.2)
d.t(546, 550, "3. 타이브레이크 3단계", 13, WARN, KR, "middle", 600)
d.t(546, 574, "생성 시각 → {ns}/{name} → 목록 순서", 12, INK, KR, "middle")

d.arrow([(684, 560), (732, 560)], OK, "ok")

# Final OK box
d.tone(736, 532, 152, 56, OK, r=6, op="14", sw=1.2)
d.t(812, 556, "승리 rule 실행", 13, OK, KR, "middle", 600)
d.t(812, 576, "필터 · 백엔드 전달", 12, MUTED, KR, "middle")

# Down exit from Decision 2 (단독 승자 -> orthogonal rejoin to Final OK)
d.arrow([(260, 596), (260, 632), (812, 632), (812, 590)], OK, "ok")
d.t(520, 622, "단독 승자 확정", 12, OK, KR, "middle", 600)

d.legend(652, [
    ("매칭 평가", INFO),
    ("5단계 구체성 (focal)", ACC),
    ("동률 타이브레이크", WARN),
    ("승리 rule 확정", OK),
    ("미매칭 404", BAD),
])

d.save("13-02.match-precedence.svg")
print("ok")
