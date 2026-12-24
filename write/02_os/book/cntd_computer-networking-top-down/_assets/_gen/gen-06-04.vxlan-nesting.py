# 타입 스펙: type-nested — 원본 이더넷 프레임(FCS 제외)을 VXLAN·UDP 4789·IP 세 겹으로 감싸는 구조.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §6.5.2 Figure 6.30 · RFC 7348 §4.3 · §5
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, OK, WARN, KR, MONO

W, H = 960, 560
d = D(W, H, "SECTION 6.5.2 · VXLAN",
      "이더넷 프레임을 UDP 4789에 담아 IP로 나릅니다",
      "서니베일 호스트 A가 보낸 원본 이더넷 프레임(FCS 제외)이 VTEP x에서 2·3단계로 감싸져 IP 망(4)을 건너 VTEP y(5)에서 복원된다.",
      "번호 1~5는 본문 다섯 단계와 대응합니다. VTEP x가 안쪽부터 2→3 순으로 감싸 총 50B 오버헤드가 붙습니다.")

# Top topology row (y=108..224, h=116)
# Left: Sunnyvale Ethernet + VTEP x (steps 1 -> 2, 3)
d.box(28, 108, 240, 116, PAPER2, OK, 1.3, 7)
d.o.append(f'<circle cx="48" cy="128" r="12" fill="{OK}" stroke="none"/>')
d.t(48, 132, "1", 11, PAPER, MONO, "middle", 600)
d.t(68, 133, "서니베일 이더넷", 13, OK, KR, "start", 600)
d.t(148, 162, "시작: 호스트 A 송신", 13, INK, KR, "middle", 600)
d.t(148, 186, "목적지 MAC = 호스트 B", 13, MUTED, KR, "middle")
d.t(148, 210, "VTEP x (단계 2·3 캡슐화)", 13, OK, KR, "middle", 600)

# Center: Underlay IP network (step 4)
d.tone(316, 108, 328, 116, INFO, 7, "10", 1.2)
d.o.append(f'<circle cx="336" cy="128" r="12" fill="{INFO}" stroke="none"/>')
d.t(336, 132, "4", 11, PAPER, MONO, "middle", 600)
d.t(356, 133, "언더레이 IP 망 전달", 13, INFO, KR, "start", 600)
d.t(480, 166, "목적지 IP = VTEP y", 13, INK, KR, "middle", 600)
d.t(480, 194, "내부 이더넷 프레임 미인식", 13, MUTED, KR, "middle")

# Right: Bangalore Ethernet + VTEP y (step 5)
d.box(692, 108, 240, 116, PAPER2, OK, 1.3, 7)
d.o.append(f'<circle cx="712" cy="128" r="12" fill="{OK}" stroke="none"/>')
d.t(712, 132, "5", 11, PAPER, MONO, "middle", 600)
d.t(732, 133, "방갈로르 이더넷", 13, OK, KR, "start", 600)
d.t(812, 162, "호스트 B 원본 수신", 13, INK, KR, "middle", 600)
d.t(812, 186, "원래 MAC 그대로 복원", 13, MUTED, KR, "middle")
d.t(812, 210, "VTEP y (역캡슐화)", 13, OK, KR, "middle", 600)

# Top horizontal arrows
d.path("M 268 166 L 312 166", OK, 1.5, m="ok")
d.path("M 644 166 L 688 166", OK, 1.5, m="ok")

# Dashed orthogonal zoom connector from VTEP x bottom (148, 224) down to nested packet (148, 260)
d.path("M 148 224 L 148 260", OK, 1.4, m="ok", dash="5 4")
d.t(164, 248, "VTEP x 캡슐화 전개 (안쪽 2 → 바깥 3)", 13, OK, KR, "start", 600)

# Nested 3-layer packet (y=264..468, h=204)
# Layer 1 (Outer IP — step 3)
d.tone(28, 264, 904, 204, INFO, 7, "0E", 1.2)
d.o.append(f'<circle cx="52" cy="288" r="12" fill="{INFO}" stroke="none"/>')
d.t(52, 292, "3", 11, PAPER, MONO, "middle", 600)
d.t(72, 293, "외부 IPv4 헤더 (20B) · 목적지 IP = VTEP y", 13, INFO, KR, "start", 600)

# Layer 2 (Outer UDP 4789 + VXLAN 8B — step 2)
d.tone(68, 312, 824, 140, WARN, 7, "10", 1.2)
d.o.append(f'<circle cx="92" cy="336" r="12" fill="{WARN}" stroke="none"/>')
d.t(92, 340, "2", 11, PAPER, MONO, "middle", 600)
d.t(112, 341, "외부 UDP (8B · 포트 4789) + VXLAN 헤더 (8B · 24비트 VNI)", 13, WARN, KR, "start", 600)

# Layer 3 (Inner Original Ethernet Frame without FCS — split into 14B header + payload, focal ACC)
d.tone(108, 360, 744, 76, ACC, 7, "18", 1.6)
d.t(124, 384, "원본 이더넷 프레임 (FCS 4B 제외 · 오버헤드 합 20+8+8+14 = 50B)", 13, ACC, KR, "start", 600)
d.box(124, 396, 280, 28, PAPER, ACC, 1.0, 4)
d.t(264, 415, "내부 이더넷 헤더 (14B · MAC A→B)", 12, INK, KR, "middle", 600)
d.box(412, 396, 424, 28, PAPER2, RULE, 1.0, 4)
d.t(624, 415, "내부 IP 패킷 · 페이로드 (최대 1,500B)", 12, MUTED, KR, "middle")

# Compact comparison line
d.t(28, 492, "VNI 24b(1,600만) vs VLAN 12b(가용 4,094)", 13, MUTED, KR, "start")

d.legend(508, [("원본 프레임 (내부 14B 포함)", ACC), ("외부 IP (언더레이)", INFO), ("외부 UDP · VXLAN", WARN), ("양 끝 이더넷 · VTEP", OK)])

out = pathlib.Path(__file__).resolve().parent.parent / "06-04.vxlan-nesting.svg"
d.save(out)
print("→", out)
