# 00-03 §5 SPIFFE 쪽 자리와 Istio 의 부품(이 노트의 역할 비교).
# 값 근거(본문 00-03 §5, Istio 보안 문서 Identity provisioning):
#   - 에이전트: 개인 키·CSR 을 만들고 받은 인증서를 Envoy SDS API 로 건넨다.
#   - Istio CA(istiod): CSR 의 자격 증명을 검증하고 서명해 인증서를 발급한다.
#   - 서비스 프록시(Envoy): 받은 신원으로 자기를 밝힌다.
#   - 선택: SVID 형식(X.509·JWT) 중 X.509 선택, SAN URI 확장에 SPIFFE ID 인코딩 → auto mTLS.
# 타입 스펙: type-swimlane — 같은 자리를 규격과 구현이라는 두 주체로 갈라 나란히 놓는 것이 논점이다.
#           레인마다 같은 열에 대응하는 항목을 두고 열 사이에 화살표를 둔다.
#           축약: accent 는 그 대응이 낳은 결과(auto mTLS) 하나에 건다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, INFO, PAPER2, RULE, KR, MONO

W, H = 1000, 580


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


d = D(W, H, "ISTIO IN ACTION · 00-03 §5",
      "신원 발급의 세 일을 Istio 의 세 부품이 나눠 맡는다",
      "위 레인이 SPIFFE 쪽에서 본 역할이고 아래 레인이 그 일을 맡는 Istio 부품이다. X.509 를 고른 덕에 "
      "워크로드끼리 상호 인증까지 되고, 색이 붙은 칸이 그 결과의 이름이다.",
      "에이전트는 곁에서 건네고 CA 는 istiod 안에서 서명합니다")

LANE_H, LANE_Y0 = 124, 140
lanes = [("SPIFFE 쪽 자리", "역할 비교"), ("Istio 구현", "무엇이 맡나")]
for k, (name, sub) in enumerate(lanes):
    top = LANE_Y0 + k * LANE_H
    d.line(0, top, W, top, RULE, 0.8)
    d.t(20, top + 52, name, 13, INK, kr(name), "start", 600)
    d.t(20, top + 76, sub, 13, MUTED, KR, "start")
d.line(0, LANE_Y0 + 2 * LANE_H, W, LANE_Y0 + 2 * LANE_H, RULE, 0.8)
d.line(164, LANE_Y0, 164, LANE_Y0 + 2 * LANE_H, RULE, 1.0)

SW, SH = 240, 76


def sx(j):
    return 188 + j * 264


def sy(k):
    return LANE_Y0 + k * LANE_H + 24


def cell(k, j, label, sub, c=None):
    x, y = sx(j), sy(k)
    if c:
        d.tone(x, y, SW, SH, c, 6, "14", 1.2)
    else:
        d.box(x, y, SW, SH, PAPER2, RULE, 1.0, 6)
    d.t(x + SW / 2, y + 30, label, 14, c or INK, kr(label), "middle", 600)
    d.t(x + SW / 2, y + 54, sub, 13, MUTED, kr(sub), "middle")


cell(0, 0, "Workload Endpoint", "워크로드 곁에서 신원을 건넴")
cell(0, 1, "SVID 를 내주는 쪽", "서명해 인증서를 발급")
cell(0, 2, "신원을 받는 워크로드", "그 신원으로 자기를 밝힘")
cell(1, 0, "파일럿 에이전트", "키 · CSR 을 만들어 전달", INFO)
cell(1, 1, "Istio CA", "자격 증명 검증 · 발급", INFO)
cell(1, 2, "서비스 프록시", "Envoy", INFO)

for j in range(3):
    cx = sx(j) + SW / 2
    d.arrow([(cx, sy(0) + SH), (cx, sy(1) - 2)], MUTED, "ar", 1.3)

BY = 408
d.tone(28, BY, 944, 68, ACC, 6, "14", 1.4)
d.t(48, BY + 26, "auto mTLS", 14, ACC, MONO, "start", 600)
d.t(48, BY + 50, "SVID 를 X.509 로 고른 덕에 공개 키가 함께 실린다 — 모든 워크로드가 상호 인증하고 트래픽을 암호화한다", 13, MUTED, KR, "start")

d.t(28, 504, "SVID 의 형식은 X.509 와 JWT 둘인데 Istio 는 앞을 골라 SPIFFE ID 를 SAN 의 URI 확장에 인코딩한다", 13, SOFT, KR, "start")
d.legend(528, [("그 선택이 낳은 결과", ACC), ("Istio 가 앉힌 부품", INFO)])
d.save("00-03.istio-mapping.svg")
print("ok istio-mapping")
