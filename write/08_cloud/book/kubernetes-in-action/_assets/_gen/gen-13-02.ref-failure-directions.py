# 13-02 §1 — 네 가지 참조·엔드포인트 실패의 apply·Gateway·Route status·HTTP 응답 비교 행렬
# 타입 스펙: type-dp-security-matrix
# 커넥터 없는 순수 행렬. 각 행이 실패 시나리오, 각 열이 관측 지점이며 focal 1곳(backendRefs 오류의 Route status)을 강조한다.
# 값 출처: Gateway API v1.7.1 shared_types.go (RouteStatus.Parents, Accepted, ResolvedRefs), httproute_types.go (500/503/404)
import sys; sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 444
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 13-02 §1",
    "참조 실패 방향별 status와 HTTP 응답",
    "없는 Gateway 이름, 리스너·호스트 불일치, backendRefs 오류, Ready 파드 0개 네 시나리오에서 "
    "kubectl apply, Gateway status, Route status.parents[], HTTP 응답 코드가 어떻게 갈리는지 비교한 행렬입니다.",
    lead="네 경우 모두 apply는 성공하며, Accepted는 위쪽(부모)·ResolvedRefs는 아래쪽(백엔드)을 진단합니다",
)

COLS = [
    (20,  196, "실패 시나리오", "원인 구분"),
    (228,  84, "apply", "API 서버"),
    (324, 152, "Gateway status", "listeners[]"),
    (488, 336, "Route status.parents[]", "conditions"),
    (836, 104, "HTTP 응답", "클라이언트"),
]

HDR_Y, HDR_H = 100, 48
for x, w, t1, t2 in COLS:
    d.box(x, HDR_Y, w, HDR_H, PAPER2, RULE, 1.0, 6)
    d.t(x + w // 2, HDR_Y + 20, t1, 13, INK, KR if any("가" <= c <= "힣" for c in t1) else MONO, "middle", 600)
    d.t(x + w // 2, HDR_Y + 38, t2, 12, MUTED, KR if any("가" <= c <= "힣" for c in t2) else MONO, "middle")

# (시나리오1, 시나리오2, [(line1, line2, color, focal), ...])
ROWS = [
    ("없는 Gateway 이름", "소유 컨트롤러 없음", [
        ("성공", None, OK, False),
        ("attachedRoutes: 0", "기존 Gateway", WARN, False),
        ("parents: []", "빈 배열 (미기록)", WARN, False),
        ("404", "Not Found", BAD, False),
    ]),
    ("리스너 · 호스트 불일치", "위쪽 결합 거부", [
        ("성공", None, OK, False),
        ("attachedRoutes: 0", None, WARN, False),
        ("Accepted: False", "NoMatchingParent · NoMatchingListenerHostname", WARN, False),
        ("404", "Not Found", BAD, False),
    ]),
    ("backendRefs 오류", "미존재 · 권한 누락", [
        ("성공", None, OK, False),
        ("attachedRoutes: 1", None, INFO, False),
        ("Accepted: True · ResolvedRefs: False", "BackendNotFound · RefNotPermitted", ACC, True),
        ("500", "내부 오류", BAD, False),
    ]),
    ("Ready 파드 0개", "유효 Service · 무엔드포인트", [
        ("성공", None, OK, False),
        ("attachedRoutes: 1", None, INFO, False),
        ("Accepted: True · ResolvedRefs: True", "참조 해석 정상", OK, False),
        ("503", "엔드포인트 없음", WARN, False),
    ]),
]

ROW_Y0, ROW_H, STRIDE = 160, 52, 58
for idx, (s1, s2, cells) in enumerate(ROWS):
    y = ROW_Y0 + idx * STRIDE
    # Label cell
    x0, w0 = COLS[0][0], COLS[0][1]
    d.box(x0, y, w0, ROW_H, PAPER2, RULE, 0.9, 4)
    d.t(x0 + 12, y + 22, s1, 13, INK, KR, "start", 600)
    d.t(x0 + 12, y + 41, s2, 12, MUTED, KR, "start")

    for cidx, (l1, l2, col, focal) in enumerate(cells):
        x, w = COLS[cidx + 1][0], COLS[cidx + 1][1]
        if focal:
            d.tone(x, y, w, ROW_H, ACC, r=4, op="18", sw=1.5)
        else:
            d.tone(x, y, w, ROW_H, col, r=4, op="10", sw=0.9)
        fam1 = KR if any("가" <= ch <= "힣" for ch in l1) else MONO
        sz1 = 12 if (cidx == 2 and len(l1) > 20) else 13
        if l2:
            d.t(x + w // 2, y + 21, l1, sz1, col if focal else INK, fam1, "middle", 600)
            fam2 = KR if any("가" <= ch <= "힣" for ch in l2) else MONO
            d.t(x + w // 2, y + 40, l2, 12, col if focal else MUTED, fam2, "middle")
        else:
            d.t(x + w // 2, y + 31, l1, sz1, col, fam1, "middle", 600)

d.legend(396, [
    ("정상 · 통과", OK),
    ("부모 결합됨", INFO),
    ("미결합 · 경고", WARN),
    ("위·아래 분기 (focal)", ACC),
    ("404 · 500 오류", BAD),
])

d.save("13-02-ref-failure-directions.svg")
print("ok")
