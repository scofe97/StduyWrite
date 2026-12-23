#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-gantt — Pod 삭제 t=0 이후 네트워크 전파 트랙(EndpointSlice 갱신 순간 마커 → kube-proxy·Ingress 1~4s 전파)과 파드 종료 트랙(preStop sleep 5s → t=5s SIGTERM 순간 마커 → 5~25s 앱 요청 드레인 → 잔여 25s 초과 시 t=30s SIGKILL 137)을 동일 시간축에 병렬 대조한다. focal 은 전파 지연 창을 흡수하는 preStop sleep 5s 막대 1곳.
"""Pod 삭제 t=0 이후 네트워크 전파와 파드 종료 병렬 시간축 Gantt 차트.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


class D2(D):
    """공용 dd.py 수정 없이 본문·요약·범례 한글을 13px 이상으로 유지한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def track_zone(self, x, y, w, h, label):
        """트랙 점선 영역과 내부 헤더를 그려 상자 변 걸침(text-box)을 없앤다."""
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" '
            f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
        )
        self.t(x + 14, y + 20, label, 13, MUTED, KR, "start", 600)

    def milestone(self, cx, cy, col):
        """순간 이벤트를 다이아몬드 마커로 표시한다."""
        r = 7
        pts = f"{cx},{cy - r} {cx + r},{cy} {cx},{cy + r} {cx - r},{cy}"
        self.o.append(
            f'<polygon points="{pts}" fill="{col}" stroke="{PAPER}" stroke-width="1.5"/>'
        )

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 40 + tw


W, H = 960, 540
assert W % 4 == 0 and H % 4 == 0

d = D2(
    W,
    H,
    "GANTT · 02-02 §3",
    "Pod 삭제 t=0 이후 네트워크와 파드 병렬 종료 시간축",
    "Pod 삭제 시점 t=0s부터 terminationGracePeriodSeconds 30s 만료까지 상단 네트워크 전파 트랙(t=0s EndpointSlice 갱신 마커, 1~4s kube-proxy 및 Ingress 규칙 반영)과 하단 파드 종료 트랙(0~5s preStop sleep, t=5s SIGTERM 마커, 5~25s 앱 요청 드레인, 잔여 25s 초과 시 t=30s SIGKILL 137)을 병렬 시간축으로 대조한다.",
    lead="네트워크 제거와 컨테이너 종료가 병렬로 시작되므로 preStop 완충이 전파 구간(예시 1~4s)을 덮어야 합니다",
)

# ── 시간축 좌표 공식 (t=0s..30s → x=232..832, 20px/s, 우측 30s 이후 832..944) ──
X0 = 232
PX_PER_SEC = 20
X_RIGHT = 944
AXIS_Y = 104
RULE_Y = 116
GRID_BOT = 468


def tx(sec):
    return X0 + int(sec * PX_PER_SEC)


# 시간축 헤더·눈금·격자선 (한글 13px → 13/960 = 1.35% >= 1.3%)
d.t(16, AXIS_Y, "시작: Pod 삭제(t=0s)", 13, INFO, KR, "start", 600)
d.line(16, RULE_Y, X_RIGHT, RULE_Y, RULE, 1.0)

for sec in (0, 5, 10, 15, 20, 25, 30):
    gx = tx(sec)
    is_limit = sec == 30
    lbl = "30s 한도" if is_limit else f"{sec}s"
    col = BAD if is_limit else MUTED
    d.t(gx, AXIS_Y, lbl, 13 if is_limit else 12, col, KR if is_limit else MONO, "middle", 700 if is_limit else 500)
    d.line(
        gx,
        RULE_Y + 2,
        gx,
        GRID_BOT,
        BAD if is_limit else RULE,
        1.2 if is_limit else 0.8,
        "4 4" if is_limit else "2 6",
    )

# ── 트랙 존 구획 (내부 헤더 배치 → text-box advice 0) ────────────────────────
Z1_Y, Z1_H = 128, 116
d.track_zone(16, Z1_Y, X_RIGHT - 16, Z1_H, "네트워크 트랙 · EndpointSlice 전파")

Z2_Y, Z2_H = 256, 212
d.track_zone(16, Z2_Y, X_RIGHT - 16, Z2_H, "파드 트랙 · preStop → SIGTERM → SIGKILL")

BAR_H = 28

# 1행: EndpointSlice 갱신 (t=0s 순간 마커)
R1_Y = 160
d.t(216, R1_Y + 19, "1 EndpointSlice 갱신", 13, INK, KR, "end", 600)
d.milestone(tx(0), R1_Y + 14, INFO)
d.t(tx(0) + 16, R1_Y + 19, "ready=false · terminating=true", 12, MUTED, MONO, "start", 500)

# 2행: kube-proxy·Ingress 규칙 전파 (1~4s — preStop 5s 내부 완료 예시)
R2_Y = 204
d.t(216, R2_Y + 19, "2 kube-proxy·Ingress", 13, INK, KR, "end", 600)
bx2, bw2 = tx(1), tx(4) - tx(1)
d.o.append(f'<rect x="{bx2}" y="{R2_Y}" width="{bw2}" height="{BAR_H}" rx="4" fill="{PAPER}"/>')
d.o.append(
    f'<rect x="{bx2}" y="{R2_Y}" width="{bw2}" height="{BAR_H}" rx="4" '
    f'fill="{WARN}18" stroke="{WARN}" stroke-width="1.2"/>'
)
d.t(bx2 + bw2 // 2, R2_Y + 19, "전파", 13, INK, KR, "middle", 600)
d.t(bx2 + bw2 + 12, R2_Y + 19, "규칙 동기화 (예시 1~4s · 트래픽 유입 창)", 13, MUTED, KR, "start", 500)

# 3행: preStop Hook (0~5s, Focal 1곳: ACC)
R3_Y = 288
d.t(216, R3_Y + 19, "3 preStop Hook", 13, ACC, KR, "end", 600)
bx3, bw3 = tx(0), tx(5) - tx(0)
d.o.append(f'<rect x="{bx3}" y="{R3_Y}" width="{bw3}" height="{BAR_H}" rx="4" fill="{PAPER}"/>')
d.o.append(
    f'<rect x="{bx3}" y="{R3_Y}" width="{bw3}" height="{BAR_H}" rx="4" '
    f'fill="{ACC}24" stroke="{ACC}" stroke-width="1.6"/>'
)
d.t(bx3 + bw3 // 2, R3_Y + 19, "sleep 5s", 12, INK, MONO, "middle", 600)
d.t(bx3 + bw3 + 12, R3_Y + 19, "전파 완료 대기 완충 (유예 시계 포함)", 13, ACC, KR, "start", 600)

# 4행: SIGTERM 전달 (t=5s 순간 마커)
R4_Y = 332
d.t(216, R4_Y + 19, "4 SIGTERM 전달", 13, INK, KR, "end", 600)
d.milestone(tx(5), R4_Y + 14, INFO)
d.t(tx(5) + 16, R4_Y + 19, "kubelet → PID 1", 12, MUTED, MONO, "start", 500)

# 5행: 앱 요청 드레인 (t=5s 시작 정렬 → 25s, 20s 드레인)
R5_Y = 376
d.t(216, R5_Y + 19, "5 앱 요청 드레인", 13, INK, KR, "end", 600)
bx5, bw5 = tx(5), tx(25) - tx(5)
d.o.append(f'<rect x="{bx5}" y="{R5_Y}" width="{bw5}" height="{BAR_H}" rx="4" fill="{PAPER}"/>')
d.o.append(
    f'<rect x="{bx5}" y="{R5_Y}" width="{bw5}" height="{BAR_H}" rx="4" '
    f'fill="{OK}18" stroke="{OK}" stroke-width="1.2"/>'
)
d.t(bx5 + bw5 // 2, R5_Y + 19, "Spring 드레인 20s · 정상 종료(0 또는 143)", 13, INK, KR, "middle", 600)

# 6행: 유예 만료 SIGKILL 137 (t=5s → t=30s 점선 화살표 + t=30s 강제 종료 막대)
R6_Y = 428
d.t(216, R6_Y + 19, "6 유예 만료 SIGKILL", 13, BAD, KR, "end", 600)
d.arrow([(tx(5), R6_Y + 18), (tx(30) - 2, R6_Y + 18)], BAD, "bad", 1.4, dash="5 4")
d.t((tx(5) + tx(30)) // 2, R6_Y + 8, "PID 1 무응답 · 잔여 25s 초과 시 (총 30s)", 13, BAD, KR, "middle", 500)

# t=30s 강제 종료 막대 (배경 PAPER 로 수직 점선 마스킹)
d.o.append(f'<rect x="{tx(30)}" y="{R6_Y}" width="96" height="{BAR_H}" rx="4" fill="{PAPER}"/>')
d.o.append(
    f'<rect x="{tx(30)}" y="{R6_Y}" width="96" height="{BAR_H}" rx="4" '
    f'fill="{BAD}22" stroke="{BAD}" stroke-width="1.3"/>'
)
d.t(tx(30) + 48, R6_Y + 19, "SIGKILL 137", 12, BAD, MONO, "middle", 700)

# ── 범례 (하단 여유 28px >= 16px) ──────────────────────────────────────────
LEGEND_Y = 488
d.legend(
    LEGEND_Y,
    [
        ("제어 · 순간 마커", INFO),
        ("전파 지연", WARN),
        ("preStop 완충", ACC),
        ("정상 드레인", OK),
        ("만료 137", BAD),
    ],
)

out = d.save("02-02.graceful-shutdown-timeline.svg")
print("saved:", out)
