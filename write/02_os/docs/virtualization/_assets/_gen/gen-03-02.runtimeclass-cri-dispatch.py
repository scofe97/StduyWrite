#!/usr/bin/env python3
# 타입 스펙: type-architecture
"""03-02 RuntimeClass와 CRI 3분기 디스패치 아키텍처."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 996, 580
d = D(
    W,
    H,
    "VIRTUALIZATION · 03-02 · ARCHITECTURE",
    "RuntimeClass와 CRI 3분기 디스패치",
    "Pod 생성 요청의 runtimeClassName(지정 또는 생략)을 kubelet이 RuntimeClass.handler로 조회해 CRI RunPodSandbox의 runtime_handler로 전달하고, containerd가 config.toml의 runtime_type에 매핑해 기본 runc, gVisor(runsc), Kata(kata) 세 shim과 실행 격리 경계로 분기하는 아키텍처.",
    "kubelet이 RuntimeClass.handler를 조회해 CRI로 넘기면 containerd가 config.toml로 shim과 격리 경계를 세 갈래로 분기합니다.",
)


def badge(x, y, w, label, color, sw=1.1):
    """rx=9 캡슐형 아라비아 숫자 순서 배지."""
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="18" rx="9" '
        f'fill="{PAPER}" stroke="{color}" stroke-width="{sw}"/>'
    )
    d.t(x + w / 2, y + 13, label, 11, color if color != MUTED else INK, MONO, "middle", 600)


# 1) Flat Zones 3개 (z-order: zones -> arrows -> nodes)
# D.zone() 기본 12px MUTED, zone_w >= len(label)*12 + 28 준수
# - "노드 제어 · CRI": 11*12+28 = 160 <= 236
# - "런타임 shim 분기": 11*12+28 = 160 <= 204
# - "실행 격리 경계": 8*12+28 = 124 <= 224
d.zone(16, 104, 236, 404, "노드 제어 · CRI", 12, MUTED)
d.zone(520, 104, 204, 404, "런타임 shim 분기", 12, MUTED)
d.zone(756, 104, 224, 404, "실행 격리 경계", 12, MUTED)

# 2) 직각 연결선·화살표 (z-order: 노드 상자보다 먼저 그림)
# Zone 1 내부 수직 흐름 (x=60)
# 시작 요청 -> kubelet (진입)
d.arrow([(60, 180), (60, 224)], MUTED, "ar", 1.3)
d.t(72, 206, "Pod 스펙 전달", 13, MUTED, KR, "start")

# 1: kubelet -> containerd (CRI RunPodSandbox + runtime_handler)
d.arrow([(60, 308), (60, 400)], MUTED, "ar", 1.5)
badge(72, 324, 20, "1", MUTED, 1.1)
d.t(98, 338, "CRI 호출", 13, INK, KR, "start", 600)
d.t(72, 362, "RunPodSandbox", 11, MUTED, MONO, "start")
d.t(72, 384, "runtime_handler 전달", 13, MUTED, KR, "start")

# 2: containerd -> 수평 분기선 -> 공통 수직 분배 버스 (x=380)
# "2 handler 매핑" 배지를 분기 수평선(y=444) 위로 올려 연결감 확보
d.path("M 240,444 H 380", MUTED, 1.5)
d.path("M 380,444 V 172", MUTED, 1.3)
badge(260, 412, 20, "2", MUTED, 1.1)
d.t(286, 426, "handler 매핑", 13, INK, KR, "start", 600)

# 3a / 3b / 3c: 수직 버스(x=380) -> 각 런타임 shim(x=532) (길이 150px)
# 1·3번 도식과 색 통일: runc=BAD(빨강), gVisor=ACC(주황), Kata=OK(초록)
# 3a: 기본 runc (BAD)
d.arrow([(380, 172), (530, 172)], BAD, "bad", 1.5)
badge(388, 142, 24, "3a", BAD, 1.1)
d.t(418, 156, "기본 runc", 13, BAD, KR, "start", 600)

# 3b: handler: runsc (ACC)
d.arrow([(380, 308), (530, 308)], ACC, "acc", 1.5)
badge(388, 278, 24, "3b", ACC, 1.1)
d.t(418, 291, "handler: runsc", 11, ACC, MONO, "start", 600)

# 3c: handler: kata (OK)
d.arrow([(380, 444), (530, 444)], OK, "ok", 1.6)
badge(388, 414, 24, "3c", OK, 1.2)
d.t(418, 427, "handler: kata", 11, OK, MONO, "start", 600)

# Zone 2 -> Zone 3 직선 화살표 (길이 54px)
d.arrow([(712, 172), (766, 172)], BAD, "bad", 1.5)
d.arrow([(712, 308), (766, 308)], ACC, "acc", 1.5)
d.arrow([(712, 444), (766, 444)], OK, "ok", 1.6)

# 3) Zone 1 노드 (공통 제어부: 중립 무채색)
# 시작 요청 (점선 테두리)
d.o.append(
    f'<rect x="28" y="124" width="212" height="56" rx="6" '
    f'fill="{PAPER2}" stroke="{MUTED}" stroke-width="1.0" stroke-dasharray="4 3"/>'
)
d.t(134, 148, "시작: Pod 생성", 13, INK, KR, "middle", 600)
d.t(134, 168, "runtimeClassName 지정·생략", 13, MUTED, KR, "middle")

# kubelet (RuntimeClass.handler 조회 주체)
d.box(28, 228, 212, 80, PAPER2, MUTED, 1.2, 6)
d.t(134, 252, "kubelet", 13, INK, MONO, "middle", 600)
d.t(134, 274, "RuntimeClass.handler 조회", 13, MUTED, KR, "middle")
d.t(134, 296, "kata-vm → handler: kata", 11, MUTED, MONO, "middle")

# containerd (config.toml runtime_handler -> runtime_type 매핑)
d.box(28, 404, 212, 80, PAPER2, MUTED, 1.2, 6)
d.t(134, 428, "containerd", 13, INK, MONO, "middle", 600)
d.t(134, 450, "config.toml 조회", 13, MUTED, KR, "middle")
d.t(134, 472, "runtime_handler, runtime_type", 11, MUTED, MONO, "middle")

# 4) Zone 2 노드 (런타임 shim 3종)
# Row A: runc shim (BAD)
d.tone(532, 132, 180, 80, BAD, 6, "0E", 1.1)
d.t(622, 156, "containerd-shim-runc-v2", 11, INK, MONO, "middle", 600)
d.t(622, 178, "io.containerd.runc.v2", 11, MUTED, MONO, "middle")
d.t(622, 200, "기본 OCI shim", 13, BAD, KR, "middle", 600)

# Row B: runsc shim (ACC)
d.tone(532, 268, 180, 80, ACC, 6, "0E", 1.1)
d.t(622, 292, "containerd-shim-runsc-v1", 11, INK, MONO, "middle", 600)
d.t(622, 314, "io.containerd.runsc.v1", 11, MUTED, MONO, "middle")
d.t(622, 336, "gVisor shim", 11, ACC, MONO, "middle", 600)

# Row C: kata shim (OK)
d.tone(532, 404, 180, 80, OK, 6, "0E", 1.1)
d.t(622, 428, "containerd-shim-kata-v2", 11, INK, MONO, "middle", 600)
d.t(622, 450, "io.containerd.kata.v2", 11, MUTED, MONO, "middle")
d.t(622, 472, "Kata shim", 11, OK, MONO, "middle", 600)

# 5) Zone 3 노드 (실행 격리 경계 3종)
# Row A: 일반 컨테이너 (BAD)
d.tone(768, 132, 200, 80, BAD, 6, "0E", 1.1)
d.t(868, 156, "일반 컨테이너 (runc)", 13, INK, KR, "middle", 600)
d.t(868, 178, "호스트 커널 공유", 13, BAD, KR, "middle", 600)
d.t(868, 200, "NS, cgroup, seccomp", 11, MUTED, MONO, "middle")

# Row B: gVisor (ACC)
d.tone(768, 268, 200, 80, ACC, 6, "12", 1.2)
d.t(868, 292, "gVisor (runsc)", 12, INK, MONO, "middle", 600)
d.t(868, 314, "Sentry, Gofer", 11, ACC, MONO, "middle", 600)
d.t(868, 336, "유저공간 syscall 가로채기", 13, MUTED, KR, "middle")

# Row C: Kata 경량 VM (OK)
d.tone(768, 404, 200, 80, OK, 6, "12", 1.3)
d.t(868, 428, "Kata 경량 VM", 13, INK, KR, "middle", 600)
d.t(868, 450, "전용 게스트 커널", 13, OK, KR, "middle", 600)
d.t(868, 472, "내부 상세: §3 배치도", 13, MUTED, KR, "middle")

# 6) 범례 (y=528, H=580 -> 아래 여유 28px >= 16px)
d.legend(
    528,
    [
        ("공통 CRI 제어", MUTED),
        ("runc (공유 커널)", BAD),
        ("gVisor (유저공간)", ACC),
        ("Kata (경량 VM)", OK),
    ],
)

out = d.save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "03-02.runtimeclass-cri-dispatch.svg"))
print("wrote:", out)
