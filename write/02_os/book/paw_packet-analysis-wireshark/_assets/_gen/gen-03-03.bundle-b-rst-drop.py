# 03-03 §5 — 묶음 B 세 실패 시나리오(B4 닫힌 포트 · B5 SO_LINGER 0 · B6b OUTPUT DROP)의 클라이언트·서버 커널 대조.
# 타입 스펙: type-swimlane — 위 레인(클라이언트)과 아래 레인(서버 커널 · iptables) 두 가로 레인 위에
#           세 시나리오를 왼쪽부터 나란히 두고, 레인 경계를 건너는 세로 화살표로 패킷 전달과 차단을 보인다.
#           focal 은 B6b 의 OUTPUT --sport 8082 DROP 규칙 상자 한 곳이다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, WARN, BAD, INFO, MUTED, INK, RULE, KR, MONO

W, H = 920, 520
d = D(
    W, H,
    "PACKET ANALYSIS WITH WIRESHARK · 03-03 §5 BUNDLE B",
    "묶음 B · RST 와 방화벽 DROP 의 선 위 차이",
    "닫힌 포트(b4)는 0.24ms 만에 RST,ACK 가 돌아오고, SO_LINGER 0(b5)은 3-way 뒤 4.50ms 에 클라이언트가 RST,ACK 로 파기하며, "
    "OUTPUT --sport 8082 DROP(b6b)은 응답이 사라져 SYN 이 1초×5회 뒤 2·4·8·16초 간격으로 9회 재전송된다.",
    "위 레인이 클라이언트, 아래 레인이 서버 커널입니다 · B4·B5 는 즉각 RST, B6b 는 무응답 재전송",
)

# 레인 구획 및 가로 구분선
LANE1_Y, LANE2_Y = 152, 328
d.line(16, 296, W - 20, 296, RULE, 1.0)

# 좌측 레인 머리글 (12~13px)
d.t(16, 196, "클라이언트", 13, INK, KR, "start", 600)
d.t(16, 216, "tcp-client", 12, MUTED, MONO, "start")
d.t(16, 368, "서버 커널", 13, INK, KR, "start", 600)
d.t(16, 388, ":8082 · ipt", 12, MUTED, MONO, "start")

# 세 시나리오 기둥 경계 (세로 점선: 트랙 폭 252, 트랙 간격 20)
for vx in (368, 636):
    d.line(vx, 108, vx, 420, RULE, 0.8, "4 4")

# ── 트랙 1: B4 닫힌 포트 (x=108..360, w=252 = 112 + 28 + 112)
d.t(234, 128, "B4 · 닫힌 포트 (b4-no-listen)", 12, BAD, KR, "middle", 600)
d.tone(108, LANE1_Y, 112, 72, INFO, 6)
d.t(164, LANE1_Y + 24, "1 SYN 송신", 12, INFO, KR, "middle", 600)
d.t(164, LANE1_Y + 44, "f1 · 0.000s", 12, MUTED, MONO)
d.t(164, LANE1_Y + 62, "port 39302", 11, MUTED, MONO)

d.arrow([(164, LANE1_Y + 72), (164, LANE2_Y)], INFO, "info", 1.5)

d.tone(108, LANE2_Y, 252, 72, BAD, 6)
d.t(234, LANE2_Y + 26, "2 :8082 LISTEN 없음", 13, BAD, KR, "middle", 600)
d.t(234, LANE2_Y + 48, "TCP 커널 거절 · seq=0 · ack=SYN+1", 12, MUTED, KR)

d.arrow([(304, LANE2_Y), (304, LANE1_Y + 72)], BAD, "bad", 1.5)

d.tone(248, LANE1_Y, 112, 72, BAD, 6)
d.t(304, LANE1_Y + 24, "3 RST, ACK", 12, BAD, MONO, "middle", 600)
d.t(304, LANE1_Y + 44, "f2 · +0.24ms", 12, MUTED, MONO)
d.t(304, LANE1_Y + 62, "즉시 거절", 12, MUTED, KR)

# ── 트랙 2: B5 SO_LINGER 0 강제 중단 (x=376..628, w=252 = 112 + 28 + 112)
d.t(502, 128, "B5 · 강제 중단 (b5-abort)", 12, WARN, KR, "middle", 600)
d.tone(376, LANE1_Y, 112, 72, INFO, 6)
d.t(432, LANE1_Y + 24, "1 3-way", 12, INFO, MONO, "middle", 600)
d.t(432, LANE1_Y + 44, "f1~f3 · 0.23ms", 11, MUTED, MONO)
d.t(432, LANE1_Y + 62, "port 43148", 11, MUTED, MONO)

d.arrow([(432, LANE1_Y + 72), (432, LANE2_Y)], INFO, "info", 1.5)

d.tone(376, LANE2_Y, 112, 72, INFO, 6)
d.t(432, LANE2_Y + 26, "2 연결 수립", 12, INFO, KR, "middle", 600)
d.t(432, LANE2_Y + 46, "ESTABLISHED", 11, MUTED, MONO)
d.t(432, LANE2_Y + 62, "29B 전송 전", 12, MUTED, KR)

# 1 -> 3 화살표 (길이 28px >= 104/4=26px, short 회피)
d.arrow([(488, LANE1_Y + 36), (516, LANE1_Y + 36)], MUTED, "ar", 1.4)

d.tone(516, LANE1_Y, 112, 72, WARN, 6)
d.t(572, LANE1_Y + 24, "3 RST, ACK", 12, WARN, MONO, "middle", 600)
d.t(572, LANE1_Y + 44, "SO_LINGER 0", 11, MUTED, MONO)
d.t(572, LANE1_Y + 62, "f4 · 4.50ms", 11, MUTED, MONO)

d.arrow([(572, LANE1_Y + 72), (572, LANE2_Y)], BAD, "bad", 1.5)

d.tone(516, LANE2_Y, 112, 72, BAD, 6)
d.t(572, LANE2_Y + 24, "4 즉시 폐기", 12, BAD, KR, "middle", 600)
d.t(572, LANE2_Y + 44, "seq=1 · ack=1", 11, MUTED, MONO)
d.t(572, LANE2_Y + 62, "FIN·TW 없음", 12, MUTED, KR)

# ── 트랙 3: B6b OUTPUT DROP (x=644..896, w=252 = 112 + 28 + 112)
d.t(770, 128, "B6b · 응답 DROP (b6b-drop-reply)", 12, ACC, KR, "middle", 600)
d.tone(644, LANE1_Y, 112, 72, INFO, 6)
d.t(700, LANE1_Y + 24, "1 SYN 송신", 12, INFO, KR, "middle", 600)
d.t(700, LANE1_Y + 44, "f1 · 0x812b", 11, MUTED, MONO)
d.t(700, LANE1_Y + 62, "port 54174", 11, MUTED, MONO)

d.arrow([(700, LANE1_Y + 72), (700, LANE2_Y)], INFO, "info", 1.5)

# focal 1곳: OUTPUT --sport 8082 DROP
d.tone(644, LANE2_Y, 252, 72, ACC, 6, "14", 1.4)
d.t(770, LANE2_Y + 26, "2 OUTPUT --sport 8082 DROP", 12, ACC, MONO, "middle", 600)
d.t(770, LANE2_Y + 48, "서버 SYN, ACK 차단 · 응답 0장", 12, MUTED, KR)

# 차단된 응답 점선 + X 표시 (레인 경계 위 y=276 에서 멈춤, 길이 52px)
d.path(f"M 840 {LANE2_Y} L 840 276", BAD, 1.4, dash="4 3")
d.t(840, 266, "X 응답 소멸", 12, BAD, KR, "middle", 600)

# 1 -> 3 재전송 진입 (길이 28px)
d.arrow([(756, LANE1_Y + 36), (784, LANE1_Y + 36)], WARN, "warn", 1.4)

d.tone(784, LANE1_Y, 112, 72, WARN, 6)
d.t(840, LANE1_Y + 24, "3 SYN ×9", 12, WARN, MONO, "middle", 600)
d.t(840, LANE1_Y + 44, "1s×5 · 2~16s", 11, MUTED, MONO)
d.t(840, LANE1_Y + 62, "0x812c~8134", 11, MUTED, MONO)

# 하단 B6 대조 칩 목록 한 줄
d.t(108, 444, "B6 대조(b6-book-rule.pcap) · --dport 8082 매칭 0건 · 9프레임 정상 완료", 12, MUTED, KR, "start")

d.legend(468, [
    ("정상 송수신", INFO),
    ("RST·거절·소멸", BAD),
    ("중단·SYN 재전송", WARN),
    ("OUTPUT DROP 규칙", ACC),
])
d.save("03-03.bundle-b-rst-drop.svg")
