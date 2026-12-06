# 타입 스펙: type-flowchart
# 4절 끝 「라벨 불일치로 큐에 남은 빌드」 — 대기 이유 → 라벨 식 → 등록 라벨(공백 분리) 순서의 확인 흐름
# 본문 사실 출처: 02-03.Executor 배정·동적 Pod.md 「4. 큐를 보고 Pod 를 만드는 길」 끝 ### 소절
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (D, PAPER2, INK, MUTED, RULE, ACC,  # noqa: E402
                INFO, KR, MONO)

W, H = 960, 416

d = D(
    W, H,
    "JENKINS · QUEUED WITH RUNNING POD",
    "Pod 는 Running 인데 큐에 남을 때",
    "큐 아이템의 대기 이유, 잡의 라벨 식, 노드에 등록된 라벨 순서로 확인하고 공백으로 쪼개진 라벨은 따옴표로 묶어 다시 적용",
    lead="Pod 는 Running 인데 빌드가 큐에 남을 때 대기 이유, 라벨 식, 등록 라벨을 차례로 확인하는 흐름"
)


def _fam(txt):
    return KR if any("가" <= ch <= "힣" for ch in str(txt)) else MONO


def oval_node(x, y, w, h, title, sub, c):
    d.box(x, y, w, h, PAPER2, c, 1.2, h // 2)
    d.t(x + w / 2, y + 24, title, 14, INK, _fam(title), "middle", 600)
    d.t(x + w / 2, y + 44, sub, 13, MUTED, _fam(sub), "middle")


def step_box(x, y, w, h, title, sub, c=INFO):
    d.box(x, y, w, h, PAPER2, c, 1.1, 6)
    d.t(x + w / 2, y + 24, title, 14, INK, _fam(title), "middle", 600)
    d.t(x + w / 2, y + 44, sub, 12 if _fam(sub) == MONO else 13, MUTED, _fam(sub), "middle")


def diamond(cx, cy, hw, hh, line1, line2, c):
    pts = f"{cx},{cy - hh} {cx + hw},{cy} {cx},{cy + hh} {cx - hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.4"/>')
    d.t(cx, cy - 4, line1, 13, INK, _fam(line1), "middle", 600)
    d.t(cx, cy + 14, line2, 13, MUTED, _fam(line2), "middle")


CY = 164
DCX = 732

# ── Arrows ─────────────────────────────────────────────────────────────
d.arrow([(148, CY), (180, CY)], INFO, "info", 1.3)
d.arrow([(368, CY), (400, CY)], INFO, "info", 1.3)
d.arrow([(588, CY), (620, CY)], INFO, "info", 1.3)
d.arrow([(DCX, CY + 44), (DCX, 272)], ACC, "acc", 1.5)
d.t(DCX + 16, 248, "예 · 여러 이름표로 쪼개짐", 13, ACC, KR, "start", 600)

# ── Nodes ──────────────────────────────────────────────────────────────
oval_node(16, CY - 28, 132, 56, "Pod Running", "빌드 큐 대기", INFO)
step_box(180, CY - 28, 188, 56, "① 큐 아이템 대기 이유", "no nodes with the label")
step_box(400, CY - 28, 188, 56, "② 잡의 라벨 식", "노드 라벨이 식을 만족")
diamond(DCX, CY, 112, 44, "③ 등록된 라벨", "공백으로 나뉨?", ACC)

d.tone(DCX - 100, 272, 200, 56, ACC, r=6, op="12", sw=1.4)
d.t(DCX, 296, "따옴표로 묶어 재적용", 14, ACC, KR, "middle", 600)
d.t(DCX, 316, '"team-a build"', 13, MUTED, MONO, "middle")

# ── Legend ─────────────────────────────────────────────────────────────
d.legend(364, [
    ("확인 단계", INFO),
    ("원인 · 조치", ACC),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "02-03.queued-pod-running-check.svg")
d.save(out_path)
print(f"saved: {out_path}")
