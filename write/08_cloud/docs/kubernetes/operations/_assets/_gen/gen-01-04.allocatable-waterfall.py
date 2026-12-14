# 타입 스펙: type-waterfall
# 클러스터 사양 산정 — 노드 메모리 Capacity → Allocatable → Pod requests 워터폴
import sys
sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 480
d = D(
    W, H,
    "KUBERNETES · OPERATIONS",
    "노드 메모리 Capacity 에서 남은 스케줄 여유까지",
    "32Gi 노드 메모리에서 kubeReserved 2Gi, systemReserved 1Gi, evictionHard 0.5Gi 를 빼면 Allocatable 28.5Gi 가 남고, 파드 requests 20Gi 를 배치하면 8.5Gi 가 남습니다",
    lead="공식 문서 예시(32 GiB 노드) 기준 · 스케줄러는 Allocatable 28.5 GiB 를 상한으로 파드 requests 합을 채웁니다",
)

# Plot area: x 84..920, y 116..356 (height 240px for 0..32 GiB -> 7.5 px/GiB)
PLOT_L, PLOT_R = 84, 920
PLOT_T, PLOT_B = 116, 356
V_MAX = 32.0
K = (PLOT_B - PLOT_T) / V_MAX  # 7.5 px per GiB

def Y(v):
    return round(PLOT_B - v * K)

# Y-axis unit & gridlines
d.t(PLOT_L - 12, PLOT_T - 12, "GiB", 11, MUTED, MONO, "end", 600)
for v in (0, 8, 16, 24, 32):
    yv = Y(v)
    if v == 0:
        d.line(PLOT_L, yv, PLOT_R, yv, MUTED, 1.0)
    else:
        d.line(PLOT_L, yv, PLOT_R, yv, RULE, 0.8)
    d.t(PLOT_L - 12, yv + 4, f"{v}", 11, MUTED, MONO, "end")

d.line(PLOT_L, PLOT_T, PLOT_L, PLOT_B, MUTED, 1.0)

# 7 bars: pitch 116, width 76, start x 108
# 108 + 6*116 + 76 = 880 <= 920
BAR_W = 76
PITCH = 116
X0 = 108

# (role, name_line1, name_line2, v_start, v_end, val_label, color, is_focal)
BARS = [
    ("total",    "Capacity",       "노드 전체",    0.0,  32.0, "32.0 Gi",  INFO, False),
    ("delta",    "kubeReserved",   "kubelet 등",  32.0,  30.0, "-2.0 Gi",  WARN, False),
    ("delta",    "systemReserved", "OS 데몬",     30.0,  29.0, "-1.0 Gi",  WARN, False),
    ("delta",    "evictionHard",   "축출 임계",   29.0,  28.5, "-0.5 Gi",  WARN, False),
    ("subtotal", "Allocatable",    "파드 상한",    0.0,  28.5, "28.5 Gi",  ACC,  True),
    ("delta",    "Pod requests",   "배치된 예약", 28.5,   8.5, "-20.0 Gi", INFO, False),
    ("total",    "남은 여유",       "추가 수용",    0.0,   8.5, "8.5 Gi",   OK,   False),
]

CARRY_COLOR = "rgba(245,245,243,0.40)"

for i, (role, l1, l2, v0, v1, vtxt, col, focal) in enumerate(BARS):
    x = X0 + i * PITCH
    cx = x + BAR_W // 2
    y_top = Y(max(v0, v1))
    y_bot = Y(min(v0, v1))
    bh = max(y_bot - y_top, 4)

    # Opaque paper mask + bar rect
    d.o.append(f'<rect x="{x}" y="{y_top}" width="{BAR_W}" height="{bh}" fill="{PAPER}"/>')
    if role == "delta":
        fill_op = "18"
        sw = 1.2
    elif focal:
        fill_op = "1F"
        sw = 1.6
    else:
        fill_op = "22"
        sw = 1.2
    d.o.append(
        f'<rect x="{x}" y="{y_top}" width="{BAR_W}" height="{bh}" '
        f'fill="{col}{fill_op}" stroke="{col}" stroke-width="{sw}" '
        f'data-role="{role}" data-value="{vtxt}" data-name="{l1}"/>'
    )

    # Value label: totals/subtotal above bar top; deltas below bar bottom (clear gridline if needed)
    val_color = ACC if focal else col
    if role in ("total", "subtotal"):
        d.t(cx, y_top - 8, vtxt, 12, val_color, MONO, "middle", 600)
    else:
        dy = 22 if l1 == "Pod requests" else 16
        d.t(cx, y_bot + dy, vtxt, 12, val_color, MONO, "middle", 600)

    # Carry line to next bar at v1 level
    if i < len(BARS) - 1:
        yc = Y(v1)
        x_next = X0 + (i + 1) * PITCH
        d.o.append(
            f'<line x1="{x + BAR_W}" y1="{yc}" x2="{x_next}" y2="{yc}" '
            f'stroke="{CARRY_COLOR}" stroke-width="1" stroke-dasharray="3 3" data-carry="{v1}"/>'
        )

    # Category labels under x-axis
    l1_fam = KR if any("가" <= ch <= "힣" for ch in l1) else MONO
    l1_size = 13 if l1_fam == KR else 12
    l1_col = ACC if focal else INK
    d.t(cx, PLOT_B + 22, l1, l1_size, l1_col, l1_fam, "middle", 600)
    d.t(cx, PLOT_B + 42, l2, 13, MUTED, KR, "middle", 400)

d.legend(428, [
    ("기준·예약 용량", INFO),
    ("시스템 예약·축출 차감", WARN),
    ("Allocatable (스케줄 상한)", ACC),
    ("추가 배치 가능 여유", OK),
])

d.save("01-04.allocatable-waterfall.svg")
