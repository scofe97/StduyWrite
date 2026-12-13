#!/usr/bin/env python3
# 타입 스펙: type-sequence
"""01-06 Client-First vs Server-First 첫 바이트 송신 주체 비교 시퀀스."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


W, H = 920, 464
d = D(
    W,
    H,
    "PROXY · 01-06 · SEQUENCE",
    "Client-First 와 Server-First 첫 바이트 비교",
    "TCP 3-way handshake 는 양쪽 모두 클라이언트가 시작하지만, 연결 성립 뒤 첫 애플리케이션 바이트를 보내는 주체가 Client-First 와 Server-First 로 갈린다",
    "TCP 3-way handshake 는 같지만 연결 직후 첫 애플리케이션 바이트를 먼저 보내는 주체가 반대입니다.",
)


def draw_panel(x_left, title, subtitle, c_title, first_from_server, first_msg, first_sub, reply_msg):
    w_panel = 420
    cx_panel = x_left + w_panel // 2
    d.t(cx_panel, 108, title, 14, c_title, MONO, "middle", 600)
    d.t(cx_panel, 128, subtitle, 12, MUTED, MONO, "middle")

    # 두 레인
    lx = x_left + 96
    rx = x_left + w_panel - 96
    lane_w = 148
    lane_y = 144
    lane_h = 36
    for x, nm in ((lx, "클라이언트"), (rx, "서버")):
        d.box(x - lane_w // 2, lane_y, lane_w, lane_h, PAPER2, RULE, 1.0)
        d.t(x, lane_y + 23, nm, 13, INK, KR, "middle", 600)
        d.line(x, lane_y + lane_h + 4, x, 392, RULE, 1.0, "3 6")

    def msg(x1, x2, label, y, c, mk, dash=None, sub=None):
        dr = 1 if x2 > x1 else -1
        d.path(f"M {x1 + 10 * dr} {y} L {x2 - 12 * dr} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) // 2
        d.t(mx, y - 9, label, 12, c, KR if has_kr(label) else MONO, "middle", 600)
        if sub:
            d.t(mx, y + 17, sub, 12, MUTED, KR if has_kr(sub) else MONO, "middle")

    # 1. TCP 3-way handshake (양쪽 동일)
    msg(lx, rx, "SYN", 204, OK, "ok")
    msg(rx, lx, "SYN-ACK", 236, OK, "ok", dash="5 4")
    msg(lx, rx, "ACK · ESTABLISHED", 268, OK, "ok")

    # 2. 첫 애플리케이션 바이트
    if first_from_server:
        d.tone(x_left + 12, 288, w_panel - 24, 60, ACC, r=6, op="12", sw=1.4)
        msg(rx, lx, first_msg, 316, ACC, "acc", sub=first_sub)
        msg(lx, rx, reply_msg, 376, MUTED, "ar", dash="5 4")
    else:
        d.tone(x_left + 12, 288, w_panel - 24, 60, INFO, r=6, op="12", sw=1.2)
        msg(lx, rx, first_msg, 316, INFO, "info", sub=first_sub)
        msg(rx, lx, reply_msg, 376, MUTED, "ar", dash="5 4")


# 중앙 구분선
d.line(W // 2, 96, W // 2, 396, RULE, 1.0)

draw_panel(
    24,
    "Client-First",
    "HTTP · TLS · gRPC · PostgreSQL",
    INFO,
    False,
    "ClientHello · GET /",
    "클라이언트가 첫 바이트 송신",
    "서버 응답",
)

draw_panel(
    476,
    "Server-First",
    "MySQL · MariaDB · SMTP · FTP",
    ACC,
    True,
    "HandshakeV10 · 220",
    "서버가 첫 바이트 송신",
    "EHLO · 클라이언트 응답",
)

d.legend(
    412,
    [
        ("TCP 3-way handshake (공통)", OK),
        ("Client-First 첫 바이트", INFO),
        ("Server-First 첫 바이트", ACC),
    ],
)

out = d.save("01-06.client-vs-server-first.svg")
print("wrote:", out)
