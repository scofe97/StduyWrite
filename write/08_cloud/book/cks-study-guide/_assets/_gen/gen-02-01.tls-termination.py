# 02-01 §3 — 기본 구성에서 HTTPS 는 Ingress 컨트롤러까지이고, 그 뒤 Service 와 파드 구간은 평문 HTTP 다.
# 본문 근거: 이 노트 §3 「TLS Ingress 설정」.
# 책 쪽: Example 2-4(t75 의 nginx-deployment·accounting-service) · Example 2-5(accounting-secret) · Example 2-6(accounting-ingress).
# 타입 스펙: type-architecture — 신뢰 경계(암호화 구간과 기본 평문 구간)로 구성요소와 설정 리소스를 묶는다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, INK, PAPER2, RULE, OK, WARN, INFO, KR, MONO

W, H = 960, 592
d = D(W, H, "CKS STUDY GUIDE · 02-01 §3",
      "TLS 종료 지점과 암호화 경계",
      "클라이언트에서 Ingress 컨트롤러까지는 HTTPS 443 으로 오가고, 컨트롤러가 Ingress 규칙과 Secret 인증서로 TLS 를 끝낸 뒤 "
      "기본 구성에서는 Service 와 파드(보통 EndpointSlice 직결)까지 평문 HTTP 80 으로 전달되는 구조도다.",
      "인증서와 키는 Secret 에 두고, 컨트롤러가 읽어 TLS 를 끝냅니다")

CXL, CW = 312, 160
CXR = CXL + CW
BX = CXL + CW / 2
BAND_Y, BAND_H = 100, 200

# 신뢰 경계 구역
d.box(12, BAND_Y, CXL - 10 - 12, BAND_H, OK + "0E", OK + "55", 0.9)
d.box(CXR + 10, BAND_Y, 948 - (CXR + 10), BAND_H, WARN + "0E", WARN + "55", 0.9)
d.t(24, BAND_Y + 28, "HTTPS 구간 (암호화)", 13, OK, KR, "start", 600)
d.t(CXR + 24, BAND_Y + 28, "기본 평문 HTTP 구간", 13, WARN, KR, "start", 600)

Y, BH = 180, 92
MID = Y + BH / 2

# 클라이언트
d.box(16, Y, 196, BH, PAPER2, RULE, 1.0)
d.t(114, Y + 36, "curl 클라이언트", 14, INK, KR, "middle", 600)
d.t(114, Y + 60, "Host: accounting.example.com", 10.5, MUTED, MONO)

# Ingress 컨트롤러 (TLS 종료 지점 · 유일한 ACC focal)
d.tone(CXL, Y - 10, CW, BH + 20, ACC, 6, "26", 1.6)
d.t(BX, Y + 36, "Ingress 컨트롤러", 14, ACC, KR, "middle", 600)
d.t(BX, Y + 60, "TLS 종료 지점", 13, MUTED, KR)

# Service (대상 파드 찾기 · EndpointSlice 직결)
d.box(554, Y, 198, BH, PAPER2, RULE, 1.0)
d.t(653, Y + 26, "Service", 14, INK, KR, "middle", 600)
d.t(653, Y + 46, "accounting-service:80", 11, MUTED, MONO)
d.t(653, Y + 66, "대상 파드 찾기", 13, MUTED, KR)
d.t(653, Y + 84, "EndpointSlice 직결", 13, MUTED, KR)

# 파드 ×3
d.box(820, Y, 120, BH, PAPER2, RULE, 1.0)
d.t(880, Y + 36, "파드 ×3", 14, INK, KR, "middle", 600)
d.t(880, Y + 60, "nginx-deployment", 10.5, MUTED, MONO)

# 트래픽 화살표 (각 칩은 소속 신뢰 경계 구역 안쪽에 온전히 배치)
d.path(f"M 212 {MID} L {CXL - 2} {MID}", OK, 1.8, m="ok")
d.chip(256, MID - 24, "HTTPS 443", OK, 11)

d.path(f"M {CXR} {MID} L 552 {MID}", WARN, 1.8, m="warn")
d.chip(518, MID - 24, "HTTP 80", WARN, 11)

d.path(f"M 752 {MID} L 818 {MID}", WARN, 1.8, m="warn")
d.chip(786, MID - 24, "HTTP 80", WARN, 11)

# 설정 리소스 (Ingress -> Secret secretName 참조 + 컨트롤러 참조)
RY, RH = 436, 72
d.box(164, RY, 188, RH, INFO + "14", INFO, 1.2)
d.t(258, RY + 28, "Ingress", 14, INFO, KR, "middle", 600)
d.t(258, RY + 52, "accounting-ingress", 12, MUTED, MONO)

d.box(488, RY, 196, RH, INFO + "14", INFO, 1.2)
d.t(586, RY + 28, "Secret", 14, INFO, KR, "middle", 600)
d.t(586, RY + 52, "accounting-secret", 12, MUTED, MONO)

# Ingress -> Secret (secretName 점선 연결)
d.path(f"M 352 {RY + 36} L 486 {RY + 36}", INFO, 1.4, m="info", dash="5 4")
d.chip(420, RY + 12, "secretName", INFO, 11)

# Ingress -> 컨트롤러
d.path(f"M 332 {RY} L 332 {Y + BH + 12}", INFO, 1.4, m="info", dash="5 4")
d.chip(332, 356, "spec.tls · rules", INFO, 11)

# Secret -> 컨트롤러 (직각 L-꺾임)
d.path(f"M 528 {RY} L 528 344 L 444 344 L 444 {Y + BH + 12}", INFO, 1.4, m="info", dash="5 4")
d.chip(528, 392, "tls.crt · tls.key", INFO, 11)

d.legend(540, [("암호화 구간", OK), ("기본 평문 구간", WARN), ("TLS 종료 지점", ACC), ("설정 리소스", INFO)])
d.save("02-01.tls-termination.svg")
