# 타입 스펙: type-process
# 주체 없는 4단계 학습 흐름 지도(semantic-patterns: Stage framework with semantic slots)
import sys
sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 408
d = D(
    W,
    H,
    "CHAPTER OVERVIEW · 01-01",
    "CPU 가상화 전체 흐름",
    "x86 보호 링의 비특권 민감 명령 17개 한계에서 소프트웨어 우회, VT-x·AMD-V 직교 모드, VM Exit 비용과 운영 진단까지 4단계 흐름",
    "권한 링 한계에서 소프트웨어 우회, VT-x·AMD-V 직교 모드, VM Exit 비용·운영 진단까지 4단계로 이어집니다.",
)

# 레이아웃 공식 (4의 배수)
N = 4
MARGIN_X = 16
CARD_W = 216
GAP = 20
STRIDE = CARD_W + GAP  # 236 -> 끝 16 + 3*236 + 216 = 940

CHIP_Y = 96
CHIP_H = 24
CARD_Y = 136
CARD_H = 192
ARROW_Y = CARD_Y + CARD_H // 2  # 232

steps = [
    {
        "chip": "§1 문제",
        "title": "권한 링과 한계",
        "color": BAD,
        "focal": False,
        "slots": [
            ("Ring 0~3", MONO, INK, 13),
            ("POPF · SGDT", MONO, BAD, 13),
            ("민감 명령 17개(POPF 무음 등)", KR, MUTED, 12),
        ],
        "sub": "가상화가 깨지는 이유",
    },
    {
        "chip": "§2 우회",
        "title": "SW 우회 방식",
        "color": WARN,
        "focal": False,
        "slots": [
            ("링 강등 (0/1/3)", KR, INK, 13),
            ("BT 번역 캐시", KR, WARN, 13),
            ("PV hypercall", MONO, MUTED, 13),
        ],
        "sub": "소프트웨어 임시 해법",
    },
    {
        "chip": "§3 해결",
        "title": "VT-x · AMD-V",
        "color": ACC,
        "focal": True,
        "slots": [
            ("Root / Non-Root", MONO, INK, 13),
            ("VMCS (6개 영역)", KR, ACC, 13),
            ("VMCB · ARM EL2", MONO, MUTED, 13),
        ],
        "sub": "하드웨어 직교 모드",
    },
    {
        "chip": "§4 비용",
        "title": "VM Exit · 운영",
        "color": OK,
        "focal": False,
        "slots": [
            ("CPUID(사유 10)·HLT(사유 12)", KR, INK, 12),
            ("VM Exit / Entry", MONO, OK, 13),
            ("vDSO · %st", MONO, MUTED, 13),
        ],
        "sub": "전환 비용과 운영 진단",
    },
]

# 커넥터 z-order: 노드 rect 보다 먼저 그린다 (화살표 색 통일)
for i in range(N - 1):
    x_from = MARGIN_X + i * STRIDE + CARD_W + 2
    x_to = MARGIN_X + (i + 1) * STRIDE - 2
    d.arrow([(x_from, ARROW_Y), (x_to, ARROW_Y)], c=MUTED, m="ar", sw=1.5)

# 단계 헤더 칩 + 카드
for i, st in enumerate(steps):
    x = MARGIN_X + i * STRIDE
    cx = x + CARD_W // 2
    c = st["color"]

    # 상단 단계 칩
    chip_w = 88
    d.tone(cx - chip_w // 2, CHIP_Y, chip_w, CHIP_H, c, r=12, op="22" if st["focal"] else "16", sw=1.2 if st["focal"] else 0.9)
    d.t(cx, CHIP_Y + 17, st["chip"], 13, c, KR, "middle", 600)

    # 카드 박스 (focal 1곳은 accent 1.4px + op 12)
    if st["focal"]:
        d.tone(x, CARD_Y, CARD_W, CARD_H, ACC, r=8, op="12", sw=1.4)
    else:
        d.tone(x, CARD_Y, CARD_W, CARD_H, c, r=8, op="0A", sw=1.0)

    # 카드 제목 + 구분선
    d.t(cx, CARD_Y + 28, st["title"], 14, INK, KR, "middle", 600)
    d.line(x + 16, CARD_Y + 44, x + CARD_W - 16, CARD_Y + 44, RULE, 0.8)

    # 3개 핵심 값 슬롯
    slot_ys = [CARD_Y + 72, CARD_Y + 100, CARD_Y + 128]
    for (txt, fam, fill, sz), sy in zip(st["slots"], slot_ys):
        d.t(cx, sy, txt, sz, fill, fam, "middle", 500 if fill != MUTED else 400)

    # 하단 쉬운 부제
    d.line(x + 24, CARD_Y + 150, x + CARD_W - 24, CARD_Y + 150, RULE, 0.6, dash="3 3")
    d.t(cx, CARD_Y + 174, st["sub"], 13, MUTED, KR, "middle", 500)

d.legend(
    356,
    [
        ("한계·실패", BAD),
        ("SW 우회·제약", WARN),
        ("HW 확장 (핵심)", ACC),
        ("비용·운영", OK),
    ],
)

d.save("01-01.chapter-overview.svg")
