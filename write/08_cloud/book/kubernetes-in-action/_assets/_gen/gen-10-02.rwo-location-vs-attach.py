# 10-02 §1 — RWO 는 위치가 아니라 동시성
# 타입 스펙: type-deployment — 파드가 어느 노드에 놓였는지가 논지라 노드를 존으로 둔 두 열 비교로 그린다.
#           아티팩트 버전 태그는 본문 논지가 아니라 생략하고 파드 상태를 적는다.
# 화살표: 파드 → 볼륨은 마운트(실선)와 attach 대기(점선) 방향이다.
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from dd import D, ACC, OK, BAD, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO
import ddx

W, H = 960, 500
d = D(W, H, "KUBERNETES IN ACTION · 10-02",
      "RWO 볼륨과 새 파드의 위치",
      "local PV 는 새 파드가 같은 노드에 놓여 디스크를 함께 마운트한다. attach 가 필요한 네트워크 RWO 는 "
      "다른 노드의 새 파드가 attach 를 기다린다.",
      "replicas 1 Deployment 를 rollout restart 한 순간")


def zone(x, y, w, h, label):
    d.o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="none" '
               f'stroke="{SOFT}" stroke-width="1" stroke-dasharray="4,4"/>')
    d.t(x + 12, y + 22, label, 13, MUTED, MONO, "start")


def card(x, y, w, h, title, sub, c):
    d.box(x, y, w, h, PAPER2, c, 1.2, 6)
    d.t(x + w / 2, y + 25, ddx.fit(title, 14, w - 12, title), 14, INK, KR, "middle", 600)
    d.t(x + w / 2, y + 47, ddx.fit(sub, 12, w - 12, sub), 12, c, MONO if sub.isascii() else KR)


# 열 머리
d.t(240, 108, "local PV — nodeAffinity 가 위치를 묶는다", 15, INK, KR, "middle", 600)
d.t(720, 108, "네트워크 RWO — attach 는 한 노드만", 15, INK, KR, "middle", 600)
d.line(480, 96, 480, 428, RULE, 0.9)

# 왼쪽: 노드 하나 안에 두 파드와 디스크
zone(20, 124, 440, 252, "node-1")
card(36, 160, 196, 60, "옛 파드", "Running", OK)
card(248, 160, 196, 60, "새 파드", "같은 노드로 스케줄", OK)
card(36, 292, 408, 64, "로컬 디스크 (RWO PV)", "nodeAffinity: node-1", MUTED)
for cx in (134, 346):
    d.arrow([(cx, 220), (cx, 290)], OK, "ok")
    d.t(cx + 12, 260, "마운트", 12, OK, KR, "start")
ddx.tag(d, 240, 406, "attach 대기 없음 · Ready 는 앱에 달림", OK, 260)

# 오른쪽: 노드 둘과 원격 볼륨
zone(498, 124, 220, 192, "worker1")
zone(730, 124, 214, 192, "worker2")
card(510, 160, 196, 60, "옛 파드", "Running", OK)
card(510, 240, 196, 60, "VolumeAttachment", "worker1 · attached: true", ACC)
card(746, 160, 182, 60, "새 파드", "ContainerCreating", BAD)
card(498, 344, 446, 44, "", "", MUTED)
d.t(720, 371, "NFS 볼륨 (RWO PVC)", 14, INK, KR, "middle", 600)
d.arrow([(608, 300), (608, 342)], OK, "ok")
d.t(620, 332, "attach 됨", 12, OK, KR, "start")
d.arrow([(837, 220), (837, 342)], BAD, "bad", dash="5,4")
d.t(849, 332, "attach 대기", 12, BAD, KR, "start")
ddx.tag(d, 720, 406, "새 파드가 멈춤 → 롤아웃 교착", BAD, 260)

d.legend(444, [("연결·실행", OK), ("한 노드의 연결 기록", ACC), ("대기", BAD)])
d.save(str(HERE.parent / "10-02-rwo-location-vs-attach.svg"))
print("ok")
