#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-layers
"""IDP 5대 Plane 계층과 포털(Backstage)의 위치.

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

# ── 레이아웃 상수 (모든 좌표 4의 배수) ────────────────────────────────────────
W, H = 900, 592
LX = 96
LW = 768
LH = 64
Y0 = 96
STRIDE = 88
CX = LX + LW // 2  # 480
DIV_Y = 356
CROSS_Y0 = 376
CROSS_STRIDE = 76
LEG_Y = 544

assert W % 4 == 0 and H % 4 == 0
assert H - (LEG_Y + 24) >= 16

d = D(
    W,
    H,
    "PLATFORM · 01-02 · FIVE PLANES",
    "IDP 5대 Plane 계층과 포털의 위치",
    "Developer Control Plane(포털·카탈로그·템플릿), Integration and Delivery Plane(CI·레지스트리·GitOps), "
    "Resource Plane(Kubernetes·IaC·DB) 3개 실행 계층과 그 기저를 횡단하는 Security Plane(OPA·시크릿·RBAC), "
    "Monitoring and Logging Plane(OpenTelemetry·대시보드·알림)을 보여 준다. Backstage 같은 포털은 최상단 Control Plane 의 앞단 접점이다.",
    lead="포털(Backstage)은 최상단 Developer Control Plane 의 앞단 접점이며, 뒤쪽 4개 Plane 이 갖춰져야 IDP 로 동작합니다",
)

# ── 좌측 축 표시 (회전 금지: 가로 2줄 + 직선·삼각형 화살표) ───────────────────
AX = 44
d.t(AX, 112, "개발자", 12, MUTED, KR, "middle", 600)
d.t(AX, 128, "접점", 12, MUTED, KR, "middle", 600)
d.line(AX, 140, AX, 304, MUTED, 1.4)
d.o.append(f'<polygon points="{AX - 4},300 {AX + 4},300 {AX},310" fill="{MUTED}"/>')
d.t(AX, 328, "인프라", 12, MUTED, KR, "middle", 600)
d.t(AX, 344, "실행", 12, MUTED, KR, "middle", 600)

# 하단 횡단 계층 묶음 브래킷
d.path(f"M 84 {CROSS_Y0 + 8} L 76 {CROSS_Y0 + 8} L 76 {CROSS_Y0 + CROSS_STRIDE + LH - 8} L 84 {CROSS_Y0 + CROSS_STRIDE + LH - 8}", MUTED, 1.1)
d.t(40, 440, "전 계층", 12, MUTED, KR, "middle", 600)
d.t(40, 456, "횡단", 12, MUTED, KR, "middle", 600)

# ── 상단 3개 실행 Plane 정의 ─────────────────────────────────────────────────
exec_planes = [
    (
        "P1 · 제어",
        "Developer Control Plane",
        "Backstage · CLI · Git · Catalog · Templates",
        "포털은 앞단 접점",
        ACC,
        True,
        "템플릿 요청 · 스펙 전달",
    ),
    (
        "P2 · 전달",
        "Integration & Delivery Plane",
        "CI · Registry · Kargo · Argo CD",
        "빌드 · 승격 · 동기화",
        INFO,
        False,
        "선언 매니페스트 · IaC 적용",
    ),
    (
        "P3 · 자원",
        "Resource Plane",
        "Kubernetes · Crossplane · Terraform · DB",
        "실행 인프라 프로비저닝",
        INFO,
        False,
        None,
    ),
]

# 계층 간 화살표 (노드 상자보다 먼저 그림, 동일 길이 24px 직각 수직)
for i in range(len(exec_planes) - 1):
    y1 = Y0 + i * STRIDE + LH
    y2 = Y0 + (i + 1) * STRIDE
    d.arrow([(CX, y1), (CX, y2)], MUTED, "ar", 1.4)
    note = exec_planes[i][6]
    if note:
        d.t(CX + 16, (y1 + y2) // 2 + 4, note, 12, MUTED, KR, "start")

# 상단 3개 Plane 박스
for i, (tag, name, tools, role, col, focal, _) in enumerate(exec_planes):
    y = Y0 + i * STRIDE
    if focal:
        d.tone(LX, y, LW, LH, ACC, r=6, op="14", sw=1.4)
    else:
        d.box(LX, y, LW, LH, PAPER2, col, sw=1.0, r=6)

    # 좌측 인덱스 태그
    d.o.append(
        f'<rect x="{LX + 12}" y="{y + 20}" width="84" height="24" rx="4" '
        f'fill="{col}22" stroke="{col}" stroke-width="0.9"/>'
    )
    d.t(LX + 54, y + 36, tag, 12, col, KR, "middle", 700)

    # 계층명(영문 정본) + 구성 도구(MONO)
    d.t(LX + 112, y + 26, name, 14, ACC if focal else INK, MONO, "start", 600)
    d.t(LX + 112, y + 48, tools, 11, INK if focal else MUTED, MONO, "start")

    # 우측 역할 요약
    d.t(LX + LW - 16, y + 36, role, 12, col, KR, "end", 600)

# ── 실행 계층 ↔ 기저 횡단 계층 구분선 (라벨 양쪽으로 선을 끊어 text-line 회피) ──
d.line(LX, DIV_Y, 340, DIV_Y, RULE, 1.0, "4 4")
d.t(CX, DIV_Y + 4, "기저 횡단 · P1~P3 전 계층 자동 적용", 12, MUTED, KR, "middle", 600)
d.line(620, DIV_Y, LX + LW, DIV_Y, RULE, 1.0, "4 4")

# ── 하단 2개 횡단 Plane 정의 ─────────────────────────────────────────────────
cross_planes = [
    (
        "P4 · 보안",
        "Security Plane",
        "OPA · Gatekeeper · ESO · Vault · RBAC",
        "정책 · 시크릿 자동 가드레일",
        WARN,
    ),
    (
        "P5 · 관측",
        "Monitoring & Logging Plane",
        "OpenTelemetry · Prometheus · Grafana · Alerts",
        "메트릭 · 로그 · 대시보드 자동 연계",
        OK,
    ),
]

for i, (tag, name, tools, role, col) in enumerate(cross_planes):
    y = CROSS_Y0 + i * CROSS_STRIDE
    d.box(LX, y, LW, LH, PAPER2, col, sw=1.0, r=6)

    d.o.append(
        f'<rect x="{LX + 12}" y="{y + 20}" width="84" height="24" rx="4" '
        f'fill="{col}22" stroke="{col}" stroke-width="0.9"/>'
    )
    d.t(LX + 54, y + 36, tag, 12, col, KR, "middle", 700)

    d.t(LX + 112, y + 26, name, 14, INK, MONO, "start", 600)
    d.t(LX + 112, y + 48, tools, 11, MUTED, MONO, "start")

    d.t(LX + LW - 16, y + 36, role, 12, col, KR, "end", 600)

# ── 범례 ────────────────────────────────────────────────────────────────────
d.legend(
    LEG_Y,
    [
        ("포털 접점(Focal)", ACC),
        ("전달·자원 계층", INFO),
        ("보안·정책 가드레일", WARN),
        ("관측 자동 연계", OK),
    ],
)

out = ASSETS / "01-02.idp-planes.svg"
d.save(str(out))
print(f"wrote {out.name}")
