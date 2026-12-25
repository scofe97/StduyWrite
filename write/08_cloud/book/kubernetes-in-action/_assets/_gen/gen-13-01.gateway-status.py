# 13-01 §5 — Gateway status 3층(addresses·conditions·listeners[]) 구성과 갱신 주체
# 타입 스펙: type-architecture
# 근거: Gateway API v1.7.1 apis/v1/gateway_types.go (GatewayStatus · ListenerStatus · AttachedRoutes)
# 모든 좌표는 4의 배수, viewBox 폭 920, 본문 한글 라벨 12px 이상으로 가독성을 확보한다.
import sys; sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, INFO, KR, MONO

W, H = 920, 432
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 13-01",
    "Gateway status 3층 구성과 갱신 주체",
    "Gateway를 apply한 뒤 컨트롤러가 1층 addresses, 2층 conditions, "
    "3층 listeners[]를 기록하고, 마지막 attachedRoutes만 Route 결합으로 갱신되는 아키텍처 구조입니다.",
    lead="컨트롤러가 1~3층 기본 상태를 모두 채워도 Route가 붙기 전에는 attachedRoutes가 0이라 404가 납니다",
)

def zone_box(x, y, w, h, label, c=MUTED):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    d.t(x + 14, y + 22, label, 12, c, KR, "start", 600)

# 시작 트리거
d.tone(24, 92, 260, 28, INFO, r=14, op="14", sw=1.1)
d.t(154, 110, "시작: kubectl apply -f gtw.kiada.yaml", 11, INFO, MONO, "middle", 600)

# 주체 존 2개 (y=136..356)
zone_box(24, 136, 624, 220, "istiod 자동 기록", INFO)
zone_box(672, 136, 224, 220, "Route 결합 시 갱신", ACC)

BY, BH = 180, 112
MIDY = BY + BH // 2  # 236

# 화살표 (본문 1~3 번호와 화살표가 들어가는 상자를 1:1 일치시킴)
# 1: 시작 타원 -> 1층 addresses (Zone 1 제목 오른쪽 여백 x=188 통과)
d.arrow([(188, 120), (188, 178)], INFO, "info")
d.t(200, 156, "1", 12, INFO, MONO, "start", 600)

# 2: 1층 addresses -> 2층 conditions
d.arrow([(212, MIDY), (242, MIDY)], OK, "ok")
d.t(228, MIDY - 12, "2", 12, OK, MONO, "middle", 600)

# 3: 2층 conditions -> 3층 listeners[]
d.arrow([(416, MIDY), (446, MIDY)], INFO, "info")
d.t(432, MIDY - 12, "3", 12, INFO, MONO, "middle", 600)

# 3층 listeners[] -> 3층 attachedRoutes (Route 결합 시 갱신, 번호 없음)
d.arrow([(636, MIDY), (684, MIDY)], ACC, "acc")

# Box 1: 1층 addresses (x=36, w=176)
d.tone(36, BY, 176, BH, INFO, r=6, op="12", sw=1.1)
d.t(124, BY + 26, "1층 · addresses", 12, INFO, KR, "middle", 600)
d.t(124, BY + 52, "172.18.255.200", 12, INK, MONO, "middle", 600)
d.t(124, BY + 76, "IPAddress · Hostname", 11, MUTED, MONO, "middle")
d.t(124, BY + 98, "외부 진입 주소 배정", 12, MUTED, KR, "middle")

# Box 2: 2층 conditions (x=244, w=172)
d.tone(244, BY, 172, BH, OK, r=6, op="12", sw=1.1)
d.t(330, BY + 26, "2층 · conditions", 12, OK, KR, "middle", 600)
d.t(330, BY + 52, "Accepted: True", 12, INK, MONO, "middle", 600)
d.t(330, BY + 74, "Programmed: True", 12, OK, MONO, "middle")
d.t(330, BY + 98, "Gateway 전체 상태", 12, MUTED, KR, "middle")

# Box 3: 3층 listeners[] (x=448, w=188)
d.tone(448, BY, 188, BH, INFO, r=6, op="12", sw=1.1)
d.t(542, BY + 26, "3층 · listeners[]", 12, INFO, KR, "middle", 600)
d.t(542, BY + 52, "supportedKinds", 11, INK, MONO, "middle", 600)
d.t(542, BY + 74, "Accepted · Conflicted", 11, MUTED, MONO, "middle")
d.t(542, BY + 96, "ResolvedRefs · Programmed", 10, MUTED, MONO, "middle")

# Box 4: attachedRoutes (focal ACC, x=688, w=192)
d.tone(688, BY, 192, BH, ACC, r=6, op="16", sw=1.5)
d.t(784, BY + 26, "3층 · attachedRoutes", 12, ACC, KR, "middle", 600)
d.t(784, BY + 54, "0  ->  1+", 14, ACC, MONO, "middle", 600)
d.t(784, BY + 78, "미연결(0) 시 HTTP 404", 12, INK, KR, "middle")
d.t(784, BY + 100, "Route 결합 뒤 증가", 12, MUTED, KR, "middle")

# 하단 보조 라벨 (존 안, 40자 이하)
d.t(336, 332, "get gtw 출력: 1층 ADDRESS · 2층 PROGRAMMED", 12, MUTED, KR, "middle")
d.t(784, 332, "HTTPRoute 적용 필요", 12, ACC, KR, "middle", 600)

d.legend(384, [
    ("1·3층 컨트롤러 기록", INFO),
    ("2층 Gateway 요약", OK),
    ("Route 결합 필요 (focal)", ACC),
])

d.save("13-01-gateway-status.svg")
print("ok")
