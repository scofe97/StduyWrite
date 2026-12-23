#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — 실제 값 갈림길. kubectl get pvc,pod 상태(Pending·ContainerCreating·Running)와 describe Events Reason·로그 문구로 원인 층과 복구 절(§5·§6·§7·§8·01-01 §3)을 분기한다. focal 은 중앙 Reason 판독 마름모 1곳.
"""PVC 장애 3층 진단 분기 흐름도 생성기.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc


class D13(D):
    """한글 13px 가독성(kr-ratio >= 1.3%)을 지키는 D 서브클래스."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>')

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            self.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 40 + tw


W, H = 920, 620
assert W % 4 == 0 and H % 4 == 0

d = D13(
    W,
    H,
    "FLOWCHART · 01-02 §4",
    "PVC 장애 3층 진단 분기",
    "PVC와 파드의 상태(Pending, ContainerCreating, Running)와 kubectl describe 이벤트 Reason 문구로 원인 층과 복구 절(§5, §6, §7, §8, 01-01 §3)을 가르는 진단 흐름도.",
    lead="파드·PVC 상태와 describe 이벤트 Reason 한 줄로 원인 층과 복구 절을 가릅니다",
)

# ── 1. 시작 타원 (Oval, rx=18) ─────────────────────────────────────────────
SX, SY, SW, SH = 304, 96, 312, 36
SCX = SX + SW // 2  # 460
d.o.append(
    f'<rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" rx="18" '
    f'fill="{INFO}18" stroke="{INFO}" stroke-width="1.2"/>'
)
d.t(SCX, SY + 23, "시작: get pvc,pod · describe", 13, INK, KR, "middle", 600)

# ── 2. 중앙 핵심 분기 마름모 (Focal 1곳: ACC) ──────────────────────────────
DIA_CX, DIA_CY = 460, 200
DIA_HW, DIA_HH = 116, 32

d.arrow([(SCX, SY + SH), (DIA_CX, DIA_CY - DIA_HH - 2)], ACC, "acc", 1.5)
d.t(SCX + 12, 154, "상태 · Events 판독", 13, ACC, KR, "start", 600)

pts = (
    f"{DIA_CX},{DIA_CY - DIA_HH} "
    f"{DIA_CX + DIA_HW},{DIA_CY} "
    f"{DIA_CX},{DIA_CY + DIA_HH} "
    f"{DIA_CX - DIA_HW},{DIA_CY}"
)
d.o.append(
    f'<polygon points="{pts}" fill="{ACC}16" stroke="{ACC}" stroke-width="1.5"/>'
)
d.t(DIA_CX, DIA_CY + 5, "상태 · Reason?", 13, INK, KR, "middle", 600)

# ── 3. 세 상태 헤더 (1 Pending / 2 ContainerCreating / 3 Running) ─────────
COL_W = 280
COL_XS = [20, 320, 620]
COL_CXS = [x + COL_W // 2 for x in COL_XS]  # 160, 460, 760
HDR_Y, HDR_H = 268, 48

# 마름모 → 세 상태 헤더 직각 화살표
d.arrow([(DIA_CX - DIA_HW, DIA_CY), (COL_CXS[0], DIA_CY), (COL_CXS[0], HDR_Y - 2)], WARN, "warn", 1.5)
d.t(252, DIA_CY - 12, "PVC 미바인딩", 13, WARN, KR, "middle", 600)

d.arrow([(DIA_CX, DIA_CY + DIA_HH), (COL_CXS[1], HDR_Y - 2)], BAD, "bad", 1.5)
d.t(DIA_CX + 12, 254, "노드 연결·마운트", 13, BAD, KR, "start", 600)

d.arrow([(DIA_CX + DIA_HW, DIA_CY), (COL_CXS[2], DIA_CY), (COL_CXS[2], HDR_Y - 2)], INFO, "info", 1.5)
d.t(668, DIA_CY - 12, "파일시스템 층", 13, INFO, KR, "middle", 600)

HEADERS = [
    ("1 Pending", "프로비저닝 · 바인딩 층", WARN),
    ("2 ContainerCreating", "Attach · Mount 층", BAD),
    ("3 Running", "쓰기 실패 · 사용률 알람", INFO),
]
for i, (title, sub, col) in enumerate(HEADERS):
    x, cx = COL_XS[i], COL_CXS[i]
    d.tone(x, HDR_Y, COL_W, HDR_H, col, r=6, op="16", sw=1.3)
    d.t(cx, HDR_Y + 20, title, 14, col, KR, "middle", 700)
    d.t(cx, HDR_Y + 39, sub, 13, MUTED, KR, "middle", 400)

# 헤더 → 결과 분기 그룹 (동일 길이 수직 화살표 32px)
GRP_Y = 348
for i, (_, _, col) in enumerate(HEADERS):
    mk = ("warn", "bad", "info")[i]
    d.arrow([(COL_CXS[i], HDR_Y + HDR_H), (COL_CXS[i], GRP_Y - 2)], col, mk, 1.4)

# ── 4. 열별 Reason · 문구 → 이동 절 카드 ──────────────────────────────────
# 열 1: Pending (3카드, 각 h=56, gap=12 → 348..540)
COL1_CARDS = [
    ("WaitForFirstConsumer", "정상 대기 (파드 전) → §5", OK),
    ("storageclass not found", "없는 클래스 · 재생성 → §5", WARN),
    ("ProvisioningFailed (SC 존재)", "백엔드 용량 부족 → §8", BAD),
]
for idx, (reason, dest, col) in enumerate(COL1_CARDS):
    cy = GRP_Y + idx * 68
    d.tone(COL_XS[0], cy, COL_W, 56, col, r=6, op="12", sw=1.2)
    d.t(COL_CXS[0], cy + 23, reason, 13, col, KR, "middle", 700)
    d.t(COL_CXS[0], cy + 44, dest, 13, INK, KR, "middle", 500)

# 열 2: ContainerCreating (2카드, 각 h=84, gap=24 → 348..540)
COL2_CARDS = [
    ("FailedAttachVolume", "Multi-Attach (RWO)", "구 파드·RS 정리 → §6", BAD),
    ("FailedMount", "권한 · 마운트 옵션 · 서버", "NFS 권한·한계 → 01-01 §3", WARN),
]
for idx, (reason, detail, dest, col) in enumerate(COL2_CARDS):
    cy = GRP_Y + idx * 108
    d.tone(COL_XS[1], cy, COL_W, 84, col, r=6, op="12", sw=1.2)
    d.t(COL_CXS[1], cy + 24, reason, 13, col, MONO, "middle", 700)
    d.t(COL_CXS[1], cy + 48, detail, 13, INK, KR, "middle", 500)
    d.t(COL_CXS[1], cy + 70, dest, 13, MUTED, KR, "middle", 500)

# 열 3: Running (2카드, 각 h=84, gap=24 → 348..540)
COL3_CARDS = [
    ("No space left on device", "블록 볼륨 df 100%", "PVC 확장 (대기 잔존 시 재시작) → §7", BAD),
    ("공유 NFS 동일 사용률 알람", "백엔드 전체 df 착시", "du -sh 확인 · 백엔드 정리 → §7", WARN),
]
for idx, (reason, detail, dest, col) in enumerate(COL3_CARDS):
    cy = GRP_Y + idx * 108
    d.tone(COL_XS[2], cy, COL_W, 84, col, r=6, op="12", sw=1.2)
    d.t(COL_CXS[2], cy + 24, reason, 13, col, KR, "middle", 700)
    d.t(COL_CXS[2], cy + 48, detail, 13, INK, KR, "middle", 500)
    d.t(COL_CXS[2], cy + 70, dest, 13, MUTED, KR, "middle", 500)

# ── 범례 (하단 여유 28px >= 16px) ──────────────────────────────────────────
LEGEND_Y = 568
d.legend(
    LEGEND_Y,
    [
        ("조회·상태 진입", INFO),
        ("정상 대기", OK),
        ("설정·마운트·착시", WARN),
        ("연결·용량 차단", BAD),
        ("핵심 Reason 판독", ACC),
    ],
)

out = d.save("01-02.pvc-diagnosis-flowchart.svg")
print("saved:", out)
