# 타입 스펙: type-dp-security-matrix — 물리 스위치 16개 포트의 VLAN 소속 배정 격자.
#   축약: 역할×대상 권한 격자가 아니라 포트×VLAN 배정 격자다. 각 포트의 브로드캐스트 도메인 소속을 칸으로 읽는다.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §6.4.4 Figure 6.25 · Figure 6.26 —
#   16포트 스위치, 포트 2~8 EE(전기공학) VLAN, 포트 9~15 CS(컴퓨터과학) VLAN, 포트 1·16 미배정
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, OK, KR, MONO

W, H = 960, 444
d = D(W, H, "SECTION 6.4.4 · PORT-BASED VLANS",
      "포트를 그룹으로 나눠 브로드캐스트 도메인을 가릅니다",
      "물리 스위치 한 대의 16개 포트를 EE(전기공학)와 CS(컴퓨터과학) VLAN으로 분할하고, 포트 8은 배선 없이 설정으로 이동한다.",
      "트렁킹과 802.1Q 4바이트 태그는 아래 별도 도식에서 다룹니다.")

PX, PY, STEP, CW, PH = 32, 128, 56, 52, 64
d.t(32, 112, "물리 스위치 1대 · 포트 16개 (포트-VLAN 매핑 표)", 13, SOFT, KR, "start", 600)

for i in range(16):
    p = i + 1
    x = PX + i * STEP
    if p == 8:
        c, tag, op, sw = ACC, "EE→CS", "20", 1.6
    elif 2 <= p <= 7:
        c, tag, op, sw = INFO, "EE", "14", 1.2
    elif 9 <= p <= 15:
        c, tag, op, sw = OK, "CS", "14", 1.2
    else:
        c, tag, op, sw = MUTED, "미배정", "10", 0.9
    d.tone(x, PY, CW, PH, c, 4, op, sw)
    d.t(x + CW // 2, PY + 24, str(p), 13, c, MONO, "middle", 600)
    d.t(x + CW // 2, PY + 48, tag, 12 if p in (1, 8, 16) else 13, c, MONO if tag in ("EE", "CS", "EE→CS") else KR, "middle", 600 if p == 8 else 400)

# Group brackets (y=208, text at y=232 — 24px below line)
d.line(PX + STEP, 208, PX + 7 * STEP + CW, 208, INFO, 1.5)
d.t(PX + 4.5 * STEP - 2, 232, "EE(전기공학) VLAN · 포트 2~8", 13, INFO, KR, "middle", 600)

d.line(PX + 8 * STEP, 208, PX + 14 * STEP + CW, 208, OK, 1.5)
d.t(PX + 11.5 * STEP - 2, 232, "CS(컴퓨터과학) VLAN · 포트 9~15", 13, OK, KR, "middle", 600)

# 3 benefit cards (y=260..364, h=104)
CARDS = [
    (32, "1 · 트래픽 격리", "브로드캐스트 · 플러딩을", "같은 VLAN 안에 가둠", INFO),
    (336, "2 · 스위치 낭비 해소", "물리 스위치 1대로", "여러 부서 LAN 수용", OK),
    (640, "3 · 배선 없는 이동", "포트 8을 EE → CS로", "설정 한 줄로 변경", ACC),
]
for x, head, l1, l2, c in CARDS:
    d.tone(x, 260, 288, 104, c, 6, "12", 1.2)
    d.t(x + 16, 288, head, 13, c, KR, "start", 600)
    d.line(x + 16, 300, x + 272, 300, RULE, 0.8)
    d.t(x + 16, 326, l1, 13, INK, KR, "start")
    d.t(x + 16, 348, l2, 13, MUTED, KR, "start")

d.legend(392, [("EE(전기공학) VLAN", INFO), ("CS(컴퓨터과학) VLAN", OK), ("이동 전 EE → CS (포트 8)", ACC), ("미배정 포트", MUTED)])

out = pathlib.Path(__file__).resolve().parent.parent / "06-04.vlan-ports.svg"
d.save(out)
print("→", out)
