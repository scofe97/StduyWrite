#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dependency
"""Argo Workflows DAG 의존 그래프 — 병렬 실행(B·C), 아티팩트·파라미터 전달, suspend 승인(D), 복구(E), onExit 정리.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

# ── 레이아웃 상수 (4개 랭크 행, 모든 좌표 4의 배수) ──────────────────────────
W, H = 928, 656
NW, NH = 208, 64
RANK_Y = [128, 252, 376, 500]  # stride = 124px, 상자 간 수직 간격 = 60px

DAG_X, DAG_Y, DAG_W, DAG_H = 24, 104, 576, 484
CX_MID = 312
CX_LEFT = 152
CX_RIGHT = 472
EXIT_X = 696
LEG_Y = 608
assert W % 4 == 0 and H % 4 == 0 and H - (LEG_Y + 24) >= 16


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def node_xy(cx, rank):
    return cx - NW // 2, RANK_Y[rank]


d = D(
    W,
    H,
    "DEPENDENCY GRAPH · 03-02 · ARGO WORKFLOWS DAG",
    "Argo Workflows DAG 의존·아티팩트·onExit 구조",
    "진단 수집 Pod(A) 완료 후 로그 아카이브(B, S3 Artifact)와 메트릭 스냅샷(C, output parameter)이 병렬 실행된다. "
    "두 작업이 모두 완료되면 fan-in 2인 suspend 승인 대기(D)로 합류하고, argo resume 뒤 복구 실행 Pod(E)가 동작한다. "
    "워크플로 성공·실패와 무관하게 onExit 종료 핸들러가 결과 보고와 임시 리소스 정리를 수행한다.",
    lead="A 완료 뒤 B(Artifact)와 C(param)가 병렬 실행돼 승인 게이트 D(2 in)로 합류하고, 종료 시 onExit 가 항상 실행됩니다",
)

# ── 1. 메인 DAG 경계 존 ──────────────────────────────────────────────────────
d.zone(DAG_X, DAG_Y, DAG_W, DAG_H, "DAG · auto-remediate", size=12, c=MUTED)

# ── 2. 노드 좌표 산출 ────────────────────────────────────────────────────────
ax, ay = node_xy(CX_MID, 0)      # A: (208, 128)
bx, by = node_xy(CX_LEFT, 1)     # B: (48, 252)
cx_, cy = node_xy(CX_RIGHT, 1)   # C: (368, 252)
dx, dy = node_xy(CX_MID, 2)      # D: (208, 376)
ex, ey = node_xy(CX_MID, 3)      # E: (208, 500)
ox, oy = EXIT_X, RANK_Y[3]       # onExit: (696, 500)

# ── 3. 직교 간선 (노드보다 먼저 그림, fanned attach 간격 48px >= 12px) ───────
# A -> B, A -> C (병렬 fan-out)
BUS1_Y = ay + NH + 28  # 220
d.arrow([(CX_MID, ay + NH), (CX_MID, BUS1_Y), (CX_LEFT, BUS1_Y), (CX_LEFT, by)], INFO, "info", 1.5)
d.arrow([(CX_MID, ay + NH), (CX_MID, BUS1_Y), (CX_RIGHT, BUS1_Y), (CX_RIGHT, cy)], INFO, "info", 1.5)

# B -> D, C -> D (다이아몬드 fan-in, D 상단 x=288 / x=336 분리)
BUS2_Y = by + NH + 28  # 344
d.arrow([(CX_LEFT, by + NH), (CX_LEFT, BUS2_Y), (CX_MID - 24, BUS2_Y), (CX_MID - 24, dy)], INFO, "info", 1.5)
d.arrow([(CX_RIGHT, cy + NH), (CX_RIGHT, BUS2_Y), (CX_MID + 24, BUS2_Y), (CX_MID + 24, dy)], INFO, "info", 1.5)

# 간선 데이터 전달 라벨 (선·상자에서 >= 20px 이격)
d.t(dx - 20, BUS2_Y + 24, "S3 Artifact", 11, INFO, MONO, "end", 600)
d.t(dx + NW + 20, BUS2_Y + 24, "param (JSON)", 11, INFO, MONO, "start", 600)

# D -> E (승인 재개 후 복구 실행)
d.arrow([(CX_MID, dy + NH), (CX_MID, ey)], OK, "ok", 1.5)
d.t(CX_MID + 16, dy + NH + 34, "argo resume", 11, OK, MONO, "start", 600)

# DAG 전체 -> onExit (성공·실패 무관 항상 실행)
EXIT_Y = oy + NH // 2  # 532
d.arrow([(DAG_X + DAG_W, EXIT_Y), (ox, EXIT_Y)], WARN, "warn", 1.5, dash="5 4")
d.t((DAG_X + DAG_W + ox) // 2, EXIT_Y - 18, "항상 실행", 13, WARN, KR, "middle", 600)

# ── 4. 노드 상자 (내부 우상단 fan-in 배지 포함) ───────────────────────────────
# (x, y, title, sub, badge, col, focal)
nodes = [
    (ax, ay, "A · 진단 수집", "Pod · 상태 점검", "0 in", INFO, False),
    (bx, by, "B · 로그 아카이브", "Pod · S3 Artifact", "1 in", INFO, False),
    (cx_, cy, "C · 메트릭 스냅샷", "Pod · output param", "1 in", INFO, False),
    (dx, dy, "D · 승인 대기", "suspend: {}", "2 in", ACC, True),
    (ex, ey, "E · 복구 실행", "Pod · retryStrategy", "1 in", OK, False),
    (ox, oy, "onExit · 정리", "결과 보고 · 자원 정리", "EXIT", WARN, False),
]

for x, y, title, sub, badge, col, focal in nodes:
    if focal:
        d.tone(x, y, NW, NH, ACC, r=6, op="18", sw=1.5)
        t_col = ACC
        b_fill, b_stroke, b_txt = f"{ACC}28", ACC, ACC
    else:
        d.box(x, y, NW, NH, fill=PAPER2, stroke=col, sw=1.1, r=6)
        t_col = OK if col == OK else (WARN if col == WARN else INK)
        b_fill, b_stroke, b_txt = PAPER, col, col

    # fan-in 배지 (상자 내부 우상단, 테두리에서 8px 안쪽)
    d.o.append(
        f'<rect x="{x + NW - 46}" y="{y + 8}" width="38" height="18" rx="3" '
        f'fill="{b_fill}" stroke="{b_stroke}" stroke-width="0.9"/>'
    )
    d.t(x + NW - 27, y + 20, badge, 10, b_txt, MONO, "middle", 600)

    d.t(x + 14, y + 26, title, 13, t_col, KR, "start", 600)
    sub_sz = 13 if has_kr(sub) else 11
    sub_fam = KR if has_kr(sub) else MONO
    d.t(x + 14, y + 48, sub, sub_sz, INK if focal else MUTED, sub_fam, "start", 600 if focal else 400)

# ── 5. 범례 ──────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("진단·수집 Pod", INFO),
        ("승인 게이트(Focal)", ACC),
        ("복구 실행 Pod", OK),
        ("종료 정리(onExit)", WARN),
    ],
)

out = ASSETS / "03-02.argo-workflows-dag.svg"
d.save(str(out))
print(f"wrote {out.name}")
