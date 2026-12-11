# 02-02 §2 「세 가지 업그레이드 전략의 비용과 위험」 — 노드 버전 값이 세 전략에서 옮겨 가는 모습.
# 같은 막대(노드 하나 또는 클러스터 하나)를 업그레이드 전·중·후 세 칸에 반복해 그려, 칸 사이의 차이가 곧 이동이 되게 한다.
# 값: v1.18.5 → v1.18.6 은 책 Platform Versioning 절의 예시다. 300 노드 · 20 노드는 책 Cluster replacement 절의
#   예시다(300노드 프로덕션 클러스터를 올려도 새 클러스터는 20노드로 시작). 노드 개수(컨트롤 플레인 1·워커 2, 노드 3)와
#   t2 의 진행 정도는 책에 없는 설명용 그림이다. 경계 문장은 본문에 둔다.
# 순서: 노드 교체는 책이 컨트롤 플레인부터(전용 etcd 가 있으면 etcd 부터) 교체하라고 하므로 컨트롤 플레인이 먼저다.
#   인플레이스는 책이 "노드를 한 대씩 제자리에서" 올리라고만 하므로 노드 순서를 정하지 않고 한 대씩 바뀌게 그렸다.
# 방향: 가로 화살표는 시간이다(전 → 중 → 후). 비용·위험 비교는 본문 Markdown 표가 맡는다.
# 타입 스펙: type-state — 같은 상자가 상태(버전 값)를 바꿔 가는 모습. 상태 전이의 조건·가드는 없으므로 상자 반복으로 그린다.
#   focal 은 인플레이스에서 같은 머신의 값이 제자리에서 바뀌는 칸 하나다.
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dd import D, INK, MUTED, SOFT, RULE, PAPER2, ACC, OK, INFO, KR, MONO

W, H = 1000, 622
LBL_X = 24
CELL_X0, CELL_W, CELL_GAP = 172, 260, 8
ROW_Y0, ROW_H, ROW_GAP = 132, 128, 12
BAR_W, BAR_H, BAR_STRIDE = 228, 28, 36

OLD, NEW = "v1.18.5", "v1.18.6"

d = D(W, H, "UPGRADE STRATEGIES · 02-02",
      "세 전략에서 노드 버전 값이 옮겨 가는 모습",
      "클러스터 교체는 새 클러스터가 옛 클러스터와 나란히 늘고, 노드 교체는 새 머신이 옛 머신을 대신하고, "
      "인플레이스는 같은 머신의 값이 제자리에서 바뀐다.",
      lead="같은 막대가 업그레이드 전 · 중 · 후에 어떤 값을 갖는지")


def kr(txt):
    return any('가' <= ch <= '힣' for ch in txt)


def est(txt, size=11):
    return sum(size * 1.0 if kr(ch) else size * 0.62 for ch in txt)


def bar(x, y, label, ver, tag=None, state="old", focal=False, dashed=False):
    """막대 하나: 라벨(좌) · 태그(중) · 버전(우). state: old(파랑) | new(초록)."""
    c = ACC if focal else (INFO if state == "old" else OK)
    if dashed:
        d.o.append(f'<rect x="{x}" y="{y}" width="{BAR_W}" height="{BAR_H}" rx="5" fill="none" stroke="{MUTED}" '
                   f'stroke-width="1" stroke-dasharray="4 3"/>')
        c = MUTED
    else:
        d.tone(x, y, BAR_W, BAR_H, c, 5, "12" if focal else "10", 1.4 if focal else 1.0)
    ty = y + BAR_H / 2 + 4
    d.t(x + 10, ty, label, 13, c if focal else INK, KR, "start")
    if tag:
        tx = x + 10 + est(label, 13) + 10
        tw = est(tag) + 14
        d.o.append(f'<rect x="{tx}" y="{y + 4}" width="{tw}" height="20" rx="4" fill="{PAPER2}" stroke="{c}" stroke-width="0.9"/>')
        d.t(tx + tw / 2, ty, tag, 11, c, KR)
    if ver:
        d.t(x + BAR_W - 10, ty, ver, 12, c, MONO, "end", 600)


def cell_x(col):
    return CELL_X0 + col * (CELL_W + CELL_GAP)


def slot_y(row, k):
    return ROW_Y0 + row * (ROW_H + ROW_GAP) + 14 + k * BAR_STRIDE


# 열 머리와 시간 화살표
for col, name in enumerate(["업그레이드 전", "진행 중", "업그레이드 후"]):
    d.t(cell_x(col) + CELL_W / 2, 104, name, 13, MUTED, KR)
d.t(LBL_X, 116, "시간", 11, SOFT, KR, "start")
d.arrow([(LBL_X + 36, 112), (CELL_X0 + 3 * CELL_W + 2 * CELL_GAP, 112)], SOFT, "soft", 1.2)

ROWS = [
    ("클러스터 교체", "새 클러스터를 옆에 띄움"),
    ("노드 교체", "새 머신으로 갈아 끼움"),
    ("인플레이스", "같은 머신을 제자리 갱신"),
]
for r, (name, sub) in enumerate(ROWS):
    y = ROW_Y0 + r * (ROW_H + ROW_GAP)
    d.t(LBL_X, y + 56, name, 14, INK, KR, "start", 600)
    d.t(LBL_X, y + 78, sub, 12, MUTED, KR, "start")
    for col in range(3):
        d.box(cell_x(col), y, CELL_W, ROW_H, PAPER2, RULE, 0.9, 6)

BX = lambda col: cell_x(col) + (CELL_W - BAR_W) / 2

# 행 0 — 클러스터 교체: 옛 클러스터는 줄고 새 클러스터는 20 노드에서 시작해 는다
bar(BX(0), slot_y(0, 0), "옛 클러스터", OLD, "300 노드", "old")
bar(BX(1), slot_y(0, 0), "옛 클러스터", OLD, "줄어듦", "old")
bar(BX(1), slot_y(0, 1), "새 클러스터", NEW, "20 노드", "new")
bar(BX(2), slot_y(0, 0), "옛 클러스터", None, "이전 끝", dashed=True)
bar(BX(2), slot_y(0, 1), "새 클러스터", NEW, None, "new")

# 행 1 — 노드 교체: 컨트롤 플레인이 먼저, 다음에 워커. 교체된 막대는 새 머신이다
for k, lab in enumerate(["컨트롤 플레인", "워커", "워커"]):
    bar(BX(0), slot_y(1, k), lab, OLD, None, "old")
    if k == 0:
        bar(BX(1), slot_y(1, k), lab, NEW, "새 머신", "new")
    else:
        bar(BX(1), slot_y(1, k), lab, OLD, None, "old")
    bar(BX(2), slot_y(1, k), lab, NEW, "새 머신", "new")

# 행 2 — 인플레이스: 같은 머신이 한 대씩 제자리에서 바뀐다
for k in range(3):
    bar(BX(0), slot_y(2, k), "노드", OLD, None, "old")
    if k == 0:
        bar(BX(1), slot_y(2, k), "노드", NEW, "제자리", "new", focal=True)
    else:
        bar(BX(1), slot_y(2, k), "노드", OLD, None, "old")
    bar(BX(2), slot_y(2, k), "노드", NEW, "제자리", "new")

d.legend(560, [("v1.18.5 이전 값", INFO), ("v1.18.6 이후 값", OK), ("같은 머신의 값이 바뀌는 칸", ACC)])
d.save("02-02.upgrade-strategies.svg")
print("ok 02-02.upgrade-strategies")
