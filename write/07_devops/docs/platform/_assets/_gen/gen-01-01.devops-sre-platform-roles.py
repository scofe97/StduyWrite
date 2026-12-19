#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
"""01-01 §2 — DevOps·SRE·플랫폼 엔지니어링·IDP 네 개념의 4축 비교 행렬.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
본문 근거: 01-01 §2 「DevOps·SRE·플랫폼 비교」.
공식 근거: CNCF Platforms White Paper, Google SRE Book(Introduction·Eliminating Toil),
Team Topologies, DORA 2024 Report, Backstage Docs.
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

# 파라미터 계약 (스펙 §2 공식 적용, 4px 단위)
LP, RP = 16, 16
COMP_W, GAP0 = 160, 12
ROLE_W, GAP = 180, 12
HEAD_Y, HEAD_H = 96, 48
ROW_H, ROW_S = 60, 68

COLS = [
    ("정체 · 층위", "Layer"),
    ("핵심 질문", "Question"),
    ("주 산출물 · 수단", "Means"),
    ("대표 지표", "Metrics"),
]

ROWS = [
    ("DevOps", "문화 · 철학"),
    ("SRE", "신뢰성 실천"),
    ("플랫폼 엔지니어링", "내부 제품 활동"),
    ("IDP", "제공 결과물"),
]

# 각 셀: (주 라벨, 보조 라벨 또는 None, 상태 레벨: info | ok | warn | focal)
# focal 1곳: 플랫폼 엔지니어링 × 주 산출물·수단 (셀프서비스 API · Golden Path)
CELLS = [
    [
        ("개발·운영 협업 문화", "특정 직무 아님", "warn"),
        ("빠르고 잦은 전달", None, "info"),
        ("CI/CD · IaC · 피드백", None, "info"),
        ("DORA 4대 지표", None, "ok"),
    ],
    [
        ("SW 공학 기반 운영", None, "info"),
        ("신뢰성 · 변화 균형", None, "info"),
        ("SLO · Error Budget", "Toil 50% 상한", "ok"),
        ("SLI · Burn Rate", "Toil 비율", "ok"),
    ],
    [
        ("공통 운영 추상화", None, "info"),
        ("개발팀 인지 부하 축소", None, "info"),
        ("셀프서비스 API", "Golden Path 구축", "focal"),
        ("채택률 · 온보딩 시간", "셀프서비스율", "ok"),
    ],
    [
        ("내부 플랫폼 실체", None, "info"),
        ("표준 경로 실행", None, "info"),
        ("포털 · 템플릿 · 기반", "Backstage는 앞단", "warn"),
        ("첫 배포 리드타임", "개발자 만족도", "ok"),
    ],
]

N = len(COLS)
W = LP + COMP_W + GAP0 + N * ROLE_W + (N - 1) * GAP + RP  # 960
ROW0 = HEAD_Y + HEAD_H + 16  # 160
rows_bottom = ROW0 + (len(ROWS) - 1) * ROW_S + ROW_H  # 424
LEG = rows_bottom + 24  # 448
H = LEG + 48  # 496

assert W == 960 and H == 496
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
    "PLATFORM · 01-01 · MATRIX",
    "DevOps · SRE · 플랫폼 엔지니어링 · IDP 역할 비교",
    "DevOps, SRE, 플랫폼 엔지니어링, IDP 네 행을 정체와 층위, 핵심 질문, 주 산출물과 수단, 대표 지표 네 열로 비교한 격자. "
    "플랫폼 엔지니어링의 셀프서비스 API와 Golden Path 구축을 핵심 전환점으로 강조하고, DevOps가 특정 직무가 아닌 문화이며 Backstage 같은 포털은 IDP 앞단 UI일 뿐임을 경계 주의로 구분한다.",
    "문화(DevOps)·신뢰성 실천(SRE)·제품화 활동(플랫폼 엔지니어링)·결과물(IDP) 네 층위를 역할 축별로 가릅니다",
)

# 열 헤더
d.box(LP, HEAD_Y, COMP_W, HEAD_H, PAPER2, RULE, 1.0, 6)
d.t(LP + COMP_W // 2, HEAD_Y + 21, "개념 · 층위", 13, INK, KR, "middle", 600)
d.t(LP + COMP_W // 2, HEAD_Y + 39, "Scope", 12, MUTED, MONO, "middle")

for j, (name, sub) in enumerate(COLS):
    x = rx(j)
    d.tone(x, HEAD_Y, ROLE_W, HEAD_H, INFO, 6, "18", 1.0)
    d.t(x + ROLE_W // 2, HEAD_Y + 21, name, 13, INK, fam(name), "middle", 600)
    d.t(x + ROLE_W // 2, HEAD_Y + 39, sub, 12, MUTED, fam(sub), "middle")

# 데이터 행
for k, (rname, rhint) in enumerate(ROWS):
    y = ry(k)
    d.box(LP, y, COMP_W, ROW_H, PAPER2, RULE, 0.9, 4)
    d.t(LP + 12, y + 25, rname, 13, INK, fam(rname), "start", 600)
    d.t(LP + 12, y + 46, rhint, 13, MUTED, fam(rhint), "start")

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

        if sub:
            d.t(cx, y + 25, val, 13, c, fam(val), "middle", 600)
            d.t(cx, y + 46, sub, 13, ACC if lv == "focal" else MUTED, fam(sub), "middle")
        else:
            d.t(cx, y + 35, val, 13, c, fam(val), "middle", 600 if lv != "info" else 500)

d.legend(
    LEG,
    [
        ("역할 · 층위 사실", INFO),
        ("정량 수단 · 지표", OK),
        ("경계 혼동 주의", WARN),
        ("핵심 추상화 수단", ACC),
    ],
)

out_path = (
    sys.argv[1]
    if len(sys.argv) > 1
    else str(ASSETS / "01-01.devops-sre-platform-roles.svg")
)
d.save(out_path)
print("ok", pathlib.Path(out_path).name, W, H)
