# 타입 스펙: type-flowchart — 같은 필터 4줄을 두 패킷이 지나며 레지스터 A 값에 따라 수락·거부로 갈리는 판정
# 사실 출처: 《Learning eBPF》 Ch.1 PDF 2쪽(ldh [12] · jeq #ETHERTYPE_IP · L1: ret #TRUE · L2: ret #0). MAC 6+6바이트는 본문 §1
# 0x0800(IPv4)·0x0806(ARP) 값은 IANA IEEE 802 Numbers. 0x0806 은 거부 갈래를 보이는 예시 입력이다
import sys
sys.path.insert(0, ".")
from dd import D, ACC, OK, BAD, SOFT, MUTED, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 920, 424
d = D(W, H, "LEARNING EBPF · 01-01 §1", "패킷 두 개가 필터를 지나는 길",
      "EtherType 값에 따라 L1 수락과 L2 거부로 갈리는 클래식 BPF 필터")

cols = [
    (176, "패킷 앞 14바이트", "바이트 오프셋", MUTED),
    (438, "ldh [12]", "2바이트 읽기 → A", MUTED),
    (610, "jeq #ETHERTYPE_IP", "IPv4 여부 비교", ACC),
    (818, "반환 (L1 · L2)", "캡처 바이트 수", MUTED),
]
for x, lab, sub, col in cols:
    d.t(x, 102, lab, 13, col, KR if any("가" <= c <= "힣" for c in lab) else MONO, "middle", 600)
    d.t(x, 120, sub, 12, MUTED, KR, "middle")

rows = [
    (144, "0x0800", "IPv4", "같음 → L1", "L1: ret #TRUE", "수락 (전체 캡처)", OK, "ok"),
    (256, "0x0806", "ARP (예시)", "다름 → L2", "L2: ret #0", "거부 (0 · 드롭)", BAD, "bad"),
]
for y, val, proto, branch, ret, verdict, col, mk in rows:
    for x, w, top, bot in ((20, 104, "목적지 MAC", "0–5"), (124, 104, "출발지 MAC", "6–11")):
        d.box(x, y, w, 64, PAPER2, RULE, 0.9, 2)
        d.t(x + w / 2, y + 28, top, 13, MUTED, KR, "middle")
        d.t(x + w / 2, y + 48, bot, 12, MUTED, MONO, "middle")
    d.tone(228, y, 104, 64, col, r=2, op="14", sw=1.3)
    d.t(280, y + 28, val, 15, col, MONO, "middle", 600)
    d.t(280, y + 48, "12–13", 12, MUTED, MONO, "middle")
    d.t(280, y + 84, proto, 12, col, KR, "middle")

    d.box(386, y + 8, 104, 48, PAPER2, RULE, 0.9, 6)
    d.t(438, y + 37, f"A = {val}", 13, INK, MONO, "middle", 600)

    d.tone(544, y + 8, 132, 48, ACC, r=6, op="12", sw=1.2)
    d.t(610, y + 37, "A == 0x0800 ?", 13, ACC, MONO, "middle", 600)

    d.tone(746, y + 4, 144, 56, col, r=6, op="14", sw=1.3)
    d.t(818, y + 28, ret, 13, col, MONO, "middle", 600)
    d.t(818, y + 48, verdict, 12, INK, KR, "middle")

    d.arrow([(334, y + 32), (383, y + 32)], MUTED, "ar", 1.4)
    d.arrow([(492, y + 32), (541, y + 32)], MUTED, "ar", 1.4)
    d.arrow([(678, y + 32), (743, y + 32)], col, mk, 1.4)
    d.t(710, y + 82, branch, 12, col, KR, "middle")

d.legend(368, [("수락 (L1)", OK), ("거부 (L2)", BAD), ("분기 판정", ACC)])
d.save("01-01.packet-filter-flow.svg")
