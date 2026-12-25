# 13-03 §2 — 선언 실패 3양상 매트릭스 (스키마 오류 · 참조 거부 · 구현 미지원)
# 타입 스펙: type-dp-security-matrix
# 세 실패 상황 × 세 관측 열(apply, status, 진단 초점)을 화살표 없는 행렬로 대조하고, 가장 잡기 어려운 구현 미지원 status 공백 셀 1곳을 focal 로 강조한다.
# 모든 좌표는 4의 배수이며, viewBox 폭 920 으로 본문 가독성을 유지한다.
import sys; sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO

W, H = 920, 404
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 13-03",
    "조용한 실패 세 양상 대조",
    "스키마 오류, 크로스 네임스페이스 참조 거부, 컨트롤러 미지원 세 상황에서 apply 결과와 status 기록, 진단 초점이 어떻게 갈리는지 비교한 행렬입니다.",
    lead="apply 는 API 서버가, status 는 컨트롤러가 채우므로 컨트롤러 미지원 시 오류 없이 status 만 비어 남습니다",
)

COLS = [
    (24, 224, "실패 상황"),
    (260, 124, "apply"),
    (396, 260, "status"),
    (668, 228, "진단 초점"),
]

HDR_Y, HDR_H = 96, 40
for x, w, title in COLS:
    d.box(x, HDR_Y, w, HDR_H, PAPER2, RULE, 0.9, 6)
    d.t(x + w // 2, HDR_Y + 25, title, 13, INK, KR, "middle", 600)

ROWS = [
    (
        ("스키마 오류", "없는 필드 · 타입 위반", BAD),
        ("실패", None, BAD, False),
        ("미생성", "오브젝트 저장 거부", BAD, False),
        ("명령 에러 즉시 확인", None, BAD),
    ),
    (
        ("참조 거부", "ReferenceGrant 누락", WARN),
        ("성공", None, OK, False),
        ("ResolvedRefs: False", "RefNotPermitted", WARN, False),
        ("status reason 조회", None, WARN),
    ),
    (
        ("구현 미지원", "Istio 1.32 + UDPRoute", MUTED),
        ("성공", None, OK, False),
        ("status 공백", "감시 컨트롤러 부재", ACC, True),
        ("빈 값 · 0 여부 점검", None, MUTED),
    ),
]

ROW_Y0, ROW_H, STRIDE = 148, 56, 68
for r, (c0, c1, c2, c3) in enumerate(ROWS):
    y = ROW_Y0 + r * STRIDE

    # Col 0: 실패 상황
    x, w, _ = COLS[0]
    t0, s0, col0 = c0
    stroke0 = col0 if col0 != MUTED else RULE
    d.box(x, y, w, ROW_H, PAPER2, stroke0, 1.1, 6)
    d.t(x + 14, y + 24, t0, 13, INK if col0 == MUTED else col0, KR, "start", 600)
    d.t(x + 14, y + 44, s0, 12, MUTED, KR, "start")

    # Col 1: apply
    x, w, _ = COLS[1]
    t1, _, col1, _ = c1
    d.box(x, y, w, ROW_H, PAPER2, col1, 1.1, 6)
    d.t(x + w // 2, y + 33, t1, 13, col1, KR, "middle", 600)

    # Col 2: status (Row 2 focal 1곳)
    x, w, _ = COLS[2]
    t2, s2, col2, focal = c2
    if focal:
        d.tone(x, y, w, ROW_H, ACC, r=6, op="14", sw=1.4)
    else:
        d.box(x, y, w, ROW_H, PAPER2, col2, 1.1, 6)
    fam2 = MONO if not any("가" <= ch <= "힣" for ch in t2) else KR
    d.t(x + w // 2, y + 24, t2, 13, col2, fam2, "middle", 600)
    fam2s = MONO if not any("가" <= ch <= "힣" for ch in s2) else KR
    d.t(x + w // 2, y + 44, s2, 12, ACC if focal else MUTED, fam2s, "middle")

    # Col 3: 진단 초점
    x, w, _ = COLS[3]
    t3, _, col3 = c3
    stroke3 = col3 if col3 != MUTED else RULE
    d.box(x, y, w, ROW_H, PAPER2, stroke3, 1.1, 6)
    d.t(x + w // 2, y + 33, t3, 12, INK if col3 == MUTED else col3, KR, "middle", 600)

d.legend(356, [("즉시 차단", BAD), ("사유 기록", WARN), ("apply 통과", OK), ("무응답 핵심", ACC)])
d.save("13-03-three-failure-modes.svg")
print("ok")
