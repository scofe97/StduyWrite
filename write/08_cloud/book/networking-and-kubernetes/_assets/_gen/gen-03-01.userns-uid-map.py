# 03-01.userns-uid-map — 기본 설정과 userns-remap 의 UID 매핑 대조
# 본문 요구: 기본 설정(uid_map: 0 0 4294967295, 1:1 항등 매핑·리매핑 꺼짐 → 컨테이너 UID 0 = 호스트 UID 0) vs
#           userns-remap(예: 0 100000 65536, /etc/subuid 의존 → 컨테이너 UID 0 = 호스트 비특권 UID 100000,
#           호스트 root 파일 보호·공유 커널 CVE 별도·마운트 시 EACCES 주의) 대조
# 타입 스펙: type-architecture-delta.md — Before(기본 비활성) · Changes(uid_map 매핑 원장, ADDED 미사용) ·
#           After(userns-remap) 3패널을 전역 좌표(transform 미사용)로 동기화 대조한다. focal 은 uid_map 규칙 변경.
import sys
sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER2, KR, MONO

W, H = 1000, 668
d = D(W, H, "ARCHITECTURE DELTA · USERNS UID MAP",
      "기본 설정과 userns-remap 의 UID 매핑 대조",
      "기본 설정은 1:1 항등 매핑(0 0 4294967295)으로 컨테이너 UID 0 이 호스트 root 에 직결되고 capabilities·seccomp·LSM·jail 로 보완한다. "
      "userns-remap 은 /etc/subuid 에 따라 예: 0 100000 65536 으로 매핑해 호스트 root 파일을 보호하되 공유 커널 CVE 는 별도이며 마운트 시 EACCES 주의가 필요하다.",
      lead="같은 컨테이너 UID 0(root)도 uid_map 설정에 따라 호스트 권한과 마운트 호환성이 갈린다")

# 3패널 좌표 (20 + 288 + 16 + 352 + 16 + 288 + 20 = 1000, 전부 4px 배수)
LX, PW = 20, 288
MX, MW = 324, 352
RX = 692

HDR_Y, HDR_H = 96, 36
BODY_Y, BODY_H = 140, 452

for px, pw, title, col in (
    (LX, PW, "BEFORE · 기본 설정", BAD),
    (MX, MW, "CHANGES · userns-remap", INK),
    (RX, PW, "AFTER · userns-remap", OK),
):
    d.box(px, HDR_Y, pw, HDR_H, PAPER2, RULE, 1.0, 6)
    d.t(px + pw // 2, HDR_Y + 23, ddx.fit(title, 13, pw - 12, title), 13, col, KR, "middle", 600)

for px, pw in ((LX, PW), (MX, MW), (RX, PW)):
    d.box(px, BODY_Y, pw, BODY_H, "#ffffff04", RULE, 1.0, 8)

# 동기화 Tier Y 좌표 (4px 배수)
Y1, H1 = 156, 96    # Tier 1: 컨테이너 안 프로세스 (양쪽 동일)
Y2, H2 = 292, 112   # Tier 2: /proc/self/uid_map 매핑 테이블
Y3, H3 = 444, 132   # Tier 3: 호스트 커널 관점 권한 · 보호 범위
IN_W = PW - 24      # 272

bx_mid = LX + PW // 2
ax_mid = RX + PW // 2

# 화살표 (노드보다 먼저 그림, 수직 직각)
d.arrow([(bx_mid, Y1 + H1), (bx_mid, Y2 - 4)], BAD, "bad", 1.4, "5 4")
d.arrow([(bx_mid, Y2 + H2), (bx_mid, Y3 - 4)], BAD, "bad", 1.4, "5 4")
d.arrow([(ax_mid, Y1 + H1), (ax_mid, Y2 - 4)], OK, "ok", 1.5)
d.arrow([(ax_mid, Y2 + H2), (ax_mid, Y3 - 4)], OK, "ok", 1.5)

# ── BEFORE 패널 (기본 설정 · 리매핑 꺼짐) ────────────────────────────────────
d.box(LX + 12, Y1, IN_W, H1, PAPER2, RULE, 1.0, 6)
d.t(bx_mid, Y1 + 28, "컨테이너 프로세스", 13, INK, KR, "middle", 600)
d.t(bx_mid, Y1 + 54, "UID 0 (root)", 12, MUTED, MONO, "middle", 600)
d.t(bx_mid, Y1 + 78, "안에서는 root", 13, MUTED, KR)

d.o.append(
    f'<rect x="{LX+12}" y="{Y2}" width="{IN_W}" height="{H2}" rx="6" '
    f'fill="{BAD}12" stroke="{BAD}" stroke-width="1.2" stroke-dasharray="5 4"/>'
)
d.t(bx_mid, Y2 + 28, "− 기본 uid_map (1:1 항등)", 13, BAD, KR, "middle", 600)
d.t(bx_mid, Y2 + 58, "0 0 4294967295", 13, INK, MONO, "middle", 600)
d.t(bx_mid, Y2 + 90, "안 0 → 밖 0 (리매핑 꺼짐)", 13, MUTED, KR)

d.tone(LX + 12, Y3, IN_W, H3, BAD, 6, "12", 1.2)
d.t(bx_mid, Y3 + 30, "호스트 UID 0 (실제 root)", 13, BAD, KR, "middle", 600)
d.t(bx_mid, Y3 + 64, "탈출 시 호스트 root 직결", 13, INK, KR)
d.t(bx_mid, Y3 + 100, ddx.fit("capabilities·seccomp·LSM·jail", 11, IN_W - 12, "before-def"), 11, MUTED, MONO)

# ── AFTER 패널 (userns-remap 적용) ───────────────────────────────────────────
d.box(RX + 12, Y1, IN_W, H1, PAPER2, RULE, 1.0, 6)
d.t(ax_mid, Y1 + 28, "컨테이너 프로세스", 13, INK, KR, "middle", 600)
d.t(ax_mid, Y1 + 54, "UID 0 (root)", 12, MUTED, MONO, "middle", 600)
d.t(ax_mid, Y1 + 78, "안에서도 root", 13, MUTED, KR)

d.tone(RX + 12, Y2, IN_W, H2, OK, 6, "12", 1.2)
d.t(ax_mid, Y2 + 28, ddx.fit("Δ uid_map (/etc/subuid)", 13, IN_W - 12, "after-uid-hdr"), 13, OK, KR, "middle", 600)
d.t(ax_mid, Y2 + 58, ddx.fit("예: 0 100000 65536", 13, IN_W - 12, "after-uid-val"), 13, INK, KR, "middle", 600)
d.t(ax_mid, Y2 + 90, ddx.fit("안 0 → 밖 100000 (65536개)", 13, IN_W - 12, "after-uid-sub"), 13, MUTED, KR)

d.tone(RX + 12, Y3, IN_W, H3, OK, 6, "12", 1.2)
d.t(ax_mid, Y3 + 30, "호스트 UID 100000 (비특권)", 13, OK, KR, "middle", 600)
d.t(ax_mid, Y3 + 64, "호스트 root 파일 보호", 13, INK, KR)
d.t(ax_mid, Y3 + 100, ddx.fit("커널 CVE 별도 · EACCES 주의", 13, IN_W - 12, "after-limit"), 13, MUTED, KR)

# ── CENTER 패널: 변화 원장 (ADDED 금지, CHANGED·NOTE 사용) ───────────────────
CX = MX + 12
CW = MW - 24   # 312
CM = CX + CW // 2

# 카드 1 (focal): uid_map 규칙 변경 + 3자리 라벨
C1Y, C1H = 156, 136
d.tone(CX, C1Y, CW, C1H, ACC, 6, "18", 1.5)
d.t(CM, C1Y + 28, ddx.fit("CHANGED · uid_map 규칙", 13, CW - 14, "c1-h"), 13, ACC, KR, "middle", 600)
d.t(CM, C1Y + 62, ddx.fit("0 0 4294967295 → 예: 0 100000 65536", 13, CW - 14, "c1-v"), 13, INK, KR, "middle", 600)
d.t(CM, C1Y + 96, ddx.fit("컨테이너 시작 ID·호스트 시작 ID·개수(범위)", 13, CW - 14, "c1-pos"), 13, MUTED, KR)
d.t(CM, C1Y + 122, "/proc/self/uid_map", 11, SOFT, MONO)

# 카드 2: 새 userns 매핑 및 방어 한계
C2Y, C2H = 308, 124
d.tone(CX, C2Y, CW, C2H, OK, 6, "10", 1.1)
d.t(CM, C2Y + 30, ddx.fit("CHANGED · 새 userns 매핑", 13, CW - 14, "c2-h"), 13, OK, KR, "middle", 600)
d.t(CM, C2Y + 66, ddx.fit("userns-remap (/etc/subuid)", 11.5, CW - 14, "c2-v"), 11.5, INK, MONO)
d.t(CM, C2Y + 100, ddx.fit("호스트 root 보호 · 커널 CVE 별도", 13, CW - 14, "c2-s"), 13, MUTED, KR)

# 카드 3: 기본 보완 방어 및 마운트 호환성 트레이드오프
C3Y, C3H = 448, 128
d.tone(CX, C3Y, CW, C3H, WARN, 6, "10", 1.1)
d.t(CM, C3Y + 30, ddx.fit("NOTE · 기본 방어 · 호환성", 13, CW - 14, "c3-h"), 13, WARN, KR, "middle", 600)
d.t(CM, C3Y + 66, ddx.fit("capabilities · seccomp · LSM · jail", 11.5, CW - 14, "c3-v"), 11.5, INK, MONO)
d.t(CM, C3Y + 102, ddx.fit("마운트 시 EACCES 주의", 13, CW - 14, "c3-s"), 13, MUTED, KR)

d.legend(612, [
    ("기본 직결 · 위험", BAD),
    ("uid_map 변경 (focal)", ACC),
    ("보완 방어 · 호환", WARN),
    ("비특권 매핑 적용", OK),
])
d.save("03-01.userns-uid-map.svg")
print("ok userns-uid-map")
