#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-architecture
"""01-01 단일 모놀리식 State(안티패턴) vs 계층별 State 분할(Blast Radius 격리) 아키텍처 비교.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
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

# ── 레이아웃 좌표 (type-architecture conventions, 모든 좌표 4의 배수) ─────────
# 폭 920 -> 1.3% 기준 = 11.96px (12~13px 한글 전부 목표치 충족)
W = 920
LEG_Y = 500
H = 544  # LEG_Y + 44 -> 아래 여백 20px >= 16px

assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "ARCHITECTURE · 01-01 · STATE BLAST RADIUS SPLIT",
    "단일 State 결합과 계층별 State 분할의 폭발 반경 비교",
    "좌측 단일 prod.tfstate 는 VPC·RDS·EKS·App 이 한 잠금과 폭발 반경에 묶여 App 변경 실수가 기반 인프라까지 전파된다. "
    "우측은 prod/network·eks·app 세 계층으로 State 를 분리해 독립 잠금과 단방향 읽기 참조로 폭발 반경을 격리한다.",
    lead="State 를 계층별로 나누면 독립 잠금이 생기고 App 변경의 폭발 반경이 기반망으로 번지지 않습니다",
)

# ── 1. 좌우 최상위 경계 Zone (2개, z-order 최하단) ────────────────────────────
LX, LY, LW, LH = 20, 104, 344, 372
d.zone(LX, LY, LW, LH, "단일 prod.tfstate", size=12, c=BAD)

RX, RY, RW, RH = 396, 104, 504, 372
d.zone(RX, RY, RW, RH, "계층별 분리 (prod/)", size=12, c=OK)

# 좌우 구분선 (sw=1.0 으로 범례 구분선 0.8 과 구분)
d.line(380, 104, 380, 476, RULE, 1.0, dash="4 4")

# ── 2. 좌측 내부: 단일 Lock + 결합된 리소스 4종 + 전파 화살표 ────────────────
d.tone(40, 132, 304, 48, BAD, 6, "14", 1.2)
d.t(192, 152, "단일 Lock · 전체 Refresh", 13, BAD, KR, "middle", 600)
d.t(192, 171, "prod.tfstate.tflock", 11, MUTED, MONO, "middle", 400)

d.tone(40, 212, 304, 180, BAD, 6, "0C", 1.2)
d.t(192, 232, "공유 Blast Radius", 12, BAD, KR, "middle", 600)

d.arrow([(192, 180), (192, 212)], BAD, "bad", 1.5)
d.arrow([(192, 392), (192, 424)], BAD, "bad", 1.5)

LEFT_RES = [
    (56, 248, 128, 56, "VPC · Subnet", "10.0.0.0/16", False),
    (200, 248, 128, 56, "RDS", "db.r6g.large", False),
    (56, 320, 128, 56, "EKS", "v1.31", False),
    (200, 320, 128, 56, "App", "변경 대상", True),
]
for bx, by, bw, bh, t1, t2, is_src in LEFT_RES:
    d.o.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="6" fill="{PAPER}"/>')
    stroke_c = BAD if is_src else RULE
    sw = 1.4 if is_src else 0.9
    d.box(bx, by, bw, bh, PAPER2, stroke_c, sw, 6)
    d.t(bx + bw // 2, by + 23, t1, 12, BAD if is_src else INK, MONO, "middle", 600)
    fam2 = KR if any("가" <= ch <= "힣" for ch in t2) else MONO
    sz2 = 12 if fam2 == KR else 11
    d.t(bx + bw // 2, by + 43, t2, sz2, BAD if is_src else MUTED, fam2, "middle", 400)

d.tone(40, 424, 304, 40, BAD, 6, "18", 1.2)
d.t(192, 449, "App 실수 → VPC·RDS 영향", 12, BAD, KR, "middle", 600)

# ── 3. 우측 내부: 3개 독립 계층 State (상→하 단방향 읽기 참조) ───────────────
BAND_X = 416
BAND_W = 464
BAND_H = 84
STRIDE = 124
Y0 = 132

LAYERS = [
    (
        Y0,
        INFO,
        False,
        "prod/network.tfstate",
        "Lock #1 · 저빈도",
        "VPC · Subnet",
        "SSM 출력",
    ),
    (
        Y0 + STRIDE,
        OK,
        False,
        "prod/eks.tfstate",
        "Lock #2 · 중빈도",
        "EKS · RDS",
        "SSM 출력",
    ),
    (
        Y0 + 2 * STRIDE,
        ACC,
        True,
        "prod/app.tfstate",
        "Lock #3 · 고빈도",
        "App · Ingress",
        "반경 격리",
    ),
]

# 단방향 참조 화살표 (노드보다 먼저 그려 z-order 보장)
ARROW_X = 760
d.arrow([(ARROW_X, Y0 + BAND_H), (ARROW_X, Y0 + STRIDE)], INFO, "info", 1.6)
d.t(ARROW_X - 12, Y0 + BAND_H + 24, "SSM / remote_state", 11, INFO, MONO, "end", 600)

d.arrow([(ARROW_X, Y0 + STRIDE + BAND_H), (ARROW_X, Y0 + 2 * STRIDE)], OK, "ok", 1.6)
d.t(ARROW_X - 12, Y0 + STRIDE + BAND_H + 24, "단방향 참조", 12, OK, KR, "end", 600)

for by, col, focal, st_name, lock_txt, res_name, out_txt in LAYERS:
    d.o.append(f'<rect x="{BAND_X}" y="{by}" width="{BAND_W}" height="{BAND_H}" rx="8" fill="{PAPER}"/>')
    if focal:
        d.tone(BAND_X, by, BAND_W, BAND_H, ACC, 8, "1A", 1.6)
    else:
        d.tone(BAND_X, by, BAND_W, BAND_H, col, 8, "0E", 1.1)

    sx, sy, sw, sh = BAND_X + 12, by + 12, 208, 60
    d.box(sx, sy, sw, sh, PAPER2, col, 1.1, 6)
    d.t(sx + sw // 2, sy + 23, st_name, 12, ACC if focal else col, MONO, "middle", 600)
    d.t(sx + sw // 2, sy + 44, lock_txt, 12, INK if focal else MUTED, KR, "middle", 400)

    rx, ry, rw, rh = BAND_X + 236, by + 12, 216, 60
    d.box(rx, ry, rw, rh, PAPER2, ACC if focal else RULE, 1.3 if focal else 0.9, 6)
    d.t(rx + rw // 2, ry + 23, res_name, 12, INK, MONO, "middle", 600)
    d.t(rx + rw // 2, ry + 44, out_txt, 12, ACC if focal else MUTED, KR, "middle", 600 if focal else 400)

# ── 4. 범례 ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("단일 State 결합", BAD),
        ("기반 계층", INFO),
        ("플랫폼 계층", OK),
        ("격리 계층(Focal)", ACC),
    ],
)

out = ASSETS / "01-01.state-blast-radius-split.svg"
d.save(str(out))
print(f"wrote {out.name}")
