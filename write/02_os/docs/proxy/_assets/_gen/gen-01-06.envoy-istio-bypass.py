#!/usr/bin/env python3
# 타입 스펙: type-architecture
"""01-06 Envoy Listener Filter 감지 경로와 Istio TCP 선언 우회 경로."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 464
d = D(
    W,
    H,
    "PROXY · 01-06 · ARCHITECTURE",
    "Envoy 인스펙터 경로와 Istio TCP 우회 경로",
    "Envoy 리스너 필터(tls_inspector·http_inspector)를 거치면 Server-First 평문이 15초 뒤 닫히지만, 자동 TCP 포트나 appProtocol 선언으로 감지를 건너뛰어 tcp_proxy 로 직행한다",
    "리스너 필터를 거치면 Server-First 평문이 15초 뒤 닫히고, TCP 명시 경로는 인스펙터를 건너뜁니다.",
)

# ── 영역: ENVOY / ISTIO SIDECAR (z-order: zone -> arrows -> boxes) ──────────
ZX, ZY, ZW, ZH = 168, 108, 576, 292
d.o.append(
    f'<rect x="{ZX}" y="{ZY}" width="{ZW}" height="{ZH}" rx="8" '
    f'fill="{PAPER2}" fill-opacity="0.35" stroke="{RULE}" stroke-width="1.0" stroke-dasharray="5 4"/>'
)
d.t(ZX + 16, ZY + 24, "ENVOY 1.40.0 · ISTIO 1.32 SIDECAR", 12, MUTED, MONO, "start", 600)

# 좌표 상수 (모두 4의 배수)
CLI_X, CLI_Y, CLI_W, CLI_H = 20, 212, 112, 76
LF_X, LF_Y, LF_W, LF_H = 188, 152, 236, 72
FC_X, FC_Y, FC_W, FC_H = 520, 152, 204, 72
CLOSE_X, CLOSE_Y, CLOSE_W, CLOSE_H = 188, 252, 236, 48
BYP_X, BYP_Y, BYP_W, BYP_H = 188, 320, 236, 64
TCP_X, TCP_Y, TCP_W, TCP_H = 520, 320, 204, 64
BE_X, BE_Y, BE_W, BE_H = 780, 212, 120, 76

# ── 화살표 (직각 경로만) ────────────────────────────────────────────────────
# 클라이언트 -> 위(Listener Filter) / 아래(TCP 우회) 분기
BX = 152
d.arrow([(CLI_X + CLI_W, 236), (BX, 236), (BX, LF_Y + LF_H // 2), (LF_X, LF_Y + LF_H // 2)], ACC, "acc", 1.5)
d.arrow([(CLI_X + CLI_W, 264), (BX, 264), (BX, BYP_Y + BYP_H // 2), (BYP_X, BYP_Y + BYP_H // 2)], OK, "ok", 1.5)

# Listener Filter -> FilterChain (Client-First / TLS)
d.arrow([(LF_X + LF_W, LF_Y + LF_H // 2), (FC_X, FC_Y + FC_H // 2)], INFO, "info", 1.4, dash="5 4")
d.t((LF_X + LF_W + FC_X) // 2, LF_Y + LF_H // 2 - 10, "Client-First", 11, INFO, MONO, "middle")

# Listener Filter -> 소켓 종료 (Server-First 0B 만료)
d.arrow([(LF_X + LF_W // 2, LF_Y + LF_H), (LF_X + LF_W // 2, CLOSE_Y)], BAD, "bad", 1.5)
d.t(LF_X + LF_W // 2 + 12, LF_Y + LF_H + 18, "0B · 15s 만료", 12, BAD, KR, "start", 600)

# FilterChain -> tcp_proxy (수직 연결)
d.arrow([(FC_X + FC_W // 2, FC_Y + FC_H), (TCP_X + TCP_W // 2, TCP_Y)], INFO, "info", 1.4, dash="5 4")
d.t(FC_X + FC_W // 2 + 12, (FC_Y + FC_H + TCP_Y) // 2 + 4, "체인 선택", 12, INFO, KR, "start")

# TCP 우회 -> tcp_proxy (인스펙터 생략)
d.arrow([(BYP_X + BYP_W, BYP_Y + BYP_H // 2), (TCP_X, TCP_Y + TCP_H // 2)], OK, "ok", 1.6)
d.t((BYP_X + BYP_W + TCP_X) // 2, BYP_Y + BYP_H // 2 - 10, "인스펙터 생략", 12, OK, KR, "middle", 600)

# tcp_proxy -> 백엔드 서버
EX = 760
d.arrow([(TCP_X + TCP_W, TCP_Y + TCP_H // 2), (EX, TCP_Y + TCP_H // 2), (EX, BE_Y + BE_H // 2), (BE_X, BE_Y + BE_H // 2)], OK, "ok", 1.6)

# ── 노드 상자 ───────────────────────────────────────────────────────────────
# 클라이언트
d.box(CLI_X, CLI_Y, CLI_W, CLI_H, PAPER2, RULE, 1.0)
d.t(CLI_X + CLI_W // 2, CLI_Y + 32, "TCP 수락", 13, INK, KR, "middle", 600)
d.t(CLI_X + CLI_W // 2, CLI_Y + 54, "클라이언트", 12, MUTED, KR, "middle")

# Listener Filter (focal 1곳)
d.tone(LF_X, LF_Y, LF_W, LF_H, ACC, r=6, op="12", sw=1.4)
d.t(LF_X + LF_W // 2, LF_Y + 26, "Listener Filter", 13, ACC, MONO, "middle", 600)
d.t(LF_X + LF_W // 2, LF_Y + 46, "tls_inspector · http_inspector", 11, INK, MONO, "middle")
d.t(LF_X + LF_W // 2, LF_Y + 64, "PERMISSIVE · 자동 감지", 11, MUTED, KR, "middle")

# 소켓 종료
d.tone(CLOSE_X, CLOSE_Y, CLOSE_W, CLOSE_H, BAD, r=6, op="12", sw=1.2)
d.t(CLOSE_X + CLOSE_W // 2, CLOSE_Y + 22, "소켓 종료 (업스트림 미연결)", 12, BAD, KR, "middle", 600)
d.t(CLOSE_X + CLOSE_W // 2, CLOSE_Y + 40, "continue_on_... : false", 11, MUTED, MONO, "middle")

# FilterChain 매칭
d.tone(FC_X, FC_Y, FC_W, FC_H, INFO, r=6, op="10", sw=1.1)
d.t(FC_X + FC_W // 2, FC_Y + 30, "FilterChain 매칭", 13, INK, KR, "middle", 600)
d.t(FC_X + FC_W // 2, FC_Y + 54, "SNI · ALPN · HTTP", 12, MUTED, MONO, "middle")

# TCP 프로토콜 명시 (우회 조건)
d.tone(BYP_X, BYP_Y, BYP_W, BYP_H, OK, r=6, op="10", sw=1.2)
d.t(BYP_X + BYP_W // 2, BYP_Y + 24, "TCP 선언 · 자동 포트", 13, OK, KR, "middle", 600)
d.t(BYP_X + BYP_W // 2, BYP_Y + 42, "appProtocol: tcp · tcp-<이름>", 11, INK, MONO, "middle")
d.t(BYP_X + BYP_W // 2, BYP_Y + 58, "자동: 25 · 53 · 3306 · 27017", 11, MUTED, MONO, "middle")

# tcp_proxy
d.tone(TCP_X, TCP_Y, TCP_W, TCP_H, OK, r=6, op="10", sw=1.2)
d.t(TCP_X + TCP_W // 2, TCP_Y + 28, "tcp_proxy", 13, OK, MONO, "middle", 600)
d.t(TCP_X + TCP_W // 2, TCP_Y + 50, "네트워크 필터 직행", 12, MUTED, KR, "middle")

# 백엔드 서버
d.box(BE_X, BE_Y, BE_W, BE_H, PAPER2, RULE, 1.0)
d.t(BE_X + BE_W // 2, BE_Y + 32, "백엔드 서버", 13, INK, KR, "middle", 600)
d.t(BE_X + BE_W // 2, BE_Y + 54, "Server-First", 12, MUTED, MONO, "middle")

d.legend(
    416,
    [
        ("감지 필터 (교착 지점)", ACC),
        ("기한 만료 종료", BAD),
        ("Client-First 매칭", INFO),
        ("TCP 우회 경로", OK),
    ],
)

out = d.save("01-06.envoy-istio-bypass.svg")
print("wrote:", out)
