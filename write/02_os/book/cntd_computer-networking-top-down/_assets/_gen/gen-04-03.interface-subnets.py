# 타입 스펙: type-architecture — R1·R2·R3 삼각 연결에서 각 인터페이스를 끊어 얻는 여섯 고립망(서브넷) 토폴로지.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §4.3.2 Figure 4.20 의 주소 그대로
# 2026-12-25 개편: 단순 6카드 나열에서 삼각 연결 + 절단 점선 토폴로지로 개편, "R1 의 세 인터페이스" 정정, 223.1.7.0 이중 배지(R1+금지).
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, BAD, INFO, KR, MONO

W, H = 960, 648
d = D(W, H, "FIGURE 4.20 · SIX SUBNETS · CUT INTERFACES",
      "인터페이스를 떼어 내면 고립망 여섯이 남습니다",
      "Figure 4.20 의 R1·R2·R3 삼각 연결에서 각 인터페이스를 장비에서 떼어 내 얻은 여섯 서브넷 토폴로지. "
      "R1 은 세 인터페이스(223.1.1.3 · 223.1.9.2 · 223.1.7.0)로 세 섬에 속하며, 223.1.7.0 과 223.1.8.0 은 RFC 1812 금지 주소다.",
      "점선 절단 자리에서 인터페이스를 떼어 내면 링크 셋을 포함해 서브넷 여섯 개가 드러납니다")


def router_node(cx, cy, name, focal=False):
    c = ACC if focal else INK
    d.o.append(f'<circle cx="{cx}" cy="{cy}" r="24" fill="{PAPER2}" stroke="{c}" stroke-width="{1.6 if focal else 1.2}"/>')
    d.t(cx, cy + 5, name, 14, c, MONO, "middle", 600)


def cut_v(x, y):
    d.line(x, y - 16, x, y + 16, INFO, 1.5, "3 3")


def cut_h(x, y):
    d.line(x - 16, y, x + 16, y, INFO, 1.5, "3 3")


def iface_row(x, y, w, addr, role, r1=False, bad=False):
    # r1+bad 이중 배지 지원
    stroke = BAD if (bad and not r1) else (ACC if r1 else f"{MUTED}55")
    d.box(x, y, w, 26, PAPER, stroke, 1.3 if (r1 or bad) else 0.9, 5)
    addr_c = BAD if (bad and not r1) else (ACC if r1 else INK)
    d.t(x + 10, y + 18, addr, 12, addr_c, MONO, "start", 600)
    if r1 and bad:
        # 이중 배지: [R1] (ACC) + [금지] (BAD)
        d.tone(x + w - 84, y + 4, 30, 18, ACC, 3, "22", 1.1)
        d.t(x + w - 69, y + 17, "R1", 11, ACC, MONO, "middle", 600)
        d.tone(x + w - 48, y + 4, 40, 18, BAD, 3, "22", 1.1)
        d.t(x + w - 28, y + 17, "금지", 11, BAD, KR, "middle", 600)
    elif bad:
        d.t(x + w - 54, y + 18, role, 12, MUTED, MONO, "end")
        d.tone(x + w - 48, y + 4, 40, 18, BAD, 3, "22", 1.1)
        d.t(x + w - 28, y + 17, "금지", 11, BAD, KR, "middle", 600)
    elif r1:
        d.tone(x + w - 42, y + 4, 34, 18, ACC, 3, "22", 1.1)
        d.t(x + w - 25, y + 17, "R1", 11, ACC, MONO, "middle", 600)
    else:
        d.t(x + w - 10, y + 18, role, 13, MUTED, KR, "end")


def island(x, y, w, h, title, sub, rows):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{INFO}08" stroke="{INFO}" stroke-width="1.1" stroke-dasharray="5 4"/>')
    d.t(x + 12, y + 22, title, 13, INK, MONO, "start", 600)
    d.t(x + w - 12, y + 22, sub, 13, MUTED, KR, "end")
    iy = y + 32
    for addr, role, r1, bad in rows:
        iface_row(x + 10, iy, w - 20, addr, role, r1=r1, bad=bad)
        iy += 30


# ── 직교 링크(먼저 그림, z-order) ─────────────────────────────
# R1(280,192) ↔ 223.1.1.0/24(right=228)
d.line(228, 192, 256, 192, MUTED, 1.5); cut_v(242, 192)
# R1(280,192) ↔ 223.1.9.0/24(344..616) ↔ R2(680,192)
d.line(304, 192, 344, 192, MUTED, 1.5); cut_v(324, 192)
d.line(616, 192, 656, 192, MUTED, 1.5); cut_v(636, 192)
# R2(680,192) ↔ 223.1.2.0/24(left=732)
d.line(704, 192, 732, 192, MUTED, 1.5); cut_v(718, 192)
# R1(280,216) → down → 223.1.7.0/24(top=300) → right(408) → R3(456,376)
d.line(280, 216, 280, 300, MUTED, 1.5); cut_h(280, 260)
d.line(408, 376, 456, 376, MUTED, 1.5); cut_v(432, 376)
# R2(680,216) → down → 223.1.8.0/24(top=300) → left(552) → R3(504,376)
d.line(680, 216, 680, 300, MUTED, 1.5); cut_h(680, 260)
d.line(504, 376, 552, 376, MUTED, 1.5); cut_v(528, 376)
# R3(480,400) → down → 223.1.3.0/24(top=456)
d.line(480, 400, 480, 456, MUTED, 1.5); cut_h(480, 428)

# ── 라우터 3대 (삼각 연결) ────────────────────────────────────
router_node(280, 192, "R1", focal=True)
router_node(680, 192, "R2")
router_node(480, 376, "R3")

# ── 여섯 고립망 (서브넷) ─────────────────────────────────────
island(20, 124, 208, 130, "223.1.1.0/24", "호스트망", [
    ("223.1.1.1", "호스트", False, False),
    ("223.1.1.4", "호스트", False, False),
    ("223.1.1.3", "R1", True, False),
])

island(344, 136, 272, 100, "223.1.9.0/24", "R1–R2 링크", [
    ("223.1.9.2", "R1", True, False),
    ("223.1.9.1", "R2", False, False),
])

island(732, 124, 208, 130, "223.1.2.0/24", "호스트망", [
    ("223.1.2.1", "호스트", False, False),
    ("223.1.2.2", "호스트", False, False),
    ("223.1.2.6", "R2", False, False),
])

island(136, 300, 272, 100, "223.1.7.0/24", "R1–R3 링크", [
    ("223.1.7.0", "R1", True, True),
    ("223.1.7.1", "R3", False, False),
])

island(552, 300, 272, 100, "223.1.8.0/24", "R2–R3 링크", [
    ("223.1.8.1", "R2", False, False),
    ("223.1.8.0", "R3", False, True),
])

# R3 아래 223.1.3.0/24 (가로 배치 3칩)
d.o.append(f'<rect x="260" y="456" width="440" height="92" rx="8" fill="{INFO}08" stroke="{INFO}" stroke-width="1.1" stroke-dasharray="5 4"/>')
d.t(276, 480, "223.1.3.0/24", 13, INK, MONO, "start", 600)
d.t(684, 480, "R3 호스트망", 13, MUTED, KR, "end")
for idx, (addr, role) in enumerate([("223.1.3.1", "호스트"), ("223.1.3.2", "호스트"), ("223.1.3.27", "R3")]):
    bx = 272 + idx * 140
    d.box(bx, 492, 132, 42, PAPER, f"{MUTED}55", 0.9, 5)
    d.t(bx + 66, 510, addr, 12, INK, MONO, "middle", 600)
    d.t(bx + 66, 528, role, 13, MUTED, KR, "middle")

d.t(24, 578, "R1 의 세 인터페이스 — 223.1.1.3 · 223.1.9.2 · 223.1.7.0", 13, INK, KR, "start", 600)

d.legend(598, [("R1 인터페이스", ACC), ("RFC 1812 금지 (.0)", BAD), ("절단선 · 고립망 6개", INFO), ("그 밖의 인터페이스", MUTED)])

out = pathlib.Path(__file__).resolve().parent.parent / "04-03.interface-subnets.svg"
d.save(out)
print("→", out)
