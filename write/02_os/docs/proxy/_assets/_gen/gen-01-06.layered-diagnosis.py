#!/usr/bin/env python3
# 타입 스펙: type-flowchart
"""01-06 계층별 연결 진단 판단 흐름도 (L4 -> L7 프록시 -> 백엔드 직결 -> tcpdump)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 628
d = D(
    W,
    H,
    "PROXY · 01-06 · FLOWCHART",
    "계층별 연결 진단 판단 흐름",
    "nc -vz 로 L4 TCP 성립을 확인하고, nc -w 5 로 프록시 경유와 백엔드 직결 첫 바이트를 대조한 뒤 tcpdump 로 초기 바이트 감지 교착을 확정하는 순서",
    "L4 연결 확인, 프록시 경유 첫 바이트, 백엔드 직결 대조, tcpdump 순서로 원인을 좁힙니다.",
)

CX = 280
RX = 708
DW = 276  # 다이아몬드 폭
DH = 72   # 다이아몬드 높이
RW = 280  # 오른쪽 결과 상자 폭
RH = 52


def oval(cx, cy, w, h, t1, t2, c):
    d.o.append(
        f'<rect x="{cx - w // 2}" y="{cy - h // 2}" width="{w}" height="{h}" rx="{h // 2}" '
        f'fill="{c}14" stroke="{c}" stroke-width="1.2"/>'
    )
    if t2:
        d.t(cx, cy - 4, t1, 13, c, KR if any("가" <= ch <= "힣" for ch in t1) else MONO, "middle", 600)
        d.t(cx, cy + 14, t2, 12, MUTED, MONO, "middle")
    else:
        d.t(cx, cy + 5, t1, 13, c, KR, "middle", 600)


def diamond(cx, cy, w, h, t1, t2, c=INFO):
    pts = f"{cx},{cy - h // 2} {cx + w // 2},{cy} {cx},{cy + h // 2} {cx - w // 2},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.2"/>')
    d.t(cx, cy - 4, t1, 13, INK, KR if any("가" <= ch <= "힣" for ch in t1) else MONO, "middle", 600)
    d.t(cx, cy + 16, t2, 12, MUTED, MONO if all(ord(ch) < 128 for ch in t2) else KR, "middle")


def outcome(cx, cy, t1, t2, c):
    d.tone(cx - RW // 2, cy - RH // 2, RW, RH, c, r=6, op="12", sw=1.2)
    d.t(cx, cy - 4, t1, 13, c, KR, "middle", 600)
    d.t(cx, cy + 15, t2, 12, MUTED, KR if any("가" <= ch <= "힣" for ch in t2) else MONO, "middle")


# 세로 중심 좌표 (4의 배수)
Y0 = 124
Y1 = 216
Y2 = 332
Y3 = 448
Y4 = 540

# ── 화살표 먼저 ─────────────────────────────────────────────────────────────
# 시작 -> 1단계
d.arrow([(CX, Y0 + 22), (CX, Y1 - DH // 2)], MUTED, "ar", 1.4)

# 1단계 -> 오른쪽(실패) / 아래(성공)
d.arrow([(CX + DW // 2, Y1), (RX - RW // 2, Y1)], BAD, "bad", 1.5)
d.t((CX + DW // 2 + RX - RW // 2) // 2, Y1 - 10, "실패", 12, BAD, KR, "middle", 600)
d.arrow([(CX, Y1 + DH // 2), (CX, Y2 - DH // 2)], OK, "ok", 1.5)
d.t(CX + 12, (Y1 + DH // 2 + Y2 - DH // 2) // 2 + 4, "성공 · TCP 성립", 12, OK, KR, "start", 600)

# 2단계 -> 오른쪽(즉시 수신) / 아래(0B EOF)
d.arrow([(CX + DW // 2, Y2), (RX - RW // 2, Y2)], OK, "ok", 1.5)
d.t((CX + DW // 2 + RX - RW // 2) // 2, Y2 - 10, "즉시 수신", 12, OK, KR, "middle", 600)
d.arrow([(CX, Y2 + DH // 2), (CX, Y3 - DH // 2)], WARN, "warn", 1.5)
d.t(CX + 12, (Y2 + DH // 2 + Y3 - DH // 2) // 2 + 4, "0B (EOF) · 만료", 12, WARN, KR, "start", 600)

# 3단계 -> 오른쪽(실패) / 아래(즉시 수신)
d.arrow([(CX + DW // 2, Y3), (RX - RW // 2, Y3)], BAD, "bad", 1.5)
d.t((CX + DW // 2 + RX - RW // 2) // 2, Y3 - 10, "실패 · 무응답", 12, BAD, KR, "middle", 600)
d.arrow([(CX, Y3 + DH // 2), (CX, Y4 - 28)], ACC, "acc", 1.6)
d.t(CX + 12, (Y3 + DH // 2 + Y4 - 28) // 2 + 4, "직결 즉시 수신", 12, ACC, KR, "start", 600)

# 4단계 -> 오른쪽(조치)
d.arrow([(CX + 148, Y4), (RX - RW // 2, Y4)], ACC, "acc", 1.6)
d.t((CX + 148 + RX - RW // 2) // 2, Y4 - 10, "확인", 12, ACC, KR, "middle", 600)

# ── 도형 배치 ───────────────────────────────────────────────────────────────
oval(CX, Y0, 260, 44, "접속 실패 · ERROR 2013", None, INFO)

diamond(CX, Y1, DW, DH, "1. nc -vz -w 3", "L4 TCP 연결 확인", INFO)
outcome(RX, Y1, "네트워크 · 리스너 문제", "방화벽 · 라우팅 · 포트 점검", BAD)

diamond(CX, Y2, DW, DH, "2. nc -w 5 (프록시)", "L7 첫 바이트 수신 확인", INFO)
outcome(RX, Y2, "초기 바이트 정상", "인증 · 상위 프로토콜 점검", OK)

diamond(CX, Y3, DW, DH, "3. nc -w 5 (백엔드 직결)", "프록시 우회 대조", INFO)
outcome(RX, Y3, "백엔드 서버 장애", "DB · 서비스 프로세스 점검", BAD)

# 4단계 (focal 1곳)
d.tone(CX - 148, Y4 - 28, 296, 56, ACC, r=6, op="12", sw=1.4)
d.t(CX, Y4 - 4, "4. 프록시 tcpdump 대조", 13, ACC, KR, "middle", 600)
d.t(CX, Y4 + 16, "앞단 0B · 뒷단 SYN 없음/지연", 12, INK, KR, "middle")

oval(RX, Y4, 280, 52, "초기 바이트 감지 제거", "ssl_preread · inspect-delay", OK)

d.legend(
    584,
    [
        ("단계 판단", INFO),
        ("통과 · 해결", OK),
        ("교착 의심", WARN),
        ("교착 확정 (focal)", ACC),
        ("다른 계층 장애", BAD),
    ],
)

out = d.save("01-06.layered-diagnosis.svg")
print("wrote:", out)
