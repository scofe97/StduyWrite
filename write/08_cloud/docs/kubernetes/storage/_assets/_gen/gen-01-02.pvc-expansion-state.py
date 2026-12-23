#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-state — PVC 볼륨 확장 상태 전이. Bound(1Gi·100%)에서 patch 2Gi 뒤 Resizing=True를 거쳐 온라인 지원 시 즉시 2Gi 완료, 대기 지속 시(오프라인) FileSystemResizePending(볼륨 2Gi·FS 974M)에서 파드 재시작 뒤 FileSystemResizeSuccessful(재시작 경로 실측 2.0G·49%)로 수렴하는 전이를 보인다. focal 은 FileSystemResizePending 상태 1곳.
"""PVC 온라인·오프라인 2단계 볼륨 확장 상태 전이도 생성기.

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


W, H = 920, 496
assert W % 4 == 0 and H % 4 == 0

d = D13(
    W,
    H,
    "STATE · 01-02 §7",
    "PVC 볼륨 확장 상태 전이",
    "용량이 100% 찬 Bound(1Gi) PVC에 2Gi 확장을 요청하면 Resizing=True를 거쳐 온라인 확장 지원 시 즉시 2Gi로 끝나고, FileSystemResizePending(볼륨 2Gi, 파일시스템 974M)이 계속 남으면(오프라인) 파드 재시작 뒤 FileSystemResizeSuccessful(재시작 경로 실측 2.0G·49%)로 완료되는 상태 전이도.",
    lead="patch 2Gi 뒤 대기 지속 여부에 따라 온라인 즉시 완료와 재시작 경로로 갈립니다",
)

# ── 시작 점 (filled dot, r=6) ──────────────────────────────────────────────
SY = 180
d.o.append(f'<circle cx="24" cy="{SY}" r="6" fill="{INK}"/>')
d.arrow([(30, SY), (68, SY)], INFO, "info", 1.5)

# ── 상태 1: Bound (1Gi · 100%) ─────────────────────────────────────────────
S1X, S1Y, S1W, S1H = 72, 136, 196, 88
d.tone(S1X, S1Y, S1W, S1H, BAD, r=8, op="14", sw=1.3)
d.t(S1X + S1W // 2, S1Y + 26, "Bound (1Gi · 100%)", 14, BAD, KR, "middle", 700)
d.t(S1X + S1W // 2, S1Y + 50, "df 974M · Avail 0", 13, INK, MONO, "middle", 500)
d.t(S1X + S1W // 2, S1Y + 72, "앱 쓰기 실패", 13, MUTED, KR, "middle", 400)

# 전이 1: patch 2Gi
d.arrow([(S1X + S1W, SY), (364, SY)], INFO, "info", 1.5)
d.t(316, SY - 12, "1 patch 2Gi", 13, INFO, KR, "middle", 600)

# ── 상태 2: Resizing=True ──────────────────────────────────────────────────
S2X, S2Y, S2W, S2H = 368, 136, 200, 88
S2CX = S2X + S2W // 2  # 468
d.tone(S2X, S2Y, S2W, S2H, INFO, r=8, op="14", sw=1.3)
d.t(S2CX, S2Y + 26, "Resizing=True", 14, INFO, MONO, "middle", 700)
d.t(S2CX, S2Y + 50, "클라우드 볼륨 2Gi 확장", 13, INK, KR, "middle", 500)
d.t(S2CX, S2Y + 72, "CSI · XFS/Ext3/Ext4", 12, MUTED, MONO, "middle", 400)

# 전이 2a: 온라인 확장 지원 (v1.24+)
d.arrow([(S2X + S2W, SY), (668, SY)], OK, "ok", 1.5)
d.t(618, SY - 14, "2a 온라인 지원", 13, OK, KR, "middle", 600)
d.t(618, SY + 22, "재시작 불필요", 13, MUTED, KR, "middle", 400)

# ── 상태 4 (완료): FileSystemResizeSuccessful (2Gi · 49%) ──────────────────
S4X, S4Y, S4W, S4H = 672, 136, 188, 88
S4CX = S4X + S4W // 2  # 766
d.tone(S4X, S4Y, S4W, S4H, OK, r=8, op="14", sw=1.3)
d.t(S4CX, S4Y + 26, "확장 완료 (2Gi)", 14, OK, KR, "middle", 700)
d.t(S4CX, S4Y + 50, "재시작 실측 2.0G·49%", 13, INK, KR, "middle", 500)
d.t(S4CX, S4Y + 72, "앱 쓰기 정상 복구", 13, MUTED, KR, "middle", 400)

# 종료 점 (ringed dot: outer r=8, inner r=5)
d.arrow([(S4X + S4W, SY), (886, SY)], OK, "ok", 1.5)
d.o.append(f'<circle cx="896" cy="{SY}" r="8" fill="none" stroke="{OK}" stroke-width="1.4"/>')
d.o.append(f'<circle cx="896" cy="{SY}" r="5" fill="{OK}"/>')

# ── 전이 2b: 대기 지속 시 (오프라인) ───────────────────────────────────────
d.arrow([(S2CX, S2Y + S2H), (S2CX, 316)], WARN, "warn", 1.5)
d.t(S2CX + 12, 272, "2b 대기 지속 시 (오프라인)", 13, WARN, KR, "start", 600)

# ── 상태 3 (Focal 1곳: ACC): FileSystemResizePending ───────────────────────
S3X, S3Y, S3W, S3H = 336, 320, 264, 92
S3CX = S3X + S3W // 2  # 468
d.tone(S3X, S3Y, S3W, S3H, ACC, r=8, op="16", sw=1.5)
d.t(S3CX, S3Y + 28, "FileSystemResizePending", 14, ACC, MONO, "middle", 700)
d.t(S3CX, S3Y + 54, "볼륨 2Gi · 파일시스템 974M", 13, INK, KR, "middle", 500)
d.t(S3CX, S3Y + 76, "df 100% 유지 · 재마운트 대기", 13, MUTED, KR, "middle", 400)

# ── 전이 3 → 4: 파드 재시작 → FileSystemResizeSuccessful ───────────────────
d.arrow([(S3X + S3W, S3Y + 46), (S4CX, S3Y + 46), (S4CX, S4Y + S4H + 4)], OK, "ok", 1.5)
d.t(684, S3Y + 32, "3 파드 재시작", 13, OK, KR, "middle", 600)
d.t(624, S3Y + 68, "4 FileSystemResizeSuccessful", 12, MUTED, MONO, "start", 500)

# ── 범례 (하단 여유 28px >= 16px) ──────────────────────────────────────────
LEGEND_Y = 444
d.legend(
    LEGEND_Y,
    [
        ("용량 가득 차단", BAD),
        ("백엔드 볼륨 확장", INFO),
        ("오프라인 분기", WARN),
        ("재시작 대기 상태", ACC),
        ("파일시스템 확장 완료", OK),
    ],
)

out = d.save("01-02.pvc-expansion-state.svg")
print("saved:", out)
