# 04-03 §4 — DHCP 네 단계 메시지 왕복(DISCOVER → OFFER → REQUEST → ACK).
# 출처: RFC 2131 §3.1 + 이 기계 실측 DHCP ACK 값(xid 0x82035391, yiaddr 192.168.0.124, lease 3,599s)
# 타입 스펙: type-sequence — 참여자 레인 + 활성화 막대 + 시간축 왕복. 응답은 점선, 최종 ACK 만 accent.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import Seq, ACC, MUTED, SOFT, INK, OK, INFO, PAPER, PAPER2, RULE, KR, MONO


def _kr(t):
    return KR if any("가" <= c <= "힣" for c in str(t)) else MONO


class SeqKR(Seq):
    def lanes_kr(s, names, y0=104, lane_w=240):
        s.LX = {}
        xs = [208, 752]
        for (nm, sub), x in zip(names, xs):
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            s.t(x, y0 + 21, nm, 14, INK, KR, "middle", 600)
            s.t(x, y0 + 40, sub, 11, MUTED, MONO)
        s.lane_top = y0 + 48
        return s.LX

    def act(s, nm, y1, y2):
        x = s.LX[nm]
        s.o.append(f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" fill="{INK}12" stroke="{MUTED}" stroke-width="0.8"/>')

    def step_msg(s, n, a, b, label, sub, y, c=MUTED, mk="ar", dash=None):
        x1, x2 = s.LX[a], s.LX[b]
        dd = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 10 * dd} {y} L {x2 - 12 * dd} {y}", c, 1.6, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        # 번호 배지 + 라벨을 화살표 위에 배치
        bx = x1 + 28 * dd if dd > 0 else x2 + 28
        s.box(bx - 10, y - 26, 20, 20, PAPER, c, 1.2, 4)
        s.t(bx, y - 11, str(n), 12, c, MONO, "middle", 600)
        s.t(mx, y - 10, label, 13, c, _kr(label), "middle", 600)
        s.t(mx, y + 18, sub, 13, MUTED, _kr(sub), "middle")


W, H = 960, 560
d = SeqKR(W, H, "DHCP 4-STEP HANDSHAKE · RFC 2131",
          "DHCP 네 단계 — 주소를 빌리는 메시지 왕복",
          "클라이언트가 새 서브넷에 붙어 DHCP DISCOVER, OFFER, REQUEST, ACK 네 메시지를 주고받으며 "
          "IP 주소 192.168.0.124 와 서브넷 마스크, 게이트웨이, 임대 시간 3,599초를 배정받는 시퀀스.",
          "시작: 주소 없는 호스트가 브로드캐스트로 서버를 찾아 임대를 확정합니다")

d.lanes_kr([("클라이언트 (호스트)", "0.0.0.0:68 → 192.168.0.124"),
            ("DHCP 서버", "192.168.0.1:67")])
d.rails(480)

# 활성화 막대
d.act("클라이언트 (호스트)", 188, 464)
d.act("DHCP 서버", 216, 304)
d.act("DHCP 서버", 372, 460)

# 시작 트리거 (클라이언트 생명선 오른쪽 여백에 배치해 선과 겹치지 않게)
d.t(224, 178, "시작: 새 서브넷 접속 (IP 없음)", 13, INFO, KR, "start", 600)

# 1~4 메시지 왕복
d.step_msg(1, "클라이언트 (호스트)", "DHCP 서버",
           "DHCP DISCOVER · UDP 68 → 67",
           "0.0.0.0 → 255.255.255.255 · 브로드캐스트 · xid 0x82035391",
           220, INFO, mk="info")

d.step_msg(2, "DHCP 서버", "클라이언트 (호스트)",
           "DHCP OFFER · UDP 67 → 68",
           "제안 yiaddr 192.168.0.124 · mask /24 · lease 3,599s",
           296, MUTED, mk="ar", dash="6 4")

d.step_msg(3, "클라이언트 (호스트)", "DHCP 서버",
           "DHCP REQUEST · UDP 68 → 67",
           "req-IP 192.168.0.124 · server-id 192.168.0.1 · 브로드캐스트",
           376, INFO, mk="info")

d.step_msg(4, "DHCP 서버", "클라이언트 (호스트)",
           "DHCP ACK · 임대 확정",
           "yiaddr 192.168.0.124 · gw/DNS 192.168.0.1 · T1 1,799s",
           452, ACC, mk="acc")

d.legend(512, [("클라이언트 요청", INFO), ("서버 제안 응답", MUTED), ("임대 확정 (ACK)", ACC)])

out = pathlib.Path(__file__).resolve().parent.parent / "04-03.dhcp-handshake.svg"
d.save(out)
print("→", out)
