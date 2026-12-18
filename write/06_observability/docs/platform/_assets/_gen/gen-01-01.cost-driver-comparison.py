#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
"""Datadog SaaS와 Grafana LGTM 자가 운영의 과금·비용 축 및 통제 수단 비교 격자.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# 스펙 §2 결정론적 좌표 공식 (W=920, right_pad=48 legend선 일치, 12px/920=1.304%)
left_pad = 12
right_pad = 48
comp_col_w = 168
comp_role_gap = 12
role_col_w = 216
role_col_gap = 16
header_h = 52
row_h = 56
row_stride = 64

roles = [
    ("Datadog SaaS", "종량·호스트 과금"),
    ("LGTM 자가 운영", "인프라·운영 비용"),
    ("핵심 통제 수단", "비용·카디널리티 억제"),
]

components = [
    ("호스트 · 노드", "인프라 규모"),
    ("커스텀 메트릭", "카디널리티"),
    ("로그 수집 · 보관", "GB · 인덱싱"),
    ("트레이스 샘플링", "APM · 스팬"),
    ("운영 인력 · 인프라", "숨은 비용"),
]

# grid[row][col] = (line1, line2, state)
# state: "focal" (1곳) | "ok" | "warn" | "bad" | "info"
grid = [
    [
        ("99% HWM 호스트", "Pro 5·Ent 10 컨테이너", "warn"),
        ("노드 단가 없음", "수집기 CPU·RAM", "ok"),
        ("오토스케일 제어", "컨테이너 집적도 조정", "info"),
    ],
    [
        ("태그 조합 시간 평균", "Pro 100·Ent 200 초과", "focal"),
        ("Ingester RAM·WAL", "샤드 증설 컴퓨트", "warn"),
        ("Metrics without Limits", "relabel 태그 차단", "info"),
    ],
    [
        ("수집 GB + 인덱싱", "보존 7~30일 이중 과금", "bad"),
        ("S3·GCS 오브젝트", "최소 색인 · API비", "ok"),
        ("제외 필터·Archive", "Flex Logs·Compactor", "info"),
    ],
    [
        ("APM 노드+150GB·1M", "초과 수집·인덱스 과금", "warn"),
        ("Tempo 오브젝트 저장", "수집량 비례 네트워크", "ok"),
        ("Retention Filter 15일", "OTel Tail Sampling", "info"),
    ],
    [
        ("전담 운영 최소화", "HA·업그레이드 위임", "ok"),
        ("전담 SRE · HA 3x", "크로스 AZ 전송 비용", "bad"),
        ("초기 SaaS 우선", "플랫폼 팀 후 이관", "info"),
    ],
]

n_roles = len(roles)
n_comp = len(components)

W = left_pad + comp_col_w + comp_role_gap + n_roles * role_col_w + (n_roles - 1) * role_col_gap + right_pad
header_y = 92
row_y0 = 156
rows_bottom = row_y0 + (n_comp - 1) * row_stride + row_h
legend_y = rows_bottom + 20
H = legend_y + 44
assert W == 920 and W % 4 == 0 and H % 4 == 0

d = D(
    W,
    H,
    "COST DRIVERS · DATADOG SAAS VS SELF-HOSTED LGTM",
    "과금 축과 비용 폭증 지점 비교 격자",
    "호스트·노드, 커스텀 메트릭 카디널리티, 로그 수집·보관, 트레이스 샘플링, 운영 인력·인프라 다섯 축에서 Datadog SaaS 과금 구조와 LGTM 자가 운영 비용 및 통제 수단을 비교한다.",
    lead="Datadog은 커스텀 메트릭 카디널리티와 로그 인덱싱에서, LGTM은 HA 3x 크로스 AZ 전송과 전담 SRE 인력에서 비용이 튑니다",
)

# Header row
d.box(left_pad, header_y, comp_col_w, header_h, PAPER2, RULE, sw=0.9, r=6)
d.t(left_pad + comp_col_w / 2, header_y + 22, "비용 · 과금 축", 13, INK, KR, weight=600)
d.t(left_pad + comp_col_w / 2, header_y + 40, "비교 기준", 12, MUTED, KR)


def role_x(j):
    return left_pad + comp_col_w + comp_role_gap + j * (role_col_w + role_col_gap)


for j, (rname, rsub) in enumerate(roles):
    rx = role_x(j)
    d.box(rx, header_y, role_col_w, header_h, PAPER2, RULE, sw=1.0, r=6)
    d.t(rx + role_col_w / 2, header_y + 22, rname, 13, INK, KR, weight=600)
    d.t(rx + role_col_w / 2, header_y + 40, rsub, 12, MUTED, KR)


def pick_font(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


STATE_COLOR = {
    "focal": ACC,
    "ok": OK,
    "warn": WARN,
    "bad": BAD,
    "info": INFO,
}

# Data rows
for i, (cname, hint) in enumerate(components):
    ry = row_y0 + i * row_stride
    d.box(left_pad, ry, comp_col_w, row_h, PAPER2, RULE, sw=0.9, r=4)
    d.t(left_pad + 12, ry + 23, cname, 13, INK, pick_font(cname), anchor="start", weight=600)
    d.t(left_pad + 12, ry + 43, hint, 12, MUTED, pick_font(hint), anchor="start")

    for j, (line1, line2, st) in enumerate(grid[i]):
        cx_box = role_x(j)
        cx_mid = cx_box + role_col_w / 2
        c = STATE_COLOR[st]
        if st == "focal":
            d.tone(cx_box, ry, role_col_w, row_h, ACC, r=4, op="14", sw=1.4)
            d.t(cx_mid, ry + 23, line1, 13, ACC, pick_font(line1), weight=600)
            d.t(cx_mid, ry + 43, line2, 12, INK, pick_font(line2))
        else:
            op = "14" if st == "bad" else "12"
            sw = 1.0 if st == "bad" else 0.9
            d.tone(cx_box, ry, role_col_w, row_h, c, r=4, op=op, sw=sw)
            d.t(cx_mid, ry + 23, line1, 13, c, pick_font(line1), weight=600)
            d.t(cx_mid, ry + 43, line2, 12, MUTED, pick_font(line2))

d.legend(
    legend_y,
    [
        ("핵심 폭증 축", ACC),
        ("고비용 · 부담", BAD),
        ("조건부 급증", WARN),
        ("부담 낮음", OK),
        ("통제 수단", INFO),
    ],
)

out = d.save("01-01.cost-driver-comparison.svg")
print("wrote", out)
