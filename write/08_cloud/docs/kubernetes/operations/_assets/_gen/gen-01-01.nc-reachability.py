#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — 워커에서 컨트롤 플레인(:6443)과 HA 로드밸런서(:9443)로 nc -zv -w 2 도달 시험을 실행했을 때 네 가지 결과(timed out, succeeded, Connection refused, No route to host)를 세 개의 이진 분기 마름모로 갈라 판정하고 다음 조치를 안내한다. focal 은 설치 전 정상 판정과 RST 거절 예외가 겹치는 Connection refused 분기.
"""노드 사이 nc -zv -w 2 포트 도달 시험 4갈래 진단 흐름도.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 672
assert W % 4 == 0 and H % 4 == 0


def text_w(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


def fit(txt, size, limit):
    w = text_w(txt, size)
    assert w <= limit, (txt, round(w, 1), limit)


class Canvas(D):
    """dd.py 를 수정하지 않고 lead·legend 한글 가독성(>=13px)을 맞춘 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            x += 20 + int(text_w(lab, 13)) + 20


def diamond(d, cx, cy, rx, ry, label, col=INFO):
    pts = f"{cx},{cy - ry} {cx + rx},{cy} {cx},{cy + ry} {cx - rx},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER}"/>')
    d.o.append(
        f'<polygon points="{pts}" fill="{col}14" stroke="{col}" stroke-width="1.3"/>'
    )
    fit(label, 13.5, rx * 1.65)
    d.t(cx, cy + 5, label, 13.5, INK, KR, "middle", 600)


def action_box(d, x, y, w, h, title, sub, col, focal=False):
    cx = x + w // 2
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{PAPER}"/>')
    if focal:
        d.tone(x, y, w, h, col, r=6, op="1F", sw=1.6)
    else:
        d.tone(x, y, w, h, col, r=6, op="14", sw=1.2)
    fit(title, 13.5, w - 16)
    fit(sub, 13, w - 16)
    d.t(cx, y + 27, title, 13.5, col if focal else INK, KR, "middle", 600)
    d.t(cx, y + 51, sub, 13, INK if focal else MUTED, KR, "middle")


d = Canvas(
    W,
    H,
    "KUBERNETES · PORT REACHABILITY",
    "노드 사이 nc 도달 시험 네 갈래 진단 흐름",
    "워커 노드에서 컨트롤 플레인 6443 포트 또는 HA 로드밸런서 9443 포트로 nc -zv -w 2 연결을 시도했을 때 timed out, succeeded, Connection refused, No route to host 네 갈래 결과의 원인과 다음 조치를 구분하는 순서도.",
    lead="설치 전에는 프로세스가 없어 Connection refused 가 기본 정상이나, RST 거절 방화벽은 예외입니다",
)

# ── 좌표 정의 (4px 격자, 중심축 CX = 432) ───────────────────────────────────
CX = 432
START = (204, 96, 456, 52)      # Oval (rx=24)
D1_CY = 228
D2_CY = 344
D3_CY = 460
DX, DY = 112, 36                # 마름모 반폭 112, 반높이 36 (좌 x=320, 우 x=544)

BOX_TO = (680, 196, 260, 68)    # timed out (BAD)
BOX_OK = (680, 312, 260, 68)    # succeeded (OK)
BOX_RF = (36, 528, 344, 68)     # Connection refused (ACC focal)
BOX_NR = (520, 528, 344, 68)    # No route to host (WARN)

# ── 화살표 (노드보다 먼저 그림, 직각만 사용, 교차 0건) ─────────────────────
# 1: Start -> D1
d.arrow([(CX, START[1] + START[3]), (CX, D1_CY - DY - 2)], INFO, m="info", sw=1.5)

# 2a: D1 right -> timed out (BAD)
d.arrow([(CX + DX, D1_CY), (BOX_TO[0] - 2, D1_CY)], BAD, m="bad", sw=1.5)

# 2b: D1 bottom -> D2
d.arrow([(CX, D1_CY + DY), (CX, D2_CY - DY - 2)], INFO, m="info", sw=1.5)

# 3a: D2 right -> succeeded (OK)
d.arrow([(CX + DX, D2_CY), (BOX_OK[0] - 2, D2_CY)], OK, m="ok", sw=1.5)

# 3b: D2 bottom -> D3
d.arrow([(CX, D2_CY + DY), (CX, D3_CY - DY - 2)], INFO, m="info", sw=1.5)

# 4a: D3 left -> Connection refused (ACC focal)
RF_CX = BOX_RF[0] + BOX_RF[2] // 2  # 208
d.arrow([(CX - DX, D3_CY), (RF_CX, D3_CY), (RF_CX, BOX_RF[1] - 2)], ACC, m="acc", sw=1.6)

# 4b: D3 right -> No route to host (WARN)
NR_CX = BOX_NR[0] + BOX_NR[2] // 2  # 692
d.arrow([(CX + DX, D3_CY), (NR_CX, D3_CY), (NR_CX, BOX_NR[1] - 2)], WARN, m="warn", sw=1.5)

# ── 시작 타원 ───────────────────────────────────────────────────────────────
sx, sy, sw, sh = START
d.o.append(f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="24" fill="{PAPER}"/>')
d.o.append(
    f'<rect x="{sx}" y="{sy}" width="{sw}" height="{sh}" rx="24" '
    f'fill="{INFO}18" stroke="{INFO}" stroke-width="1.4"/>'
)
fit("시작: nc -zv -w 2 <IP> <포트>", 13.5, sw - 28)
fit("워커 → 컨트롤 플레인 :6443 · HA LB :9443", 13, sw - 28)
d.t(CX, sy + 22, "시작: nc -zv -w 2 <IP> <포트>", 13.5, INK, KR, "middle", 600)
d.t(CX, sy + 43, "워커 → 컨트롤 플레인 :6443 · HA LB :9443", 13, MUTED, KR, "middle")

# ── 마름모 분기 3개 ─────────────────────────────────────────────────────────
diamond(d, CX, D1_CY, DX, DY, "패킷 응답 도착?", INFO)
diamond(d, CX, D2_CY, DX, DY, "TCP 연결 성립?", INFO)
diamond(d, CX, D3_CY, DX, DY, "거절 오류 문구", INFO)

# ── 결과·조치 상자 4개 ──────────────────────────────────────────────────────
action_box(d, *BOX_TO, "패킷 DROP · 경로 차단", "방화벽 · 보안 그룹 개방 요청", BAD)
action_box(d, *BOX_OK, "포트 개방 · 수신 중", "HA LB 가동 · 설치 후 정상", OK)
action_box(d, *BOX_RF, "설치 전 정상 (프로세스 없음)", "단, RST 거절 방화벽은 별도 확인", ACC, focal=True)
action_box(d, *BOX_NR, "firewalld REJECT · 경로 없음", "호스트 방화벽 개방 · 라우팅 확인", WARN)

# ── 순서 번호 · 분기 라벨 (선과 최소 10px 이격) ────────────────────────────
# 1 (세로선 오른쪽)
d.t(CX + 12, 174, "1 연결 시도", 13, INFO, KR, "start", 600)

# 2a (가로선 위, x=544..680 중앙 612)
d.t(612, D1_CY - 12, "2a timed out", 12, BAD, MONO, "middle", 600)
d.t(612, D1_CY + 20, "응답 없음", 13, BAD, KR, "middle")

# 2b (세로선 오른쪽)
d.t(CX + 12, 290, "2b 응답 수신", 13, INFO, KR, "start", 600)

# 3a (가로선 위)
d.t(612, D2_CY - 12, "3a succeeded", 12, OK, MONO, "middle", 600)
d.t(612, D2_CY + 20, "연결 성공", 13, OK, KR, "middle")

# 3b (세로선 오른쪽)
d.t(CX + 12, 406, "3b 연결 실패", 13, INFO, KR, "start", 600)

# 4a (좌측 수평 구간 위)
d.t(224, D3_CY - 12, "4a Connection refused", 12, ACC, MONO, "middle", 600)
d.t(208 - 12, 502, "TCP RST", 11.5, ACC, MONO, "end")

# 4b (우측 수평 구간 위)
d.t(648, D3_CY - 12, "4b No route to host", 12, WARN, MONO, "middle", 600)
d.t(692 + 12, 502, "ICMP 거부", 13, WARN, KR, "start")

# ── 범례 (y=620, H=672 → 하단 여유 28px) ────────────────────────────────────
d.legend(
    620,
    [
        ("시험 · 분기", INFO),
        ("수신 중 (정상)", OK),
        ("설치 전 정상 · 예외", ACC),
        ("호스트 거부", WARN),
        ("중간 차단 (DROP)", BAD),
    ],
)

out = ASSETS / "01-01.nc-reachability.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
