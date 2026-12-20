#!/usr/bin/env python3
# 타입 스펙: type-architecture-delta
"""02-01. QEMU BQL 단일 락 직렬 병목(Before) vs ioeventfd·IOThread·irqfd 병렬 우회(After)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, INK, MUTED, RULE, ACC, OK, BAD, INFO, KR, MONO

W, H = 960, 532
d = D(
    W,
    H,
    "VIRTUALIZATION · 02-01 · ARCHITECTURE DELTA",
    "QEMU BQL 직렬 병목에서 IOThread 병렬 우회로",
    "여러 vCPU 스레드가 KVM_EXIT_IO·MMIO로 돌아와 단일 bql_lock에서 직렬 대기하던 구조(Before)를 virtio kick → kvm.ko io_bus → ioeventfd → 전용 IOThread(AioContext) → irqfd → kvm.ko(irqchip) → vCPU 완료 주입으로 데이터 평면 BQL을 우회해 병렬 처리하는 구조(After)로 대비한다.",
    "고빈도 블록 데이터 평면을 bql_lock 밖의 전용 IOThread(AioContext)로 분리하고 완료 IRQ는 irqfd로 커널 주입",
)

# 3패널(Before · Changes · After), 모든 좌표 4의 배수, transform 없음
OY = 100
PH = 368
PW = 296
OX_B = 16
OX_L = 332
OX_A = 648


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


def panel(ox, tag, subtitle, c):
    d.box(ox, OY, PW, PH, PAPER, RULE, 1.0, r=8)
    d.tone(ox + 12, OY + 12, PW - 24, 28, c, r=4, op="18", sw=1.0)
    d.t(ox + 24, OY + 31, tag, 12, c, MONO, "start", 600)
    d.t(ox + PW - 20, OY + 31, subtitle, 13, MUTED, KR if has_kr(subtitle) else MONO, "end", 400)


panel(OX_B, "BEFORE", "BQL 직렬", BAD)
panel(OX_L, "CHANGES", "분리", ACC)
panel(OX_A, "AFTER", "IOThread", OK)

# Before/After 동일 Y 좌표 공유 (안정된 mental map)
Y_VCPU = 152   # h=44 (152..196)
Y_MID1 = 236   # h=52 (236..288)
Y_MID2 = 336   # h=60 (336..396)
Y_FOOT = 428   # h=28 (428..456)

PAD = 16
FULL_W = PW - PAD * 2  # 264
BC = OX_B + PW // 2    # 164
AC = OX_A + PW // 2    # 796
A_IO_X = OX_A + 12     # 660
A_IO_W = 144           # 660..804 (center 732)
A_RT_X = OX_A + 172    # 820
A_RT_W = 112           # 820..932 (center 876)

# --- 연결선 먼저 그리기 (z-order, 전부 직각, 요약 배지에는 화살표 미연결) ---
# Before: vCPU → bql_lock → 메인 루프
d.arrow([(BC, Y_VCPU + 44), (BC, Y_MID1 - 2)], BAD, "bad", 1.5)
d.t(BC + 10, Y_VCPU + 66, "1 heavy", 11, BAD, MONO, "start", 600)

d.arrow([(BC, Y_MID1 + 52), (BC, Y_MID2 - 2)], BAD, "bad", 1.5)
d.t(BC + 10, Y_MID1 + 76, "2 대기", 12, BAD, KR, "start", 600)

# After 요청 경로: vCPU → ioeventfd (동기 io_bus) → IOThread (비동기 알림)
d.arrow([(704, Y_VCPU + 44), (704, Y_MID1 - 2)], OK, "ok", 1.5)
d.t(714, Y_VCPU + 66, "1 io_bus", 11, OK, MONO, "start", 600)

d.arrow([(704, Y_MID1 + 52), (704, Y_MID2 - 2)], OK, "ok", 1.5, dash="4 3")
d.t(714, Y_MID1 + 76, "2 우회", 12, OK, KR, "start", 600)

# After 완료 경로 (점선 상향): IOThread → kvm.ko(irqchip) → vCPU 0..N
d.arrow([(784, Y_MID2), (784, 316), (876, 316), (876, Y_MID1 + 54)], OK, "ok", 1.4, dash="4 3")
d.t(832, 306, "3 irqfd", 11, OK, MONO, "middle", 600)

d.arrow([(876, Y_MID1), (876, Y_VCPU + 46)], OK, "ok", 1.4, dash="4 3")
d.t(886, Y_VCPU + 66, "IRQ", 11, OK, MONO, "start", 600)

# --- BEFORE 컴포넌트 ---
d.tone(OX_B + PAD, Y_VCPU, FULL_W, 44, INFO, 6, "10", 1.0)
d.t(BC, Y_VCPU + 19, "vCPU 0..N", 12, INK, MONO, "middle", 600)
d.t(BC, Y_VCPU + 36, "KVM_EXIT_IO · MMIO", 11, MUTED, MONO)

d.tone(OX_B + PAD, Y_MID1, FULL_W, 52, BAD, 6, "14", 1.3)
d.t(BC, Y_MID1 + 22, "bql_lock (경합)", 12, BAD, KR, "middle", 600)
d.t(BC, Y_MID1 + 42, "전역 락", 12, MUTED, KR)

d.tone(OX_B + PAD, Y_MID2, FULL_W, 60, BAD, 6, "10", 1.1)
d.t(BC, Y_MID2 + 25, "메인 루프", 13, INK, KR, "middle", 600)
d.t(BC, Y_MID2 + 46, "장치·QMP", 12, MUTED, KR)

# 독립 요약 배지 (화살표 없음)
d.tone(OX_B + PAD, Y_FOOT, FULL_W, 28, BAD, 4, "14", 0.9)
d.t(BC, Y_FOOT + 19, "직렬 병목", 12, BAD, KR, "middle", 600)

# --- CENTER LEDGER (4항목, stride 68) ---
ledger = [
    ("BYPASSED", "데이터 평면 BQL 대기", "heavy", BAD, False),
    ("ADDED", "ioeventfd", "io_bus", OK, False),
    ("ADDED", "IOThread", "전용 큐", ACC, True),
    ("REWIRED", "irqfd", "IRQ 주입", OK, False),
]
for i, (tag, head, sub, col, focal) in enumerate(ledger):
    ly = 160 + i * 68
    if focal:
        d.tone(OX_L + 12, ly, PW - 24, 52, ACC, 6, "14", 1.4)
    else:
        d.tone(OX_L + 12, ly, PW - 24, 52, col, 6, "0A", 1.0)
    d.tone(OX_L + 20, ly + 8, 68, 18, col, 3, "22", 0.9)
    d.t(OX_L + 54, ly + 21, tag, 10, col, MONO, "middle", 600)
    d.t(OX_L + 96, ly + 22, head, 12, INK, KR if has_kr(head) else MONO, "start", 600)
    d.t(OX_L + 20, ly + 43, sub, 12 if has_kr(sub) else 11, MUTED, KR if has_kr(sub) else MONO, "start")

# --- AFTER 컴포넌트 (Before와 동일 Y 좌표 유지) ---
d.tone(OX_A + 12, Y_VCPU, PW - 24, 44, INFO, 6, "10", 1.0)
d.t(AC, Y_VCPU + 19, "vCPU 0..N", 12, INK, MONO, "middle", 600)
d.t(AC, Y_VCPU + 36, "virtio kick", 11, MUTED, MONO)

d.tone(A_IO_X, Y_MID1, A_IO_W, 52, OK, 6, "12", 1.2)
d.t(A_IO_X + A_IO_W // 2, Y_MID1 + 22, "ioeventfd", 12, OK, MONO, "middle", 600)
d.t(A_IO_X + A_IO_W // 2, Y_MID1 + 42, "신호·재개", 12, MUTED, KR)

d.tone(A_RT_X, Y_MID1, A_RT_W, 52, OK, 6, "12", 1.2)
d.t(A_RT_X + A_RT_W // 2, Y_MID1 + 22, "kvm.ko", 12, OK, MONO, "middle", 600)
d.t(A_RT_X + A_RT_W // 2, Y_MID1 + 42, "irqchip", 11, MUTED, MONO)

# Focal 1곳 (AFTER IOThread)
d.tone(A_IO_X, Y_MID2, A_IO_W, 60, ACC, 6, "16", 1.4)
d.t(A_IO_X + A_IO_W // 2, Y_MID2 + 25, "IOThread", 12, ACC, MONO, "middle", 600)
d.t(A_IO_X + A_IO_W // 2, Y_MID2 + 46, "AioContext", 11, INK, MONO)

d.tone(A_RT_X, Y_MID2, A_RT_W, 60, INFO, 6, "0C", 1.0)
d.t(A_RT_X + A_RT_W // 2, Y_MID2 + 25, "메인 루프", 12, INK, KR, "middle", 600)
d.t(A_RT_X + A_RT_W // 2, Y_MID2 + 46, "BQL", 11, MUTED, MONO)

# 독립 요약 배지 (화살표 없음)
d.tone(OX_A + 12, Y_FOOT, PW - 24, 28, OK, 4, "14", 0.9)
d.t(AC, Y_FOOT + 19, "병렬 처리 (BQL 미경유)", 12, OK, KR, "middle", 600)

# --- 범례 (색상 + 실선/점선 스타일) ---
d.legend(
    484,
    [
        ("유지", INFO),
        ("BQL 경합", BAD),
        ("핵심 분리", ACC),
        ("우회·병렬", OK),
    ],
)
d.line(540, 502, 564, 502, MUTED, 1.5)
d.t(572, 506, "실선 동기 경로", 11, MUTED, KR, "start")
d.line(684, 502, 708, 502, MUTED, 1.5, "4 3")
d.t(716, 506, "점선 비동기 알림", 11, MUTED, KR, "start")

d.save("02-01.bql-vs-iothread.svg")
