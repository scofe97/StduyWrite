# 09-01 §4 정책이 붙는 순서에 따라 워크로드의 기본값이 바뀐다.
# 본문(저자 9.3.3 "gotcha"): ALLOW 인가 정책이 하나 이상 적용되면 그 워크로드로 가는 접근은 기본 거부가 된다.
#       처방은 메시 전역에 전부 거부 정책(spec: {}, action 생략 기본값 ALLOW)을 먼저 까는 것이다.
# 가운데 상태가 사고를 흐리는 자리다 — 허용도 거부도 적지 않은 요청이 막힌다.
# 위 우회 경로가 권장 순서(정책 없음 -> 전부 거부 먼저 적용 -> 명시한 것만 허용)를 보인다.
# 두 결과는 저자가 적용하지 않고 "mentally examine" 한 예측이라 응답값을 적지 않는다(적대적 검증 2026-08-31).
# 타입 스펙: type-state — 주체 하나(워크로드의 인가 기본값)의 상태 전이. 시작점 · 상태 3 · 종료점,
#           전이 라벨은 event [guard] 형태, coral 은 사고가 뒤집히는 상태 하나에.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

W, H = 1000, 560
d = D(W, H, "ISTIO IN ACTION · 09-01 §4",
      "허용을 하나 적으면 나머지가 닫힌다",
      "정책이 없을 때는 전부 허용이다. 워크로드에 ALLOW 정책 하나만 붙이면 기본값이 갑자기 거부로 "
      "뒤집힌다. 메시 전역에 전부 거부 정책(spec: {}, 규칙 없는 ALLOW)을 먼저 깔아 두면 허용 목록만 관리한다.",
      "전부 거부 정책(spec: {}, 규칙 없는 ALLOW)을 먼저 깔면 허용할 것만 적으면 됩니다")

CY, SW, SH = 276, 280, 72
XS = [36, 360, 684]

def state(x, name, sub, focal=False):
    y = CY - SH / 2
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{SW}" height="{SH}" rx="8" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    else:
        d.box(x, y, SW, SH, PAPER2, RULE, 1.0, 8)
    d.t(x + SW / 2, y + 30, name, 14, ACC if focal else INK, KR, "middle", 600)
    d.t(x + SW / 2, y + 52, sub, 12, MUTED, KR)

# 시작점은 첫 상자(x=36) 왼쪽에 둔다. 종료점 쪽 여백과 대칭으로 맞춘다.
d.o.append(f'<circle cx="12" cy="{CY}" r="6" fill="{INK}"/>')
d.o.append(f'<circle cx="988" cy="{CY}" r="8" fill="none" stroke="{INK}" stroke-width="1.2"/>')
d.o.append(f'<circle cx="988" cy="{CY}" r="5" fill="{INK}"/>')

d.arrow([(24, CY), (XS[0] - 2, CY)], MUTED, "ar", 1.4)
d.arrow([(XS[0] + SW, CY), (XS[1] - 2, CY)], ACC, "acc", 1.5)
d.arrow([(XS[1] + SW, CY), (XS[2] - 2, CY)], MUTED, "ar", 1.4)
d.arrow([(XS[2] + SW, CY), (974, CY)], MUTED, "ar", 1.4)

# 권장 경로: 정책 없음에서 전부 거부 정책(spec: {})을 먼저 깔아 바로 명시적 허용 상태로 간다.
BY = 148
d.arrow([(XS[0] + SW / 2, CY - SH / 2), (XS[0] + SW / 2, BY), (XS[2] + SW / 2, BY), (XS[2] + SW / 2, CY - SH / 2 - 2)], MUTED, "ar", 1.4)
d.t((XS[0] + XS[2] + SW) / 2, BY - 28, "권장: 메시 전역 전부 거부 먼저 적용", 12, INK, KR, "middle", 600)
d.t((XS[0] + XS[2] + SW) / 2, BY - 10, "[spec: {} · 규칙 없는 ALLOW]", 11, MUTED, KR)

state(XS[0], "정책 없음", "전부 허용")
state(XS[1], "조용한 기본 거부", "ALLOW 에 맞아야 통과", focal=True)
state(XS[2], "명시한 것만 허용", "전부 거부(spec: {}) + ALLOW")

d.t((XS[0] + SW + XS[1]) / 2, CY - 74, "ALLOW 하나 추가", 12, ACC, KR, "middle", 600)
d.t((XS[0] + SW + XS[1]) / 2, CY - 56, "[전부 거부 없이]", 11, MUTED, KR)
d.t((XS[1] + SW + XS[2]) / 2, CY - 74, "전부 거부 추가", 12, MUTED, KR, "middle", 600)
d.t((XS[1] + SW + XS[2]) / 2, CY - 56, "[spec: {} · 전역]", 11, MUTED, KR)

OY = CY + SH / 2 + 40
d.box(XS[1] - 60, OY, 420, 108, PAPER2, RULE, 1.0, 6)
d.t(XS[1] - 44, OY + 26, "가운데 상태에서 벌어지는 일", 12, ACC, KR, "start", 600)
d.t(XS[1] - 44, OY + 52, "/api/catalog   ->  허용 (경로 일치)", 11, MUTED, MONO, "start")
d.t(XS[1] - 44, OY + 74, "/hello/world   ->  거부 (일치 정책 없음)", 11, MUTED, MONO, "start")
d.t(XS[1] - 44, OY + 96, "허용·거부 모두 없는 요청 차단", 11, SOFT, KR, "start")
d.line(XS[1] + 110, CY + SH / 2, XS[1] + 110, OY, MUTED, 1.0, "3 5")

d.legend(504, [("사고가 뒤집히는 상태", ACC)])
d.save("09-01.default-flip.svg")
