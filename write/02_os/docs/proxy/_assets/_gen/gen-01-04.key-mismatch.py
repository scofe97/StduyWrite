# Nginx ssl_certificate 결합 순서에 따른 첫 PEM 블록 추출과 key values mismatch 판정 흐름
# 타입 스펙: type-flowchart
# 사실 출처: 01-04.SSL certificate chains·crt.md §2 (Nginx Configuring HTTPS servers — SSL certificate chains, ngx_http_ssl_module)
# Layout conventions: Start/End oval (rx=20), Step rect (rx=6), Decision diamond (208x96), top-down paired traces, focal ACC on mismatch decision, all coordinates multiples of 4.
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from dd import D, ACC, BAD, INFO, INK, KR, MONO, MUTED, OK, PAPER, PAPER2, RULE

W, H = 1000, 648
d = D(
    W,
    H,
    "02_OS / REVERSE-PROXY · 01-04 §2",
    "Nginx ssl_certificate 결합 순서와 key values mismatch",
    "정상 순서(www.example.com.chained.crt)와 역순 결합(wrong.crt)이 같은 Nginx 첫 PEM 블록 꺼내기와 개인키 짝 판정를 거쳐 기동 성공과 key values mismatch 기동 실패로 갈리는 흐름",
    lead="ssl_certificate 첫 번째 인증서의 공개키와 ssl_certificate_key 개인키의 대조",
)

LX, MX, RX = 244, 500, 756


def oval(cx, y, w, h, stroke, fill=PAPER2, sw=1.2):
    d.o.append(
        f'<rect x="{cx - w // 2}" y="{y}" width="{w}" height="{h}" rx="20" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    )


def diamond(cx, cy, hw, hh, stroke, fill=PAPER2, sw=1.2):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(
        f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
    )


# ── 1. 시작: 결합된 ssl_certificate 파일 둘 (Start ovals, rx=20) ───────────
Y1, H1, W1 = 92, 48, 344
oval(LX, Y1, W1, H1, OK, f"{OK}10", 1.1)
d.t(LX, Y1 + 20, "www.example.com.chained.crt", 12, INK, MONO, "middle", 600)
d.t(LX, Y1 + 38, "정상 결합 (서버 → 중간 CA)", 13, OK, KR, "middle")

oval(RX, Y1, W1, H1, BAD, f"{BAD}10", 1.1)
d.t(RX, Y1 + 20, "wrong.crt", 12, INK, MONO, "middle", 600)
d.t(RX, Y1 + 38, "역순 결합 (중간 CA → 서버)", 13, BAD, KR, "middle")

# Start -> Step 화살표 (길이 36px)
Y2, H2, W2 = 176, 112, 368
d.arrow([(LX, Y1 + H1), (LX, Y2 - 2)], MUTED, "ar", 1.4)
d.arrow([(RX, Y1 + H1), (RX, Y2 - 2)], MUTED, "ar", 1.4)

# ── 2. 처리 단계: 첫 PEM 블록 꺼내기 (Step rects, rx=6) ────────────────────
# 좌측 정상 파일
d.box(LX - W2 // 2, Y2, W2, H2, PAPER2, RULE, 1.0, 6)
d.t(LX, Y2 + 22, "ssl_certificate 첫 PEM 블록 꺼냄", 13, INK, KR, "middle", 600)
d.tone(LX - 168, Y2 + 34, 336, 30, OK, 4, "14", 1.1)
d.t(LX - 156, Y2 + 54, "[1] www.example.com.crt · 서버 인증서", 13, OK, KR, "start", 600)
d.box(LX - 168, Y2 + 72, 336, 30, PAPER, RULE, 0.9, 4)
d.t(LX - 156, Y2 + 92, "[2] bundle.crt · 중간 CA", 13, MUTED, KR, "start")

# 우측 역순 파일
d.box(RX - W2 // 2, Y2, W2, H2, PAPER2, RULE, 1.0, 6)
d.t(RX, Y2 + 22, "ssl_certificate 첫 PEM 블록 꺼냄", 13, INK, KR, "middle", 600)
d.tone(RX - 168, Y2 + 34, 336, 30, BAD, 4, "14", 1.1)
d.t(RX - 156, Y2 + 54, "[1] bundle.crt · 중간 CA", 13, BAD, KR, "start", 600)
d.box(RX - 168, Y2 + 72, 336, 30, PAPER, RULE, 0.9, 4)
d.t(RX - 156, Y2 + 92, "[2] www.example.com.crt · 서버 인증서", 13, MUTED, KR, "start")

# Step -> Decision 화살표 (길이 52px) + 추출된 공개키 값 라벨
CY3, HW3, HH3 = 388, 104, 48
Y3_TOP = CY3 - HH3  # 340
d.arrow([(LX, Y2 + H2), (LX, Y3_TOP - 2)], OK, "ok", 1.5)
d.t(LX + 16, Y2 + H2 + 30, "서버 공개키", 13, OK, KR, "start", 600)

d.arrow([(RX, Y2 + H2), (RX, Y3_TOP - 2)], BAD, "bad", 1.5)
d.t(RX + 16, Y2 + H2 + 30, "중간 CA 공개키", 13, BAD, KR, "start", 600)

# ── 3. 판정: 첫 블록 공개키 == 개인키? (Decision diamonds + 중앙 개인키 입력) ─
# 좌측 판정 (중립)
diamond(LX, CY3, HW3, HH3, MUTED, PAPER2, 1.2)
d.t(LX, CY3 - 4, "첫 블록 공개키 · 개인키", 13, INK, KR, "middle", 600)
d.t(LX, CY3 + 16, "짝이 맞는가?", 13, INK, KR, "middle", 600)

# 우측 판정 (Focal 1곳 — ACC)
diamond(RX, CY3, HW3, HH3, ACC, PAPER2, 1.4)
diamond(RX, CY3, HW3, HH3, ACC, f"{ACC}14", 1.4)
d.t(RX, CY3 - 4, "첫 블록 공개키 · 개인키", 13, INK, KR, "middle", 600)
d.t(RX, CY3 + 16, "짝이 맞는가?", 13, ACC, KR, "middle", 600)

# 중앙 공통 입력: ssl_certificate_key (마스터 프로세스가 읽는 서버 개인키)
KW, KH = 192, 68
oval(MX, CY3 - KH // 2, KW, KH, INFO, f"{INFO}12", 1.2)
d.t(MX, CY3 - 12, "ssl_certificate_key", 11, INFO, MONO, "middle", 600)
d.t(MX, CY3 + 6, "www.example.com.key", 11, INK, MONO, "middle", 600)
d.t(MX, CY3 + 24, "서버 개인키", 13, MUTED, KR, "middle")

# 개인키 -> 양쪽 판정 마름모 화살표 (길이 54px)
d.arrow([(MX - KW // 2, CY3), (LX + HW3 + 2, CY3)], INFO, "info", 1.4)
d.arrow([(MX + KW // 2, CY3), (RX - HW3 - 2, CY3)], INFO, "info", 1.4)

# ── 4. 결과: 기동 성공 vs 기동 실패 (End ovals, rx=20) ─────────────────────
Y4, H4, W4 = 488, 88, 456
d.arrow([(LX, CY3 + HH3), (LX, Y4 - 2)], OK, "ok", 1.5)
d.t(LX + 16, CY3 + HH3 + 30, "짝 일치", 13, OK, KR, "start", 600)

d.arrow([(RX, CY3 + HH3), (RX, Y4 - 2)], BAD, "bad", 1.5)
d.t(RX + 16, CY3 + HH3 + 30, "짝 불일치", 13, BAD, KR, "start", 600)

# 좌측 종료: 기동 성공
oval(LX, Y4, W4, H4, OK, f"{OK}14", 1.2)
d.t(LX, Y4 + 34, "Nginx 정상 기동", 15, OK, KR, "middle", 600)
d.t(LX, Y4 + 60, "서버 공개키 · 개인키 대조 통과", 13, MUTED, KR, "middle")

# 우측 종료: 기동 실패 + 본문 코드 블록 오류 문자열 원문
oval(RX, Y4, W4, H4, BAD, f"{BAD}14", 1.2)
d.t(RX, Y4 + 26, "Nginx 기동 실패", 15, BAD, KR, "middle", 600)
d.t(RX, Y4 + 48, 'SSL_CTX_use_PrivateKey_file(" ... /www.example.com.key") failed', 10, INK, MONO, "middle")
d.t(RX, Y4 + 68, "(SSL: error:05800074:x509 certificate routines::key values mismatch)", 10, BAD, MONO, "middle", 600)

# ── 5. 범례 ────────────────────────────────────────────────────────────────
d.legend(
    H - 48,
    [
        ("짝 일치 · 정상 기동", OK),
        ("서버 개인키 입력", INFO),
        ("불일치 판정 지점", ACC),
        ("키 불일치 · 기동 실패", BAD),
    ],
)

out_path = os.path.join(os.path.dirname(__file__), "..", "01-04.key-mismatch.svg")
d.save(out_path)
print("ok generated 01-04.key-mismatch.svg")
