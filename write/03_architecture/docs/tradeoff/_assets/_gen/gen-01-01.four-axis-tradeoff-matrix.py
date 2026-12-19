#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-dp-security-matrix
"""5대 아키텍처 설계 선택별 가용성·확장성·성능·비용·핵심 리스크 비교 격자.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO
except ModuleNotFoundError:
    _p = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _p)
    _mod = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    sys.modules["dd"] = _mod
    from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

# 스펙 §2 결정론적 좌표 공식 (W=996, 13px/996=1.305% >= 1.3%)
left_pad = 12
right_pad = 48
comp_col_w = 176
comp_role_gap = 12
role_col_w = 140
role_col_gap = 12
header_h = 52
row_h = 52
row_stride = 60

roles = [
    ("가용성", "장애 격리"),
    ("확장성", "부하 탄력"),
    ("성능 · 지연", "p99 · 처리량"),
    ("비용", "자원 · 전송"),
    ("핵심 리스크", "실패 지점"),
]

components = [
    ("Multi-Region", "Active-Active DR"),
    ("동기·비동기 복제", "PACELC"),
    ("캐시 계층", "Read · Write"),
    ("Spot·오토스케일", "탄력 수평 확장"),
    ("단일 AZ 집약", "격리 경계 축소"),
]

# grid[row][col] = (line1, line2, state)
# state: "focal" (1곳) | "ok" | "warn" | "bad" | "info"
grid = [
    [
        ("최고", "AZ·리전 격리", "ok"),
        ("높음", "리전 분산", "ok"),
        ("지연 증가", "복제 RTT", "warn"),
        ("2~3배 상승", "이중·전송비", "focal"),
        ("쓰기 충돌", "Split-brain", "bad"),
    ],
    [
        ("비동기 유리", "동기 차단", "warn"),
        ("읽기 분리", "Replica 증설", "info"),
        ("동기 저하", "비동기 고속", "warn"),
        ("중간", "복제 트래픽", "info"),
        ("복제 지연", "Stale Read", "bad"),
    ],
    [
        ("의존 추가", "캐시 SPOF", "warn"),
        ("읽기 흡수", "DB 부하 완화", "ok"),
        ("p99 단축", "메모리 응답", "ok"),
        ("DB 절감", "캐시 노드비", "ok"),
        ("스탬피드", "DB 연쇄 포화", "bad"),
    ],
    [
        ("중단 위험", "2분 회수", "warn"),
        ("최고", "탄력 확장", "ok"),
        ("꼬리 지연", "콜드스타트", "warn"),
        ("최대 90%↓", "유휴 최소화", "ok"),
        ("동시 회수", "Pending 지연", "bad"),
    ],
    [
        ("취약", "AZ 단일 장애", "bad"),
        ("제한", "단일 AZ 한도", "warn"),
        ("최적", "동일 AZ 지연", "ok"),
        ("최저", "전송비 $0", "ok"),
        ("전면 중단", "AZ 단절", "bad"),
    ],
]

n_roles = len(roles)
n_comp = len(components)

W = left_pad + comp_col_w + comp_role_gap + n_roles * role_col_w + (n_roles - 1) * role_col_gap + right_pad
header_y = 92
row_y0 = 156
rows_bottom = row_y0 + (n_comp - 1) * row_stride + row_h
legend_y = rows_bottom + 20
H = legend_y + 48
assert W == 996 and W % 4 == 0 and H % 4 == 0
assert H - (legend_y + 24) >= 16

d = D(
    W,
    H,
    "FOUR-AXIS ARCHITECTURE TRADEOFFS · 5 PATTERNS X 5 CRITERIA",
    "5대 설계 선택별 4축 트레이드오프 매트릭스",
    "Multi-Region Active-Active DR, 동기·비동기 복제, 캐시 계층, Spot·오토스케일, 단일 AZ 집약 다섯 가지 설계 선택을 가용성, 확장성, 성능·지연, 비용, 핵심 리스크 다섯 축으로 대조하는 비교 격자다.",
    lead="한 축을 끌어올리면 다른 축의 지연·비용·장애 리스크가 함께 커집니다",
)

# Component header cell
d.box(left_pad, header_y, comp_col_w, header_h, PAPER2, RULE, sw=0.9, r=6)
d.t(left_pad + comp_col_w // 2, header_y + 22, "설계 선택", 13, INK, KR, weight=600)
d.t(left_pad + comp_col_w // 2, header_y + 40, "인프라 패턴", 13, MUTED, KR)


def role_x(j):
    return left_pad + comp_col_w + comp_role_gap + j * (role_col_w + role_col_gap)


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def pick_font(txt):
    return KR if has_kr(txt) else MONO


def pick_size(txt, kr_sz=13, mono_sz=12):
    return kr_sz if has_kr(txt) else mono_sz


for j, (rname, rsub) in enumerate(roles):
    rx = role_x(j)
    d.box(rx, header_y, role_col_w, header_h, PAPER2, RULE, sw=1.0, r=6)
    d.t(rx + role_col_w // 2, header_y + 22, rname, 13, INK, KR, weight=600)
    d.t(rx + role_col_w // 2, header_y + 40, rsub, 13, MUTED, KR)

STATE_COLOR = {
    "focal": ACC,
    "ok": OK,
    "warn": WARN,
    "bad": BAD,
    "info": INFO,
}

for i, (cname, hint) in enumerate(components):
    ry = row_y0 + i * row_stride
    d.box(left_pad, ry, comp_col_w, row_h, PAPER2, RULE, sw=0.9, r=4)
    d.t(left_pad + 12, ry + 22, cname, pick_size(cname, 13, 12), INK, pick_font(cname), anchor="start", weight=600)
    d.t(left_pad + 12, ry + 40, hint, pick_size(hint, 13, 12), MUTED, pick_font(hint), anchor="start")

    for j, (line1, line2, st) in enumerate(grid[i]):
        cx_box = role_x(j)
        cx_mid = cx_box + role_col_w // 2
        c = STATE_COLOR[st]
        if st == "focal":
            d.tone(cx_box, ry, role_col_w, row_h, ACC, r=4, op="14", sw=1.4)
            d.t(cx_mid, ry + 22, line1, pick_size(line1, 13, 12), ACC, pick_font(line1), weight=600)
            d.t(cx_mid, ry + 40, line2, pick_size(line2, 13, 11), INK, pick_font(line2))
        else:
            op = "14" if st == "bad" else "12"
            sw = 1.0 if st == "bad" else 0.9
            d.tone(cx_box, ry, role_col_w, row_h, c, r=4, op=op, sw=sw)
            d.t(cx_mid, ry + 22, line1, pick_size(line1, 13, 12), c, pick_font(line1), weight=600)
            d.t(cx_mid, ry + 40, line2, pick_size(line2, 13, 11), MUTED, pick_font(line2))

d.legend(
    legend_y,
    [
        ("비용 급증 (focal)", ACC),
        ("유리 · 개선", OK),
        ("조건부 · 상충", WARN),
        ("핵심 리스크 · 취약", BAD),
        ("기준 · 중립", INFO),
    ],
)

out = ASSETS / "01-01.four-axis-tradeoff-matrix.svg"
d.save(str(out))
print("wrote", out)
