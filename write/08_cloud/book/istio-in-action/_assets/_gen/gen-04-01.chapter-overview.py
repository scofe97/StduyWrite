# 04-01 학습 목표 뒤 개요 그림 — 클러스터 밖 요청 한 건이 서비스에 닿기까지의 줄기.
# 본문 요구(04-01 「학습 목표」): 클라이언트 -> 인그레스 게이트웨이(Envoy) -> Gateway(받아들이는가: 포트·프로토콜·호스트·TLS 모드)
#           -> VirtualService(어디로 보내는가: 호스트·경로·포트·SNI -> 목적지) -> 서비스. TLS 종료 갈래(§4)와 TCP·SNI 패스스루 갈래(§5), 흐름 밖 운영 판단(§6) 포함.
# 값 근거: 04-01 §1~§6 및 ch04.txt (80·443·31400, blackhole:80, SIMPLE·MUTUAL·PASSTHROUGH, Host·:authority·SNI).
# 타입 스펙: type-architecture — 존으로 경계(클러스터 밖 · 인그레스 게이트웨이 · 클러스터 안)를 묶고 직교 화살표로 요청 흐름과 갈래를 잇는다.
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, INFO, WARN, KR, MONO

W, H = 984, 624


def kr(t):
    return KR if any("가" <= c <= "힣" for c in t) else MONO


def text_w(t, size):
    return sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)


class D13(D):
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += int(text_w(lab, 13)) + 40


d = D13(
    W, H, "ARCHITECTURE · 04-01 OVERVIEW",
    "밖의 요청이 인그레스 게이트웨이를 거쳐 서비스에 닿기까지",
    "클러스터 밖 요청이 가상 IP·가상 호스팅을 거쳐 인그레스 게이트웨이(Envoy)에 닿는다. "
    "Gateway가 포트·프로토콜·TLS 모드로 무엇을 받아들일지 정하고, VirtualService가 호스트·경로·포트·SNI로 목적지 서비스를 고른다.",
    lead="색은 문제(파랑)·문 열기(코랄)·길·TLS(초록)·TCP·SNI(노랑)·흐름 밖 판단(회색) 구분",
)


def node(x, y, w, h, title, sub, c, sec, sub2=None, op="14"):
    d.tone(x, y, w, h, c, 6, op, 1.3 if c == ACC else 1.1)
    cw = len(sec) * 7.2 + 14
    d.chip(x + cw / 2 + 8, y + 14, sec, c if c != MUTED else MUTED, 11)
    d.t(x + w / 2, y + 40, title, 14, c if c != MUTED else INK, kr(title), "middle", 600)
    d.t(x + w / 2, y + 58, sub, 13, MUTED, kr(sub), "middle")
    if sub2:
        d.t(x + w / 2, y + 76, sub2, 13, MUTED, kr(sub2), "middle")


# 구역 경계 (12px MUTED — soft-small 해소, §6 은 존 밖 하단에 분리)
zones = [
    (16, 100, 172, 376, "OUTSIDE CLUSTER"),
    (228, 100, 504, 376, "INGRESS GATEWAY · ENVOY"),
    (796, 100, 172, 376, "INSIDE MESH"),
]
for zx, zy, zw, zh, zlab in zones:
    d.o.append(f'<rect x="{zx}" y="{zy}" width="{zw}" height="{zh}" rx="8" fill="rgba(245,245,245,0.02)" stroke="{RULE}" stroke-width="0.9"/>')
    d.t(zx + 14, zy + 22, zlab, 12, MUTED, MONO, "start", 600)

# 구역 1: 클러스터 밖 (문제)
node(28, 140, 148, 92, "클라이언트", "도메인 → 가상 IP", INFO, "§1", "단일 IP 장애 회피")
node(28, 292, 148, 92, "가상 호스팅 단서", "Host · :authority", INFO, "§1", "TLS · SNI")

# 구역 2: 인그레스 게이트웨이 (핵심 분리 + 갈래)
node(308, 140, 168, 92, "Gateway · 문 열기", "L4·L5 포트·프로토콜", ACC, "§2·§4", "받아들이는 규칙", op="1e")
node(548, 140, 172, 92, "VirtualService", "호스트·경로·포트·SNI", OK, "§2·§5", "HTTP 미매칭 404")

node(308, 272, 168, 84, "TLS 종료·리다이렉트", "SIMPLE · MUTUAL", OK, "§4", "평문 80 → 301")
node(308, 380, 168, 84, "TCP·SNI 패스스루", "포트 · sniHosts", WARN, "§5", "미종료 통과")

# 구역 3: 클러스터 안
node(808, 140, 148, 92, "사이드카 서비스", "webapp", OK, "§2·§4", "Auto mTLS 구간")
node(808, 312, 148, 92, "TCP·TLS 백엔드", "tcp-echo-service", WARN, "§5", "simple-tls-service")

# 흐름 밖 운영 판단 (존 밖 하단 분리)
d.tone(228, 496, 504, 60, MUTED, 6, "12", 1.1)
d.chip(256, 512, "§6", MUTED, 11)
d.t(480, 522, "흐름 밖 운영 판단 넷", 14, INK, KR, "middle", 600)
d.t(480, 544, "게이트웨이 분리 · 주입 · Telemetry 로그 · 설정 축소", 13, MUTED, KR, "middle")

# 화살표 (직교 경로, 텍스트는 존 경계·선과 분리)
# 클라이언트 -> Gateway (130px)
d.arrow([(176, 176), (306, 176)], INFO, "info", 1.4)
d.t(208, 164, "진입", 13, MUTED, KR, "middle", 600)

# 가상 호스팅 단서 -> Gateway
d.arrow([(176, 338), (208, 338), (208, 200), (306, 200)], INFO, "info", 1.3, "4 3")
d.t(208, 362, "단서", 13, MUTED, KR, "middle")

# Gateway -> VirtualService (70px — HTTP 허용)
d.arrow([(476, 176), (546, 176)], ACC, "acc", 1.5)
d.t(511, 164, "HTTP 허용", 13, ACC, KR, "middle", 600)

# Gateway -> TLS 종료 (38px — HTTPS 종료)
d.arrow([(392, 232), (392, 270)], OK, "ok", 1.3)
d.t(402, 256, "HTTPS 종료", 13, OK, KR, "start")

# TLS 종료 -> VirtualService
d.arrow([(476, 314), (588, 314), (588, 234)], OK, "ok", 1.3)
d.t(532, 302, "복호화 뒤", 13, OK, KR, "middle")

# Gateway -> TCP/SNI 패스스루 (존 2 내부 왼쪽 통로, 13px 한글)
d.arrow([(308, 218), (296, 218), (296, 422), (306, 422)], WARN, "warn", 1.3)
d.t(290, 410, "비-HTTP", 13, WARN, KR, "end")

# TCP/SNI 패스스루 -> VirtualService (tcp:·tls: 경유 — F3 교정)
d.arrow([(476, 422), (636, 422), (636, 234)], WARN, "warn", 1.4)
d.t(556, 412, "tcp:·tls:", 12, WARN, MONO, "middle", 600)

# VirtualService -> 사이드카 서비스 (86px)
d.arrow([(720, 176), (806, 176)], OK, "ok", 1.5)
d.t(764, 164, "HTTP 전달", 13, OK, KR, "middle", 600)

# VirtualService -> TCP/TLS 백엔드
d.arrow([(684, 232), (684, 358), (806, 358)], WARN, "warn", 1.4)
d.t(764, 346, "TCP·SNI", 12, WARN, MONO, "middle", 600)

d.legend(H - 44, [
    ("진입 문제", INFO),
    ("문 열기(핵심)", ACC),
    ("길 내기 · TLS 종료", OK),
    ("TCP·SNI 갈래", WARN),
    ("흐름 밖 판단", MUTED),
])
d.save("04-01.chapter-overview.svg")
print("ok 04-01 chapter-overview")
