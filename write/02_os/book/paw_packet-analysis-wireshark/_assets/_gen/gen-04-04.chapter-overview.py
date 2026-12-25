# 04-04 실습 편 전체 지도 — 묶음 A·B·C 흐름과 실제 캡처 산출물·복호화 분기.
# 타입 스펙: type-flowchart — 실습 준비 → 묶음 A(평문) → 묶음 B(키 교환별 복호화 분기) → 묶음 C(실패·복원·TLS 1.3).
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from _tls_lab import W, EYEBROW, Flow, ACC, OK, WARN, INFO, MUTED, INK, PAPER2, RULE, KR, MONO

H = 596
d = Flow(
    W, H, EYEBROW + "OVERVIEW",
    "실습 흐름 · 평문에서 복호화·진단까지",
    "랩 기동 뒤 묶음 A(a1·a3)에서 평문 핸드셰이크와 경계를 읽고, 묶음 B(b5·b7)에서 정적 RSA와 ECDHE의 복호화 경로를 가른 뒤, 묶음 C(c8·c10)에서 Alert·지원 목록 복원·TLS 1.3 가시성을 확인한다.",
    "각 묶음이 남기는 pcap 파일과 핵심 관측값을 순서대로 잇습니다",
)

CX = 440
LX, RX = 228, 652

# 시작
d.oval(CX, 96, 404, 40, "시작: make-certs.sh · docker compose up", INFO)
d.arrow([(CX, 136), (CX, 176)], MUTED, "ar", 1.4)

# 1 묶음 A
d.tone(112, 176, 656, 64, INFO, 6)
d.t(CX, 202, "1 묶음 A · 평문 핸드셰이크 읽기 (A1~A4)", 13, INFO, KR, "middle", 600)
d.t(CX, 224, "a1-handshake.pcap · a3-sni.pcap → 0xc030 · 프레임 7(2,11,12,14) · 프레임 9 경계", 12, MUTED, KR)
d.arrow([(CX, 240), (CX, 280)], MUTED, "ar", 1.4)

# 2 묶음 B 분기 (focal 1곳)
d.diamond(CX, 280, 148, 38, "2 묶음 B · 키 교환 방식", focal=True)

# 2a 정적 RSA (왼쪽)
d.arrow([(CX - 148, 318), (LX, 318), (LX, 360)], MUTED, "ar", 1.4)
d.t(CX - 160, 308, "정적 RSA (B5~B6)", 12, MUTED, KR, "end", 600)
d.tone(40, 360, 376, 64, OK, 6)
d.t(LX, 386, "2a 정적 RSA · b5-static-rsa.pcap", 13, OK, KR, "middle", 600)
d.t(LX, 408, "12번 생략(2,11,14) · 개인키로 평문 복호화", 12, MUTED, KR)

# 2b ECDHE (오른쪽)
d.arrow([(CX + 148, 318), (RX, 318), (RX, 360)], MUTED, "ar", 1.4)
d.t(CX + 160, 308, "ECDHE (B6~B7)", 12, MUTED, KR, "start", 600)
d.tone(464, 360, 376, 64, WARN, 6)
d.t(RX, 386, "2b ECDHE · b7-keylog.pcap", 13, WARN, KR, "middle", 600)
d.t(RX, 408, "개인키 불가 · SSLKEYLOGFILE 로 복호화", 12, MUTED, KR)

# 3 묶음 C (합류)
d.arrow([(LX, 424), (LX, 464)], MUTED, "ar", 1.4)
d.arrow([(RX, 424), (RX, 464)], MUTED, "ar", 1.4)
d.tone(112, 464, 656, 64, INFO, 6)
d.t(CX, 490, "3 묶음 C · 실패·목록 복원·TLS 1.3 (C8~C10)", 13, INFO, KR, "middle", 600)
d.t(CX, 512, "c8-alerts.pcap(Alert 40·70) · 140개 스캔 · c10-tls13.pcap(프레임 5·7)", 12, MUTED, KR)

d.legend(548, [("복호화 갈림길", ACC), ("캡처·진단 단계", INFO), ("개인키 복호화", OK), ("키 로그 필요", WARN)])
d.save("04-04.chapter-overview.svg")
