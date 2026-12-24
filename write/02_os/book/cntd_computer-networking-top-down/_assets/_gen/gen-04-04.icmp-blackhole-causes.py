# 04-04 §3 「ICMP 블랙홀 원인 네 가지」 — 알림이 사라지는 네 자리.
# 타입 스펙: type-architecture — 문제 · 해결 도식과 같은 상단 토폴로지와 세로 라이프라인 위에
#       1500B 버림 계기를 노드 아래 첫 트랙에 두고, 아래 네 트랙에 경우 A~D 의 차단 장비와 왼쪽 화살촉을 배치한다.
# 출처: RFC 2923 §2.1 · RFC 8900 §3.8.2 · RFC 7690 §2 · RFC 8899 §2
# focal: 알림이 사라지는 네 자리(A~D).
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from dd import D, PAPER, PAPER2, INK, OK, BAD, INFO, ACC, MUTED, SOFT, KR, MONO
from _cc_04_04_pmtu import (frame, topology, send, badge, chip, cross,
                            SND_CX, FW_CX, RT_CX, RT_X, RT_W, RCV_CX, DROP_X)

H = 640
TRIG_Y = 216
TR = (284, 352, 424, 496)          # 경우 A~D 트랙 (C·D 장치 태그 여유 확보)
CHIP_Y, LEGEND_Y = 548, 584

d = frame(H, "ICMP · BLACK HOLE · WHERE ALERTS VANISH",
          "줄이라는 알림은 대표 네 자리에서 사라집니다",
          "1500 바이트 패킷이 터널 입구에서 버려진 뒤 Packet Too Big 이 송신자에게 닿지 못하는 대표 네 경우. "
          "A 라우터 미생성, B 방화벽 ICMP 전부 차단, C 상태 추적 방화벽의 인용 미확인 폐기, D ECMP 뒤 공유 주소 서버 중 하나에서 보낸 패킷의 알림이 ECMP 앞단에서 다른 서버로 전달.",
          "큰 패킷이 버려진 뒤, 알림이 만들어지지 않거나 막히거나 버려지거나 엉뚱한 서버로 갑니다")

topology(d, "ICMP 필터", BAD, "동적 MTU 입구", y_bot=TR[-1] + 24)

# 계기 · 큰 패킷이 노드 아래 첫 트랙에서 터널 입구 라우터에 버려짐
send(d, TRIG_Y, SND_CX, DROP_X, BAD, drop=BAD)
d.t(SND_CX + 16, TRIG_Y - 14, "계기: 1500 B · 터널 MTU 초과 · 버림", 13, BAD, KR, "start", 600)

CASE_X = RT_X + RT_W + 24
ALERT_X = RT_CX - 6


def case(y, letter, label):
    badge(d, CASE_X, y - 2, letter, ACC)
    d.t(CASE_X + 18, y + 3, label, 13, ACC, KR, "start", 600)


def device_tag(cx, y, txt, c=ACC):
    w = sum(12 if "가" <= ch <= "힣" else 7.2 for ch in txt) + 18
    d.box(cx - w / 2, y - 12, w, 24, PAPER, c, 1.1, 5)
    d.t(cx, y + 4, txt, 12, c, KR, "middle", 600)


# A · 알림을 만들지 않는 라우터
cross(d, RT_CX, TR[0], ACC)
d.t(RT_CX - 18, TR[0] + 5, "알림 미생성", 13, ACC, KR, "end", 600)
case(TR[0], "A", "라우터가 알림을 만들지 않음")

# B · 모든 ICMP 를 막는 방화벽 (왼쪽 화살촉 → 방화벽 X)
send(d, TR[1], ALERT_X, FW_CX, INFO, dash="5 4", drop=ACC)
d.t(FW_CX - 18, TR[1] + 5, "ICMP 전부 차단", 13, ACC, KR, "end", 600)
case(TR[1], "B", "방화벽이 ICMP 전부 막음")

# C · 출발지 주소만 보고 버리는 상태 추적 방화벽 (장비 태그 명시)
send(d, TR[2], ALERT_X, FW_CX, INFO, dash="5 4", drop=ACC)
device_tag(FW_CX, TR[2] - 28, "상태 추적 방화벽", ACC)
d.t(FW_CX - 18, TR[2] + 5, "인용 미확인 · 폐기", 13, ACC, KR, "end", 600)
case(TR[2], "C", "상태 추적 · 인용 미확인 폐기")

# D · ECMP 뒤 공유 주소 서버 중 하나 → ECMP 앞단이 연결 없는 다른 서버로 전달
ECMP_X = 304
send(d, TR[3], ALERT_X, ECMP_X, INFO, dash="5 4", drop=ACC)
device_tag(SND_CX + 8, TR[3] - 28, "ECMP 뒤 서버 중 하나", INFO)
device_tag(ECMP_X, TR[3] - 28, "ECMP 앞단", ACC)
d.t(ECMP_X - 18, TR[3] + 5, "다른 서버로 전달", 13, ACC, KR, "end", 600)
case(TR[3], "D", "ECMP 앞단 → 다른 서버")

chip(d, SND_CX + 116, CHIP_Y, "넷 모두 송신자엔 블랙홀 연결", BAD)

d.legend(LEGEND_Y, [("버려진 패킷", BAD), ("Packet Too Big", INFO), ("알림이 사라진 자리 · 핵심", ACC)])
d.t(960, H - 8, "RFC 2923 §2.1 · RFC 8900 §3.8.2 · RFC 7690 §2 · RFC 8899 §2", 8, SOFT, MONO, "end")
d.save("04-04.icmp-blackhole-causes.svg")
print("→ 04-04.icmp-blackhole-causes.svg")
