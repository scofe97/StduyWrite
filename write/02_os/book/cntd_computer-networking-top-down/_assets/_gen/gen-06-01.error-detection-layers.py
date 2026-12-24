# 타입 스펙: type-layers — 위아래로 쌓인 프로토콜 계층별 오류 검출 범위·구현 위치와 라우터 메모리 틈 비교.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §6.2.2–§6.2.3 · 03-01 §6 홉별 재계산과 라우터 메모리 틈
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER2, INK, MUTED, RULE, ACC, INFO, WARN, BAD, KR, MONO

W, H = 940, 512
d = D(W, H, "SECTION 6.2 · ERROR DETECTION ACROSS LAYERS",
      "계층별 오류 검출 범위와 라우터 메모리 틈",
      "링크 CRC는 프레임 전체를 덮지만 한 링크만 유효하고, 라우터 메모리에서 생긴 오류는 새 CRC로 봉인되므로 종단 간 체크섬이 함께 필요하다.",
      lead="링크 CRC(한 링크·NIC) vs IPv4 헤더(L3 홉별) vs TCP·UDP 체크섬(종단 간·OS, NIC 오프로드)")

# 열 머리
d.t(92, 102, "계층", 13, MUTED, KR, "start", 600)
d.t(284, 102, "검출 기법", 13, MUTED, KR, "start", 600)
d.t(452, 102, "실행 위치", 13, MUTED, KR, "start", 600)
d.t(896, 102, "보호 범위 · 유효 구간", 13, MUTED, KR, "end", 600)

LX, LW, LH = 24, 892, 68
LAYERS = [
    ("L4", "트랜스포트 (TCP·UDP)", "16비트 체크섬", "OS SW (NIC 오프로드)",
     "세그먼트+의사헤더 · 종단 1회", INFO, False),
    ("L3", "네트워크 (IPv4)", "16비트 헤더 체크섬", "라우터 · 호스트",
     "IPv4 헤더만(IPv6 없음) · L3 홉별", WARN, False),
    ("L2", "링크 (이더넷·WiFi)", "32비트 CRC (FCS)", "NIC 전용 하드웨어",
     "프레임 전체 · 한 링크만 유효", ACC, True),
]

for i, (idx, name, tech, loc, scope, c, focal) in enumerate(LAYERS):
    y = 114 + i * (LH + 12)
    d.tone(LX, y, LW, LH, c, 6, "18" if focal else "12", 1.5 if focal else 1.1)
    d.t(LX + 28, y + 40, idx, 12, c, MONO, "middle", 600)
    d.t(92, y + 40, name, 14, INK, KR, "start", 600)
    d.t(284, y + 40, tech, 13, c, KR, "start", 600)
    d.t(452, y + 40, loc, 13, INK, KR, "start")
    d.t(896, y + 40, scope, 13, MUTED, KR, "end")

d.line(24, 362, 916, 362, RULE, 0.8)
d.t(24, 386, "링크 경계 CRC 재계산이 남기는 라우터 메모리 틈", 13, BAD, KR, "start", 600)

GY, GH = 398, 56
# 1. 들어온 링크 · 수신 NIC
d.tone(24, GY, 252, GH, ACC, 6, "12", 1.2)
d.t(150, GY + 24, "들어온 링크 · 수신 NIC", 13, ACC, KR, "middle", 600)
d.t(150, GY + 44, "들어온 CRC 검증 통과", 13, MUTED, KR)

d.arrow([(280, GY + 28), (332, GY + 28)], MUTED, "ar", 1.4)

# 2. 라우터 메모리 틈
d.tone(336, GY, 268, GH, BAD, 6, "18", 1.5)
d.t(470, GY + 24, "라우터 메모리 대기 (틈)", 13, BAD, KR, "middle", 600)
d.t(470, GY + 44, "비트 손상 시 링크 계층 무보호", 13, INK, KR)

d.arrow([(608, GY + 28), (660, GY + 28)], MUTED, "ar", 1.4)

# 3. 나가는 링크 · 송신 NIC
d.tone(664, GY, 252, GH, ACC, 6, "12", 1.2)
d.t(790, GY + 24, "나가는 링크 · 송신 NIC", 13, ACC, KR, "middle", 600)
d.t(790, GY + 44, "깨진 값 위에 새 CRC 봉인", 13, MUTED, KR)

d.legend(468, [
    ("링크 CRC (한 링크)", ACC),
    ("종단 체크섬 (TCP·UDP)", INFO),
    ("IPv4 헤더 체크섬", WARN),
    ("라우터 메모리 틈", BAD),
])

out = pathlib.Path(__file__).resolve().parent.parent / "06-01.error-detection-layers.svg"
d.save(out)
print("→", out)
