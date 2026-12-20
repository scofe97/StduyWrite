# 타입 스펙: type-layers
# Intel VT-x(직교 2축)·AMD-V(직교 2축)·ARM64(수직 4계층, 반대 번호 방향)의 권한 계층과 제어 구조체·진입 명령 대조
import sys
sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 536
d = D(
    W,
    H,
    "ARCHITECTURE COMPARISON · 01-01",
    "Intel VT-x · AMD-V · ARM64 EL2 권한 계층 대조",
    "Intel VT-x와 AMD-V의 좌우 직교 2축(Ring 3→0)과 ARM64의 수직 4계층(EL0→EL3 반대 방향), 제어 구조체와 진입 명령 대조",
    "위(앱)에서 아래(최고 권한)로 갈수록 특권이 높으며, x86(3→0)과 ARM64(EL0→EL3)은 숫자 방향이 반대입니다.",
)

# 왼쪽 권한 방향 축 (회전 금지)
d.t(48, 128, "낮음", 13, MUTED, KR, "middle", 500)
d.line(48, 144, 48, 344, MUTED, 1.4)
d.t(48, 362, "↓", 14, MUTED, KR, "middle", 600)
d.t(48, 384, "높음", 13, MUTED, KR, "middle", 500)

# 3개 아키텍처 패널 좌표 (4의 배수)
COL_XS = [96, 384, 672]
PW = 268
PY = 100
PH = 360

# 패널 외곽 및 헤더
headers = [
    ("Intel VT-x", "직교 2축 (3→0)", INK, MUTED),
    ("AMD-V", "직교 2축 (3→0)", INK, MUTED),
    ("ARM64", "수직 4계층 (EL0→3 반대)", ACC, ACC),
]
for ci, (title, sub, tc, sc) in enumerate(headers):
    x = COL_XS[ci]
    cx = x + PW // 2
    d.box(x, PY, PW, PH, PAPER, RULE, 1.0, r=8)
    d.t(cx, PY + 24, title, 14, tc, MONO, "middle", 600)
    d.t(cx, PY + 44, sub, 13, sc, KR, "middle", 500)
    d.line(x + 12, PY + 56, x + PW - 12, PY + 56, RULE, 0.8)

# ── 열 0 (Intel VT-x) & 열 1 (AMD-V): 좌우 직교 2축 ──
x86_specs = [
    (
        0,
        "Non-Root",
        "Root",
        "VMCS (4KB)",
        "VMREAD · VMWRITE",
        "VMLAUNCH / VMRESUME",
    ),
    (
        1,
        "Guest",
        "Host",
        "VMCB (4KB)",
        "메모리 R/W",
        "VMRUN",
    ),
]

for ci, l_name, r_name, ctrl_t, ctrl_acc, ctrl_ent in x86_specs:
    x = COL_XS[ci]
    lx = x + 12
    rx = x + 140
    sw = 116
    lcx = lx + sw // 2
    rcx = rx + sw // 2

    # 서브 헤더
    d.t(lcx, 176, l_name, 12, OK, MONO, "middle", 600)
    d.t(rcx, 176, r_name, 12, INFO, MONO, "middle", 600)

    # Ring 3 행 (y=188..244)
    d.box(lx, 188, sw, 56, PAPER2, RULE, 0.9, r=6)
    d.t(lcx, 210, "R3", 12, INK, MONO, "middle", 600)
    d.t(lcx, 230, "앱", 13, MUTED, KR, "middle", 400)

    d.box(rx, 188, sw, 56, PAPER2, RULE, 0.9, r=6)
    d.t(rcx, 210, "R3", 12, INK, MONO, "middle", 600)
    d.t(rcx, 230, "유저 VMM", 13, MUTED, KR, "middle", 400)

    # Ring 0 행 (y=268..328)
    d.tone(lx, 268, sw, 60, OK, r=6, op="12", sw=1.1)
    d.t(lcx, 292, "R0", 12, OK, MONO, "middle", 600)
    d.t(lcx, 312, "게스트 OS", 13, INK, KR, "middle", 600)

    d.tone(rx, 268, sw, 60, INFO, r=6, op="12", sw=1.1)
    d.t(rcx, 292, "R0", 12, INFO, MONO, "middle", 600)
    d.t(rcx, 312, "VMM", 13, INK, MONO, "middle", 600)

    # 직교 축 양방향 연결 화살표 (Ring 0 <-> 제어 구조체, Exit / Entry)
    d.arrow([(x + 60, 328), (x + 60, 368)], c=MUTED, m="ar", sw=1.4)
    d.arrow([(x + 80, 368), (x + 80, 328)], c=MUTED, m="ar", sw=1.4)
    d.arrow([(x + 188, 368), (x + 188, 328)], c=MUTED, m="ar", sw=1.4)
    d.arrow([(x + 208, 328), (x + 208, 368)], c=MUTED, m="ar", sw=1.4)
    d.t(x + PW // 2, 352, "Exit/Entry", 11, MUTED, MONO, "middle", 500)

    # 제어 구조체 카드 (y=368..448)
    d.box(lx, 368, 244, 80, PAPER2, RULE, 0.9, r=6)
    d.t(x + PW // 2, 390, ctrl_t, 13, INK, MONO, "middle", 600)
    d.t(x + PW // 2, 412, ctrl_acc, 13 if any("가" <= ch <= "힣" for ch in ctrl_acc) else 12, INFO, KR if any("가" <= ch <= "힣" for ch in ctrl_acc) else MONO, "middle", 500)
    d.t(x + PW // 2, 434, ctrl_ent, 12, MUTED, MONO, "middle", 500)

# ── 열 2 (ARM64 Armv8-A): 수직 4계층 (EL0 → EL3) ──
ax = COL_XS[2]
bx = ax + 12
bw = 244
acx = ax + PW // 2

arm_layers = [
    ("EL0", "앱", None, False),
    ("EL1", "게스트 OS", OK, False),
    ("EL2", "하이퍼바이저", ACC, True),
    ("EL3", "보안 모니터", WARN, False),
]
for idx, (el, desc, c, focal) in enumerate(arm_layers):
    ly = 168 + idx * 48  # 168, 216, 264, 312 (끝 352)
    if focal:
        d.tone(bx, ly, bw, 40, ACC, r=6, op="14", sw=1.4)
    elif c:
        d.tone(bx, ly, bw, 40, c, r=6, op="12", sw=1.1)
    else:
        d.box(bx, ly, bw, 40, PAPER2, RULE, 0.9, r=6)
    d.t(bx + 32, ly + 25, el, 13, c if c else INK, MONO, "middle", 600)
    d.t(bx + 148, ly + 25, desc, 13, INK if (c or focal) else MUTED, KR, "middle", 600 if focal else 500)

# 제어 레지스터 카드 (y=368..448)
d.box(bx, 368, bw, 80, PAPER2, RULE, 0.9, r=6)
d.t(acx, 390, "HCR_EL2 · VTTBR_EL2", 12, INK, MONO, "middle", 600)
d.t(acx, 412, "MRS·MSR 명령", 13, ACC, KR, "middle", 500)
d.t(acx, 434, "ERET (진입)", 13, MUTED, KR, "middle", 500)

d.legend(
    484,
    [
        ("게스트 OS", OK),
        ("호스트 VMM", INFO),
        ("ARM64 EL2 (핵심)", ACC),
        ("ARM64 EL3 보안", WARN),
    ],
)

d.save("01-01.arch-virt-comparison.svg")
