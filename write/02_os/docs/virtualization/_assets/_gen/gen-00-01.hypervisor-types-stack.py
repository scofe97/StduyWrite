#!/usr/bin/env python3
# 타입 스펙: type-layers
# Bare-metal(Type 1)·Hosted(Type 2)·Linux KVM(커널 내장) 3열 스택과 게스트 I/O 경로 대비
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 608
d = D(
    W,
    H,
    "VIRTUALIZATION · 00-01 · LAYER STACK",
    "하이퍼바이저 유형별 계층 배치와 I/O 경로",
    "Bare-metal(Type 1), Hosted(Type 2), Linux KVM 3열 스택에서 게스트 앱과 게스트 OS의 I/O 요청이 하이퍼바이저와 드라이버를 거쳐 물리 하드웨어에 닿는 계층 차이를 대비한다.",
    "자체 드라이버형(ESXi)은 전용 드라이버로 직접 닿고, Hosted는 호스트 OS를 거치며, KVM은 커널 드라이버를 재사용합니다.",
)

# 좌표 공식 (4의 배수)
IDX_X = 16
IDX_W = 88
COL_X0 = 120
COL_W = 256
COL_GAP = 24
COL_STRIDE = COL_W + COL_GAP  # 280 -> 끝 120 + 2*280 + 256 = 936

ROW_Y0 = 128
ROW_H = 56
ROW_GAP = 24
ROW_STRIDE = ROW_H + ROW_GAP  # 80 -> 마지막 바닥 128 + 4*80 + 56 = 504


def fam_of(txt):
    return KR if any("가" <= ch <= "힣" for ch in txt) else MONO


# 왼쪽 방향 표시 (회전 금지)
d.t(IDX_X + IDX_W // 2, 112, "I/O 요청 ↓", 13, MUTED, KR, "middle", 600)

# 열 제목
col_titles = [
    ("Type 1 · 자체 드라이버형", OK),
    ("Hosted (Type 2)", BAD),
    ("Linux KVM (커널 내장)", ACC),
]
for ci, (title, tc) in enumerate(col_titles):
    cx = COL_X0 + ci * COL_STRIDE + COL_W // 2
    d.t(cx, 112, title, 14, tc, KR, "middle", 600)

# 층 인덱스 태그 (L4 → L0)
layers = [
    ("L4", "게스트 앱"),
    ("L3", "게스트 OS"),
    ("L2", "VMM 계층"),
    ("L1", "드라이버"),
    ("L0", "하드웨어"),
]
for ri, (tag, sub) in enumerate(layers):
    y = ROW_Y0 + ri * ROW_STRIDE
    d.box(IDX_X, y, IDX_W, ROW_H, PAPER2, RULE, 0.9, r=6)
    d.t(IDX_X + IDX_W // 2, y + 24, tag, 13, INK, MONO, "middle", 600)
    d.t(IDX_X + IDX_W // 2, y + 44, sub, 13, MUTED, KR, "middle", 400)

# 열별 세로 I/O 경로 화살표 (상자보다 먼저 그림)
arrow_styles = [
    # Col 0: Bare-metal (게스트 → VMM 직접 → 전용 드라이버 → 하드웨어 직접)
    [(MUTED, "ar", None), (OK, "ok", None), (WARN, "warn", None), (OK, "ok", None)],
    # Col 1: Hosted (게스트 → Hosted VMM → 호스트 OS 경유 → 하드웨어)
    [(MUTED, "ar", None), (WARN, "warn", None), (BAD, "bad", "4 3"), (BAD, "bad", "4 3")],
    # Col 2: Linux KVM (게스트 → KVM 커널 직접 → 커널 드라이버 재사용 → 하드웨어 직접)
    [(MUTED, "ar", None), (ACC, "acc", None), (OK, "ok", None), (OK, "ok", None)],
]
for ci in range(3):
    cx = COL_X0 + ci * COL_STRIDE + COL_W // 2
    for ri in range(4):
        y_from = ROW_Y0 + ri * ROW_STRIDE + ROW_H
        y_to = ROW_Y0 + (ri + 1) * ROW_STRIDE - 2
        c, m, dash = arrow_styles[ci][ri]
        d.arrow([(cx, y_from), (cx, y_to)], c=c, m=m, sw=1.5, dash=dash)

# 셀 정의: (col, row, title, sub, tone_color, focal)
cells = [
    # Col 0: Bare-metal (Type 1 — 자체 드라이버형)
    (0, 0, "게스트 앱", "VM별 격리 실행", INFO, False),
    (0, 1, "게스트 OS", "독립 OS 커널", INFO, False),
    (0, 2, "하이퍼바이저 (VMM)", "VMware ESXi", OK, False),
    (0, 3, "전용·인증 드라이버", "VMkernel · HCL 제약", WARN, False),
    (0, 4, "물리 하드웨어", "CPU · 메모리 · NIC 직접 접근", None, False),
    # Col 1: Hosted (Type 2)
    (1, 0, "게스트 앱", "VM별 격리 실행", INFO, False),
    (1, 1, "게스트 OS", "독립 OS 커널", INFO, False),
    (1, 2, "Hosted 하이퍼바이저", "VirtualBox · Workstation", WARN, False),
    (1, 3, "호스트 OS · 드라이버", "범용 OS 경유 · 계층 이중화", BAD, False),
    (1, 4, "물리 하드웨어", "호스트 OS 경유 접근", None, False),
    # Col 2: Linux KVM
    (2, 0, "게스트 앱", "VM별 격리 실행", INFO, False),
    (2, 1, "게스트 OS", "독립 OS 커널", INFO, False),
    (2, 2, "Linux 커널 + KVM", "kvm.ko · 커널 직접 제어", ACC, True),
    (2, 3, "리눅스 커널 드라이버", "기존 생태계 재사용", OK, False),
    (2, 4, "물리 하드웨어", "CPU · 메모리 · NIC 직접 접근", None, False),
]

for ci, ri, title, sub, tc, focal in cells:
    x = COL_X0 + ci * COL_STRIDE
    y = ROW_Y0 + ri * ROW_STRIDE
    cx = x + COL_W // 2
    if focal:
        d.tone(x, y, COL_W, ROW_H, ACC, r=6, op="12", sw=1.4)
    elif tc:
        d.tone(x, y, COL_W, ROW_H, tc, r=6, op="10", sw=1.0)
    else:
        d.box(x, y, COL_W, ROW_H, PAPER2, RULE, 0.9, r=6)

    title_c = ACC if focal else (INK if tc else INK)
    sub_c = tc if tc in (ACC, OK, WARN, BAD) else MUTED
    d.t(cx, y + 24, title, 14, title_c, fam_of(title), "middle", 600)
    d.t(cx, y + 44, sub, 13, sub_c, fam_of(sub), "middle", 500 if tc in (ACC, BAD) else 400)

# Type 1 특권 도메인형 주석 (y=528)
d.t(
    480,
    528,
    "※ Type 1 특권 도메인형: Xen(dom0) · Hyper-V(부모 파티션) — 범용 OS 드라이버로 I/O 중계",
    13,
    MUTED,
    KR,
    "middle",
    400,
)

# 범례 (y=560, 바닥 여백 24px >= 16px)
d.legend(
    560,
    [
        ("게스트 계층", INFO),
        ("직접 제어·재사용", OK),
        ("KVM 커널 내장", ACC),
        ("제약·주의", WARN),
        ("호스트 OS 경유", BAD),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "00-01.hypervisor-types-stack.svg"))
print("wrote:", out)
