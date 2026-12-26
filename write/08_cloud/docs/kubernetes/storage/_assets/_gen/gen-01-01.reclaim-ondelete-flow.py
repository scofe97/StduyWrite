#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-flowchart — 실제 값 갈림길. PVC 삭제 요청이 PV persistentVolumeReclaimPolicy(Retain vs Delete)와 단일 focal 분기인 volumeHandle 의 onDelete(미지정·delete / retain / archive) 조합을 거쳐 DeleteVolume RPC 호출 후 PV 상태와 NFS 디렉터리 최종 결과로 갈리는 흐름도.
"""reclaimPolicy 와 onDelete 삭제 분기 흐름도 생성기.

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
        x = 84
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 20, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 8 for ch in lab)
            x += 34 + tw


# ── 파라미터 격자 (모든 좌표·간격은 4의 배수) ──────────────────────────────
W, H = 920, 652
CX = 460
LEG_Y = 604
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D13(
    W,
    H,
    "FLOWCHART · 01-01 §1",
    "reclaimPolicy 와 onDelete 삭제 분기",
    "PVC 삭제 요청이 PV persistentVolumeReclaimPolicy(Retain과 Delete)와 volumeHandle 의 onDelete(미지정·delete, retain, archive) 조합을 거쳐 DeleteVolume RPC 호출 후 PV 상태와 NFS 디렉터리 최종 보존 결과로 갈리는 흐름도.",
    lead="PVC 삭제 시 PV 반환 정책과 volumeHandle 의 onDelete 에 따라 PV 와 NFS 폴더 결과가 갈립니다",
)

# ── 1. 시작 타원 (Oval, rx=18) ─────────────────────────────────────────────
SX, SY, SW, SH = CX - 112, 96, 224, 36
d.o.append(
    f'<rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" rx="18" '
    f'fill="{INFO}18" stroke="{INFO}" stroke-width="1.2"/>'
)
d.t(CX, SY + 23, "시작: PVC 삭제", 13, INK, KR, "middle", 700)

# ── 2. 첫째 분기 마름모: PV reclaimPolicy (INFO) ───────────────────────────
D1_CY, D1_HW, D1_HH = 204, 132, 36
d.arrow([(CX, SY + SH), (CX, D1_CY - D1_HH - 2)], INFO, "info", 1.5)
d.t(CX + 12, 154, "1 PV 정책 확인", 13, INFO, KR, "start", 600)

pts1 = (
    f"{CX},{D1_CY - D1_HH} "
    f"{CX + D1_HW},{D1_CY} "
    f"{CX},{D1_CY + D1_HH} "
    f"{CX - D1_HW},{D1_CY}"
)
d.o.append(f'<polygon points="{pts1}" fill="{INFO}12" stroke="{INFO}" stroke-width="1.2"/>')
d.t(CX, D1_CY + 5, "PV reclaimPolicy?", 13, INK, KR, "middle", 600)

# 2a Retain → 우측 결과 카드 (OK)
RX, RY, RW, RH = 672, 164, 224, 80
d.arrow([(CX + D1_HW, D1_CY), (RX - 4, D1_CY)], OK, "ok", 1.5)
d.t((CX + D1_HW + RX) // 2, D1_CY - 10, "2a Retain", 12, OK, MONO, "middle", 700)

d.tone(RX, RY, RW, RH, OK, r=6, op="12", sw=1.2)
d.t(RX + RW // 2, RY + 24, "PV: Released 잔존", 13, OK, KR, "middle", 700)
d.t(RX + RW // 2, RY + 46, "DeleteVolume 미호출", 13, INK, KR, "middle", 500)
d.t(RX + RW // 2, RY + 66, "NFS 폴더 그대로 보존", 13, MUTED, KR, "middle", 400)

# 2b Delete → Action 상자 (중립 INFO: DeleteVolume 성공 후 PV 삭제)
AX, AY, AW, AH = CX - 144, 288, 288, 52
d.arrow([(CX, D1_CY + D1_HH), (CX, AY - 2)], INFO, "info", 1.5)
d.t(CX + 12, 266, "2b Delete", 12, INFO, MONO, "start", 700)

d.tone(AX, AY, AW, AH, INFO, r=6, op="12", sw=1.2)
d.t(CX, AY + 22, "DeleteVolume RPC 호출", 13, INFO, KR, "middle", 700)
d.t(CX, AY + 42, "호출 성공 후 PV 자동 삭제", 13, MUTED, KR, "middle", 500)

# ── 3. 둘째 핵심 분기 마름모: volumeHandle 의 onDelete (Focal 1곳: ACC) ────
D2_CY, D2_HW, D2_HH = 416, 160, 40
d.arrow([(CX, AY + AH), (CX, D2_CY - D2_HH - 2)], ACC, "acc", 1.6)
d.t(CX + 12, 362, "3 onDelete 분기", 13, ACC, KR, "start", 700)

pts2 = (
    f"{CX},{D2_CY - D2_HH} "
    f"{CX + D2_HW},{D2_CY} "
    f"{CX},{D2_CY + D2_HH} "
    f"{CX - D2_HW},{D2_CY}"
)
d.o.append(f'<polygon points="{pts2}" fill="{ACC}16" stroke="{ACC}" stroke-width="1.6"/>')
d.t(CX, D2_CY + 5, "volumeHandle 의 onDelete?", 13, INK, KR, "middle", 700)

# ── 4. 하단 3개 결과 카드 (y=508..584, 폭 272px, 간격 28px) ────────────────
BY, BW, BH = 508, 272, 76
BX_L, BX_C, BX_R = 24, 324, 624
CX_L, CX_C, CX_R = BX_L + BW // 2, BX_C + BW // 2, BX_R + BW // 2  # 160, 460, 760

# 3a 미지정·delete → 좌측 카드 (BAD)
d.arrow([(CX - D2_HW, D2_CY), (CX_L, D2_CY), (CX_L, BY - 2)], BAD, "bad", 1.5)
d.t((CX - D2_HW + CX_L) // 2, D2_CY - 12, "3a 미지정 · delete", 13, BAD, KR, "middle", 600)

d.tone(BX_L, BY, BW, BH, BAD, r=6, op="12", sw=1.2)
d.t(CX_L, BY + 28, "NFS 폴더 영구 삭제", 14, BAD, KR, "middle", 700)
d.t(CX_L, BY + 54, "하위 데이터 완전 소실", 13, MUTED, KR, "middle", 400)

# 3b retain → 중앙 카드 (WARN)
d.arrow([(CX, D2_CY + D2_HH), (CX_C, BY - 2)], WARN, "warn", 1.5)
d.t(CX_C + 12, 484, "3b retain", 12, WARN, MONO, "start", 700)

d.tone(BX_C, BY, BW, BH, WARN, r=6, op="12", sw=1.2)
d.t(CX_C, BY + 28, "PV 삭제 · 폴더 보존", 14, WARN, KR, "middle", 700)
d.t(CX_C, BY + 54, "PV 기록 사라짐 · 수동 정리", 13, MUTED, KR, "middle", 400)

# 3c archive → 우측 카드 (OK)
d.arrow([(CX + D2_HW, D2_CY), (CX_R, D2_CY), (CX_R, BY - 2)], OK, "ok", 1.5)
d.t((CX + D2_HW + CX_R) // 2, D2_CY - 12, "3c archive", 12, OK, MONO, "middle", 700)

d.tone(BX_R, BY, BW, BH, OK, r=6, op="12", sw=1.2)
d.t(CX_R, BY + 28, "archived-<폴더명> 보존", 13, OK, KR, "middle", 700)
d.t(CX_R, BY + 54, "기본 이름 archived-<pv>", 13, MUTED, KR, "middle", 400)

# ── 5. 범례 (하단 여유 24px >= 16px) ───────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("진입 · 판별 · 호출", INFO),
        ("onDelete 분기 (핵심)", ACC),
        ("안전 보존", OK),
        ("잔존 · 수동 정리", WARN),
        ("영구 삭제", BAD),
    ],
)

out = d.save("01-01.reclaim-ondelete-flow.svg")
print("saved:", out)
