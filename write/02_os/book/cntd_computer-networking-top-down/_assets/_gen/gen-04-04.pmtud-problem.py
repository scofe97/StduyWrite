# 04-04 §3 「Packet Too Big 차단과 블랙홀」 — 문제 도식. 같은 골격의 해결 도식(gen-04-04.pmtud-solution.py)보다 앞에 둔다.
# 타입 스펙: type-architecture — 송신자 · 방화벽 · 터널 입구 라우터 · 수신자를 상단 한 줄에 두고 세로 라이프라인 위로 번호 붙은 수평 화살표를 쌓는다.
# 출처: §4.3.4 + RFC 4213 §3.2.2 · RFC 2923 §2.1 · RFC 8201 §1
# 노트의 예시: IPv4 경로 MTU 1500(터널 안쪽 1480), 방화벽이 송신자와 터널 입구 사이에 있는 배치.
# focal: 방화벽에서 막힌 Packet Too Big.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from dd import OK, BAD, INFO, ACC, SOFT, MONO
from _cc_04_04_pmtu import (frame, topology, step, send, chip,
                            SND_CX, FW_CX, RT_CX, RCV_CX, DROP_X)

H = 584
TR = (220, 280, 344, 412)
CHIP_Y, LEGEND_Y = 468, 520

d = frame(H, "IPV6 · PATH MTU · BLACK HOLE",
          "알림이 막히면 같은 크기로 되풀이하다 멈춥니다",
          "송신자와 수신자 사이에 방화벽과 터널 입구 라우터가 있고 터널 안쪽 MTU 는 1480 이다. "
          "작은 SYN 은 끝까지 간다. 1500 바이트 패킷은 터널 입구에서 버려지고 라우터가 Packet Too Big 을 돌려보내지만 "
          "ICMP 를 막는 방화벽에서 사라진다. 송신자는 같은 1500 바이트를 다시 보내고 또 버려진다.",
          "작은 패킷은 끝까지 가고 큰 패킷만 터널 앞에서 버려집니다. 줄이라는 알림은 방화벽에서 사라집니다")

topology(d, "ICMP 막음", BAD, "동적 MTU 입구", y_bot=TR[-1] + 24)

# 1 · 작은 패킷은 끝까지
send(d, TR[0], SND_CX, RCV_CX, OK)
step(d, SND_CX + 20, TR[0], 1, "SYN · 작은 패킷 통과", OK)

# 2 · 큰 패킷은 터널 입구에서 버려짐
send(d, TR[1], SND_CX, DROP_X, BAD, drop=BAD)
step(d, SND_CX + 20, TR[1], 2, "1500 B · 터널 MTU 초과 · 버림", BAD)
chip(d, RCV_CX - 16, TR[1], "큰 데이터 못 받음", BAD)

# 3 · 라우터가 알림을 왼쪽으로 보내고  4 · 방화벽 X 바로 옆에서 차단됨
send(d, TR[2], RT_CX - 6, FW_CX, INFO, dash="5 4", drop=ACC)
step(d, FW_CX + 18, TR[2], 3, "Packet Too Big · MTU 1480", INFO)
step(d, FW_CX - 22, TR[2], 4, "방화벽 ICMP 차단", ACC, anchor="end")

# 5 · 모르는 송신자는 같은 크기를 재전송
send(d, TR[3], SND_CX, DROP_X, BAD, drop=BAD)
step(d, SND_CX + 20, TR[3], 5, "같은 1500 B 재전송 · 또 버림", BAD)
chip(d, SND_CX + 56, CHIP_Y, "블랙홀 연결", BAD)

d.legend(LEGEND_Y, [("통과한 패킷", OK), ("버려진 패킷", BAD), ("ICMP 알림", INFO), ("막힌 알림 · 핵심", ACC)])
d.t(960, H - 8, "RFC 4213 §3.2.2 · RFC 2923 §2.1 · RFC 8201 §1", 8, SOFT, MONO, "end")
d.save("04-04.pmtud-problem.svg")
print("→ 04-04.pmtud-problem.svg")
