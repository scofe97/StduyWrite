# 04-01 §1 진입점 앞의 두 장치 — 가상 IP 와 가상 호스팅.
# 본문 요구: 단일 인스턴스 IP 에 DNS 를 직접 매핑하면 인스턴스 장애 때 오류가 이어진다.
#           가상 IP 를 리버스 프록시에 묶고, 호스트 여럿을 프로토콜별 단서(Host · :authority · SNI)로 가른다.
# 값 근거: 04-01 §1 및 ch04.txt 4.1.1~4.1.2 (api.istioinaction.io, prod.istioinaction.io, Host, :authority, SNI).
# 타입 스펙: type-architecture — 문제(직접 매핑)와 해결(가상 IP + 가상 호스팅) 경계를 나누고 직교 화살표로 연결.
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, INFO, BAD, KR, MONO

W, H = 920, 528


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
    W, H, "ARCHITECTURE · 04-01 §1",
    "가상 IP로 장애를 가리고 가상 호스팅으로 서비스를 나눈다",
    "직접 인스턴스 IP 매핑은 인스턴스가 죽으면 DNS 갱신 전까지 오류가 이어진다. "
    "도메인 여럿을 하나의 가상 IP와 리버스 프록시로 받고, 프로토콜별 호스트 단서로 각 서비스 풀에 분산한다.",
    lead="위쪽은 직접 IP 매핑 장애(빨강), 아래쪽은 가상 IP(코랄)와 가상 호스팅(초록)",
)

# 상단 존: 안티패턴 — 단일 인스턴스 IP 직접 매핑
d.o.append(f'<rect x="24" y="96" width="848" height="120" rx="8" fill="rgba(240,97,109,0.04)" stroke="{BAD}" stroke-width="0.9" stroke-dasharray="4 3"/>')
d.t(38, 118, "AVOID · DIRECT INSTANCE IP", 12, BAD, MONO, "start", 600)

d.tone(44, 134, 200, 66, INFO, 6, "14", 1.1)
d.t(144, 160, "api.istioinaction.io", 13, INK, MONO, "middle", 600)
d.t(144, 182, "DNS가 인스턴스 IP 응답", 13, MUTED, KR, "middle")

d.tone(332, 134, 212, 66, BAD, 6, "14", 1.1)
d.t(438, 160, "단일 서비스 인스턴스", 14, BAD, KR, "middle", 600)
d.t(438, 182, "인스턴스 장애 → 즉시 오류", 13, MUTED, KR, "middle")

d.tone(632, 134, 220, 66, BAD, 6, "14", 1.1)
d.t(742, 160, "운영자 수동 DNS 변경", 14, BAD, KR, "middle", 600)
d.t(742, 182, "전파 지연 · 가용성 저하", 13, MUTED, KR, "middle")

d.arrow([(244, 167), (330, 167)], BAD, "bad", 1.4)
d.t(287, 155, "직접 묶음", 13, BAD, KR, "middle")
d.arrow([(544, 167), (630, 167)], BAD, "bad", 1.4)
d.t(587, 155, "장애 시 개입", 13, BAD, KR, "middle")

# 하단 존: 해결 — 가상 IP + 리버스 프록시 + 가상 호스팅
d.o.append(f'<rect x="24" y="236" width="848" height="228" rx="8" fill="rgba(245,245,245,0.02)" stroke="{RULE}" stroke-width="0.9"/>')
d.t(38, 258, "SOLUTION · VIP + VIRTUAL HOSTING", 12, OK, MONO, "start", 600)

# 도메인 둘
d.tone(44, 276, 200, 68, INFO, 6, "14", 1.1)
d.t(144, 302, "api.istioinaction.io", 13, INK, MONO, "middle", 600)
d.t(144, 324, "같은 가상 IP로 풀이", 13, MUTED, KR, "middle")

d.tone(44, 376, 200, 68, INFO, 6, "14", 1.1)
d.t(144, 402, "prod.istioinaction.io", 13, INK, MONO, "middle", 600)
d.t(144, 424, "같은 가상 IP로 풀이", 13, MUTED, KR, "middle")

# 가운데: 가상 IP + 리버스 프록시 (코랄 focal)
d.tone(332, 290, 220, 136, ACC, 6, "1e", 1.4)
d.t(442, 320, "가상 IP · 리버스 프록시", 15, ACC, KR, "middle", 700)
d.t(442, 344, "부하 분산 · 교체 은닉", 13, INK, KR, "middle")
d.t(442, 370, "HTTP/1.1 → Host 헤더", 13, MUTED, KR, "middle")
d.t(442, 390, "HTTP/2 → :authority", 13, MUTED, KR, "middle")
d.t(442, 410, "TCP+TLS → SNI", 13, MUTED, KR, "middle")

# 오른쪽: 서비스 인스턴스 풀 둘
d.tone(640, 276, 212, 68, OK, 6, "14", 1.1)
d.t(746, 302, "api 인스턴스 풀", 14, OK, KR, "middle", 600)
d.t(746, 324, "인스턴스 교체 가능", 13, MUTED, KR, "middle")

d.tone(640, 376, 212, 68, OK, 6, "14", 1.1)
d.t(746, 402, "prod 인스턴스 풀", 14, OK, KR, "middle", 600)
d.t(746, 424, "인스턴스 교체 가능", 13, MUTED, KR, "middle")

# 화살표 (직교)
d.arrow([(244, 310), (288, 310), (288, 336), (330, 336)], INFO, "info", 1.3)
d.arrow([(244, 410), (288, 410), (288, 380), (330, 380)], INFO, "info", 1.3)
d.t(288, 362, "가상 IP", 13, MUTED, KR, "middle")

d.arrow([(552, 336), (596, 336), (596, 310), (638, 310)], OK, "ok", 1.4)
d.arrow([(552, 380), (596, 380), (596, 410), (638, 410)], OK, "ok", 1.4)
d.t(596, 362, "호스트 분기", 13, OK, KR, "middle", 600)

d.legend(H - 44, [
    ("직접 IP 장애", BAD),
    ("외부 도메인 요청", INFO),
    ("가상 IP · 프록시(핵심)", ACC),
    ("인스턴스 풀 분산", OK),
])
d.save("04-01.vip-virtual-hosting.svg")
print("ok 04-01 vip-virtual-hosting")
