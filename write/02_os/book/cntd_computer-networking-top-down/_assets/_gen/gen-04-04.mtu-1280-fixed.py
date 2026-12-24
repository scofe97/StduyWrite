# 04-04 §3 「탐색 없는 MTU 1280 고정」 — 1280 B 통과와 미사용 여유폭 200 B 비교 막대.
# 타입 스펙: type-architecture — 문제 도식과 같은 상단 토폴로지 아래 1280 B 통과 흐름과 1280 vs 1480 여유폭 비교 막대를 둔다.
# 출처: RFC 8200 §5 · RFC 8900 §2.1
# 노트의 예시: 1480 B 터널 경로에서 1280 B 고정 → 패킷당 여유폭 200 B 미사용.
# focal: 미사용 여유폭 200 B(대가).
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from dd import OK, BAD, INFO, ACC, MUTED, SOFT, INK, KR, MONO
from _cc_04_04_pmtu import (frame, topology, step, send, badge, chip,
                            SND_CX, FW_CX, RT_CX, RCV_CX)

H = 540
TR0 = 216
BAR_Y, BAR_H = 296, 44
CHIP_Y, LEGEND_Y = 416, 472

d = frame(H, "IPV6 · MINIMUM MTU 1280",
          "1280 을 넘지 않으면 어느 경로든 들어맞습니다",
          "방화벽이 ICMP 를 막는 망에서 송신자가 경로 MTU 를 1280 으로 고정해 보낸다. "
          "1280 바이트 패킷은 탐색 없이 통과하지만, 이 경로가 허락하는 1480 바이트 중 200 바이트 여유폭을 매 패킷 쓰지 못한다.",
          "방화벽은 그대로 ICMP 를 막습니다. 송신자가 처음부터 1280 을 넘지 않게 보냅니다")

topology(d, "ICMP 막음", BAD, "터널 입구", y_bot=248)

# 1 · 1280 B 고정 전송 통과
send(d, TR0, SND_CX, RCV_CX, OK)
step(d, SND_CX + 20, TR0, 1, "MTU 1280 고정 · 1280 B · 탐색 없이 통과", OK)

# 2 · 여유폭 200 B 비교 막대 (화살촉 제거 → 실제 사용 1280 B vs 미사용 여유폭 200 B 직관 비교)
BX = 112
SCALE = 0.52                                  # 1480 B = 769.6 px
W_USED = round(1280 * SCALE)                  # 666 px
W_GAP = round(200 * SCALE)                    # 104 px

badge(d, BX - 20, BAR_Y - 18, 2, ACC)
d.t(BX, BAR_Y - 13, "경로 허용 1480 B 대비 패킷 크기 비교", 13, INFO, KR, "start", 600)
d.path(f"M {BX} {BAR_Y + BAR_H + 10} L {BX} {BAR_Y + BAR_H + 18} L {BX + W_USED + 4 + W_GAP} {BAR_Y + BAR_H + 18} L {BX + W_USED + 4 + W_GAP} {BAR_Y + BAR_H + 10}", INFO, 1.2)
d.t(BX + (W_USED + 4 + W_GAP) / 2, BAR_Y + BAR_H + 34, "터널 경로 허용 상한 1480 B", 12, INFO, KR, "middle", 600)

d.tone(BX, BAR_Y, W_USED, BAR_H, OK, 5, "18", 1.3)
d.t(BX + W_USED / 2, BAR_Y + 27, "실제 전송 1280 B (IPv6 최소 MTU 보장)", 13, OK, KR, "middle", 600)

d.o.append(f'<rect x="{BX + W_USED + 4}" y="{BAR_Y}" width="{W_GAP}" height="{BAR_H}" rx="5" '
           f'fill="{ACC}1C" stroke="{ACC}" stroke-width="1.4" stroke-dasharray="5 3"/>')
d.t(BX + W_USED + 4 + W_GAP / 2, BAR_Y + 20, "미사용", 12, ACC, KR, "middle", 600)
d.t(BX + W_USED + 4 + W_GAP / 2, BAR_Y + 36, "200 B", 12, ACC, MONO, "middle", 600)

# 하단 상태 칩
chip(d, 200, CHIP_Y, "ICMP 막혀도 무관", MUTED)
chip(d, 444, CHIP_Y, "Packet Too Big 없음", OK)
chip(d, 744, CHIP_Y, "패킷당 200 B 성능 손실", ACC)

d.legend(LEGEND_Y, [("통과·실제 전송 1280 B", OK), ("미사용 여유폭 200 B · 대가", ACC), ("ICMP 막는 방화벽", BAD), ("터널 허용 1480 B", INFO)])
d.t(960, H - 8, "RFC 8200 §5 · RFC 8900 §2.1", 8, SOFT, MONO, "end")
d.save("04-04.mtu-1280-fixed.svg")
print("→ 04-04.mtu-1280-fixed.svg")
