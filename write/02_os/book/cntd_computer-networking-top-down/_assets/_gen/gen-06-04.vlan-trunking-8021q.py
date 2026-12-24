# 타입 스펙: type-architecture — 두 VLAN 스위치를 잇는 트렁크 링크 1선의 태그 부착·제거 흐름과 802.1Q 4바이트 구조.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §6.4.4 Figure 6.27 · Figure 6.28 · RFC 2674
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, INFO, OK, WARN, KR, MONO

W, H = 960, 552
d = D(W, H, "SECTION 6.4.4 · VLAN TRUNKING AND 802.1Q TAG",
      "트렁크 1선과 802.1Q 4바이트 태그 구조",
      "두 스위치 사이 트렁크 포트에서 4바이트 802.1Q 태그를 붙이고 떼는 4단계와 출발지 MAC~EtherType 사이 비트 배치다.",
      "번호 1~4는 본문 트렁킹 흐름과 대응합니다. 12비트 VID 중 0과 4,095는 예약되어 4,094개를 씁니다.")

# Top flow: Host -> Switch A -> Trunk Link -> Switch B -> Dest Port
# Start Host (x=28, y=132, w=128, h=76)
d.tone(28, 132, 128, 76, INFO, 6, "12", 1.2)
d.t(92, 156, "시작: EE 호스트", 13, INFO, KR, "middle", 600)
d.t(92, 178, "원본 프레임", 13, INK, KR, "middle")
d.t(92, 198, "(태그 없음)", 13, MUTED, KR, "middle")

# Arrow 1 (x=156..244, span 88px — plenty of room for "액세스 포트")
d.path("M 156 170 L 240 170", INFO, 1.4, m="info")
d.o.append(f'<circle cx="198" cy="144" r="12" fill="{INFO}" stroke="none"/>')
d.t(198, 148, "1", 11, PAPER, MONO, "middle", 600)
d.t(198, 194, "액세스 포트", 12, INFO, KR, "middle")

# Switch A (x=244, y=120, w=160, h=100)
d.box(244, 120, 160, 100, PAPER2, INFO, 1.3, 6)
d.o.append(f'<circle cx="266" cy="142" r="12" fill="{ACC}" stroke="none"/>')
d.t(266, 146, "2", 11, PAPER, MONO, "middle", 600)
d.t(286, 146, "스위치 A", 13, INK, KR, "start", 600)
d.t(324, 174, "4B 태그 부착", 13, ACC, KR, "middle", 600)
d.t(324, 198, "VID = EE 삽입", 12, MUTED, MONO, "middle")

# Trunk Link Arrow 3 (x=404 -> 556, y=170)
d.path("M 404 170 L 552 170", ACC, 2.0, m="acc")
d.o.append(f'<circle cx="480" cy="144" r="12" fill="{ACC}" stroke="none"/>')
d.t(480, 148, "3", 11, PAPER, MONO, "middle", 600)
d.t(480, 120, "트렁크 링크 1선", 13, ACC, KR, "middle", 600)
d.t(480, 196, "EE · CS 공용", 13, INK, KR, "middle")
d.t(480, 216, "(허용 목록 적용)", 13, MUTED, KR, "middle")

# Switch B (x=556, y=120, w=160, h=100)
d.box(556, 120, 160, 100, PAPER2, OK, 1.3, 6)
d.o.append(f'<circle cx="578" cy="142" r="12" fill="{OK}" stroke="none"/>')
d.t(578, 146, "4", 11, PAPER, MONO, "middle", 600)
d.t(598, 146, "스위치 B", 13, INK, KR, "start", 600)
d.t(636, 174, "VID 판별 · 제거", 13, OK, KR, "middle", 600)
d.t(636, 198, "원본 프레임 복원", 13, MUTED, KR, "middle")

# Arrow to Dest (x=716..800, span 84px)
d.path("M 716 170 L 796 170", OK, 1.4, m="ok")
d.t(758, 194, "EE 액세스", 12, OK, KR, "middle")

# Dest Host (x=804, y=132, w=128, h=76)
d.tone(804, 132, 128, 76, OK, 6, "12", 1.2)
d.t(868, 156, "EE 호스트", 13, OK, KR, "middle", 600)
d.t(868, 178, "원본 수신", 13, INK, KR, "middle")
d.t(868, 198, "(태그 제거됨)", 13, MUTED, KR, "middle")

# Bottom: 802.1Q insertion position & 4B (32-bit) breakdown
d.line(28, 252, 932, 252, RULE, 0.8)
d.t(28, 278, "802.1Q 태그 삽입 위치 (출발지 MAC과 EtherType 사이)", 13, INK, KR, "start", 600)

# Row 1: Ethernet frame with 802.1Q tag (x=28..932, y=292, h=48)
FRAME_SEGMENTS = [
    (28, 148, "목적지 MAC", "6B", PAPER2, RULE, INK),
    (176, 148, "출발지 MAC", "6B", PAPER2, RULE, INK),
    (324, 184, "802.1Q 태그", "4B (32b)", f"{ACC}22", ACC, ACC),
    (508, 132, "EtherType", "2B", PAPER2, RULE, INK),
    (640, 192, "데이터 (MTU 1,500B)", "46~1,500B", PAPER2, RULE, MUTED),
    (832, 100, "CRC", "4B", PAPER2, RULE, MUTED),
]
for x, w, top_lbl, bot_lbl, fill, stroke, tc in FRAME_SEGMENTS:
    sw = 1.6 if stroke is ACC else 1.0
    d.box(x, 292, w, 48, fill, stroke, sw, 2)
    d.t(x + w // 2, 312, top_lbl, 13, tc, KR, "middle", 600 if stroke is ACC else 400)
    d.t(x + w // 2, 332, bot_lbl, 12, tc if stroke is ACC else MUTED, MONO, "middle")

# Orthogonal expansion connector from 802.1Q box center (416, 340) down to Row 2 (416, 384)
d.path("M 416 340 L 416 384", ACC, 1.4, m="acc", dash="4 3")
d.t(432, 368, "4바이트 TCI·TPID 분해", 13, ACC, KR, "start", 600)

# Row 2: 4B tag expanded (x=28..932, y=388, h=60)
TAG_FIELDS = [
    (28, 336, "TPID · 16비트 (2B)", "고정값 0x8100 (81-00)", INFO),
    (364, 144, "PCP · 3비트", "우선순위", WARN),
    (508, 120, "DEI · 1비트", "폐기 표시", WARN),
    (628, 304, "VID · 12비트", "가용 1~4,094 (0·4,095 예약)", ACC),
]
for x, w, t1, t2, c in TAG_FIELDS:
    d.tone(x, 388, w, 60, c, 2, "18" if c is ACC else "12", 1.5 if c is ACC else 1.2)
    d.t(x + w // 2, 412, t1, 13, c, KR, "middle", 600)
    d.t(x + w // 2, 436, t2, 13, INK if c is ACC else MUTED, KR, "middle")

d.t(28, 476, "프레임 최대치: 1,518B → 1,522B · 구형 L2 조용한 드롭 주의", 13, MUTED, KR, "start")

d.legend(504, [("802.1Q 태그 · 트렁크", ACC), ("송신 · TPID", INFO), ("TCI 제어 (PCP · DEI)", WARN), ("수신 · 복원", OK)])

out = pathlib.Path(__file__).resolve().parent.parent / "06-04.vlan-trunking-8021q.svg"
d.save(out)
print("→", out)
