# 타입 스펙: type-architecture — 같은 송신 패킷이 사이드카 프록시가 있을 때와 없을 때 지나는 커널 안 경로
# 사실 출처: 《Learning eBPF》 Ch.1 PDF 14~15쪽, Figure 1-5(App → 소켓·TCP/IP·네트워크 → loopback → Service mesh proxy → veth(Pod) → veth(호스트) → TCP/IP → eth0). 커널은 하나라 Pod 내부 구간은 Pod netns 틀로 묶고 Pod 밖 구간은 호스트 스택으로 적는다
# 아랫단은 프록시와 loopback 왕복을 뺀 비교선이다
import sys
sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, SOFT, MUTED, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 920, 646
d = D(W, H, "LEARNING EBPF · 01-01 §5", "송신 패킷 하나가 지나는 길",
      "사이드카 프록시가 있으면 Pod netns 커널 네트워크 스택을 loopback 으로 왕복하는 경로 비교")

def pod_zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{INK}04" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>')
    d.t(x + 16, y + 20, label, 12, MUTED, KR, "start", 600)

def node(x, y, w, label, sub=None, tone=None):
    if tone:
        d.tone(x, y, w, 48, tone, r=6, op="14", sw=1.3)
    else:
        d.box(x, y, w, 48, PAPER2, RULE, 0.9, 6)
    fam = KR if any("가" <= c <= "힣" for c in label) else MONO
    if sub:
        d.t(x + w / 2, y + 21, label, 14, tone or INK, fam, "middle", 600)
        d.t(x + w / 2, y + 39, sub, 12, MUTED, KR if any("가" <= c <= "힣" for c in sub) else MONO, "middle")
    else:
        d.t(x + w / 2, y + 29, label, 14, tone or INK, fam, "middle", 600)

# 상단: 사이드카 프록시가 있을 때
d.t(24, 102, "사이드카 프록시가 있을 때", 14, WARN, KR, "start", 600)
pod_zone(24, 114, 514, 190, "Pod netns (Pod 내부 네트워크)")
node(40, 148, 116, "App", "컨테이너")
node(252, 148, 192, "서비스 메시 프록시", "사이드카 (Envoy)", WARN)
node(40, 238, 252, "커널 스택", "loopback 인터페이스", INFO)
node(364, 238, 158, "커널 스택", "Pod veth (가상 랜선)", INFO)
node(572, 238, 176, "호스트 스택", "호스트 veth · TCP/IP")
node(796, 238, 96, "eth0", "물리 NIC")

for pts in ([(98, 198), (98, 235)], [(272, 236), (272, 199)], [(408, 198), (408, 235)]):
    d.arrow(pts, WARN, "warn", 1.5)
d.t(108, 221, "1 내려감", 13, INK, KR, "start")
d.t(262, 221, "2 올라감", 13, INK, KR, "end")
d.t(418, 221, "3 다시 내려감", 13, INK, KR, "start")
for a, b in ((524, 569), (750, 793)):
    d.arrow([(a, 262), (b, 262)], MUTED, "ar", 1.5)

d.line(24, 324, 896, 324, RULE, 0.8, "3 5")

# 하단: 프록시를 뺀 비교선
d.t(24, 350, "프록시를 뺀 비교선", 14, OK, KR, "start", 600)
pod_zone(24, 362, 514, 190, "Pod netns (Pod 내부 네트워크)")
node(40, 396, 116, "App", "컨테이너")
node(364, 486, 158, "커널 스택", "Pod veth (가상 랜선)", INFO)
node(572, 486, 176, "호스트 스택", "호스트 veth · TCP/IP")
node(796, 486, 96, "eth0", "물리 NIC")

d.arrow([(98, 446), (98, 510), (361, 510)], OK, "ok", 1.5)
d.t(110, 478, "1 바로 내려감 (loopback 생략)", 13, OK, KR, "start")
for a, b in ((524, 569), (750, 793)):
    d.arrow([(a, 510), (b, 510)], MUTED, "ar", 1.5)

d.legend(588, [("늘어난 왕복 구간", WARN), ("Pod netns 커널 스택", INFO), ("프록시 없는 경로", OK)])
d.save("01-01.sidecar-packet-path.svg")
