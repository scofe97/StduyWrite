# 타입 스펙: type-architecture — 같은 송신 패킷이 사이드카 프록시가 있을 때와 없을 때 지나는 커널 안 경로
# 사실 출처: 《Learning eBPF》 Ch.1 PDF 14~15쪽, Figure 1-5(App → 소켓·TCP/IP·네트워크 → loopback → Service mesh proxy → veth(Pod) → veth(호스트) → TCP/IP → eth0). 커널은 하나라 Pod 밖 구간은 「호스트 쪽 스택」으로 적는다
# 아랫단은 원서 그림이 아니라 윗단에서 프록시와 loopback 왕복을 뺀 비교선이다
import sys
sys.path.insert(0, ".")
from dd import D, ACC, OK, WARN, INFO, SOFT, MUTED, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 940, 590
d = D(W, H, "LEARNING EBPF · 01-01 §5", "송신 패킷 하나가 지나는 길",
      "사이드카 프록시가 있으면 Pod 쪽 커널 네트워크 스택을 더 지나는 경로 비교")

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

d.t(24, 104, "사이드카 프록시가 있을 때", 14, WARN, KR, "start", 600)
node(40, 120, 120, "App", "컨테이너")
node(268, 120, 188, "서비스 메시 프록시", "사이드카", WARN)
node(40, 224, 268, "커널 스택", "loopback", INFO)
node(388, 224, 160, "커널 스택", "Pod 쪽 veth", INFO)
node(596, 224, 176, "호스트 쪽 스택", "veth · TCP/IP")
node(820, 224, 96, "eth0")
for pts in ([(100, 170), (100, 221)], [(288, 222), (288, 171)], [(424, 170), (424, 221)]):
    d.arrow(pts, WARN, "warn", 1.5)
d.t(112, 202, "1 내려감", 12, INK, KR, "start")
d.t(276, 202, "2 올라감", 12, INK, KR, "end")
d.t(436, 202, "3 다시 내려감", 12, INK, KR, "start")
for a, b in ((550, 593), (774, 817)):
    d.arrow([(a, 248), (b, 248)], MUTED, "ar", 1.5)

d.line(24, 296, 916, 296, RULE, 0.8, "3 5")
d.t(24, 324, "프록시를 뺀 비교선 · 원서 그림에는 없음", 14, OK, KR, "start", 600)
node(40, 340, 120, "App", "컨테이너")
node(388, 444, 160, "커널 스택", "Pod 쪽 veth", INFO)
node(596, 444, 176, "호스트 쪽 스택", "veth · TCP/IP")
node(820, 444, 96, "eth0")
d.arrow([(100, 390), (100, 468), (385, 468)], OK, "ok", 1.5)
d.t(112, 422, "1 내려감", 12, INK, KR, "start")
for a, b in ((550, 593), (774, 817)):
    d.arrow([(a, 468), (b, 468)], MUTED, "ar", 1.5)

d.legend(536, [("늘어난 구간", WARN), ("Pod 쪽 커널 스택", INFO), ("프록시 없는 경로", OK)])
d.save("01-01.sidecar-packet-path.svg")
