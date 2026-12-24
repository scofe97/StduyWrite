#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — 실제 값 갈림길. 기존 PV가 ONTAP 등 Trident 지원 백엔드의 단독 FlexVol·LUN인지와 클러스터 교체·일괄 이전 여부 두 분기로 Trident 볼륨 임포트, Velero 전환, 병행 PVC+rsync 복사 세 전략을 가른다. focal 은 첫째 핵심 분기 마름모 1곳.
"""CSI 드라이버 이전 전략 선택 분기 흐름도 생성기.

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
            self.o.append(
                f'<text x="12" y="74" font-family="{KR}" font-size="13" fill="{MUTED}">{esc(lead)}</text>'
            )

    def legend(self, y, items):
        self.line(12, y, self.w - 20, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 88
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 36 + tw


# ── 파라미터 격자 (모든 좌표·간격은 4의 배수) ──────────────────────────────
W, H = 920, 576
assert W % 4 == 0 and H % 4 == 0

d = D13(
    W,
    H,
    "FLOWCHART · 01-03 §3",
    "CSI 이전 전략 선택 분기",
    "기존 PV가 단독 FlexVol·LUN인지와 클러스터 교체·일괄 이전 여부에 따라 Trident 볼륨 임포트, Velero 백업·복원 전환, 병행 PVC+rsync 복사 세 전략을 가르는 흐름도.",
    lead="기존 볼륨의 백엔드 위치와 클러스터 교체 여부로 세 이전 방식 중 하나를 고릅니다",
)

CX = 280
BX = 560
BW = 336
BH = 88

# ── 1. 시작 타원 (Oval, rx=18) ─────────────────────────────────────────────
SX, SY, SW, SH = CX - 140, 96, 280, 36
d.o.append(
    f'<rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" rx="18" '
    f'fill="{INFO}18" stroke="{INFO}" stroke-width="1.2"/>'
)
d.t(CX, SY + 23, "시작: 기존 PV 이전 전략 선택", 13, INK, KR, "middle", 600)

# ── 2. 첫째 핵심 분기 마름모 (Focal 1곳: ACC) ──────────────────────────────
D1_CY, D1_HW, D1_HH = 204, 144, 36
d.arrow([(CX, SY + SH), (CX, D1_CY - D1_HH - 2)], INFO, "info", 1.5)
d.t(CX + 12, 154, "1 백엔드 확인", 13, INFO, KR, "start", 600)

pts1 = (
    f"{CX},{D1_CY - D1_HH} "
    f"{CX + D1_HW},{D1_CY} "
    f"{CX},{D1_CY + D1_HH} "
    f"{CX - D1_HW},{D1_CY}"
)
d.o.append(f'<polygon points="{pts1}" fill="{ACC}16" stroke="{ACC}" stroke-width="1.5"/>')
d.t(CX, D1_CY + 5, "PV 가 단독 FlexVol·LUN?", 13, INK, KR, "middle", 600)

# 2a 예 → 전략 2: Trident 볼륨 임포트 (OK)
d.arrow([(CX + D1_HW, D1_CY), (BX - 4, D1_CY)], OK, "ok", 1.5)
d.t((CX + D1_HW + BX) // 2, D1_CY - 12, "2a 예 (ONTAP)", 13, OK, KR, "middle", 600)

BA_Y = D1_CY - BH // 2  # 160
d.tone(BX, BA_Y, BW, BH, OK, r=6, op="12", sw=1.2)
d.t(BX + BW // 2, BA_Y + 26, "전략 2: Trident 볼륨 임포트", 14, OK, KR, "middle", 700)
d.t(BX + BW // 2, BA_Y + 50, "tridentctl import volume", 12, INK, MONO, "middle", 500)
d.t(BX + BW // 2, BA_Y + 72, "복사 없음 · RW 단독 FlexVol·LUN", 13, MUTED, KR, "middle", 400)

# ── 3. 둘째 분기 마름모 (INFO) ─────────────────────────────────────────────
D2_CY, D2_HW, D2_HH = 332, 144, 36
d.arrow([(CX, D1_CY + D1_HH), (CX, D2_CY - D2_HH - 2)], INFO, "info", 1.5)
d.t(CX + 12, 272, "2b 아니오 (하위 폴더·일반 NFS)", 13, INFO, KR, "start", 600)

pts2 = (
    f"{CX},{D2_CY - D2_HH} "
    f"{CX + D2_HW},{D2_CY} "
    f"{CX},{D2_CY + D2_HH} "
    f"{CX - D2_HW},{D2_CY}"
)
d.o.append(f'<polygon points="{pts2}" fill="{INFO}12" stroke="{INFO}" stroke-width="1.2"/>')
d.t(CX, D2_CY + 5, "클러스터 교체 · 일괄?", 13, INK, KR, "middle", 600)

# 3a 예 → 전략 3: Velero 전환 (INFO)
d.arrow([(CX + D2_HW, D2_CY), (BX - 4, D2_CY)], INFO, "info", 1.5)
d.t((CX + D2_HW + BX) // 2, D2_CY - 12, "3a 예 (일괄 이동)", 13, INFO, KR, "middle", 600)

BC_Y = D2_CY - BH // 2  # 288
d.tone(BX, BC_Y, BW, BH, INFO, r=6, op="12", sw=1.2)
d.t(BX + BW // 2, BC_Y + 26, "전략 3: Velero 백업 · 복원", 14, INFO, KR, "middle", 700)
d.t(BX + BW // 2, BC_Y + 50, "change-storage-class-config", 12, INK, MONO, "middle", 500)
d.t(BX + BW // 2, BC_Y + 72, "오브젝트 백업 경유 · 02-03 참조", 13, MUTED, KR, "middle", 400)

# 3b 아니오 → 전략 1: 병행 PVC + rsync 복사 (WARN)
BB_Y = 416
BB_X = CX - BW // 2  # 112
d.arrow([(CX, D2_CY + D2_HH), (CX, BB_Y - 2)], WARN, "warn", 1.5)
d.t(CX + 12, 396, "3b 아니오 (동일 클러스터)", 13, WARN, KR, "start", 600)

d.tone(BB_X, BB_Y, BW, BH, WARN, r=6, op="12", sw=1.2)
d.t(CX, BB_Y + 26, "전략 1: 병행 PVC + rsync 복사", 14, WARN, KR, "middle", 700)
d.t(CX, BB_Y + 50, "Retain 패치 → 정지 → rsync Job", 13, INK, KR, "middle", 500)
d.t(CX, BB_Y + 72, "이기종 범용 · 구 PV 보존 (§4)", 13, MUTED, KR, "middle", 400)

# ── 범례 (하단 여유 24px >= 16px) ──────────────────────────────────────────
LEG_Y = 528
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("진입 · 일괄(Velero)", INFO),
        ("핵심 백엔드 분기 (강조)", ACC),
        ("무복사 임포트", OK),
        ("범용 병행 복사", WARN),
    ],
)

out = d.save("01-03.csi-migration-strategy-flowchart.svg")
print("saved:", out)
