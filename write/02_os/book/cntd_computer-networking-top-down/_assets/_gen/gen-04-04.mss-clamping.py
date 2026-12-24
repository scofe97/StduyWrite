# 04-04 §3 「SYN MSS를 낮추는 MSS 클램핑」 — 문제 도식과 같은 노드 자리·라이프라인을 쓴다.
# 타입 스펙: type-architecture — 송신자 · 방화벽 · 터널 입구 라우터 · 수신자를 상단 한 줄에 두고 세로 라이프라인 위로 번호 붙은 수평 화살표를 쌓는다.
# 출처: iptables-extensions(8) TCPMSS · linux net/netfilter/xt_TCPMSS.c · RFC 9293 §3.2·§3.7.1
# focal: 터널 입구가 SYN(2번)과 SYN-ACK(4번)의 MSS 를 1420 으로 고쳐 넘기는 주황 화살표.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from dd import OK, BAD, INFO, ACC, MUTED, SOFT, MONO
from _cc_04_04_pmtu import (frame, topology, step, send, chip,
                            SND_CX, FW_CX, RT_CX, RCV_CX)

H = 564
TR = (216, 280, 344)
CHIP_Y, LEGEND_Y = 428, 496

d = frame(H, "TCP · MSS CLAMPING · TCPMSS",
          "SYN 의 MSS 를 고치면 알림 없이도 들어맞습니다",
          "문제 도식과 같은 망이고 방화벽은 여전히 ICMP 를 막는다. 송신자가 MSS 1440 을 적은 SYN 을 보내면 "
          "터널 입구 라우터가 1420 으로 고쳐 수신자에게 넘긴다. 수신자의 SYN-ACK 도 1440 에서 1420 으로 고쳐 송신자에게 간다. "
          "이후 데이터는 세그먼트 1420 에 헤더 60(IPv6 40+TCP 20)을 더한 1480 바이트라 터널에 들어맞고 Packet Too Big 이 생기지 않는다.",
          "방화벽은 그대로 ICMP 를 막습니다. 달라진 것은 터널 입구가 SYN·SYN-ACK 의 MSS 를 고친다는 한 가지입니다")

topology(d, "ICMP 막음", BAD, "TCPMSS 규칙", ACC, rt_stroke=ACC, y_bot=TR[-1] + 24)

RT_L, RT_R = RT_CX - 6, RT_CX + 6

# 1 · SYN 은 1440 으로 출발  2 · 터널 입구가 1420 으로 고쳐 넘김 (주황 ACC)
send(d, TR[0], SND_CX, RT_L, INFO)
step(d, SND_CX + 20, TR[0], 1, "SYN · MSS 1440", INFO)
send(d, TR[0], RT_R, RCV_CX, ACC)
step(d, RT_R + 24, TR[0], 2, "MSS 1420 으로 고침", ACC)

# 3 · SYN-ACK 도 1440 으로 오고  4 · 같은 규칙이 1420 으로 고쳐 돌려보냄 (주황 ACC 통일)
send(d, TR[1], RCV_CX, RT_R, INFO)
step(d, RT_R + 24, TR[1], 3, "SYN-ACK · MSS 1440", INFO)
send(d, TR[1], RT_L, SND_CX, ACC)
step(d, SND_CX + 20, TR[1], 4, "MSS 1420 으로 고침", ACC)

# 5 · 이후 데이터는 처음부터 1480 B (헤더 60 명시)
send(d, TR[2], SND_CX, RCV_CX, OK)
step(d, SND_CX + 20, TR[2], 5, "세그먼트 1420 + 헤더 60 (IPv6 40+TCP 20) = 1480 B · 통과", OK)

chip(d, FW_CX - 44, CHIP_Y, "ICMP 는 여전히 막힘", MUTED)
chip(d, RT_CX + 12, CHIP_Y, "Packet Too Big 없음", OK)
chip(d, RCV_CX - 16, CHIP_Y, "데이터 받음", OK)

d.legend(LEGEND_Y, [("통과한 패킷", OK), ("SYN · SYN-ACK", INFO), ("고친 MSS · 핵심", ACC), ("ICMP 막는 방화벽", BAD)])
d.t(960, H - 8, "IPTABLES-EXTENSIONS(8) TCPMSS · XT_TCPMSS.C · RFC 9293 §3.7.1", 8, SOFT, MONO, "end")
d.save("04-04.mss-clamping.svg")
print("→ 04-04.mss-clamping.svg")
