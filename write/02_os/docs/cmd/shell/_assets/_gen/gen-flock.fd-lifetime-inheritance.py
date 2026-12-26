# 사실 출처: flock(2) Linux man-pages 6.9.1 (open file description, fork/dup FD inheritance), util-linux v2.41 flock(1) (-o/--close), Debian 13 컨테이너 실측
# 타입 스펙: type-data-flow
import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, ".")
if "dd" not in sys.modules:
    _local = Path(__file__).resolve().parent.parent / "dd.py"
    _fallback = Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _src = _local if _local.is_file() else _fallback
    _spec = importlib.util.spec_from_file_location("dd", _src)
    _mod = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(_mod)
    sys.modules["dd"] = _mod

from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO


class FlowD(D):
    """한글 lead·legend 를 12px 로 유지해 920px 폭에서 kr-ratio 1.3% 이상 확보."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 12, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            tw = sum(12.5 if "가" <= ch <= "힣" else 7.2 for ch in lab)
            x += int((22 + tw + 36 + 3) // 4 * 4)


W, H = 920, 460
LABEL_W = 112
N_STEPS = 4
N_LANES = 2
STEP_W = 196
NODE_W = 152
NODE_H = 76
Y_STEP = 96
HEADER_H = 44
Y_LANES = Y_STEP + HEADER_H  # 140
LANE_H = 128
Y_END = Y_LANES + N_LANES * LANE_H  # 396


def cx(j):
    return LABEL_W + j * STEP_W + STEP_W // 2


def lane_y(k):
    return Y_LANES + k * LANE_H


def node_xy(k, j):
    return cx(j) - NODE_W // 2, lane_y(k) + (LANE_H - NODE_H) // 2


d = FlowD(
    W,
    H,
    "LINUX FLOCK(2) · FD LIFETIME",
    "FD 수명과 자식 상속에 따른 락 해제 경로",
    "위험 경로 A는 exec 9> 또는 상속으로 백그라운드 자식이 FD 9를 열어 두어 부모 종료 후에도 자식이 닫을 때까지 LOCK_EX가 남고 후속 flock -n이 exit 1로 실패한다. 안전 경로 B는 서브셸의 9>&- 또는 명령형 flock -o로 자식 FD 상속을 차단해 종료 즉시 락 FD가 닫히고 LOCK_EX가 풀려 후속 flock -n이 exit 0으로 성공한다.",
    lead="자식이 락 FD 를 물려받으면 자식이 끝날 때까지 락이 남고, 상속을 끊어야 종료 시 풀립니다",
)

# 1. 단계 헤더 (01~04)
steps = [
    ("01", "LOCK_EX", False),
    ("02", "CHILD FORK", False),
    ("03", "EXIT · CLOSE", True),
    ("04", "NEXT FLOCK", False),
]
for j, (num, lab, focal) in enumerate(steps):
    x = cx(j)
    col = ACC if focal else MUTED
    d.o.append(
        f'<rect x="{x - 20}" y="{Y_STEP + 2}" width="40" height="16" rx="8" '
        f'fill="{col}22" stroke="{col}" stroke-width="1.0"/>'
    )
    d.t(x, Y_STEP + 14, num, 10, col, MONO, "middle", 600)
    d.t(x, Y_STEP + 32, lab, 10, col, MONO, "middle", 600)

# 2. 상하 2트랙 레인
lanes = [
    ("위험 (A)", "exec · 상속", BAD),
    ("안전 (B)", "서브셸 · -o", OK),
]
for k, (name, sub, col) in enumerate(lanes):
    ly = lane_y(k)
    if k == 1:
        d.o.append(
            f'<rect x="{LABEL_W}" y="{ly}" width="{W - LABEL_W - 12}" '
            f'height="{LANE_H}" fill="{PAPER2}" opacity="0.45"/>'
        )
    d.line(16, ly, W - 12, ly, RULE, 0.8)
    d.t(LABEL_W // 2, ly + LANE_H // 2 - 4, name, 13, col, KR, "middle", 600)
    d.t(LABEL_W // 2, ly + LANE_H // 2 + 16, sub, 12, MUTED, KR, "middle")

d.line(16, Y_END, W - 12, Y_END, RULE, 0.8)
d.line(LABEL_W, Y_STEP, LABEL_W, Y_END, RULE, 0.8)

# 3. 화살표 먼저 배치 (z-order)
my0 = lane_y(0) + LANE_H // 2
my1 = lane_y(1) + LANE_H // 2

for j, lbl, col, mk in [
    (0, "A1", BAD, "bad"),
    (1, "A2", BAD, "bad"),
    (2, "A3", BAD, "bad"),
]:
    x1 = cx(j) + NODE_W // 2
    x2 = cx(j + 1) - NODE_W // 2
    d.arrow([(x1, my0), (x2, my0)], col, mk, sw=1.5)
    d.t((x1 + x2) // 2, my0 - 10, lbl, 11, col, MONO, "middle", 600)

for j, lbl, col, mk in [
    (0, "B1", OK, "ok"),
    (1, "B2", ACC, "acc"),
    (2, "B3", OK, "ok"),
]:
    x1 = cx(j) + NODE_W // 2
    x2 = cx(j + 1) - NODE_W // 2
    d.arrow([(x1, my1), (x2, my1)], col, mk, sw=1.6 if col == ACC else 1.5)
    d.t((x1 + x2) // 2, my1 - 10, lbl, 11, col, MONO, "middle", 600)


# 4. 노드 배치
def draw_node(k, j, lines, kind="info"):
    x, y = node_xy(k, j)
    mx = cx(j)
    if kind == "focal":
        d.tone(x, y, NODE_W, NODE_H, ACC, r=6, op="18", sw=1.4)
    elif kind == "bad":
        d.tone(x, y, NODE_W, NODE_H, BAD, r=6, op="14", sw=1.2)
    elif kind == "ok":
        d.tone(x, y, NODE_W, NODE_H, OK, r=6, op="14", sw=1.1)
    else:
        d.tone(x, y, NODE_W, NODE_H, INFO, r=6, op="14", sw=1.1)

    ys = [y + 22, y + 42, y + 62]
    for (txt, sz, col, fam, wt), ly in zip(lines, ys):
        d.t(mx, ly, txt, sz, col, fam, "middle", wt)


# Track A (위험 경로)
draw_node(0, 0, [
    ("시작: exec 9>", 12, INFO, KR, 600),
    ("app.lock (FD 9)", 11, INK, MONO, 600),
    ("LOCK_EX 획득", 12, MUTED, KR, 400),
], "info")

draw_node(0, 1, [
    ("백그라운드 자식", 12, BAD, KR, 600),
    ("sleep & 실행", 12, INK, KR, 400),
    ("FD 9 상속", 12, MUTED, KR, 400),
], "bad")

draw_node(0, 2, [
    ("부모 셸 종료", 12, BAD, KR, 600),
    ("자식 FD 9 열림", 12, INK, KR, 400),
    ("LOCK_EX 유지", 12, MUTED, KR, 400),
], "bad")

draw_node(0, 3, [
    ("후속 flock -n", 12, BAD, KR, 600),
    ("충돌 실패", 12, INK, KR, 400),
    ("exit 1", 11, BAD, MONO, 600),
], "bad")

# Track B (안전 경로)
draw_node(1, 0, [
    ("시작: 서브셸 9>", 12, INFO, KR, 600),
    ("또는 flock -o", 12, INK, KR, 400),
    ("LOCK_EX 획득", 12, MUTED, KR, 400),
], "info")

draw_node(1, 1, [
    ("자식 상속 차단", 12, OK, KR, 600),
    ("서브셸: 9>&-", 12, INK, KR, 600),
    ("명령형: flock -o", 12, MUTED, KR, 400),
], "ok")

draw_node(1, 2, [
    ("블록·명령 종료", 12, ACC, KR, 600),
    ("락 FD 닫힘", 12, INK, KR, 600),
    ("LOCK_EX 해제", 12, MUTED, KR, 400),
], "focal")

draw_node(1, 3, [
    ("후속 flock -n", 12, OK, KR, 600),
    ("정상 락 획득", 12, INK, KR, 400),
    ("exit 0", 11, OK, MONO, 600),
], "ok")

# 5. 범례
d.legend(412, [
    ("시작 상태", INFO),
    ("상속 · 자식이 닫을 때까지 점유", BAD),
    ("락 FD 닫힘 (핵심)", ACC),
    ("안전 해제 · 성공", OK),
])

out = Path(__file__).resolve().parent.parent / "flock.fd-lifetime-inheritance.svg"
d.save(str(out))
print(f"saved: {out}")
