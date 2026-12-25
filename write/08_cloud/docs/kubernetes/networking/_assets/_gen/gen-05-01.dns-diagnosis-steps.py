#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-steps — CoreDNS 장애를 Pod /etc/resolv.conf 확인(01), dig·nslookup 분리 질의(02), CoreDNS 로그 오류 분류(03, focal), :9153/metrics 확인(04), 노드 상류 DNS 점검(05)의 5단계 순차 진단 레일로 보인다.
"""CoreDNS 장애 5단계 진단 체크리스트 순서 도식.

선언이 SSOT 다. 생성된 SVG 를 손으로 고치지 않는다.
"""
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, KR, MONO

W, H = 960, 408
OUTER_X = 40
N = 5
STAGE_W = 176
assert OUTER_X * 2 + N * STAGE_W == W
assert W % 4 == 0 and H % 4 == 0

RAIL_Y = 164
RAIL_H = 44
MED_CY = RAIL_Y + RAIL_H // 2  # 186
MED_R = 24
NUM_Y = 116
GUIDE_Y1, GUIDE_Y2 = 128, 156
TITLE_Y = 244
DESC1_Y = 272
DESC2_Y = 296
DESC3_Y = 320
LEGEND_Y = 360  # bottom margin: 408 - (360 + 22) = 26 >= 16

STAGES = [
    ("01", "Pod 설정 확인", "/etc/resolv.conf", "nameserver, ndots", "search 목록 점검", False),
    ("02", "분리 질의", "dig, nslookup", "내부 · 외부 · .svc.", "RCODE 위치 분리", False),
    ("03", "CoreDNS 로그", "kubectl logs", "max_concurrent 초과", "Loop · SERVFAIL 분류", True),
    ("04", "메트릭 확인", ":9153/metrics", "rejects_total 증가", "rcode · 지연 확인", False),
    ("05", "노드 상류 점검", "resolvectl status", "127.0.0.53 스텁 확인", "상류 방화벽 점검", False),
]


def has_kr(text):
    return any("가" <= ch <= "힣" for ch in str(text))


def text_w(txt, size):
    return sum(size if "가" <= ch <= "힣" else size * 0.62 for ch in str(txt))


def fit(txt, size, limit):
    w = text_w(txt, size)
    assert w <= limit, (txt, round(w, 1), limit)


d = D(
    W,
    H,
    "COREDNS · 5-STEP DIAGNOSTIC PLAYBOOK",
    "CoreDNS 장애 단계별 진단 순서",
    "Pod 내부 /etc/resolv.conf 확인(01), dig와 nslookup으로 내부·외부·.svc. 분리 질의(02), CoreDNS 로그의 max_concurrent 초과와 Loop 오류 분류(03, 핵심 분기), Prometheus :9153/metrics 지표 확인(04), 노드 상류 DNS와 systemd-resolved 스텁 점검(05)까지 5단계 순차 진단 경로.",
    lead=None,
)
d.t(
    12,
    74,
    "Pod 설정에서 노드 상류까지 5단계로 범위를 좁히며, 3단계 로그 분류가 내부·상류·루프 원인을 가릅니다",
    13,
    MUTED,
    KR,
    "start",
)

# 1) 연속 가로 레일 (화살표 없이 인접 구간으로 순서 표현 — 단계 레일 규칙)
for i, (_, _, _, _, _, is_focal) in enumerate(STAGES):
    sx = OUTER_X + i * STAGE_W
    if is_focal:
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{ACC}1C" stroke="none"/>'
        )
        d.line(sx, RAIL_Y, sx + STAGE_W, RAIL_Y, ACC, 1.2)
        d.line(sx, RAIL_Y + RAIL_H, sx + STAGE_W, RAIL_Y + RAIL_H, ACC, 1.2)
    else:
        op = "0F" if i % 2 == 0 else "1A"
        d.o.append(
            f'<rect x="{sx}" y="{RAIL_Y}" width="{STAGE_W}" height="{RAIL_H}" '
            f'fill="{INFO}{op}" stroke="none"/>'
        )
        d.line(sx, RAIL_Y, sx + STAGE_W, RAIL_Y, RULE, 0.8)
        d.line(sx, RAIL_Y + RAIL_H, sx + STAGE_W, RAIL_Y + RAIL_H, RULE, 0.8)

# 2) 단계 번호 · 수직 가이드 · 메달리온 · 설명
for i, (num, title, cmd, l1, l2, is_focal) in enumerate(STAGES):
    sx = OUTER_X + i * STAGE_W
    cx = sx + STAGE_W // 2
    col = ACC if is_focal else INFO

    # 상단 단계 번호 + 세로 가이드
    d.t(cx, NUM_Y, f"STEP {num}", 11, ACC if is_focal else MUTED, MONO, "middle", 600)
    d.line(cx, GUIDE_Y1, cx, GUIDE_Y2, ACC if is_focal else RULE, 1.2 if is_focal else 0.9)

    # 불투명 배경 원 + 테두리 원 + 중앙 숫자
    d.o.append(f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" fill="{PAPER}" stroke="none"/>')
    d.o.append(
        f'<circle cx="{cx}" cy="{MED_CY}" r="{MED_R}" '
        f'fill="{col}22" stroke="{col}" stroke-width="{1.6 if is_focal else 1.2}"/>'
    )
    d.t(cx, MED_CY + 5, num, 13, ACC if is_focal else INK, MONO, "middle", 600)

    # 제목 + 3줄 요약 (모두 13px KR / 12px MONO)
    fit(title, 13, STAGE_W - 14)
    d.t(cx, TITLE_Y, title, 13, ACC if is_focal else INK, KR, "middle", 600)

    fc = KR if has_kr(cmd) else MONO
    sc = 13 if fc == KR else 12
    fit(cmd, sc, STAGE_W - 14)
    d.t(cx, DESC1_Y, cmd, sc, INK if is_focal else INFO, fc, "middle", 600)

    f1 = KR if has_kr(l1) else MONO
    s1 = 13 if f1 == KR else 11.5
    fit(l1, s1, STAGE_W - 12)
    d.t(cx, DESC2_Y, l1, s1, MUTED, f1, "middle")

    f2 = KR if has_kr(l2) else MONO
    s2 = 13 if f2 == KR else 11.5
    fit(l2, s2, STAGE_W - 12)
    d.t(cx, DESC3_Y, l2, s2, MUTED, f2, "middle")

# 범례 (13px, 하단 여유 408 - (360 + 22) = 26px >= 16px)
d.line(12, LEGEND_Y, W - 24, LEGEND_Y, RULE, 0.8)
d.t(12, LEGEND_Y + 22, "LEGEND", 8, SOFT, MONO, "start")
lx = 96
for lab, c in [
    ("순차 진단 단계 (01 · 02 · 04 · 05)", INFO),
    ("핵심 원인 분기 (03 CoreDNS 로그)", ACC),
]:
    d.o.append(
        f'<rect x="{lx}" y="{LEGEND_Y + 11}" width="14" height="12" rx="2" '
        f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(lx + 22, LEGEND_Y + 22, lab, 13, MUTED, KR, "start")
    lx += 40 + int(text_w(lab, 13))

out = ASSETS / "05-01.dns-diagnosis-steps.svg"
d.save(str(out))
print(f"wrote {out.name} viewBox={W}x{H}")
