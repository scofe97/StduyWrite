# 03-01.userns-uid-map — 기본 설정과 userns-remap 의 UID 매핑 대조
# 본문 요구: 기본 설정(uid_map: 0 0 4294967295 → 컨테이너 UID 0 = 호스트 UID 0) vs
#           userns-remap(uid_map: 0 100000 65536 → 컨테이너 UID 0 = 호스트 비특권 UID 100000) 대조
# 타입 스펙: type-architecture-delta.md — Before(기본 설정) · Changes(uid_map 변경 원장) · After(userns-remap)
#           3패널을 전역 좌표(transform 미사용)로 동기화 대조한다. focal 은 uid_map 규칙 변경.
import sys
sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER2, KR, MONO

W, H = 1000, 640
d = D(W, H, "ARCHITECTURE DELTA · USERNS UID MAP",
      "기본 설정과 userns-remap 의 UID 매핑 대조",
      "기본 설정에서는 uid_map 이 0 0 4294967295 로 컨테이너 UID 0 이 호스트 UID 0(root)에 직결되지만, "
      "userns-remap 을 켜면 0 100000 65536 으로 컨테이너 UID 0 이 호스트 비특권 UID 100000 에 대응된다.",
      lead="같은 컨테이너 안 UID 0(root)이라도 uid_map 설정에 따라 호스트 커널이 보는 권한이 갈린다")

# 3패널 좌표 (20 + 296 + 16 + 336 + 16 + 296 + 20 = 1000)
LX, PW = 20, 296
MX, MW = 332, 336
RX = 684

HDR_Y, HDR_H = 96, 36
BODY_Y, BODY_H = 140, 432

for px, pw, title, col in (
    (LX, PW, "BEFORE · 기본 설정", BAD),
    (MX, MW, "CHANGES · userns-remap", INK),
    (RX, PW, "AFTER · userns-remap 적용", OK),
):
    d.box(px, HDR_Y, pw, HDR_H, PAPER2, RULE, 1.0, 6)
    d.t(px + pw // 2, HDR_Y + 23, ddx.fit(title, 13, pw - 12, title), 13, col, KR, "middle", 600)

for px, pw in ((LX, PW), (MX, MW), (RX, PW)):
    d.box(px, BODY_Y, pw, BODY_H, "#ffffff04", RULE, 1.0, 8)

# 동기화 Tier Y 좌표
Y1, H1 = 156, 96    # Tier 1: 컨테이너 안 프로세스 (양쪽 동일)
Y2, H2 = 288, 104   # Tier 2: /proc/self/uid_map 매핑 테이블
Y3, H3 = 428, 124   # Tier 3: 호스트 커널 관점 권한 · 탈출 결과
IN_W = PW - 24      # 272

bx_mid = LX + PW // 2
ax_mid = RX + PW // 2

# 화살표 (노드보다 먼저 그림, 수직 직각)
d.arrow([(bx_mid, Y1 + H1), (bx_mid, Y2 - 4)], BAD, "bad", 1.4, "5 4")
d.arrow([(bx_mid, Y2 + H2), (bx_mid, Y3 - 4)], BAD, "bad", 1.4, "5 4")
d.arrow([(ax_mid, Y1 + H1), (ax_mid, Y2 - 4)], OK, "ok", 1.5)
d.arrow([(ax_mid, Y2 + H2), (ax_mid, Y3 - 4)], OK, "ok", 1.5)

# ── BEFORE 패널 (기본 설정) ──────────────────────────────────────────────────
d.box(LX + 12, Y1, IN_W, H1, PAPER2, RULE, 1.0, 6)
d.t(bx_mid, Y1 + 28, "컨테이너 안 프로세스", 13, INK, KR, "middle", 600)
d.t(bx_mid, Y1 + 54, "UID 0 (root)", 12, MUTED, MONO, "middle", 600)
d.t(bx_mid, Y1 + 78, "안에서는 관리자 권한", 13, MUTED, KR)

d.o.append(
    f'<rect x="{LX+12}" y="{Y2}" width="{IN_W}" height="{H2}" rx="6" '
    f'fill="{BAD}12" stroke="{BAD}" stroke-width="1.2" stroke-dasharray="5 4"/>'
)
d.t(bx_mid, Y2 + 28, "− 기본 uid_map (미격리)", 13, BAD, KR, "middle", 600)
d.t(bx_mid, Y2 + 56, "0 0 4294967295", 13, INK, MONO, "middle", 600)
d.t(bx_mid, Y2 + 84, "안 0 → 밖 0 (전 범위 직결)", 13, MUTED, KR)

d.tone(LX + 12, Y3, IN_W, H3, BAD, 6, "12", 1.2)
d.t(bx_mid, Y3 + 30, "호스트 UID 0 (실제 root)", 13, BAD, KR, "middle", 600)
d.t(bx_mid, Y3 + 60, "탈출 시 호스트 root 권한", 13, INK, KR)
d.t(bx_mid, Y3 + 92, "별도 방어: cap·seccomp·LSM", 13, MUTED, KR)

# ── AFTER 패널 (userns-remap) ────────────────────────────────────────────────
d.box(RX + 12, Y1, IN_W, H1, PAPER2, RULE, 1.0, 6)
d.t(ax_mid, Y1 + 28, "컨테이너 안 프로세스", 13, INK, KR, "middle", 600)
d.t(ax_mid, Y1 + 54, "UID 0 (root)", 12, MUTED, MONO, "middle", 600)
d.t(ax_mid, Y1 + 78, "안에서는 동일하게 root", 13, MUTED, KR)

d.tone(RX + 12, Y2, IN_W, H2, OK, 6, "12", 1.2)
d.t(ax_mid, Y2 + 28, "+ userns-remap uid_map", 13, OK, KR, "middle", 600)
d.t(ax_mid, Y2 + 56, "0 100000 65536", 13, INK, MONO, "middle", 600)
d.t(ax_mid, Y2 + 84, "안 0 → 밖 100000 (대역 이동)", 13, MUTED, KR)

d.tone(RX + 12, Y3, IN_W, H3, OK, 6, "12", 1.2)
d.t(ax_mid, Y3 + 30, "호스트 UID 100000 (비특권)", 13, OK, KR, "middle", 600)
d.t(ax_mid, Y3 + 60, "탈출해도 일반 사용자 권한", 13, INK, KR)
d.t(ax_mid, Y3 + 92, "호스트 파일·시스템 보호", 13, MUTED, KR)

# ── CENTER 패널: 변화 원장 ───────────────────────────────────────────────────
CX = MX + 12
CW = MW - 24   # 312
CM = CX + CW // 2

ENTRIES = [
    ("CHANGED · uid_map 규칙", "0 0 4294967295 → 0 100000 65536", "컨테이너 0번을 비특권 대역 이동", ACC, 156, 116, True),
    ("ADDED · user namespace", "Docker userns-remap 활성화", "컨테이너 root = 호스트 UID 100000", OK, 288, 120, False),
    ("NOTE · 기본 설정 보완 방어", "기본값은 매핑 미적용(0 → 0)", "cap · seccomp · LSM · jail 적용", WARN, 424, 128, False),
]

for head, sub1, sub2, col, ey, eh, focal in ENTRIES:
    d.tone(CX, ey, CW, eh, col, 6, "18" if focal else "10", 1.5 if focal else 1.1)
    d.t(CM, ey + 30, ddx.fit(head, 13, CW - 14, head), 13, col, KR, "middle", 600)
    sub1_mono = all(ord(ch) < 128 or ch in "→" for ch in sub1)
    d.t(CM, ey + 64, ddx.fit(sub1, 11.5 if sub1_mono else 13, CW - 14, sub1),
        11.5 if sub1_mono else 13, INK, MONO if sub1_mono else KR)
    d.t(CM, ey + 96, ddx.fit(sub2, 13, CW - 14, sub2), 13, MUTED, KR)

d.legend(588, [("기본 직결 · 위험", BAD), ("uid_map 변경 (focal)", ACC), ("기본 보완 방어", WARN), ("비특권 격리 완료", OK)])
d.save("03-01.userns-uid-map.svg")
print("ok userns-uid-map")
