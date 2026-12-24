# 04-04 §3 「경로 MTU 발견(PMTUD) 절차」 — 해결 도식. 문제 도식과 같은 노드 자리·라이프라인을 쓴다.
# 타입 스펙: type-architecture — 송신자 · 방화벽 · 터널 입구 라우터 · 수신자를 상단 한 줄에 두고 세로 라이프라인 위로 번호 붙은 수평 화살표를 쌓는다.
# 출처: §4.3.4 + RFC 8201 §3·§4 · RFC 4443 §3.2 · RFC 4213 §3.2.2
# focal: 송신자가 경로 MTU 추정을 1480 으로 낮추는 상태 상자.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from dd import OK, BAD, INFO, ACC, SOFT, MONO
from _cc_04_04_pmtu import (frame, topology, step, send, chip, state_box,
                            SND_CX, FW_CX, RT_CX, RCV_CX, DROP_X)

H = 608
TR = (216, 276, 336, 396, 464)
CHIP_Y, LEGEND_Y = 508, 548

d = frame(H, "IPV6 · PATH MTU DISCOVERY · RFC 8201",
          "알림이 닿으면 1480 으로 줄여 통과합니다",
          "문제 도식과 같은 망에서 방화벽이 ICMP 를 통과시킨다. 작은 패킷은 끝까지 간다. "
          "1500 바이트 패킷이 터널 입구에서 버려지고 라우터가 MTU 1480 을 적은 Packet Too Big 을 돌려보낸다. "
          "알림이 방화벽을 지나 송신자에게 닿고, 송신자는 경로 MTU 추정을 1480 으로 낮춘 뒤 1480 바이트로 보내 수신자까지 통과한다.",
          "위 그림과 같은 망입니다. 달라진 것은 방화벽이 알림을 통과시킨다는 한 가지입니다")

topology(d, "ICMP 통과", OK, "동적 MTU 입구", y_bot=TR[-1] + 24)

# 1 · 작은 패킷은 끝까지
send(d, TR[0], SND_CX, RCV_CX, OK)
step(d, SND_CX + 20, TR[0], 1, "SYN · 작은 패킷 통과", OK)

# 2 · 큰 패킷은 터널 입구에서 버려짐
send(d, TR[1], SND_CX, DROP_X, BAD, drop=BAD)
step(d, SND_CX + 20, TR[1], 2, "1500 B · 터널 MTU 초과 · 버림", BAD)

# 3 · 알림이 방화벽을 지나 송신자까지
send(d, TR[2], RT_CX - 6, SND_CX + 4, INFO, dash="5 4")
step(d, FW_CX + 18, TR[2], 3, "Packet Too Big · MTU 1480", INFO)

# 4 · 송신자 상태 상자 분리 (5번 화살표와 분리된 전용 트랙)
state_box(d, SND_CX - 40, TR[3], "경로 MTU 추정 1480 으로 낮춤", ACC, n=4)

# 5 · 줄인 크기로 통과
send(d, TR[4], SND_CX, RCV_CX, OK)
step(d, SND_CX + 20, TR[4], 5, "1480 B 재전송 · 터널 통과", OK)
chip(d, RCV_CX - 16, CHIP_Y, "데이터 받음", OK)

d.legend(LEGEND_Y, [("통과한 패킷", OK), ("버려진 패킷", BAD), ("ICMP 알림", INFO), ("추정 하향 · 핵심", ACC)])
d.t(960, H - 8, "RFC 8201 §3 §4 · RFC 4443 §3.2 · RFC 4213 §3.2.2", 8, SOFT, MONO, "end")
d.save("04-04.pmtud-solution.svg")
print("→ 04-04.pmtud-solution.svg")
