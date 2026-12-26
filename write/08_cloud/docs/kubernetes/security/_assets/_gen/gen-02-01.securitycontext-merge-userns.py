#!/usr/bin/env python3
# 타입 스펙: type-data-flow
"""securityContext 병합(Pod + Container)과 User Namespaces(spec.hostUsers: false) UID 매핑 데이터 흐름."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 무수정으로 lead·legend 한글 12px(폭 920 기준 1.30%)을 보장한다."""
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 12, MUTED, KR, "start")

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(
                f'<rect x="{x}" y="{y+12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w_est = sum(12.0 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += 40 + round(w_est)


# 스펙 §2 결정론적 열·레인 좌표 (W=920, 모든 좌표 4의 배수)
W, H = 920, 668
assert W % 4 == 0 and H % 4 == 0

COL0_X, COL0_W = 20, 248    # 20..268  (cx=144)
COL1_X, COL1_W = 304, 252   # 304..556 (cx=430)
COL2_X, COL2_W = 676, 224   # 676..900 (cx=788)
C0 = COL0_X + COL0_W // 2   # 144
C1 = COL1_X + COL1_W // 2   # 430
C2 = COL2_X + COL2_W // 2   # 788

d = D12(
    W, H,
    "KUBERNETES · SECURITYCONTEXT MERGE & USERNS DATA FLOW",
    "securityContext 병합과 User Namespaces UID 매핑",
    "Pod.securityContext(runAsUser=1000, fsGroup=2000), spec.hostUsers: false, Container.securityContext(runAsUser=1500, allowPrivilegeEscalation=false)가 병합될 때 컨테이너 값이 겹치는 필드를 덮어쓰고, 내부 UID 1500 을 유지한 채 커널 idmap 으로 호스트 비특권 UID 65536+ 에 매핑되는 흐름을 보여 준다.",
    lead="겹치는 필드는 Container 값이 덮어쓰고, spec.hostUsers: false 는 내부 UID 를 유지한 채 호스트 비특권 UID 로 매핑합니다",
)


def layer_zone(y, h, label):
    """실행 계층 구획 (안쪽 좌상단 12px 라벨로 테두리 겹침 회피)."""
    d.o.append(
        f'<rect x="12" y="{y}" width="896" height="{h}" rx="8" '
        f'fill="{INK}05" stroke="{INK}33" stroke-width="1" stroke-dasharray="4 4"/>'
    )
    d.t(24, y + 20, label, 12, MUTED, KR, "start", 600)


def step_pill(cx, y, txt, c):
    """상단 순차 단계 헤더 배지 (rx=9 로 dd-lint chip 간섭 회피)."""
    w = round(sum(12.0 if "가" <= ch <= "힣" else 7.4 for ch in txt)) + 24
    d.o.append(
        f'<rect x="{cx - w/2:.0f}" y="{y}" width="{w}" height="24" rx="9" '
        f'fill="{c}18" stroke="{c}" stroke-width="1.0"/>'
    )
    d.t(cx, y + 16, txt, 12, c, KR, "middle", 600)


# Top step header strip (y=92..116)
step_pill(C0, 92, "시작: 스펙 선언", INFO)
step_pill(C1, 92, "1 병합 · 2 컨테이너 실행", ACC)
step_pill(C2, 92, "3 호스트 커널 매핑", OK)

# 1. Execution boundary zones (drawn first for z-order)
layer_zone(132, 172, "선언 계층 · PodSpec (API)")
layer_zone(320, 132, "런타임 병합 계층 · kubelet")
layer_zone(468, 132, "커널 격리 · UserNS (spec.hostUsers: false)")

# Container / Host boundary line inside Zone 3 (split around idmap arrow & 2-line label)
d.line(616, 492, 616, 512, WARN, 1.0, dash="4 4")
d.line(616, 576, 616, 592, WARN, 1.0, dash="4 4")

# 2. Arrows (drawn before node boxes per data-flow §3 z-order rule)
# Pod.securityContext -> Merge box (single-bend orthogonal: right then down)
d.arrow([(268, 194), (472, 194), (472, 348)], INFO, "info", 1.4)
d.t(370, 184, "Pod 전용 유지", 12, INFO, KR, "middle", 600)

# Container.securityContext -> Merge box (focal accent handoff)
d.arrow([(268, 264), (388, 264), (388, 348)], ACC, "acc", 1.5)
d.t(328, 254, "1 겹침 덮어씀", 12, ACC, KR, "middle", 600)

# Merge box -> Container user namespace box (vertical 64px)
d.arrow([(C1, 440), (C1, 504)], OK, "ok", 1.4)
d.t(C1 + 12, 496, "2 컨테이너 적용", 12, OK, KR, "start", 600)

# Container user namespace -> Host kernel idmap box (horizontal 116px)
d.arrow([(556, 548), (672, 548)], OK, "ok", 1.4)
d.t(616, 536, "3 idmap", 11, OK, MONO, "middle", 700)
d.t(616, 566, "hostUsers: false", 11, MUTED, MONO, "middle")

# 3. Nodes
# Zone 1: PodSpec & Pod.securityContext
d.box(COL0_X, 162, COL0_W, 64, PAPER2, INFO, sw=1.1, r=6)
d.t(C0, 180, "PodSpec · Pod.securityContext", 11, INFO, MONO, "middle", 600)
d.t(C0, 198, "runAsUser=1000 · fsGroup=2000", 11, INK, MONO)
d.t(C0, 216, "spec.hostUsers: false", 11, OK, MONO, "middle", 600)

# Zone 1: Container.securityContext
d.box(COL0_X, 234, COL0_W, 60, PAPER2, INFO, sw=1.1, r=6)
d.t(C0, 252, "Container.securityContext", 12, INFO, MONO, "middle", 600)
d.t(C0, 270, "runAsUser=1500", 11, ACC, MONO, "middle", 600)
d.t(C0, 287, "allowPrivilegeEscalation=false", 11, MUTED, MONO)

# Zone 2: Merged effective context (FOCAL ACC)
d.tone(COL1_X, 348, COL1_W, 92, ACC, r=6, op="14", sw=1.4)
d.t(C1, 370, "1 병합 결과 (Container 우선)", 13, ACC, KR, "middle", 600)
d.t(C1, 392, "runAsUser=1500 (1000 덮어씀)", 12, INK, KR)
d.t(C1, 412, "fsGroup=2000 (Pod 전용 유지)", 12, OK, KR)
d.t(C1, 431, "allowPrivilegeEscalation=false", 11, MUTED, MONO)

# Zone 3: Container user namespace
d.tone(COL1_X, 508, COL1_W, 80, OK, r=6, op="10", sw=1.1)
d.t(C1, 530, "2 컨테이너 user namespace", 13, OK, KR, "middle", 600)
d.t(C1, 552, "내부 UID 1500 유지 · no_new_privs", 12, INK, KR)
d.t(C1, 574, "UID 0 이어도 호스트 비특권", 12, WARN, KR)

# Zone 3: Host Kernel (idmap)
d.tone(COL2_X, 508, COL2_W, 80, OK, r=6, op="12", sw=1.2)
d.t(C2, 530, "3 호스트 커널 (idmap)", 13, OK, KR, "middle", 600)
d.t(C2, 552, "호스트 비특권 UID 65536+", 12, OK, KR, "middle", 600)
d.t(C2, 574, "탈출 시 호스트 root 차단", 12, MUTED, KR)

LEG_Y = 620
assert LEG_Y + 48 == H
d.legend(LEG_Y, [
    ("선언 입력", INFO),
    ("병합 규칙(핵심)", ACC),
    ("격리·UID 매핑", OK),
    ("컨테이너/호스트 경계", WARN),
])

out = os.path.join(ASSETS, "02-01.securitycontext-merge-userns.svg")
d.save(out)
print("wrote", out)
