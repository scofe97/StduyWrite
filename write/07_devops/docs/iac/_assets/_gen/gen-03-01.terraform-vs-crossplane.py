#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
"""03-01 §4 — Terraform·Crossplane·kro 3종 도구의 5개 비교 축 격자.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
본문 근거: 03-01 §3 「Crossplane v2 변경점과 kro 와의 경계」, §4 「Terraform 과 Crossplane 비교」.
공식 근거: Terraform Docs, Crossplane Docs v2.5, kro Docs v0.10.0.
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO

# ── 파라미터 계약 (§2 parametric grid, 모든 좌표 4의 배수) ──────────────────
LP, RP = 16, 16
COMP_W, GAP0 = 144, 12
ROLE_W, GAP = 148, 12
HEAD_Y, HEAD_H = 96, 48
ROW_H, ROW_S = 64, 72

COLS = [
    ("상태 저장", "State"),
    ("실행 모델", "Execution"),
    ("드리프트 복구", "Drift"),
    ("변경 미리보기", "Preview"),
    ("주 적용 계층", "Primary Layer"),
]

ROWS = [
    ("Terraform", "State 기반 IaC"),
    ("Crossplane", "K8s 제어 평면"),
    ("kro", "RGD 리소스 묶기"),
]

# 각 셀: (주 라벨, 보조 라벨, 상태 레벨: info | ok | warn | focal)
# focal 1곳: Crossplane × 드리프트 복구 (지속 자동 복구 / Reconcile 루프)
CELLS = [
    [
        ("State 파일", "S3 · GCS 잠금", "info"),
        ("1회성 실행", "plan · apply", "info"),
        ("재실행 시 감지", "수동 · 주기 실행", "warn"),
        ("terraform plan", "실제 API diff", "ok"),
        ("기반 인프라", "VPC · IAM · EKS", "ok"),
    ],
    [
        ("K8s etcd · API", "CR 선언 저장", "info"),
        ("상시 컨트롤러", "Provider 루프", "ok"),
        ("지속 자동 복구", "Reconcile 루프", "focal"),
        ("로컬 YAML 렌더", "render · validate", "warn"),
        ("앱 종속 클라우드", "XR 셀프서비스", "ok"),
    ],
    [
        ("K8s etcd · API", "RGD · 인스턴스", "info"),
        ("상시 컨트롤러", "CEL DAG 평가", "ok"),
        ("클러스터 내 조정", "클라우드 미내장", "warn"),
        ("K8s diff · 검증", "CEL 정적 검사", "info"),
        ("K8s 리소스 묶기", "네이티브 · CRD", "ok"),
    ],
]

N = len(COLS)
W = LP + COMP_W + GAP0 + N * ROLE_W + (N - 1) * GAP + RP  # 976
ROW0 = HEAD_Y + HEAD_H + 16  # 160
rows_bottom = ROW0 + (len(ROWS) - 1) * ROW_S + ROW_H  # 368
LEG = rows_bottom + 24  # 392
H = LEG + 48  # 440

assert W == 976 and H == 440
assert W % 4 == 0 and H % 4 == 0 and H - (LEG + 24) >= 16


def fam(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) or "·" in txt else MONO


def rx(j):
    return LP + COMP_W + GAP0 + j * (ROLE_W + GAP)


def ry(k):
    return ROW0 + k * ROW_S


d = D(
    W,
    H,
    "IAC · 03-01 · MATRIX",
    "Terraform · Crossplane · kro 비교 격자",
    "Terraform, Crossplane, kro 세 도구를 상태 저장, 실행 모델, 드리프트 복구, 변경 미리보기, 주 적용 계층 다섯 열로 비교한 격자. "
    "Crossplane의 지속적 조정 루프 기반 드리프트 자동 복구를 핵심 차별점으로 강조하고, 기반 인프라(Terraform)와 앱 종속 클라우드(Crossplane), 클러스터 내 리소스 묶기(kro)의 역할 경계를 구분한다.",
    "상태 저장·실행 모델·드리프트 복구·변경 미리보기·적용 계층 다섯 축으로 세 도구의 역할을 가릅니다",
)

# ── 1. 열 헤더 ───────────────────────────────────────────────────────────────
d.box(LP, HEAD_Y, COMP_W, HEAD_H, PAPER2, RULE, 1.0, 6)
d.t(LP + COMP_W // 2, HEAD_Y + 21, "도구 · 계층", 13, INK, KR, "middle", 600)
d.t(LP + COMP_W // 2, HEAD_Y + 39, "Tool", 11, MUTED, MONO, "middle")

for j, (name, sub) in enumerate(COLS):
    x = rx(j)
    d.tone(x, HEAD_Y, ROLE_W, HEAD_H, INFO, 6, "18", 1.0)
    d.t(x + ROLE_W // 2, HEAD_Y + 21, name, 13, INK, fam(name), "middle", 600)
    d.t(x + ROLE_W // 2, HEAD_Y + 39, sub, 11, MUTED, fam(sub), "middle")

# ── 2. 데이터 행 ─────────────────────────────────────────────────────────────
for k, (rname, rhint) in enumerate(ROWS):
    y = ry(k)
    d.box(LP, y, COMP_W, ROW_H, PAPER2, RULE, 0.9, 4)
    d.t(LP + 12, y + 26, rname, 13, INK, fam(rname), "start", 600)
    d.t(LP + 12, y + 48, rhint, 13, MUTED, fam(rhint), "start")

    for j, (val, sub, lv) in enumerate(CELLS[k]):
        x = rx(j)
        cx = x + ROLE_W // 2
        if lv == "ok":
            d.tone(x, y, ROLE_W, ROW_H, OK, 4, "14", 1.0)
            c = OK
        elif lv == "warn":
            d.tone(x, y, ROLE_W, ROW_H, WARN, 4, "14", 1.0)
            c = WARN
        elif lv == "focal":
            d.tone(x, y, ROLE_W, ROW_H, ACC, 4, "18", 1.5)
            c = ACC
        else:
            d.tone(x, y, ROLE_W, ROW_H, INFO, 4, "10", 0.9)
            c = INK

        v_sz = 13 if any("가" <= ch <= "힣" for ch in val) else 12
        s_sz = 13 if any("가" <= ch <= "힣" for ch in sub) else (12 if "·" in sub else 11)
        d.t(cx, y + 26, val, v_sz, c, fam(val), "middle", 600)
        d.t(cx, y + 48, sub, s_sz, ACC if lv == "focal" else MUTED, fam(sub), "middle")

# ── 3. 범례 ──────────────────────────────────────────────────────────────────
d.legend(
    LEG,
    [
        ("구조 · 기본 특성", INFO),
        ("강점 · 주 역할", OK),
        ("제약 · 주의 지점", WARN),
        ("핵심 차별점", ACC),
    ],
)

out = sys.argv[1] if len(sys.argv) > 1 else str(ASSETS / "03-01.terraform-vs-crossplane.svg")
d.save(out)
print("wrote", pathlib.Path(out).name, W, H)
