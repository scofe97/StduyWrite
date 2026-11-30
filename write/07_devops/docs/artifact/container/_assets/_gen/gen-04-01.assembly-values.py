# 타입 스펙: type-swimlane
# 04-01.assembly-values — 조립 단계마다 같은 셸이 본 /·옛 루트·PID·hostname·/proc 값의 변화
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, INK, MUTED, SOFT, RULE, ACC, INFO, PAPER2, KR, MONO

W, H = 960, 480

d = D(
    W,
    H,
    "DEVOPS · CONTAINER · 04-01",
    "조립 단계마다 셸이 보는 값",
    "호스트에서 unshare, pivot_root, proc 마운트, umount, exec 를 거치며 셸이 보는 루트, 옛 루트, PID, hostname, /proc 번호, 마운트 줄 수가 바뀌는 흐름",
    lead="2026-11-30 실행 기록 · 파란 칸은 직전 단계에서 바뀐 값 · — 는 그 단계에서 재지 않음",
)

# 6단계 열 × 6개 값 레인 (좌표는 4의 배수)
LANE_X, LANE_W = 12, 108
COL_X0, SLOT, CELL_W = 128, 136, 128
HEAD_Y = 92
ROW_Y0, ROW_STRIDE, CELL_H = 136, 48, 40

STEPS = ["호스트", "unshare", "pivot_root", "mount proc", "umount -l", "exec sh"]
LANES = ["/", "옛 루트", "$$", "hostname", "/proc/self", "마운트 줄"]

# (값, 보조 값, 직전 대비 변화)
CELLS = [
    [("호스트", "Users … var", False), ("호스트", "", False), ("alpine", "bin … var", True), ("alpine", "", False), ("alpine", "", False), ("alpine 3.24.4", "", False)],
    [("—", "", False), ("—", "", False), ("/.old", "호스트 /", True), ("/.old", "", False), ("없음", "", True), ("—", "", False)],
    [("15441", "", False), ("1", "", True), ("1", "", False), ("—", "", False), ("—", "", False), ("1", "/bin/sh", False)],
    [("ubuntu", "", False), ("ep6-box", "직접 지정", True), ("ep6-box", "", False), ("—", "", False), ("—", "", False), ("ep6-box", "", False)],
    [("—", "", False), ("15463", "호스트 proc", False), ("—", "", False), ("23", "새 proc", True), ("—", "", False), ("—", "", False)],
    [("—", "", False), ("—", "", False), ("—", "", False), ("154", "옛 루트 151", False), ("3", "", True), ("—", "", False)],
]


def col_x(c):
    return COL_X0 + SLOT * c


def has_kr(s):
    return any("가" <= ch <= "힣" for ch in s)


for c, label in enumerate(STEPS):
    focal = label == "pivot_root"
    d.box(col_x(c), HEAD_Y, CELL_W, 28, f"{ACC}22" if focal else PAPER2, ACC if focal else RULE, 1.2 if focal else 0.9, 14)
    d.t(col_x(c) + CELL_W // 2, HEAD_Y + 19, label, 13, ACC if focal else INK, KR if has_kr(label) else MONO, "middle", 600)
    if c:
        d.arrow([(col_x(c) - 8, HEAD_Y + 14), (col_x(c) - 1, HEAD_Y + 14)], MUTED, "ar", 1.2)

for r, lane in enumerate(LANES):
    y = ROW_Y0 + ROW_STRIDE * r
    d.box(LANE_X, y, LANE_W, CELL_H, PAPER2, RULE, 0.9, 6)
    d.t(LANE_X + LANE_W // 2, y + 25, lane, 13, INK, KR if has_kr(lane) else MONO, "middle", 600)
    for c, (val, sub, changed) in enumerate(CELLS[r]):
        x = col_x(c)
        focal = r == 0 and c == 2
        if focal:
            d.tone(x, y, CELL_W, CELL_H, ACC, 6, "1A", 1.6)
        elif changed:
            d.tone(x, y, CELL_W, CELL_H, INFO, 6, "1A", 1.2)
        else:
            d.box(x, y, CELL_W, CELL_H, "none", RULE, 0.9, 6)
        color = ACC if focal else INFO if changed else (SOFT if val == "—" else MUTED)
        fam = KR if has_kr(val) else MONO
        if sub:
            d.t(x + CELL_W // 2, y + 17, val, 13, color, fam, "middle", 600)
            d.t(x + CELL_W // 2, y + 33, sub, 12, MUTED, KR if has_kr(sub) else MONO, "middle")
        else:
            d.t(x + CELL_W // 2, y + 25, val, 13, color, fam, "middle", 600 if changed else 400)

d.legend(432, [("루트 전환", ACC), ("바뀐 값", INFO), ("그대로", MUTED)])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "04-01.assembly-values.svg")
d.save(out_path)
print("ok gen-04-01.assembly-values")
