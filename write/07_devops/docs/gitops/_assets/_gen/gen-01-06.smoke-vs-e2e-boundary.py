#!/usr/bin/env python3
# 타입 스펙: type-dp-security-matrix
# 01-06 §2 — Readiness Probe 와 배포 후 검증 4계층(Smoke, API/Contract, Synthetic, Core E2E) 비교 행렬.
# 본문 근거: 01-06 §2, Argo CD v3.6.7 sync-waves.md, Argo Rollouts v1.10.2 Analysis Docs, Grafana k6, Playwright Docs.
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

LP, RP, COMP_W, GAP0, ROLE_W, GAP = 16, 16, 168, 12, 148, 8
HEAD_Y, HEAD_H, ROW_H, ROW_S = 96, 52, 56, 64

COLS = [
    ("실행 시점", "트리거"),
    ("소요 시간", "목표 예산"),
    ("검증 범위", "확인 대상"),
    ("실패 시 조치", "게이트 반응"),
    ("Flaky 위험", "오탐 가능성"),
]

ROWS = [
    ("Readiness Probe", "kubelet"),
    ("Smoke Test", "배포 직후"),
    ("API·Contract", "스키마 계약"),
    ("Synthetic Probe", "Blackbox"),
    ("Core E2E", "Playwright"),
]

# 각 셀: (주 라벨, 보조 라벨 또는 None, 상태 레벨)
CELLS = [
    [
        ("Pod 기동·주기", None, "info"),
        ("수 초", None, "ok"),
        ("프로세스·포트", None, "info"),
        ("Endpoint 제외", None, "info"),
        ("매우 낮음", None, "ok"),
    ],
    [
        ("Preview·PostSync", None, "info"),
        ("30초 ~ 2분", None, "ok"),
        ("핵심 API 생존", None, "ok"),
        ("Abort·Sync 실패", "1차 배포 게이트", "focal"),
        ("낮음", None, "ok"),
    ],
    [
        ("Preview·Stage", None, "info"),
        ("1 ~ 3분", None, "ok"),
        ("응답 스키마", None, "info"),
        ("승격·전환 차단", None, "warn"),
        ("낮음", None, "ok"),
    ],
    [
        ("배포 후 상시", None, "info"),
        ("수 초 · 상시 반복", None, "ok"),
        ("DNS·TLS·LB", None, "info"),
        ("경보·수동 대응", None, "warn"),
        ("낮음", None, "ok"),
    ],
    [
        ("Stage·핵심 선별", None, "info"),
        ("3 ~ 10분", None, "warn"),
        ("종단 사용자 여정", None, "info"),
        ("승격 차단·재시도", None, "warn"),
        ("높음", "완충·격리 필수", "bad"),
    ],
]

N = len(COLS)
W = LP + COMP_W + GAP0 + N * ROLE_W + (N - 1) * GAP + RP  # 984
ROW0 = HEAD_Y + HEAD_H + 16  # 164
rows_bottom = ROW0 + (len(ROWS) - 1) * ROW_S + ROW_H  # 476
LEG = rows_bottom + 24  # 500
H = LEG + 44  # 544


def fam(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


def rx(j):
    return LP + COMP_W + GAP0 + j * (ROLE_W + GAP)


def ry(k):
    return ROW0 + k * ROW_S


d = D(
    W,
    H,
    "GITOPS · 01-06 · MATRIX",
    "배포 후 검증 계층 비교 — Smoke · Contract · Synthetic · E2E",
    "Readiness Probe, Smoke Test, API/Contract Test, Synthetic Probe, Core E2E 다섯 계층을 실행 시점, 소요 시간, 검증 범위, 실패 시 조치, Flaky 위험 다섯 축으로 비교한 행렬. Smoke Test 는 30초~2분과 낮은 Flaky 위험으로 1차 배포 게이트(Rollouts 자동 Abort·Argo CD Sync 실패)에 적합하고, Core E2E 는 높은 Flaky 위험 때문에 완충과 격리가 필요하다.",
    "빠르고 안정적인 Smoke Test 를 1차 배포 게이트에 두고, Flaky 위험이 높은 Core E2E 는 핵심 여정만 선별해 완충 장치를 붙입니다.",
)

# 열 헤더
d.box(LP, HEAD_Y, COMP_W, HEAD_H, PAPER2, RULE, 1.0, 6)
d.t(LP + COMP_W // 2, HEAD_Y + 22, "검증 계층", 14, INK, KR, "middle", 600)
d.t(LP + COMP_W // 2, HEAD_Y + 42, "도구 · 성격", 13, MUTED, KR, "middle")

for j, (name, sub) in enumerate(COLS):
    x = rx(j)
    d.tone(x, HEAD_Y, ROLE_W, HEAD_H, INFO, 6, "18", 1.0)
    d.t(x + ROLE_W // 2, HEAD_Y + 22, name, 14, INK, KR, "middle", 600)
    d.t(x + ROLE_W // 2, HEAD_Y + 42, sub, 13, MUTED, fam(sub), "middle")

# 데이터 행
for k, (rname, rhint) in enumerate(ROWS):
    y = ry(k)
    d.box(LP, y, COMP_W, ROW_H, PAPER2, RULE, 0.9, 4)
    d.t(LP + 12, y + 24, rname, 14, INK, fam(rname), "start", 600)
    d.t(LP + 12, y + 44, rhint, 13, MUTED, fam(rhint), "start")

    for j, (val, sub, lv) in enumerate(CELLS[k]):
        x = rx(j)
        cx = x + ROLE_W // 2
        if lv == "ok":
            d.tone(x, y, ROLE_W, ROW_H, OK, 4, "14", 1.0)
            c = OK
        elif lv == "warn":
            d.tone(x, y, ROLE_W, ROW_H, WARN, 4, "14", 1.0)
            c = WARN
        elif lv == "bad":
            d.tone(x, y, ROLE_W, ROW_H, BAD, 4, "14", 1.0)
            c = BAD
        elif lv == "focal":
            d.tone(x, y, ROLE_W, ROW_H, ACC, 4, "1A", 1.6)
            c = ACC
        else:
            d.tone(x, y, ROLE_W, ROW_H, INFO, 4, "10", 0.9)
            c = INK

        if sub:
            d.t(cx, y + 24, val, 13, c, fam(val), "middle", 600)
            d.t(cx, y + 44, sub, 13, ACC if lv == "focal" else MUTED, fam(sub), "middle")
        else:
            d.t(cx, y + 34, val, 13, c, fam(val), "middle", 600 if lv != "info" else 500)

d.legend(
    LEG,
    [
        ("안전·빠름", OK),
        ("조건·주의", WARN),
        ("높은 위험", BAD),
        ("시점·범위", INFO),
        ("1차 배포 게이트", ACC),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "01-06.smoke-vs-e2e-boundary.svg"
d.save(str(out_path))
print("ok", out_path.name, W, H)
