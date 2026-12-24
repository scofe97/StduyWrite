# 03-02.macvlan-vs-ipvlan — 같은 부모 NIC 아래에서 스위치가 학습하는 MAC 이 몇 개인가
# 본문 요구: §1 「Macvlan 과 IPvlan」 — MAC 을 컨테이너마다 주느냐 부모 것을 공유하느냐가
#           스위치 정책·클라우드 차단 여부를 가른다.
# 타입 스펙: type-architecture.md — 위아래 두 트랙에 같은 자리의 부품(컨테이너 · 부모 NIC · 스위치).
# 근거: docker/docs network drivers macvlan·ipvlan, 커널 v6.12 Documentation/networking/ipvlan.rst.
# 이력: 2026-12-24 신설.
# 좌표: 트랙 stride 172, 컨테이너 둘은 60 간격. 전부 4의 배수.
import sys
sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 1000, 504
d = D(W, H, "MACVLAN VS IPVLAN · WHAT THE SWITCH LEARNS",
      "Macvlan 은 MAC 이 늘고 IPvlan 은 하나로 남는다",
      "같은 부모 NIC 아래 컨테이너 둘. Macvlan 은 컨테이너마다 다른 MAC 을 내보내 스위치가 MAC 둘을 학습하고, "
      "IPvlan 은 부모 MAC 하나를 공유하고 IP 로만 나눈다.",
      lead="MAC0 은 부모 NIC 의 MAC · IP 는 예시값입니다")


def box(x, y, w, h, lines, c, focal=False):
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    else:
        d.box(x, y, w, h, PAPER2, c, 1.1, 6)
    cx = x + w // 2
    top = y + h // 2 - 10 * (len(lines) - 1) + 4
    for k, (txt, size, col, weight) in enumerate(lines):
        d.t(cx, top + 20 * k, ddx.fit(txt, size, w - 10, txt), size, col,
            MONO if all(ord(ch) < 128 for ch in txt) else KR, "middle", weight)


def track(top, name, c, macs, parent_sub, wire, learned, note, focal):
    d.t(24, top, name, 13, c, KR, "start", 600)
    cys = [top + 40, top + 100]
    for cy, mac, ip, who in zip(cys, macs, ["192.168.1.101", "192.168.1.102"], ["컨테이너 A", "컨테이너 B"]):
        box(24, cy - 24, 228, 48, [(who, 13, INK, 600), (f"{mac} · {ip}", 11, MUTED, 400)], c)
        d.path(f"M 258 {cy} L 370 {cy}", c, 1.4, m="info" if c == INFO else "ok")
    box(376, top + 16, 180, 108, [("부모 NIC eth0", 13, INK, 600), ("MAC0", 11, MUTED, 400),
                                  (parent_sub, 11, MUTED, 400)], c)
    # 선 위의 글자는 물리망으로 나가는 프레임의 출발지 MAC
    ys = [cys[0], cys[1]] if len(wire) == 2 else [top + 70]
    for cy, lab in zip(ys, wire):
        d.path(f"M 562 {cy} L 694 {cy}", c, 1.4, m="info" if c == INFO else "ok")
        d.t(628, cy - 8, lab, 11, c, MONO, "middle", 600)
    box(700, top + 16, 276, 108, [("스위치가 학습한 MAC", 13, ACC if focal else INK, 600),
                                  (learned, 13, ACC if focal else c, 600),
                                  (note, 11, MUTED, 400)], RULE, focal)


track(120, "Macvlan — 컨테이너마다 MAC", INFO, ["MAC1", "MAC2"], "MAC 으로 갈라 전달",
      ["src MAC1", "src MAC2"], "MAC1 · MAC2", "컨테이너 수만큼 늘어남", True)
track(292, "IPvlan — 부모 MAC 을 공유", OK, ["MAC0", "MAC0"], "IP 로 갈라 전달 (l2·l3)",
      ["src MAC0"], "MAC0", "MAC 은 하나 · IP 는 둘", False)

d.legend(448, [("Macvlan 트랙", INFO), ("IPvlan 트랙", OK), ("스위치 정책에 걸리는 자리", ACC)])
d.save("03-02.macvlan-vs-ipvlan.svg")
print("ok macvlan-vs-ipvlan")
