# 사실 출처: IEEE 802.1D / Linux kernel net/bridge/br_input.c · br_fdb.c (__fdb_update)
# 타입 스펙: type-flowchart
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


class Canvas(D):
    """dd.py 무수정으로 부제·범례 한글을 13px 로 렌더하고 다이아몬드·타원을 추가한다."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def oval(self, x, y, w, h, c, op="14", sw=1.2):
        r = h // 2
        self.o.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" '
            f'fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>'
        )

    def diamond(self, cx, cy, rx, ry, c, op="14", sw=1.4):
        pts = f"{cx},{cy - ry} {cx + rx},{cy} {cx},{cy + ry} {cx - rx},{cy}"
        self.o.append(
            f'<polygon points="{pts}" fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>'
        )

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
            x += int(tw) + 48


W, H = 920, 520
d = Canvas(
    W,
    H,
    "L2 LOOP · BROADCAST STORM",
    "L2 루프의 브로드캐스트 증폭과 FDB 오염",
    "Host A(aa:01)의 브로드캐스트 1발이 SW1·SW2 이중 링크에서 복제·역플러딩된다. 이더넷 헤더에 TTL이 없어 폐기되지 못하고, 트래픽·CPU 폭증과 FDB 소스 MAC 오재학습(MAC 플래핑) 두 갈래 장애로 번진다.",
    "시작: Host A(aa:01) 브로드캐스트 1발 — TTL 없는 이중 링크에서 증폭과 FDB 오염으로 갈림",
)

# Row 1: Entry -> SW1 Flood -> SW2 Reflect (all coords multiples of 4)
R1_Y, R1_H = 104, 60
S_X, S_W = 24, 212
B1_X, B1_W = 328, 224
B2_X, B2_W = 644, 248

# Row 2: Decision Diamond (focal ACC) + L3 TTL comparison end oval (OK)
DM_CX, DM_CY = 440, 260
DM_RX, DM_RY = 112, 44
L3_X, L3_Y, L3_W, L3_H = 668, 232, 224, 56

# Row 3: Two BAD failure branches
R3_Y, R3_H = 368, 84
F1_X, F1_W = 24, 392
F2_X, F2_W = 480, 412

# Arrows drawn before shapes
# 1. Host A -> SW1
d.arrow([(S_X + S_W, R1_Y + 30), (B1_X - 4, R1_Y + 30)], INFO, "info", sw=1.5)
d.t((S_X + S_W + B1_X) // 2, R1_Y + 16, "1 eth1", 12, INFO, MONO)

# 2. SW1 -> SW2
d.arrow([(B1_X + B1_W, R1_Y + 30), (B2_X - 4, R1_Y + 30)], WARN, "warn", sw=1.5)
d.t((B1_X + B1_W + B2_X) // 2, R1_Y + 16, "2 복제", 13, WARN, KR)

# 3. SW2 -> Decision diamond (orthogonal down-left-down)
d.arrow(
    [
        (B2_X + B2_W // 2, R1_Y + R1_H),
        (B2_X + B2_W // 2, 192),
        (DM_CX, 192),
        (DM_CX, DM_CY - DM_RY - 4),
    ],
    WARN,
    "warn",
    sw=1.5,
)
d.t(604, 182, "3 이중 링크 재유입", 13, WARN, KR)

# Decision -> Right (Yes: L3 IP TTL=0 drop, dashed OK)
d.arrow([(DM_CX + DM_RX, DM_CY), (L3_X - 4, DM_CY)], OK, "ok", sw=1.4, dash="4 3")
d.t((DM_CX + DM_RX + L3_X) // 2, DM_CY - 12, "예 (L3 IP)", 12, OK, KR)

# Decision -> Down split to 4a and 4b (No: L2 no TTL, BAD)
SPLIT_Y = 336
d.line(DM_CX, DM_CY + DM_RY, DM_CX, SPLIT_Y, BAD, sw=1.6)
d.t(DM_CX + 12, 322, "아니오 (L2 TTL 없음)", 12, BAD, KR, "start")

# Split bus to 4a & 4b
d.arrow([(DM_CX, SPLIT_Y), (F1_X + F1_W // 2, SPLIT_Y), (F1_X + F1_W // 2, R3_Y - 4)], BAD, "bad", sw=1.6)
d.arrow([(DM_CX, SPLIT_Y), (F2_X + F2_W // 2, SPLIT_Y), (F2_X + F2_W // 2, R3_Y - 4)], BAD, "bad", sw=1.6)
d.t(F1_X + F1_W // 2 - 12, 356, "4a 증폭", 12, BAD, KR, "end")
d.t(F2_X + F2_W // 2 + 12, 356, "4b 오염", 12, BAD, KR, "start")

# Shapes
# Start oval (Host A)
d.oval(S_X, R1_Y, S_W, R1_H, INFO, op="14", sw=1.2)
d.t(S_X + S_W // 2, R1_Y + 24, "Host A (aa:01)", 13, INK, MONO, "middle", 600)
d.t(S_X + S_W // 2, R1_Y + 46, "DST ff:ff (ARP 1발)", 12, INFO, MONO)

# Step 1: SW1 Flood
d.tone(B1_X, R1_Y, B1_W, R1_H, INFO, r=6, op="12", sw=1.2)
d.t(B1_X + B1_W // 2, R1_Y + 24, "SW1 이중 링크 플러딩", 13, INK, KR, "middle", 600)
d.t(B1_X + B1_W // 2, R1_Y + 46, "eth2 · eth3 → SW2", 12, MUTED, MONO)

# Step 2: SW2 Reflect
d.tone(B2_X, R1_Y, B2_W, R1_H, WARN, r=6, op="14", sw=1.2)
d.t(B2_X + B2_W // 2, R1_Y + 24, "SW2 교차 역플러딩", 13, INK, KR, "middle", 600)
d.t(B2_X + B2_W // 2, R1_Y + 46, "eth3→eth2 · eth2→eth3", 12, WARN, MONO)

# Focal 1: Decision Diamond
d.diamond(DM_CX, DM_CY, DM_RX, DM_RY, ACC, op="14", sw=1.4)
d.t(DM_CX, DM_CY - 4, "TTL 필드?", 14, INK, KR, "middle", 600)
d.t(DM_CX, DM_CY + 18, "이더넷 헤더 검사", 12, ACC, KR)

# L3 End Oval (comparison)
d.oval(L3_X, L3_Y, L3_W, L3_H, OK, op="12", sw=1.2)
d.t(L3_X + L3_W // 2, L3_Y + 24, "TTL=0 폐기", 13, INK, KR, "middle", 600)
d.t(L3_X + L3_W // 2, L3_Y + 44, "L3 루프 자동 종료", 12, OK, KR)

# Failure 4a: Storm
d.tone(F1_X, R3_Y, F1_W, R3_H, BAD, r=6, op="14", sw=1.2)
d.t(F1_X + F1_W // 2, R3_Y + 26, "트래픽 · CPU 폭증", 14, INK, KR, "middle", 600)
d.t(F1_X + F1_W // 2, R3_Y + 50, "무한 복제 · 대역폭 포화", 13, BAD, KR)
d.t(F1_X + F1_W // 2, R3_Y + 72, "CPU · RX/TX 큐 고갈", 12, MUTED, KR)

# Failure 4b: FDB MAC Flapping
d.tone(F2_X, R3_Y, F2_W, R3_H, BAD, r=6, op="14", sw=1.2)
d.t(F2_X + F2_W // 2, R3_Y + 26, "FDB 오염 · MAC 플래핑", 14, INK, KR, "middle", 600)
d.t(F2_X + F2_W // 2, R3_Y + 50, "aa:01: eth1 → eth2 ↔ eth3", 12, BAD, MONO)
d.t(F2_X + F2_W // 2, R3_Y + 72, "정상 유니캐스트 단절", 12, MUTED, KR)

d.legend(
    476,
    [
        ("프레임 진입", INFO),
        ("루프 순환", WARN),
        ("TTL 분기", ACC),
        ("L3 폐기", OK),
        ("스톰·오염", BAD),
    ],
)

d.save("05-01.l2-loop-storm.svg")
