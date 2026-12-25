# 04-04 실험실 배치 — 호스트 판독 도구, 컨테이너 2대, 공유 볼륨 경계.
# 타입 스펙: type-deployment — 실행 환경 존(Docker Compose · Host)과 컨테이너·호스트 노드, 아티팩트 칩, 포트·볼륨 경로.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from _tls_lab import W, EYEBROW, D, ACC, OK, WARN, INFO, MUTED, INK, PAPER, PAPER2, RULE, KR, MONO

H = 500
d = D(
    W, H, EYEBROW + "LAB",
    "실험실 · 캡처 컨테이너와 호스트 판독 배치",
    "Docker Compose 네트워크 안 tls-client가 tls-server:4433으로 TLS 접속하면 tls-server 안 tcpdump가 공유 볼륨 /pcap에 기록하고, 호스트의 tshark·look-tls.sh가 ./pcap 파일을 읽는다.",
    "잡는 일은 컨테이너 tcpdump, 읽는 일은 호스트 tshark 가 맡습니다",
)

def zone(x, y, w, h, title):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="rgba(245,245,245,0.02)" stroke="rgba(191,192,192,0.32)" stroke-width="1" stroke-dasharray="4 4"/>')
    d.t(x + 14, y + 22, title, 12, MUTED, KR, "start", 600)

def node(x, y, w, h, tag, name, sub, chips, c=None, focal=False):
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
        tc = ACC
    elif c:
        d.tone(x, y, w, h, c, 6)
        tc = c
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 6)
        tc = INK
    # 타입 태그 (rx=2)
    tw = len(tag) * 6.5 + 12
    d.o.append(f'<rect x="{x + 12}" y="{y + 10}" width="{tw:.0f}" height="16" rx="2" fill="{PAPER}" stroke="{RULE}" stroke-width="0.9"/>')
    d.t(x + 12 + tw / 2, y + 21, tag, 9, MUTED, MONO)
    d.t(x + 12, y + 46, name, 14, tc, KR if any("가" <= ch <= "힣" for ch in name) else MONO, "start", 600)
    d.t(x + 12, y + 64, sub, 11, MUTED, MONO, "start")
    cy = y + 76
    for cname, ver in chips:
        d.o.append(f'<rect x="{x + 12}" y="{cy}" width="{w - 24}" height="24" rx="4" fill="rgba(245,245,245,0.05)" stroke="rgba(139,152,169,0.45)" stroke-width="0.9"/>')
        d.t(x + 20, cy + 16, cname, 12, INK, MONO, "start")
        d.t(x + w - 20, cy + 16, ver, 10, MUTED, MONO, "end")
        cy += 32

# Zone 1: Docker Compose
zone(24, 104, 504, 200, "DOCKER COMPOSE (ubuntu:24.04)")
node(40, 140, 188, 148, "CONTAINER", "tls-client", "hostname: client",
     [("openssl", "3.0.13"), ("curl", "8.5.0")])
node(324, 140, 188, 148, "CONTAINER", "tls-server", "hostname: a.test",
     [("s_server", ":4433"), ("tcpdump", "-i eth0")], focal=True)

# Network path 1: tls-client -> tls-server
d.arrow([(228, 214), (320, 214)], INFO, "info", 1.5)
d.t(276, 202, "1 TLS :4433", 12, INFO, MONO, "middle", 600)
d.t(276, 232, "IPv4 (-4)", 11, MUTED, MONO)

# Zone 2: Host
zone(564, 104, 292, 200, "HOST (macOS / Linux)")
node(584, 140, 252, 148, "HOST", "호스트 판독 도구", "~/study/.../04-tls",
     [("tshark", "4.6.8"), ("look-tls.sh", "Wireshark")], c=OK)

# Zone 3: Shared Volumes
zone(24, 344, 832, 88, "공유 볼륨")
d.tone(48, 376, 332, 44, WARN, 6)
d.t(214, 396, "./certs → /certs:ro (읽기 전용)", 12, WARN, KR, "middle", 600)
d.t(214, 412, "ca.crt · a.test.{crt,key} · b.test.{crt,key}", 11, MUTED, MONO)

d.tone(420, 376, 412, 44, OK, 6)
d.t(626, 396, "./pcap → /pcap (캡처·키 로그 공유)", 12, OK, KR, "middle", 600)
d.t(626, 412, "*.pcap · b7-keys.log · c10-keys.log", 11, MUTED, MONO)

# Volume paths (vertical, len = 88px each -> zero short warnings; x=148 clears "공유 볼륨" title)
d.arrow([(148, 376), (148, 292)], WARN, "warn", 1.4, "4 3")
d.t(160, 330, "ca.crt 검증 입력", 12, WARN, KR, "start")

d.arrow([(464, 288), (464, 372)], ACC, "acc", 1.5)
d.t(476, 330, "2 .pcap 쓰기", 12, ACC, KR, "start", 600)

d.arrow([(712, 376), (712, 292)], OK, "ok", 1.4, "4 3")
d.t(724, 330, "3 판독·복호화", 12, OK, KR, "start", 600)

d.legend(452, [("캡처·서버 컨테이너", ACC), ("TLS 통신", INFO), ("공유 pcap·판독", OK), ("읽기 전용 인증서", WARN)])
d.save("04-04.lab-topology.svg")
