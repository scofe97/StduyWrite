# 13-01 전체 개요 — Gateway API 역할 3층(GatewayClass·Gateway·Route)과 5절 흐름
# 타입 스펙: type-architecture
# 근거: Gateway API v1.7.1 (apis/v1/gatewayclass_types.go, gateway_types.go, Standard CRDs) · Istio 1.32
# 모든 좌표는 4의 배수, viewBox 폭 920, 본문 한글 라벨 12px 이상으로 가독성을 확보한다.
import sys; sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 920, 496
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 13-01",
    "Gateway API 역할 3층과 배포·진단 흐름",
    "인프라 제공자(GatewayClass), 클러스터 운영자(Gateway), 앱 개발자(Route 5종)의 역할 3층 구조와 "
    "13-01 본문 1~5절의 학습 흐름을 한 장으로 요약한 아키텍처 개요도입니다.",
    lead="역할별로 리소스 소유 경계를 나누고, Gateway 배포 뒤 status 3층으로 준비 여부를 확인합니다",
)

def zone_box(x, y, w, h, label, c=MUTED):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    d.t(x + 14, y + 22, label, 12, c, KR, "start", 600)

# 시작 트리거 (Gateway 상자 위로 배치해 화살표로 연결)
d.tone(364, 88, 224, 28, INFO, r=14, op="14", sw=1.1)
d.t(476, 106, "시작: 외부 트래픽 노출 설계", 12, INFO, KR, "middle", 600)

# 상단 3역할 존 (y=128..312, 간격 56px 확보 -> 화살표 라벨이 존 경계에 닿지 않음)
zone_box(24, 128, 240, 184, "인프라 제공자 · 클러스터", MUTED)
zone_box(320, 128, 280, 184, "클러스터 운영자 · 플랫폼 팀", ACC)
zone_box(656, 128, 240, 184, "앱 개발자 · 앱 네임스페이스", OK)

# 화살표 (존 경계 사이의 빈 통로에만 라벨 배치)
# 시작 -> Gateway (Zone 2 제목 오른쪽 여백 x=552 통과)
d.arrow([(552, 116), (552, 158)], INFO, "info")

# 1: Gateway -> GatewayClass (참조 방향: 둘째 도식과 통일)
d.arrow([(332, 192), (254, 192)], INFO, "info")
d.t(292, 180, "1 참조", 12, INFO, KR, "middle", 600)

# 2: Gateway -> 전용 Envoy · LB (수직)
d.arrow([(460, 220), (460, 246)], ACC, "acc")
d.t(472, 237, "2 자동 배포", 12, ACC, KR, "start", 600)

# 3: Route -> Gateway (parentRefs 결합)
d.arrow([(668, 192), (590, 192)], OK, "ok")
d.t(628, 180, "3 결합", 12, OK, KR, "middle", 600)

# 4: Route -> Service (backendRefs 설정 참조)
d.arrow([(776, 220), (776, 246)], OK, "ok")
d.t(788, 237, "4 백엔드 참조", 12, OK, KR, "start", 600)

# 데이터 플레인: 전용 Envoy · LB -> 백엔드 Service (점선으로 설정 참조와 구분)
d.arrow([(588, 276), (666, 276)], OK, "ok", dash="4 3")
d.t(628, 264, "트래픽", 12, OK, KR, "middle", 600)

# Zone 1 Boxes
d.tone(36, 160, 216, 60, INFO, r=6, op="12", sw=1.1)
d.t(144, 184, "GatewayClass (gc)", 13, INFO, MONO, "middle", 600)
d.t(144, 206, "istio.io/gateway-controller", 11, MUTED, MONO, "middle")

d.box(36, 248, 216, 52, PAPER2, WARN, 1.0, 6)
d.t(144, 270, "CRD v1.7.1 · 두 축 계약", 12, WARN, KR, "middle", 600)
d.t(144, 288, "channel · support level", 11, MUTED, MONO, "middle")

# Zone 2 Boxes (focal ACC)
d.tone(332, 160, 256, 60, ACC, r=6, op="16", sw=1.5)
d.t(460, 184, "Gateway (gtw)", 13, ACC, MONO, "middle", 600)
d.t(460, 206, "listeners · infra · status", 11, INK, MONO, "middle")

d.box(332, 248, 256, 52, PAPER2, OK, 1.1, 6)
d.t(460, 270, "전용 Envoy 파드 · LB Service", 12, INK, KR, "middle", 600)
d.t(460, 290, "kiada-istio · 자동 생성", 12, MUTED, KR, "middle")

# Zone 3 Boxes
d.tone(668, 160, 216, 60, OK, r=6, op="12", sw=1.1)
d.t(776, 184, "Route 5종 (Standard v1)", 12, OK, KR, "middle", 600)
d.t(776, 206, "HTTP·gRPC·TLS·TCP·UDP", 11, MUTED, MONO, "middle")

d.box(668, 248, 216, 52, PAPER2, INFO, 1.1, 6)
d.t(776, 270, "백엔드 Service", 12, INK, KR, "middle", 600)
d.t(776, 288, "orders:80 · payments:80", 11, MUTED, MONO, "middle")

# 하단 5절 흐름 지도 (y=340..428)
d.t(24, 344, "이 편의 다섯 절 전개 흐름", 12, MUTED, KR, "start", 600)

SECTIONS = [
    ("1절 · 역할 분리", "Ingress · RBAC", INFO),
    ("2절 · 채널·등급", "CEL · 컨트롤러", WARN),
    ("3절 · CRD·Istio", "v1.7.1 · istiod", INFO),
    ("4절 · 배포·격리", "리스너 · LB 비용", INFO),
    ("5절 · status 진단", "3층 · 404 원인", OK),
]
SW, SH, SG = 152, 64, 28
SY = 356
for i, (st, ss, sc) in enumerate(SECTIONS):
    sx = 24 + i * (SW + SG)
    scx = sx + SW // 2
    d.box(sx, SY, SW, SH, PAPER2, sc, 1.1, 6)
    d.t(scx, SY + 26, st, 12, sc, KR, "middle", 600)
    d.t(scx, SY + 48, ss, 12, MUTED, KR, "middle")
    if i < len(SECTIONS) - 1:
        d.arrow([(sx + SW + 2, SY + SH // 2), (sx + SW + SG - 2, SY + SH // 2)], MUTED, "ar")

d.legend(448, [
    ("인프라 · 서비스", INFO),
    ("Gateway 핵심 (focal)", ACC),
    ("Route · 정상 경로", OK),
    ("규격 · 등급 계약", WARN),
])

d.save("13-01.chapter-overview.svg")
print("ok")
