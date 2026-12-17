# 12장 전체 마무리 — 요청 경로와 제어 경로의 분리.
# 타입 스펙: type-architecture — 브라우저→파드 요청 경로와 관리자→프록시 설정 제어 경로가 분리되고,
#           설정만 위로 올라가 L7 프록시에 닿는다. 960 폭·13px+ 한글로 본문 가독성 기준(≥1.3%)을 맞췄다.
# 값 근거: 12-01~12-03 본문(DNS, Service externalTrafficPolicy SNAT, L7 프록시 TLS/경로/쿠키/defaultBackend, passthrough SNI).
import sys
sys.path.insert(0, ".")
from dd import D, ACC, INFO, OK, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

W, H = 960, 588
assert W % 4 == 0 and H % 4 == 0

d = D(W, H, "KUBERNETES IN ACTION · CH12",
      "12장 전체 — 요청 경로와 제어 경로",
      "위 줄 요청 경로(브라우저→DNS→로드밸런서→L7 프록시→백엔드 파드)와 아래 줄 제어 경로"
      "(관리자→API 서버→컨트롤러→프록시 설정)는 분리되고 설정만 L7 프록시로 올라간다.",
      "요청 경로와 제어 경로는 분리되고 설정만 L7 프록시에 반영됩니다")

PAD = 20
BW, GP = 152, 28
X0 = 24 + PAD                         # 44 (밴드 x=24..936 좌우 20px 여백)
CX = [X0 + BW // 2 + i * (BW + GP) for i in range(5)]

# 1) 요청 경로 밴드
d.box(24, 100, 912, 204, PAPER2, RULE, 0.9, 8)
d.t(40, 124, "요청 경로", 13, SOFT, KR, "start", 600)

REQ = [
    ("브라우저", "인증서 검증", None),
    ("DNS", "도메인 → IP", None),
    ("로드밸런서", "Service 소관", None),
    ("L7 프록시", "TLS · 경로 · 쿠키", ACC),
    ("백엔드 파드", "파드 IP 직행", OK),
]
RY, BH = 188, 76
for cx, (title, sub, c) in zip(CX, REQ):
    x, y = cx - BW // 2, RY - BH // 2
    if c is ACC:
        d.o.append(f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
        tc = ACC
    else:
        d.box(x, y, BW, BH, PAPER2, c or RULE, 1.1, 6)
        tc = c or INK
    d.t(cx, RY - 6, title, 14, tc, KR, "middle", 600)
    d.t(cx, RY + 18, sub, 13, MUTED, KR, "middle")

for a, b in zip(CX, CX[1:]):
    d.path(f"M {a + BW // 2 + 4} {RY} L {b - BW // 2 - 8} {RY}", MUTED, 1.5, m="ar")

# 요청 경로 하단 짧은 주석 (13px, 겹침 없음)
d.t(CX[0], 260, "클러스터 밖 검증", 13, MUTED, KR, "middle")
d.t(CX[2], 260, "Cluster 시 SNAT", 13, MUTED, KR, "middle")
d.t(CX[3] + 16, 260, "default backend", 12, ACC, MONO, "start")
d.t(CX[3] + 16, 284, "passthrough: SNI 만", 13, ACC, KR, "start")

# 2) 제어 경로 밴드 (요청 밴드와 64px 간격을 두어 '설정 반영' 라벨 자리 확보)
d.box(24, 368, 912, 144, PAPER2, RULE, 0.9, 8)
d.t(40, 392, "제어 경로", 13, SOFT, KR, "start", 600)

CTL = [
    ("관리자", "kubectl apply"),
    ("API 서버", "Ingress 저장"),
    ("컨트롤러", "감시 · 변환"),
    ("프록시 설정", "nginx.conf · ALB"),
]
CY = 452
for cx, (title, sub) in zip(CX[:4], CTL):
    x, y = cx - BW // 2, CY - BH // 2
    d.box(x, y, BW, BH, PAPER2, INFO, 1.1, 6)
    d.t(cx, CY - 6, title, 14, INFO, KR, "middle", 600)
    is_ascii = all(ord(ch) < 128 or ch in "· " for ch in sub)
    d.t(cx, CY + 18, sub, 11 if is_ascii else 13, MUTED, MONO if is_ascii else KR, "middle")

for a, b in zip(CX[:3], CX[1:4]):
    d.path(f"M {a + BW // 2 + 4} {CY} L {b - BW // 2 - 8} {CY}", MUTED, 1.5, m="ar")

# 3) 제어 → 요청 유일 연결선 (프록시 설정 → L7 프록시)
d.path(f"M {CX[3]} {CY - BH // 2 - 4} L {CX[3]} {RY + BH // 2 + 8}", ACC, 1.6, m="acc")
d.t(CX[3] + 16, 340, "설정 반영", 13, ACC, KR, "start", 600)

d.legend(536, [("제어 경로", INFO), ("12장 핵심 (프록시)", ACC), ("ClusterIP 우회", OK)])
d.save("12-full-request-journey.svg")
print("ok 12-full-request-journey")
