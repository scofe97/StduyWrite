#!/usr/bin/env python3
# 타입 스펙: type-process
# 주체 없는 4단계 I/O 가상화 진화 흐름(semantic-patterns: Stage framework with semantic slots)
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 444
d = D(
    W,
    H,
    "VIRTUALIZATION · 02-02 · PROCESS",
    "I/O 가상화 4단계 스펙트럼과 병목 해소",
    "풀 에뮬레이션에서 반가상화 virtio, vhost 데이터 평면 오프로드, VFIO·SR-IOV 하드웨어 패스스루로 갈수록 제거되는 병목과 남는 경계·트레이드오프를 4단계로 대비한다.",
    "오른쪽으로 갈수록 소프트웨어 경유 단계와 지연이 줄고, 대신 호환성·오버커밋·라이브 마이그레이션 유연성이 줄어듭니다.",
)

# Deterministic grid geometry (all multiples of 4)
N = 4
DIV_X = 116
LABEL_CX = 58
X0 = 132
CARD_W = 184
GAP = 24
STRIDE = CARD_W + GAP  # 208

CHIP_Y = 96
CHIP_H = 24
CARD_Y = 136
CARD_H = 232
ARROW_Y = CARD_Y + CARD_H // 2  # 252

SLOT_YS = [CARD_Y + 76, CARD_Y + 120, CARD_Y + 164, CARD_Y + 208]
SLOT_LABELS = ["데이터 경로", "제거 병목", "남는 경계", "유연성"]

stages = [
    {
        "chip": "1단계 · 풀 에뮬",
        "title": "e1000 · AHCI",
        "title_fam": MONO,
        "color": BAD,
        "focal": False,
        "slots": [
            ("KVM ↔ QEMU", MONO, INK),
            ("없음 (기본 호환)", KR, MUTED),
            ("MMIO Exit·복사", KR, BAD),
            ("이주 쉬움", KR, MUTED),
        ],
    },
    {
        "chip": "2단계 · virtio",
        "title": "virtio (QEMU)",
        "title_fam": MONO,
        "color": WARN,
        "focal": False,
        "slots": [
            ("Virtqueue → QEMU", MONO, INK),
            ("MMIO Exit 축소", KR, WARN),
            ("QEMU 전환·BQL", KR, WARN),
            ("이주 쉬움", KR, MUTED),
        ],
    },
    {
        "chip": "3단계 · vhost",
        "title": "vhost-net · user",
        "title_fam": MONO,
        "color": ACC,
        "focal": True,
        "slots": [
            ("TAP · user PMD", MONO, INK),
            ("QEMU·user 커널 우회", KR, ACC),
            ("호스트 CPU 중계", KR, INK),
            ("이주 유지", KR, MUTED),
        ],
    },
    {
        "chip": "4단계 · 패스스루",
        "title": "VFIO · SR-IOV",
        "title_fam": MONO,
        "color": OK,
        "focal": False,
        "slots": [
            ("직접 DMA (IOMMU)", KR, INK),
            ("SW 스위치 제거", KR, OK),
            ("장치 종속·VF 한도", KR, INK),
            ("pinning·이주 제약", KR, MUTED),
        ],
    },
]

# Left slot-label column divider & horizontal row guides
d.line(DIV_X, CARD_Y, DIV_X, CARD_Y + CARD_H, RULE, 0.9)
for idx, (lab, sy) in enumerate(zip(SLOT_LABELS, SLOT_YS)):
    d.t(LABEL_CX, sy, lab, 13, MUTED, KR, "middle", 600)
    if idx > 0:
        d.line(16, sy - 24, DIV_X - 8, sy - 24, RULE, 0.6)

# Connectors first (z-order rule: before node rects)
for i in range(N - 1):
    x_from = X0 + i * STRIDE + CARD_W + 2
    x_to = X0 + (i + 1) * STRIDE - 2
    is_focal = stages[i]["focal"] or stages[i + 1]["focal"]
    c = ACC if is_focal else MUTED
    m = "acc" if is_focal else "ar"
    sw = 1.6 if is_focal else 1.2
    d.arrow([(x_from, ARROW_Y), (x_to, ARROW_Y)], c=c, m=m, sw=sw)

# Stage header chips + cards
for i, st in enumerate(stages):
    x = X0 + i * STRIDE
    cx = x + CARD_W // 2
    c = st["color"]

    chip_w = 120
    d.tone(
        cx - chip_w // 2,
        CHIP_Y,
        chip_w,
        CHIP_H,
        c,
        r=12,
        op="22" if st["focal"] else "16",
        sw=1.2 if st["focal"] else 0.9,
    )
    d.t(cx, CHIP_Y + 17, st["chip"], 13, c, KR, "middle", 600)

    if st["focal"]:
        d.tone(x, CARD_Y, CARD_W, CARD_H, ACC, r=8, op="12", sw=1.4)
    else:
        d.tone(x, CARD_Y, CARD_W, CARD_H, c, r=8, op="0A", sw=1.0)

    d.t(cx, CARD_Y + 28, st["title"], 13, INK, st["title_fam"], "middle", 600)
    d.line(x + 12, CARD_Y + 44, x + CARD_W - 12, CARD_Y + 44, RULE, 0.8)

    for (txt, fam, fill), sy in zip(st["slots"], SLOT_YS):
        sz = 12 if fam == MONO else 13
        w = 600 if fill in (ACC, OK, WARN, BAD) else 400
        d.t(cx, sy, txt, sz, fill, fam, "middle", w)

d.legend(
    396,
    [
        ("풀 에뮬 (최고 지연)", BAD),
        ("반가상화 (QEMU)", WARN),
        ("데이터 평면 오프로드", ACC),
        ("HW 패스스루", OK),
    ],
)

out = d.save(os.path.join(os.path.dirname(__file__), "..", "02-02.io-virt-spectrum.svg"))
print("wrote:", out)
