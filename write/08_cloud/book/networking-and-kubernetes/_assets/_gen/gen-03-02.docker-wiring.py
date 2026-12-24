# 03-02.docker-wiring — Docker 가 bridge 컨테이너에 만든 배선과 출발지 주소가 바뀌는 자리
# 본문 요구: §2 가 veth · docker0 · 경로 · masquerade 를 말한다. 어느 네임스페이스에 무엇이 있고
#           패킷의 출발지 주소가 어디에서 바뀌는지를 한 장에 둔다.
# 타입 스펙: type-architecture.md — 영역 둘(컨테이너 netns · 호스트 root netns)과 직각 연결.
# 근거: docker/docs network drivers bridge(172.17.0.1/16 · 게시 · masquerade),
#       docker/docs packet-filtering-firewalls, 실측 값 형식은 03-04 §2.
# 이력: 2026-12-24 신설.
# 좌표: 노드 6개를 한 줄에 두고 아래에 라우팅 표와 출발지 주소 띠를 둔다. 전부 4의 배수.
import sys
sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 1000, 544
CY = 224
d = D(W, H, "DOCKER BRIDGE · WHERE THE SOURCE ADDRESS CHANGES",
      "컨테이너의 패킷은 docker0 를 거쳐 주소가 바뀌어 나간다",
      "컨테이너 네임스페이스의 eth0 에서 나간 패킷이 veth 와 docker0 를 거쳐 호스트의 라우팅과 MASQUERADE 를 지나 "
      "호스트의 eth0 로 나간다. 출발지 주소는 172.17.0.2 에서 호스트 주소 192.168.1.20 으로 한 번 바뀐다.",
      lead="호스트 주소 192.168.1.20 은 예시값입니다 · 출발지 주소는 나갈 때 한 번 바뀝니다")


def zone(x, w, label, c):
    d.o.append(f'<rect x="{x}" y="116" width="{w}" height="288" rx="10" '
               f'fill="{c}06" stroke="{c}" stroke-width="1.2" stroke-dasharray="7 6"/>')
    # ddx.ring_label 은 배경 폭이 넉넉해 점선이 크게 끊기므로 글자 폭에 맞춰 직접 찍는다
    lw = int(ddx.textw(label, 11)) + 12
    d.o.append(f'<rect x="{x + 16}" y="108" width="{lw}" height="16" fill="{PAPER}"/>')
    d.t(x + 16 + lw // 2, 120, label, 11, c, KR)


def node(x, w, title, sub, c=None, focal=False):
    y, h = CY - 32, 64
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
        tc = ACC
    else:
        d.box(x, y, w, h, PAPER2, c or RULE, 1.1, 6)
        tc = c or INK
    cx = x + w // 2
    d.t(cx, CY - 4, ddx.fit(title, 13, w - 10, title), 13, tc,
        MONO if all(ord(ch) < 128 for ch in title) else KR, "middle", 600)
    d.t(cx, CY + 18, ddx.fit(sub, 11, w - 8, sub), 11, MUTED,
        MONO if all(ord(ch) < 128 for ch in sub) else KR)


zone(24, 164, "컨테이너 netns", OK)
zone(212, 608, "호스트 root netns", INFO)

# (x, 폭, 제목, 부제, 색, focal)
NODES = [(44, 124, "eth0", "172.17.0.2", OK, False),
         (232, 112, "veth", "호스트 쪽 끝", INFO, False),
         (376, 132, "docker0", "172.17.0.1/16", INFO, False),
         (540, 128, "MASQUERADE", "출발지를 바꿈", None, True),
         (700, 104, "eth0", "192.168.1.20", INFO, False),
         (852, 124, "외부 서버", "물리망 너머", None, False)]
for n in NODES:
    node(*n)
for i in range(len(NODES) - 1):
    a = NODES[i][0] + NODES[i][1]
    b = NODES[i + 1][0]
    d.path(f"M {a+4} {CY} L {b-6} {CY}", MUTED, 1.4, m="ar")
# 본문의 번호 1~4
for x, lab in ((200, "1."), (360, "2."), (524, "3."), (684, "4.")):
    d.t(x, CY - 12, lab, 12, INK, MONO, "middle", 600)

# 라우팅 표 — docker0 아래
d.box(328, 304, 228, 76, PAPER2, INFO, 1.1, 6)
d.t(442, 324, "라우팅 테이블", 13, INFO, KR, "middle", 600)
d.t(442, 346, "172.17.0.0/16 dev docker0", 11, MUTED, MONO)
d.t(442, 366, "default → eth0", 11, MUTED, KR)
d.path(f"M 442 304 L 442 {CY+38}", INFO, 1.4, m="info")
d.t(452, 284, "응답은 이 경로로", 11, INFO, KR, "start")

# 출발지 주소 띠 — 값이 단계마다 어떻게 바뀌는지
d.t(24, 432, "패킷의 출발지 주소", 12, SOFT, KR, "start", 600)
for (x, w, *_), val, c in zip(NODES,
                              ["172.17.0.2", "172.17.0.2", "172.17.0.2", "여기서 바뀜",
                               "192.168.1.20", "192.168.1.20"],
                              [OK, OK, OK, ACC, INFO, INFO]):
    d.chip(x + w // 2, 456, val, c)

d.legend(488, [("컨테이너 주소", OK), ("호스트의 장치와 주소", INFO), ("주소가 바뀌는 자리", ACC)])
d.save("03-02.docker-wiring.svg")
print("ok docker-wiring")
