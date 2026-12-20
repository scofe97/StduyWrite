#!/usr/bin/env python3
# 타입 스펙: type-er
# 필드 연결도: struct kvm_userspace_memory_region 필드(원문 필드 순서 유지)가 GPA·HVA·EPT/NPT(HPA)와
# 별도 mmap(vcpu_fd, mmap_sz) → struct kvm_run 공유 페이지에 어떻게 연결되는지 보인다.
# 값 출처: 구조체 필드명은 Linux v6.12 uapi/linux/kvm.h, 주소(0x0, 0x7f...)·크기(4 GiB)는 가상 예시.
"""02-01. kvm_userspace_memory_region 필드와 주소 공간·kvm_run 공유 페이지 연결도."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, INFO, KR, MONO


def mix(c, bg, t):
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


# diagram-draw.md 필드 연결도 확정 상수
HL_INSET = 8
TEXT_X = 20
ROW = 22
HL_H = 18
HEAD = 32
BOT = 11
HL_SW = 1.0
HL_STROKE_MIX = 0.55
HL_FILL_ALPHA = "18"
ARROW_SW = 1.4
FS_CODE = 11

W, H = 960, 564
d = D(
    W,
    H,
    "KVM MEMORY REGION · FIELD MAP",
    "kvm_userspace_memory_region과 kvm_run 매핑",
    "struct kvm_userspace_memory_region의 slot·guest_phys_addr·memory_size가 GPA 슬롯으로, userspace_addr가 QEMU HVA(mmap)로 연결되고, 호스트 PT(HVA→HPA)와 EPT/NPT(GPA→HPA)가 물리 RAM(HPA)에 도달하며, 별도 mmap(vcpu_fd, mmap_sz)가 struct kvm_run 공유 페이지에 연결되는 필드 연결도.",
    "같은 색 테두리가 연결 쌍입니다(주소·크기는 가상 예시). 상단은 게스트 RAM, 하단은 kvm_run 공유 페이지",
)

# 4개 연결 쌍 색 (OK=GPA, ACC=HVA 핵심, WARN=HPA 변환, INFO=kvm_run 공유)
C_GPA = mix(OK, PAPER2, HL_STROKE_MIX)
C_HVA = mix(ACC, PAPER2, HL_STROKE_MIX)
C_HPA = mix(WARN, PAPER2, HL_STROKE_MIX)
C_RUN = mix(INFO, PAPER2, HL_STROKE_MIX)
MK = {}
for col, name in ((C_GPA, "gpa"), (C_HVA, "hva"), (C_HPA, "hpa"), (C_RUN, "run")):
    MK[col] = "p_" + name
    d.o.insert(
        d.o.index("</defs>"),
        f'<marker id="p_{name}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto">'
        f'<path d="M0 0 L8 4 L0 8 z" fill="{col}"/></marker>',
    )


def rc(by, n):
    """행 n(1부터)의 중심 y."""
    return by + HEAD + (n - 1) * ROW + ROW // 2


def hl(bx, cy, bw, col):
    d.o.append(
        f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" height="{HL_H}" rx="3" '
        f'fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{HL_SW}"/>'
    )


def res_kv(bx, by, bw, title, rows, marks):
    """좌측 키·우측 값 정렬 엔티티 상자 (외곽은 항상 중립 회색 RULE 유지)."""
    h = HEAD + len(rows) * ROW + BOT
    d.box(bx, by, bw, h, PAPER2, RULE, 1.0, 6)
    d.t(bx + TEXT_X, by + 21, title, 12, INK, KR if has_kr(title) else MONO, "start", 600)
    for n, item in enumerate(rows, 1):
        cy = rc(by, n)
        col = marks.get(n)
        if col:
            hl(bx, cy, bw, col)
        if isinstance(item, tuple):
            k, v = item
            d.t(bx + TEXT_X, cy + 4, k, 12 if has_kr(k) else FS_CODE, INK if col else MUTED, KR if has_kr(k) else MONO, "start")
            d.t(bx + bw - TEXT_X, cy + 4, v, 12 if has_kr(v) else FS_CODE, INK if col else MUTED, KR if has_kr(v) else MONO, "end")
        else:
            kr = has_kr(item)
            d.t(bx + TEXT_X, cy + 4, item, 12 if kr else FS_CODE, INK if col else MUTED, KR if kr else MONO, "start")
    return h


def link(pts, col, dash=None):
    d.arrow(pts, col, MK[col], ARROW_SW, dash=dash)


# 좌측 상자 2개 (등록 구조체 + vCPU mmap), 우측 상자 4개 (GPA, HVA, HPA, kvm_run)
LX, LW = 20, 320
RX, RW = 448, 300

REG_ROWS = [
    ("slot", "0"),
    ("flags", "0"),
    ("guest_phys_addr", "0x0"),
    ("memory_size", "4 GiB"),
    ("userspace_addr", "0x7f..."),
]
MMAP_ROWS = [
    ("length", "mmap_sz"),
    ("flags", "MAP_SHARED"),
    ("return", "kvm_run *"),
]
GPA_ROWS = ["slot 0: 0x0..4GiB"]
HVA_ROWS = ["0x7f... (mmap)"]
HPA_ROWS = ["HPA: 물리 RAM"]
RUN_ROWS = [
    "vcpu_fd mmap",
    "exit_reason·io",
]

LY1, LY2 = 104, 392
RY1, RY2, RY3, RY4 = 104, 192, 296, 404

# 0. 상단(게스트 RAM) / 하단(kvm_run 공유 페이지) 얇은 수평 구분선 (x1=20, sw=1.0으로 legend SEP와 분리)
d.line(20, 376, 940, 376, RULE, 1.0, "4 4")

# 1. 엔티티 상자 먼저 그리기 (z-order: 화살표 끝이 하이라이트 테두리에 가려지지 않도록 선을 나중에 그림)
res_kv(LX, LY1, LW, "kvm_userspace_memory_region", REG_ROWS, {1: C_GPA, 3: C_GPA, 4: C_GPA, 5: C_HVA})
res_kv(LX, LY2, LW, "mmap(vcpu_fd, mmap_sz)", MMAP_ROWS, {1: C_RUN, 3: C_RUN})

res_kv(RX, RY1, RW, "게스트 GPA", GPA_ROWS, {1: C_GPA})
res_kv(RX, RY2, RW, "QEMU HVA", HVA_ROWS, {1: C_HVA})
res_kv(RX, RY3, RW, "호스트 RAM", HPA_ROWS, {1: C_HPA})
res_kv(RX, RY4, RW, "kvm_run 공유", RUN_ROWS, {1: C_RUN})

# 2. 연결선 그리기 (직각 경로, 각 하이라이트 테두리에서 테두리로 연결)
LR = LX + LW  # 340

# OK: slot · guest_phys_addr · memory_size → GPA slot 0 (단일 트렁크 합류)
d.line(LR - HL_INSET, rc(LY1, 1), LR + 28, rc(LY1, 1), C_GPA, ARROW_SW)
d.line(LR - HL_INSET, rc(LY1, 3), LR + 28, rc(LY1, 3), C_GPA, ARROW_SW)
d.line(LR - HL_INSET, rc(LY1, 4), LR + 28, rc(LY1, 4), C_GPA, ARROW_SW)
d.line(LR + 28, rc(LY1, 1), LR + 28, rc(LY1, 4), C_GPA, ARROW_SW)
link([(LR + 28, rc(RY1, 1)), (RX + HL_INSET - 2, rc(RY1, 1))], C_GPA)

# ACC (핵심): userspace_addr → QEMU HVA (수평 직결)
link([(LR - HL_INSET, rc(LY1, 5)), (RX + HL_INSET - 2, rc(RY2, 1))], C_HVA)

# WARN: HVA → HPA (호스트 페이지 테이블 변환)
link([(RX + 48, RY2 + HEAD + ROW + BOT), (RX + 48, RY3 - 2)], C_HPA, dash="4 3")
d.t(RX + 60, RY3 - 14, "호스트 PT (HVA→HPA)", 12, WARN, KR, "start", 600)

# WARN: slot 0 (GPA) → HPA: 물리 RAM (EPT/NPT 2단계 변환, 우측 바깥 직각 경로)
link([(RX + RW - HL_INSET, rc(RY1, 1)), (RX + RW + 28, rc(RY1, 1)), (RX + RW + 28, rc(RY3, 1)), (RX + RW - HL_INSET + 2, rc(RY3, 1))], C_HPA)
d.t(RX + RW + 40, 240, "EPT/NPT (GPA→HPA)", 11, WARN, MONO, "start", 600)

# INFO: mmap length · return (kvm_run *) → 공유 페이지 (단일 트렁크 합류)
d.line(LR - HL_INSET, rc(LY2, 1), LR + 28, rc(LY2, 1), C_RUN, ARROW_SW)
d.line(LR - HL_INSET, rc(LY2, 3), LR + 28, rc(LY2, 3), C_RUN, ARROW_SW)
d.line(LR + 28, rc(LY2, 1), LR + 28, rc(LY2, 3), C_RUN, ARROW_SW)
link([(LR + 28, rc(RY4, 1)), (RX + HL_INSET - 2, rc(RY4, 1))], C_RUN)

# 3. 범례
d.legend(
    516,
    [
        ("GPA 슬롯", OK),
        ("HVA 매핑 (핵심)", ACC),
        ("HPA 변환 (EPT·PT)", WARN),
        ("kvm_run 공유", INFO),
    ],
)

d.save("02-01.kvm-memory-region-map.svg")
