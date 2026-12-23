# 사실 출처: RFC 4592 §2.2.2·§3.3.1, BIND 9.18.49 실측 (b.apps NOERROR 빈 답)
# 타입 스펙: type-tree
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO


class Canvas(D):
    """dd.py 무수정으로 부제·범례 한글을 13px 로 렌더한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 13 * 0.62 for ch in lab)
            x += int(tw) + 40


W, H = 960, 540
d = Canvas(
    W,
    H,
    "RFC 4592 WILDCARD · ENT TREE",
    "와일드카드(*.apps) 매칭과 빈 비단말(ENT) 차단 계층",
    "example.internal 존 트리에서 apps 부모 노드는 미매칭, demo 와 형제 d 는 *.apps 로 10.0.0.10 을 받고, 하위 a 가 명시된 b 는 빈 비단말(ENT)이 되어 NOERROR 빈 답을 반환한다.",
    "하위 a.b.apps 가 명시 등록되면 중간 노드 b.apps 는 빈 비단말(ENT)로 *.apps 매칭이 차단됨",
)

# Node dimensions (2 widths max: root 240, child 212)
W_ROOT, H_ROOT = 240, 56
W_NODE = 212

# Tier centers (4px grid)
CX_ROOT = 480
Y_T0 = 96

CX_API, CX_APPS = 148, 592
Y_T1, H_T1 = 180, 64

CX_DEMO, CX_B, CX_D = 352, 592, 832
Y_T2, H_T2 = 276, 76

CX_A = 592
Y_T3, H_T3 = 384, 72

# Orthogonal elbow connectors (drawn before nodes)
BUS_1 = 164
d.line(CX_ROOT, Y_T0 + H_ROOT, CX_ROOT, BUS_1, MUTED, 1.2)
d.line(CX_API, BUS_1, CX_APPS, BUS_1, MUTED, 1.2)
d.line(CX_API, BUS_1, CX_API, Y_T1, MUTED, 1.2)
d.line(CX_APPS, BUS_1, CX_APPS, Y_T1, MUTED, 1.2)

BUS_2 = 260
d.line(CX_APPS, Y_T1 + H_T1, CX_APPS, BUS_2, MUTED, 1.2)
d.line(CX_DEMO, BUS_2, CX_D, BUS_2, MUTED, 1.2)
d.line(CX_DEMO, BUS_2, CX_DEMO, Y_T2, MUTED, 1.2)
d.line(CX_B, BUS_2, CX_B, Y_T2, ACC, 1.4)
d.line(CX_D, BUS_2, CX_D, Y_T2, MUTED, 1.2)

d.line(CX_B, Y_T2 + H_T2, CX_A, Y_T3, INFO, 1.4)

# Tier 0: Root zone
d.box(CX_ROOT - W_ROOT // 2, Y_T0, W_ROOT, H_ROOT, PAPER2, RULE, 1.1)
d.t(CX_ROOT, Y_T0 + 24, "example.internal", 14, INK, MONO, "middle", 600)
d.t(CX_ROOT, Y_T0 + 44, "type primary 존 · 10.0.0.53", 13, MUTED, KR)

# Tier 1: api & apps
d.tone(CX_API - W_NODE // 2, Y_T1, W_NODE, H_T1, OK, r=6, op="12", sw=1.1)
d.t(CX_API, Y_T1 + 26, "api", 14, INK, MONO, "middle", 600)
d.t(CX_API, Y_T1 + 48, "명시 A → 10.0.0.10", 13, OK, KR)

d.tone(CX_APPS - W_NODE // 2, Y_T1, W_NODE, H_T1, WARN, r=6, op="12", sw=1.2)
d.t(CX_APPS, Y_T1 + 26, "apps", 14, INK, MONO, "middle", 600)
d.t(CX_APPS, Y_T1 + 48, "부모 노드 · *.apps 미매칭", 13, WARN, KR)

# Tier 2: demo, b (focal ENT), d
d.tone(CX_DEMO - W_NODE // 2, Y_T2, W_NODE, H_T2, OK, r=6, op="12", sw=1.1)
d.t(CX_DEMO, Y_T2 + 24, "demo.apps", 13, INK, MONO, "middle", 600)
d.t(CX_DEMO, Y_T2 + 46, "*.apps 매칭", 13, OK, KR)
d.t(CX_DEMO, Y_T2 + 66, "→ 10.0.0.10", 12, MUTED, MONO)

d.tone(CX_B - W_NODE // 2, Y_T2, W_NODE, H_T2, ACC, r=6, op="14", sw=1.5)
d.t(CX_B, Y_T2 + 24, "b.apps", 13, ACC, MONO, "middle", 600)
d.t(CX_B, Y_T2 + 46, "빈 비단말(ENT) · 차단", 13, INK, KR, "middle", 600)
d.t(CX_B, Y_T2 + 66, "NOERROR · 빈 답", 13, ACC, KR)

d.tone(CX_D - W_NODE // 2, Y_T2, W_NODE, H_T2, OK, r=6, op="12", sw=1.1)
d.t(CX_D, Y_T2 + 24, "d.apps", 13, INK, MONO, "middle", 600)
d.t(CX_D, Y_T2 + 46, "형제 · *.apps 매칭", 13, OK, KR)
d.t(CX_D, Y_T2 + 66, "→ 10.0.0.10", 12, MUTED, MONO)

# Tier 3: a.b.apps (explicit leaf under b)
d.tone(CX_A - W_NODE // 2, Y_T3, W_NODE, H_T3, INFO, r=6, op="12", sw=1.2)
d.t(CX_A, Y_T3 + 24, "a.b.apps", 13, INFO, MONO, "middle", 600)
d.t(CX_A, Y_T3 + 46, "하위 명시 등록", 13, INK, KR)
d.t(CX_A, Y_T3 + 64, "부모 b 를 ENT 로 고정", 13, MUTED, KR)

d.legend(488, [
    ("*.apps 매칭 · 정상 A", OK),
    ("빈 비단말(ENT) · 차단", ACC),
    ("부모 미매칭", WARN),
    ("명시 등록 하위", INFO),
])

d.save("02-01.wildcard-ent-tree.svg")
