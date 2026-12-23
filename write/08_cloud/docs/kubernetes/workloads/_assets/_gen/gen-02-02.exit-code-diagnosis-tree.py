#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — 실제 값 갈림길. kubectl describe 종료 코드(126·127·128 StartError, 1, 137, 139, 143)로 1차 점검 지점을 가르고, 137(SIGKILL)은 Reason·Events·삭제/축출 여부로 OOMKilled·Liveness 실패·유예 만료(State.Terminated)·축출/누락 OOM 4갈래로 세분한다. focal 은 137의 1차 판정 마름모 1곳.
"""kubectl describe 종료 코드 분기 및 137 네 갈래 진단 플로우차트.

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


W, H = 960, 668
assert W % 4 == 0 and H % 4 == 0

d = D2(
    W,
    H,
    "FLOWCHART · 02-02 §1",
    "kubectl describe 종료 코드 분기 진단",
    "kubectl describe pod의 종료 코드를 126·127·128(StartError), 1, 137, 139, 143으로 분기하고, 137(SIGKILL)을 Reason과 Events 기준으로 OOMKilled, Liveness Probe 실패, 유예 만료(State.Terminated), 축출·누락 OOM 네 갈래로 나누는 진단 흐름도.",
    lead="Exit Code로 1차 점검 지점을 가르고, 137은 Reason·Events·노드 기록으로 원인을 분리합니다",
)

# ── 1. 시작 타원 (Oval, rx=18) ─────────────────────────────────────────────
SX, SY, SW, SH = 352, 92, 256, 36
SCX = SX + SW // 2  # 480
d.o.append(
    f'<rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" rx="18" '
    f'fill="{INFO}18" stroke="{INFO}" stroke-width="1.2"/>'
)
d.t(SCX, SY + 23, "시작: kubectl describe", 13, INK, KR, "middle", 600)

# 시작 → 분기 버스 (직교 세로선 + 가로 버스 + 5개 수직 화살표)
BUS_Y = 156
ROW2_Y = 188
ROW2_H = 80
d.line(SCX, SY + SH, SCX, BUS_Y, MUTED, 1.4)
d.t(SCX + 12, 146, "1 Exit Code 확인", 13, MUTED, KR, "start", 600)

# 5개 열 배치: 16 + 5*176 + 4*12 + 16 = 960 (중심 104, 292, 480, 668, 856)
COL_W = 176
COL_GAP = 12
COLS = [
    ("126 · 127 · 128", "셸 오류 · StartError", "Message · 권한 점검", WARN, "warn"),
    ("1", "앱 예외 · 설정", "logs --previous", WARN, "warn"),
    ("137 (SIGKILL)", "강제 종료 시그널", "Reason · Events 분기", BAD, "bad"),
    ("139 (SIGSEGV)", "메모리 참조 오류", "네이티브 · 커널 로그", BAD, "bad"),
    ("143 (SIGTERM)", "종료 요청 수신", "롤아웃 · soft 축출", INFO, "info"),
]

col_cxs = [16 + i * (COL_W + COL_GAP) + COL_W // 2 for i in range(len(COLS))]
d.line(col_cxs[0], BUS_Y, col_cxs[-1], BUS_Y, MUTED, 1.4)

for idx, (code, title, action, col, mk) in enumerate(COLS):
    cx = col_cxs[idx]
    bx = cx - COL_W // 2
    d.arrow([(cx, BUS_Y), (cx, ROW2_Y - 2)], col, mk, 1.4)
    d.tone(bx, ROW2_Y, COL_W, ROW2_H, col, r=6, op="14", sw=1.2)
    d.t(cx, ROW2_Y + 24, code, 13, col, MONO, "middle", 700)
    d.t(cx, ROW2_Y + 46, title, 13, INK, KR, "middle", 600)
    d.t(cx, ROW2_Y + 66, action, 13, MUTED, KR, "middle", 400)

# ── 2. 137 1차 판정 마름모 (Focal 1곳: ACC, 출구 3개 이하) ──────────────────
DIA1_CX = col_cxs[2]  # 480
DIA1_CY = 336
DIA1_HW = 108
DIA1_HH = 32

d.arrow([(DIA1_CX, ROW2_Y + ROW2_H), (DIA1_CX, DIA1_CY - DIA1_HH - 2)], ACC, "acc", 1.5)
d.t(DIA1_CX + 12, 290, "2 Reason · Events 대조", 13, ACC, KR, "start", 600)

pts1 = (
    f"{DIA1_CX},{DIA1_CY - DIA1_HH} "
    f"{DIA1_CX + DIA1_HW},{DIA1_CY} "
    f"{DIA1_CX},{DIA1_CY + DIA1_HH} "
    f"{DIA1_CX - DIA1_HW},{DIA1_CY}"
)
d.o.append(
    f'<polygon points="{pts1}" fill="{ACC}16" stroke="{ACC}" stroke-width="1.5"/>'
)
d.t(DIA1_CX, DIA1_CY + 5, "Reason · Events?", 13, INK, MONO, "middle", 600)

# ── 3. Error 하위 판정 마름모 (출구 2개: 삭제 흐름 vs 해당 없음) ─────────────
DIA2_CX = 712
DIA2_CY = 416
DIA2_HW = 80
DIA2_HH = 28

d.arrow(
    [(DIA1_CX + DIA1_HW, DIA1_CY), (DIA2_CX, DIA1_CY), (DIA2_CX, DIA2_CY - DIA2_HH - 2)],
    INFO,
    "info",
    1.5,
)
d.t(652, DIA1_CY - 10, "Reason: Error", 12, INFO, MONO, "middle", 600)

pts2 = (
    f"{DIA2_CX},{DIA2_CY - DIA2_HH} "
    f"{DIA2_CX + DIA2_HW},{DIA2_CY} "
    f"{DIA2_CX},{DIA2_CY + DIA2_HH} "
    f"{DIA2_CX - DIA2_HW},{DIA2_CY}"
)
d.o.append(
    f'<polygon points="{pts2}" fill="{PAPER2}" stroke="{INFO}" stroke-width="1.3"/>'
)
d.t(DIA2_CX, DIA2_CY + 5, "삭제 흐름?", 13, INK, KR, "middle", 600)

# ── 4. 137 네 갈래 결과 카드 (3a~3d: 24 + 4*216 + 3*16 + 24 = 960) ─────────
CARD_Y = 480
CARD_W = 216
CARD_H = 116
CARD_CXS = [132, 364, 596, 828]

# 3a: 마름모 1 좌측 → 좌로 직선 → 아래로 화살표
d.arrow(
    [(DIA1_CX - DIA1_HW, DIA1_CY), (CARD_CXS[0], DIA1_CY), (CARD_CXS[0], CARD_Y - 2)],
    BAD,
    "bad",
    1.5,
)
d.t(252, DIA1_CY - 10, "Reason: OOMKilled", 12, BAD, MONO, "middle", 600)

# 3b: 마름모 1 하단 → 아래 → 좌로 직선 → 아래로 화살표
d.arrow(
    [(DIA1_CX, DIA1_CY + DIA1_HH), (DIA1_CX, 416), (CARD_CXS[1], 416), (CARD_CXS[1], CARD_Y - 2)],
    WARN,
    "warn",
    1.5,
)
d.t(468, 404, "Events: Unhealthy", 12, WARN, MONO, "end", 600)

# 3c: 마름모 2 좌측 → 좌로 직선 → 아래로 화살표
d.arrow(
    [(DIA2_CX - DIA2_HW, DIA2_CY), (CARD_CXS[2], DIA2_CY), (CARD_CXS[2], CARD_Y - 2)],
    INFO,
    "info",
    1.5,
)
d.t(584, 456, "종료 진행 중", 13, INFO, KR, "end", 600)

# 3d: 마름모 2 우측 → 우로 직선 → 아래로 화살표
d.arrow(
    [(DIA2_CX + DIA2_HW, DIA2_CY), (CARD_CXS[3], DIA2_CY), (CARD_CXS[3], CARD_Y - 2)],
    BAD,
    "bad",
    1.5,
)
d.t(840, 456, "해당 없음", 13, BAD, KR, "start", 600)

CARDS = [
    ("3a OOMKilled", "Last State: OOMKilled", "dmesg · memory.events", "한도 · 오프힙 · 누수", BAD),
    ("3b Liveness 실패", "Events: Unhealthy", "Last State: Error", "프로브 · 데드락 점검", WARN),
    ("3c 유예 만료", "State.Terminated: Error", "종료 진행 중만 관측", "삭제 뒤 사라짐 · Events", INFO),
    ("3d 축출 · 누락 OOM", "Evicted · Error 경합", "hard eviction(0s) 확인", "노드 dmesg · kubelet", BAD),
]

for idx, (title, sub1, sub2, sub3, col) in enumerate(CARDS):
    cx = CARD_CXS[idx]
    bx = cx - CARD_W // 2
    d.tone(bx, CARD_Y, CARD_W, CARD_H, col, r=6, op="12", sw=1.2)
    d.t(cx, CARD_Y + 26, title, 14, col, KR, "middle", 700)
    is_s1_kr = any("가" <= ch <= "힣" for ch in sub1)
    is_s2_kr = any("가" <= ch <= "힣" for ch in sub2)
    is_s3_kr = any("가" <= ch <= "힣" for ch in sub3)
    d.t(cx, CARD_Y + 52, sub1, 13 if is_s1_kr else 12, INK, KR if is_s1_kr else MONO, "middle", 500)
    d.t(cx, CARD_Y + 76, sub2, 13 if is_s2_kr else 12, MUTED, KR if is_s2_kr else MONO, "middle", 400)
    d.t(cx, CARD_Y + 100, sub3, 13 if is_s3_kr else 12, MUTED, KR if is_s3_kr else MONO, "middle", 400)

# ── 범례 (하단 여유 28px >= 16px) ──────────────────────────────────────────
LEGEND_Y = 616
d.legend(
    LEGEND_Y,
    [
        ("제어 · 정상 경로", INFO),
        ("설정 · 앱 · 프로브 오류", WARN),
        ("치명 시그널 · OOM", BAD),
        ("핵심 137 분기", ACC),
    ],
)

out = d.save("02-02.exit-code-diagnosis-tree.svg")
print("saved:", out)
