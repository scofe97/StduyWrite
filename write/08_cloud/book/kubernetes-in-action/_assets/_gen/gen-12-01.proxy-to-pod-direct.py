# 12-01 §2 — ClusterIP 경유 대 파드 IP 직접 전달에서 L7 판단의 보존 여부.
# 값 출처: 12-01 §2 (카나리 결정, 노드 커널 L4 확률 재선택, 10.244.3.4:8080).
# 타입 스펙: type-architecture
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, BAD, MUTED, INK, PAPER2, RULE, KR, MONO
import ddx

W, H = 960, 504
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-01 §2",
    "프록시의 판단이 목적지까지 살아남는 길",
    "ClusterIP를 거치면 노드 커널의 L4 확률 선택이 L7 카나리 판단을 덮어쓰고, "
    "EndpointSlice 파드 IP로 직접 보내면 프록시의 판단이 유지된다.",
    "카나리 파드로 보내기로 정한 요청 한 건",
)

# 상단: ClusterIP 경유
ddx.band(d, 100, 260, "ClusterIP 경유", x=24, w=912)
cy1 = 192
d.box(48, cy1 - 36, 176, 72, PAPER2, ACC, 1.1, 6)
d.t(136, cy1 - 6, "L7 프록시", 13, ACC, KR, "middle", 600)
d.t(136, cy1 + 16, "카나리 결정", 12, MUTED, KR)

d.path(f"M 224 {cy1} L 304 {cy1}", MUTED, 1.5, m="ar")

d.box(308, cy1 - 36, 184, 72, PAPER2, RULE, 1.1, 6)
d.t(400, cy1 - 6, "노드 커널 (L4)", 13, INK, KR, "middle", 600)
d.t(400, cy1 + 16, "확률로 재선택", 12, MUTED, KR)

d.path(f"M 492 {cy1} L 572 {cy1}", BAD, 1.5, m="bad")

d.box(576, cy1 - 36, 184, 72, PAPER2, BAD, 1.1, 6)
d.t(668, cy1 - 6, "임의 파드", 13, BAD, KR, "middle", 600)
d.t(668, cy1 + 16, "무작위 도착", 12, MUTED, KR)

ddx.tag(d, 850, cy1, "판단 유실", BAD, 128)

# 하단: 파드 IP 직접 전달
ddx.band(d, 280, 440, "파드 IP 직접 전달", x=24, w=912)
cy2 = 372
d.box(48, cy2 - 36, 176, 72, PAPER2, ACC, 1.1, 6)
d.t(136, cy2 - 6, "L7 프록시", 13, ACC, KR, "middle", 600)
d.t(136, cy2 + 16, "카나리 결정", 12, MUTED, KR)

# 직통 구간: 중간 EndpointSlice IP 라벨
d.path(f"M 224 {cy2} L 572 {cy2}", OK, 1.5, m="ok")
d.t(398, cy2 - 14, "EndpointSlice 파드 IP 직통", 12, OK, KR)

d.box(576, cy2 - 36, 184, 72, PAPER2, OK, 1.1, 6)
d.t(668, cy2 - 6, "카나리 파드", 13, OK, KR, "middle", 600)
d.t(668, cy2 + 16, "10.244.3.4:8080", 12, MUTED, MONO)

ddx.focal_tag(d, 850, cy2, "판단 유지", 128)

d.legend(456, [("프록시 판단", ACC), ("직통 유지", OK), ("커널 덮어쓰기", BAD)])
d.save("12-01-proxy-to-pod-direct.svg")
print("ok proxy-to-pod-direct")
