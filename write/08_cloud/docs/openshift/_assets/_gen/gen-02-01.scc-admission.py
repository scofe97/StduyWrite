#!/usr/bin/env python3
# 타입 스펙: type-flowchart
"""OpenShift Pod 생성 시 SCC 평가·변형과 PSA enforce 검증 흐름."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO, esc

W, H = 920, 660
d = D(
    W, H,
    "OPENSHIFT · SCC ADMISSION AND PSA FLOW",
    "OpenShift Pod 생성 시 SCC 평가·변형과 PSA 검증",
    "Pod 생성 요청이 네임스페이스 SCC 대역을 조회하고 허용 SCC 를 평가·변형한 뒤 Pod Security Admission enforce 검사를 통과해 스케줄링되는 분기 흐름이다.",
    "SCC 는 요청을 거부하거나 기본값을 주입하고, 그 결과가 네임스페이스 PSA enforce 레이블과 충돌하면 다시 차단된다",
)

def diamond(cx, cy, hw, hh, fill, stroke, sw=1.2):
    pts = f"{cx},{cy-hh} {cx+hw},{cy} {cx},{cy+hh} {cx-hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

cx = 264
rx = 504
rw = 368

# 1. Start oval
d.box(104, 96, 320, 40, PAPER2, INFO, sw=1.2, r=20)
d.t(cx, 120, "Pod 생성 요청 · SA + securityContext", 12, INK, KR, weight=600)

# Arrow 1 -> 2
d.arrow([(cx, 136), (cx, 164)], MUTED, "ar")

# 2. Step 1: namespace annotations
d.box(92, 168, 344, 52, PAPER2, INFO, sw=1.1, r=6)
d.t(cx, 190, "1. 네임스페이스 SCC 대역 조회", 12, INFO, KR, weight=600)
d.t(cx, 209, "uid-range · supplemental-groups · mcs", 11, MUTED, MONO)

# Arrow 2 -> Diamond 1
d.arrow([(cx, 220), (cx, 248)], MUTED, "ar")

# 3. Decision 1: SCC match
diamond(cx, 288, 124, 36, PAPER2, INFO, sw=1.2)
d.t(cx, 292, "허용 SCC 조건 충족?", 12, INK, KR, weight=600)

# Decision 1 -> No (right) -> Forbidden
d.arrow([(cx + 124, 288), (rx - 4, 288)], BAD, "bad")
d.t((cx + 124 + rx) / 2, 276, "아니오", 12, BAD, KR, weight=600)
d.tone(rx, 260, rw, 56, BAD, r=6, op="14", sw=1.2)
d.t(rx + rw / 2, 283, "SCC Admission 거부 (Forbidden)", 12, BAD, KR, weight=600)
d.t(rx + rw / 2, 303, "고정 UID 472 · hostPath · 허용 밖 fsGroup", 11, MUTED, KR)

# Decision 1 -> Yes (down) -> Step 2 (focal)
d.arrow([(cx, 324), (cx, 356)], ACC, "acc")
d.t(cx + 14, 344, "예 · 미지정 또는 허용 SCC", 12, ACC, KR, anchor="start")

# 4. Step 2: SCC mutation (focal)
d.tone(80, 360, 368, 52, ACC, r=6, op="14", sw=1.4)
d.t(cx, 382, "2. SCC 변형 · 기본 보안값 주입", 12, ACC, KR, weight=600)
d.t(cx, 401, "임의 UID · fsGroup · SELinux MCS · seccomp", 11, INK, KR)

# Arrow 4 -> Diamond 2
d.arrow([(cx, 412), (cx, 440)], MUTED, "ar")

# 5. Decision 2: PSA enforce
diamond(cx, 480, 124, 36, PAPER2, WARN, sw=1.2)
d.t(cx, 484, "PSA enforce 통과?", 12, INK, KR, weight=600)

# Decision 2 -> No (right) -> PSA Reject
d.arrow([(cx + 124, 480), (rx - 4, 480)], WARN, "warn")
d.t((cx + 124 + rx) / 2, 468, "아니오", 12, WARN, KR, weight=600)
d.tone(rx, 452, rw, 56, WARN, r=6, op="14", sw=1.2)
d.t(rx + rw / 2, 475, "PSA 거부 (enforce 위반)", 12, WARN, KR, weight=600)
d.t(rx + rw / 2, 495, "SCC 허용해도 네임스페이스 enforce 충돌", 11, MUTED, KR)

# Decision 2 -> Yes (down) -> End oval
d.arrow([(cx, 516), (cx, 548)], OK, "ok")
d.t(cx + 14, 536, "예 · 통과", 12, OK, KR, anchor="start")

# 6. End oval
d.tone(112, 552, 304, 40, OK, r=20, op="14", sw=1.2)
d.t(cx, 576, "etcd 저장 · Pod 스케줄링", 12, OK, KR, weight=600)

d.legend(616, [
    ("SCC 변형(핵심)", ACC),
    ("조회·판정 단계", INFO),
    ("SCC 거부", BAD),
    ("PSA 충돌", WARN),
    ("통과·스케줄링", OK),
])

out = os.path.join(ASSETS, "02-01.scc-admission.svg")
d.save(out)
print("wrote", out)
