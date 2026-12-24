# 04-04 §3 「PLPMTUD와 tcp_mtu_probing」 — 알림 대신 시험용 패킷의 확인 응답으로 경로 MTU 를 찾는다.
# 타입 스펙: type-architecture — 문제 도식과 같은 상단 토폴로지와 세로 라이프라인 위에 6단계 탐색 흐름을 쌓는다.
# 출처: RFC 4821 · RFC 8900 §2.3 · linux Documentation/networking/ip-sysctl.rst · include/net/tcp.h
# 노트의 예시: tcp_mtu_probing=2(초기 MSS tcp_base_mss 1024 → 1084 B = 1024 + IPv6 40 + TCP 20).
# focal: 1480 B 시험 패킷의 확인 응답(6번)으로 경로 MTU 확정.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from dd import OK, BAD, INFO, ACC, SOFT, MONO
from _cc_04_04_pmtu import (frame, topology, step, send, chip, state_box,
                            SND_CX, FW_CX, RT_CX, RCV_CX, DROP_X)

H = 668
TR = (212, 272, 332, 396, 460, 520)
CHIP_Y, LEGEND_Y = 568, 608

d = frame(H, "TCP · PLPMTUD · TCP_MTU_PROBING=2",
          "시험용 패킷이 닿았는지로 크기를 정합니다",
          "방화벽이 ICMP 를 막는 망에서 tcp_mtu_probing=2 개념 순서. 송신자는 초기 MSS 1024(1084 B = 1024+60)로 시작해 통과한다. "
          "1500 B 시험 패킷은 버려지고 PTB 도 막혀 타임아웃이 난다. 실제 리눅스는 통과 하한과 실패 상한 사이를 이진 탐색으로 좁혀 1480 B 확인 응답으로 경로 MTU 를 확정한다.",
          "개념 순서(tcp_mtu_probing=2) · 실제 리눅스는 통과 하한~실패 상한 이진 탐색으로 좁힙니다")

topology(d, "ICMP 막음", BAD, "동적 MTU 입구", y_bot=TR[-1] + 24)

# 1 · 초기 MSS 1024 (1084 B = 1024 + 헤더 60) 통과
send(d, TR[0], SND_CX, RCV_CX, OK)
step(d, SND_CX + 20, TR[0], 1, "초기 MSS 1024 · 1084 B (1024+60) · 통과", OK)

# 2 · 큰 시험 패킷 버림
send(d, TR[1], SND_CX, DROP_X, BAD, drop=BAD)
step(d, SND_CX + 20, TR[1], 2, "시험 패킷 1500 B · 터널 MTU 초과 · 버림", BAD)

# 3 · PTB 알림은 방화벽에서 막힘 (왼쪽 화살촉)
send(d, TR[2], RT_CX - 6, FW_CX, INFO, dash="5 4", drop=ACC)
step(d, FW_CX + 24, TR[2], 3, "Packet Too Big · 방화벽 차단", INFO)

# 4 · 송신자 라이프라인 위 타임아웃 상태 상자
state_box(d, SND_CX - 40, TR[3], "타임아웃 · 1500 B 상한 제외 · 범위 축소", ACC, n=4)

# 5 · 이진 탐색으로 좁힌 1480 B 통과
send(d, TR[4], SND_CX, RCV_CX, OK)
step(d, SND_CX + 20, TR[4], 5, "이진 탐색으로 좁힌 1480 B · 통과", OK)

# 6 · 확인 응답으로 경로 MTU 확정
send(d, TR[5], RCV_CX, SND_CX, ACC)
step(d, SND_CX + 20, TR[5], 6, "확인 응답(ACK) · 경로 MTU 1480 확정", ACC)

chip(d, RCV_CX - 64, CHIP_Y, "Packet Too Big 없이 크기 결정", OK)

d.legend(LEGEND_Y, [("통과한 패킷", OK), ("버려진 시험 패킷", BAD), ("막힌 알림", INFO), ("타임아웃·확인 응답 · 핵심", ACC)])
d.t(960, H - 8, "RFC 4821 · RFC 8900 §2.3 · IP-SYSCTL TCP_MTU_PROBING=2 · TCP_BASE_MSS=1024", 8, SOFT, MONO, "end")
d.save("04-04.plpmtud-probing.svg")
print("→ 04-04.plpmtud-probing.svg")
